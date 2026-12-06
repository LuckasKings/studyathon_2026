"""Analise epidemiologica e econometrica oficial da Fase 2 (Study-a-thon 2026 - Time 03 Coracao Gauderio).

Le exclusivamente `dados/processed/coorte.parquet` (n = 460.627) e
`dados/processed/painel_anual.parquet` (n = 1.842.508), aplicando:
- Guarda programatica anti-leakage bloqueando todas as variaveis `out_*`;
- Descritiva da linha de base pelas 4 trajetorias economicas (`out_trajetoria_cv`),
  matriz de transicao bienal (`I00-I99` e sensibilidade 14 grupos), distribuicao
  de custos (`out_gasto_cv`), controle de variancia por UF (Wilson + Empirical Bayes)
  e curva anual de Pareto / persistencia (2022 -> 2023 -> 2024 -> 2025);
- Modelo 1: Logit Multinomial (`MNLogit` com erro-padrao clusterizado por `uf_res` e AME
  em pontos percentuais) + Logit Binario de entrada incidente no Top 5% com validacao
  fora da amostra (split estratificado 70/30, seed=42, AUC-ROC e Brier Score);
- Modelo 2: Modelo em Duas Partes (Two-Part Model: Logit + GLM logaritmico) com
  Teste de Park Modificado, Teste de Pregibon, calibracao por decis e efeitos marginais
  combinados em R$ por G-computation;
- Modelo 3: Estratificacao farmacoeconomica nos subgrupos homogeneos de Doenca Isquemica
  (`I20-I25`, Atorvastatina e Clopidogrel) e Insuficiencia Cardiaca (`I50`, Sacubitril/Valsartana
  e Dapagliflozina), incluindo robustez por IPTW (pesos estabilizados truncados P1-P99 e SMD);
- Sensibilidades obrigatorias (S1 a S6): custo por mes vivo, sobreviventes, rastreaveis,
  14 grupos + dialise, subcoorte IMC (MNAR sem imputacao) e simulacao de impacto
  orcamentario no SUS (incluindo sensibilidade externa BPS/CONITEC para Dapagliflozina).

Uso:
  .\\.venv\\Scripts\\python.exe src/analytics/analise_picot.py
"""

from __future__ import annotations

import json
import math
import time
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from patsy import dmatrix
from scipy import stats
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split

COORTE_PATH = Path("dados/processed/coorte.parquet")
PAINEL_PATH = Path("dados/processed/painel_anual.parquet")
OUTPUT_JSON_PATH = Path("src/analytics/resultados_estatisticos.json")
SEED = 42

# Guarda programatica anti-leakage: nenhuma coluna `out_*` ou identificador pode entrar como preditora.
FORBIDDEN_PREFIXES = ("out_",)
FORBIDDEN_STATIC = frozenset(
    {
        "patient_id",
        "ano_nascimento",
        "munic_res",
        "out_ativo_2425",
        "out_gasto_cv",
        "out_gasto_sih_cv",
        "out_gasto_sia_cv",
        "out_gasto_14g",
        "out_gasto_cv_mais_dialise",
        "out_gasto_i20_i25",
        "out_gasto_i30_i52",
        "out_gasto_i50",
        "out_n_int_cv",
        "out_diarias_cv",
        "out_diarias_uti_cv",
        "out_obito_hosp_cv",
        "out_obito_hosp_qualquer",
        "out_dt_obito_hosp",
        "out_meses_vivos_2425",
        "out_gasto_cv_por_mes_vivo",
        "out_top5_cv",
        "out_top5_14g",
        "out_trajetoria_cv",
        "out_trajetoria_14g",
        "out_ceaf_meses_dapa",
        "cep",
    }
)
FORBIDDEN_PREDICTORS: frozenset[str] = FORBIDDEN_STATIC
LEAKAGE_CHECKS_EXECUTED = 0


def build_forbidden_predictors(columns: list[str] | pd.Index) -> frozenset[str]:
    """Constroi conjunto completo de variaveis proibidas incluindo todas as colunas `out_*`."""
    out_cols = {c for c in columns if any(c.startswith(p) for p in FORBIDDEN_PREFIXES)}
    return frozenset(FORBIDDEN_STATIC | out_cols)


def validate_predictors_no_leakage(predictors: list[str], forbidden: frozenset[str]) -> None:
    """Valida via assert que nenhum preditor pertence a lista anti-leakage."""
    global LEAKAGE_CHECKS_EXECUTED
    overlap = sorted(p for p in predictors if p in forbidden or any(p.startswith(px) for px in FORBIDDEN_PREFIXES))
    assert not overlap, f"VIOLACAO ANTI-DATA-LEAKAGE: preditores proibidos detectados -> {overlap}"
    LEAKAGE_CHECKS_EXECUTED += 1


def extract_predictors_from_formula(formula: str, available_cols: set[str]) -> list[str]:
    """Extrai nomes de colunas utilizados no lado direito de uma formula Patsy."""
    rhs = formula.split("~", 1)[1]
    found = []
    for col in available_cols:
        if col in rhs:
            # Garante correspondencia de token exato
            import re

            if re.search(rf"\b{re.escape(col)}\b", rhs):
                found.append(col)
    return sorted(found)


def r_round(val: float | int | np.floating | None, digits: int = 4) -> float | None:
    if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
        return None
    return round(float(val), digits)


def wilson_ci(k: int | float, n: int | float, z: float = 1.959963984540054) -> tuple[float, float]:
    """Intervalo de confianca de Wilson (95%) para proporcoes."""
    if n <= 0:
        return (0.0, 0.0)
    p = float(k) / float(n)
    denom = 1.0 + (z**2) / float(n)
    center = (p + (z**2) / (2.0 * float(n))) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z**2) / (4.0 * float(n))) / float(n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def compute_distribution_stats(arr: np.ndarray) -> dict[str, Any]:
    """Estatisticas completas para variaveis assimetricas (zeros, media, mediana, IIQ, P95, P99, max, skewness)."""
    x = np.asarray(arr, dtype=np.float64)
    n = len(x)
    if n == 0:
        return {"n": 0}
    q25, q50, q75, q90, q95, q99 = np.percentile(x, [25, 50, 75, 90, 95, 99])
    pct_zeros = float((x == 0).mean() * 100.0)
    mean_v = float(x.mean())
    std_v = float(x.std(ddof=1)) if n > 1 else 0.0
    skew_v = float(stats.skew(x, bias=False)) if n > 2 and std_v > 0 else 0.0
    return {
        "n": int(n),
        "soma_total": round(float(x.sum()), 2),
        "pct_zeros": round(pct_zeros, 2),
        "media": round(mean_v, 2),
        "dp": round(std_v, 2),
        "mediana": round(float(q50), 2),
        "p25": round(float(q25), 2),
        "p75": round(float(q75), 2),
        "iiq": round(float(q75 - q25), 2),
        "p90": round(float(q90), 2),
        "p95": round(float(q95), 2),
        "p99": round(float(q99), 2),
        "maximo": round(float(x.max()), 2),
        "skewness": round(skew_v, 4),
    }


def empirical_bayes_shrinkage(agg_df: pd.DataFrame, count_col: str, rate_name: str) -> dict[str, Any]:
    """Empirical Bayes Shrinkage (Martuzzi-Hills / Beta-Binomial) + Wilson IC 95% por estrato."""
    k = agg_df[count_col].to_numpy(dtype=float)
    n = agg_df["n"].to_numpy(dtype=float)
    total_n = float(n.sum())
    p_raw = k / n
    p_bar = float(k.sum()) / total_n
    n_bar = float(n.mean())

    v_obs = float(np.sum(n * (p_raw - p_bar) ** 2) / total_n)
    v_samp = (p_bar * (1.0 - p_bar)) / n_bar if n_bar > 0 else 0.0
    tau2 = max(0.0, v_obs - v_samp)

    rows = []
    for idx, row in agg_df.iterrows():
        ki = float(row[count_col])
        ni = float(row["n"])
        pi = ki / ni
        ci_l, ci_u = wilson_ci(ki, ni)
        w = 0.0 if (tau2 == 0.0 or p_bar in (0.0, 1.0)) else tau2 / (tau2 + (p_bar * (1.0 - p_bar)) / ni)
        eb = w * pi + (1.0 - w) * p_bar
        rows.append(
            {
                "uf_res": str(row["uf_res"]),
                "n": int(ni),
                count_col: int(ki),
                f"{rate_name}_bruta_pct": round(pi * 100.0, 2),
                "wilson_ic95_inf_pct": round(ci_l * 100.0, 2),
                "wilson_ic95_sup_pct": round(ci_u * 100.0, 2),
                "eb_peso_proprio": round(w, 4),
                f"{rate_name}_eb_pct": round(eb * 100.0, 2),
            }
        )
    return {
        "metadados_shrinkage": {
            "taxa_global_pct": round(p_bar * 100.0, 4),
            "variancia_observada": round(v_obs, 8),
            "variancia_amostral_esperada": round(v_samp, 8),
            "tau2_entre_ufs": round(tau2, 8),
        },
        "estratos": rows,
    }


def summarize_trajectory_group(df: pd.DataFrame, total_n: int, total_base_gasto: float, total_out_gasto: float) -> dict[str, Any]:
    """Descritiva completa de linha de base e desfecho para um estrato da coorte."""
    n = int(len(df))
    age = df["idade_indice"].to_numpy(dtype=float)
    q_age = np.percentile(age, [25, 50, 75])

    fem_n = int((df["sexo"] == "FEMININO").sum())
    hist_n = int(df["teve_hist_cm_antes_2022"].sum())

    raca_counts = df["raca_cor"].value_counts().to_dict()
    raca_dict = {
        str(k): {"n": int(v), "pct": round(int(v) / n * 100.0, 2)}
        for k, v in raca_counts.items()
    }
    reg_counts = df["regiao_res"].value_counts().to_dict()
    reg_dict = {
        str(k): {"n": int(v), "pct": round(int(v) / n * 100.0, 2)}
        for k, v in reg_counts.items()
    }

    bin_cols_base = [
        "base_dm",
        "base_obesidade",
        "base_esteatose_nash",
        "base_hipertensao",
        "base_isquemica",
        "base_iam",
        "base_ic",
        "base_outras_coracao",
        "base_cerebrovasc",
        "base_arterias",
        "base_drc_ou_dialise",
        "base_oncologia",
        "base_teve_uti_cv",
        "base_upa_frequente_3p",
        "base_teve_cardiologista",
        "base_teve_ecocardiograma",
        "base_desloc_intermun_cv",
        "base_ceaf_dapa",
        "base_ceaf_sacub",
        "base_ceaf_atorva",
        "base_ceaf_clopid",
        "base_ceaf_qualquer_cv",
    ]
    flags_summary = {}
    for col in bin_cols_base:
        cnt = int(df[col].sum())
        flags_summary[col] = {"n": cnt, "pct": round(cnt / n * 100.0, 2)}

    # Multimorbidade e utilizacao continua basal
    q_ngrp = np.percentile(df["base_n_grupos_cm"].to_numpy(dtype=float), [25, 50, 75])
    n_int_base_ge1 = int((df["base_n_int_cv"] >= 1).sum())
    n_upa_base_ge1 = int((df["base_n_upa"] >= 1).sum())

    # IMC valido apenas onde base_tem_imc == 1 (MNAR)
    imc_sub = df.loc[df["base_tem_imc"] == 1, "base_imc_mediano"].dropna().to_numpy(dtype=float)
    n_imc = len(imc_sub)
    if n_imc > 0:
        q_imc = np.percentile(imc_sub, [25, 50, 75])
        imc_stats = {
            "n_com_imc": int(n_imc),
            "cobertura_imc_pct": round(n_imc / n * 100.0, 2),
            "mediana": round(float(q_imc[1]), 2),
            "p25": round(float(q_imc[0]), 2),
            "p75": round(float(q_imc[2]), 2),
            "iiq": round(float(q_imc[2] - q_imc[0]), 2),
            "media": round(float(imc_sub.mean()), 2),
            "dp": round(float(imc_sub.std(ddof=1)), 2),
        }
    else:
        imc_stats = {"n_com_imc": 0, "cobertura_imc_pct": 0.0}

    # Gastos basais e desfecho
    base_gasto_stats = compute_distribution_stats(df["base_gasto_cv"].to_numpy())
    base_gasto_stats["participacao_gasto_total_pct"] = round(
        base_gasto_stats["soma_total"] / total_base_gasto * 100.0, 2
    )

    out_gasto_stats = compute_distribution_stats(df["out_gasto_cv"].to_numpy())
    out_gasto_stats["participacao_gasto_total_pct"] = round(
        out_gasto_stats["soma_total"] / total_out_gasto * 100.0, 2
    )
    out_sih_sum = float(df["out_gasto_sih_cv"].sum())
    out_sia_sum = float(df["out_gasto_sia_cv"].sum())

    # Internacoes, diarias e obitos em 2024-2025
    n_int_out_ge1 = int((df["out_n_int_cv"] >= 1).sum())
    diarias_all = df["out_diarias_cv"].to_numpy(dtype=float)
    q_d_all = np.percentile(diarias_all, [25, 50, 75])
    diarias_int = df.loc[df["out_n_int_cv"] >= 1, "out_diarias_cv"].to_numpy(dtype=float)
    if len(diarias_int) > 0:
        q_d_int = np.percentile(diarias_int, [25, 50, 75])
        diarias_int_dict = {
            "n_internados": int(len(diarias_int)),
            "mediana": round(float(q_d_int[1]), 2),
            "p25": round(float(q_d_int[0]), 2),
            "p75": round(float(q_d_int[2]), 2),
            "iiq": round(float(q_d_int[2] - q_d_int[0]), 2),
            "media": round(float(diarias_int.mean()), 2),
        }
    else:
        diarias_int_dict = {"n_internados": 0}

    n_uti_out = int((df["out_diarias_uti_cv"] > 0).sum())
    ob_cv = int(df["out_obito_hosp_cv"].sum())
    ob_cv_l, ob_cv_u = wilson_ci(ob_cv, n)
    ob_qq = int(df["out_obito_hosp_qualquer"].sum())
    ob_qq_l, ob_qq_u = wilson_ci(ob_qq, n)
    ativo_n = int(df["out_ativo_2425"].sum())
    perda_n = n - ativo_n

    return {
        "n": n,
        "pct_coorte": round(n / total_n * 100.0, 2),
        "idade_indice": {
            "media": round(float(age.mean()), 2),
            "dp": round(float(age.std(ddof=1)), 2),
            "mediana": round(float(q_age[1]), 2),
            "p25": round(float(q_age[0]), 2),
            "p75": round(float(q_age[2]), 2),
            "iiq": round(float(q_age[2] - q_age[0]), 2),
        },
        "sexo_feminino": {"n": fem_n, "pct": round(fem_n / n * 100.0, 2)},
        "teve_hist_cm_antes_2022": {"n": hist_n, "pct": round(hist_n / n * 100.0, 2)},
        "raca_cor": raca_dict,
        "regiao_res": reg_dict,
        "variaveis_clinicas_assistenciais_ceaf_base": flags_summary,
        "base_n_grupos_cm": {
            "media": round(float(df["base_n_grupos_cm"].mean()), 2),
            "mediana": round(float(q_ngrp[1]), 2),
            "p25": round(float(q_ngrp[0]), 2),
            "p75": round(float(q_ngrp[2]), 2),
        },
        "base_internacao_cv_ge1": {
            "n": n_int_base_ge1,
            "pct": round(n_int_base_ge1 / n * 100.0, 2),
            "media_internacoes": round(float(df["base_n_int_cv"].mean()), 3),
        },
        "base_upa_ge1": {
            "n": n_upa_base_ge1,
            "pct": round(n_upa_base_ge1 / n * 100.0, 2),
            "media_atendimentos": round(float(df["base_n_upa"].mean()), 3),
        },
        "base_ceaf_meses_cv_media": round(float(df["base_ceaf_meses_cv"].mean()), 2),
        "imc_base_mnar_subcoorte": imc_stats,
        "base_gasto_cv": base_gasto_stats,
        "out_gasto_cv": out_gasto_stats,
        "out_gasto_decomposicao_sih_sia": {
            "sih_soma_total": round(out_sih_sum, 2),
            "sih_pct_gasto_cv": round(out_sih_sum / out_gasto_stats["soma_total"] * 100.0, 2)
            if out_gasto_stats["soma_total"] > 0
            else 0.0,
            "sia_soma_total": round(out_sia_sum, 2),
            "sia_pct_gasto_cv": round(out_sia_sum / out_gasto_stats["soma_total"] * 100.0, 2)
            if out_gasto_stats["soma_total"] > 0
            else 0.0,
        },
        "out_gasto_cv_por_mes_vivo": compute_distribution_stats(df["out_gasto_cv_por_mes_vivo"].to_numpy()),
        "out_internacoes_e_diarias_cv": {
            "internados_ge1_n": n_int_out_ge1,
            "internados_ge1_pct": round(n_int_out_ge1 / n * 100.0, 2),
            "total_internacoes_cv": int(df["out_n_int_cv"].sum()),
            "total_diarias_cv": int(df["out_diarias_cv"].sum()),
            "diarias_geral_mediana": round(float(q_d_all[1]), 2),
            "diarias_geral_iiq": round(float(q_d_all[2] - q_d_all[0]), 2),
            "diarias_entre_internados": diarias_int_dict,
            "uso_uti_cv_n": n_uti_out,
            "uso_uti_cv_pct": round(n_uti_out / n * 100.0, 2),
            "total_diarias_uti_cv": int(df["out_diarias_uti_cv"].sum()),
        },
        "out_obito_hosp_cv": {
            "n": ob_cv,
            "taxa_pct": round(ob_cv / n * 100.0, 2),
            "wilson_ic95_pct": [round(ob_cv_l * 100.0, 2), round(ob_cv_u * 100.0, 2)],
        },
        "out_obito_hosp_qualquer": {
            "n": ob_qq,
            "taxa_pct": round(ob_qq / n * 100.0, 2),
            "wilson_ic95_pct": [round(ob_qq_l * 100.0, 2), round(ob_qq_u * 100.0, 2)],
        },
        "rastreabilidade_2425": {
            "ativos_n": ativo_n,
            "ativos_pct": round(ativo_n / n * 100.0, 2),
            "perda_seguimento_n": perda_n,
            "perda_seguimento_pct": round(perda_n / n * 100.0, 2),
        },
    }


def compute_transition_matrix(df: pd.DataFrame, base_col: str, out_col: str, base_cost_col: str, out_cost_col: str) -> dict[str, Any]:
    """Matriz de transicao bienal Top 5% vs 95% restantes (persistencia vs regressao a media)."""
    n_total = len(df)
    ct = pd.crosstab(df[base_col], df[out_col])
    n00 = int(ct.loc[0, 0])
    n01 = int(ct.loc[0, 1])
    n10 = int(ct.loc[1, 0])
    n11 = int(ct.loc[1, 1])
    n_base_top5 = n10 + n11
    n_out_top5 = n01 + n11

    p95_base = float(df.loc[df[base_col] == 1, base_cost_col].min())
    p95_out = float(df.loc[df[out_col] == 1, out_cost_col].min())
    gasto_out_total = float(df[out_cost_col].sum())
    gasto_incidente = float(df.loc[(df[base_col] == 0) & (df[out_col] == 1), out_cost_col].sum())
    gasto_persistente = float(df.loc[(df[base_col] == 1) & (df[out_col] == 1), out_cost_col].sum())

    return {
        "n_total": int(n_total),
        "corte_p95_base_min_reais": round(p95_base, 2),
        "corte_p95_out_min_reais": round(p95_out, 2),
        "celulas": {
            "Estavel_Baixo_Custo_0_0": n00,
            "Incidente_Novo_Top5_0_1": n01,
            "Transitorio_Saiu_1_0": n10,
            "Persistente_Top5_1_1": n11,
        },
        "n_base_top5": n_base_top5,
        "n_out_top5": n_out_top5,
        "taxa_persistencia_pct": round(n11 / n_base_top5 * 100.0, 2),
        "taxa_regressao_media_pct": round(n10 / n_base_top5 * 100.0, 2),
        "taxa_incidencia_entre_95pct_pct": round(n01 / (n00 + n01) * 100.0, 2),
        "participacao_incidentes_no_top5_futuro_pct": round(n01 / n_out_top5 * 100.0, 2),
        "gasto_out_total_reais": round(gasto_out_total, 2),
        "gasto_out_incidentes_reais": round(gasto_incidente, 2),
        "gasto_out_incidentes_pct": round(gasto_incidente / gasto_out_total * 100.0, 2),
        "gasto_out_persistentes_reais": round(gasto_persistente, 2),
        "gasto_out_persistentes_pct": round(gasto_persistente / gasto_out_total * 100.0, 2),
    }


def analyze_annual_panel(painel_df: pd.DataFrame) -> dict[str, Any]:
    """Curva anual de concentracao Pareto (Top 1%, 5%, 10%) e persistencia ano a ano (2022 -> 2025)."""
    anos_resumo = []
    for ano in [2022, 2023, 2024, 2025]:
        sub = painel_df[painel_df["ano"] == ano].sort_values("gasto_cv", ascending=False)
        n = len(sub)
        g = sub["gasto_cv"].to_numpy(dtype=np.float64)
        tot = float(g.sum())
        n1 = max(1, int(round(0.01 * n)))
        n5 = int(sub["top5_cv_ano"].sum())
        n10 = max(1, int(round(0.10 * n)))
        stats_g = compute_distribution_stats(g)
        anos_resumo.append(
            {
                "ano": int(ano),
                "n_pacientes": int(n),
                "ativos_gasto_cv_pos_n": int((g > 0).sum()),
                "ativos_gasto_cv_pos_pct": round(float((g > 0).mean() * 100.0), 2),
                "pct_zeros": stats_g["pct_zeros"],
                "soma_gasto_cv": stats_g["soma_total"],
                "media": stats_g["media"],
                "mediana": stats_g["mediana"],
                "p95": stats_g["p95"],
                "p99": stats_g["p99"],
                "skewness": stats_g["skewness"],
                "pareto_top1_pct_gasto": round(float(g[:n1].sum() / tot * 100.0), 2),
                "pareto_top5_pct_gasto": round(float(sub.loc[sub["top5_cv_ano"] == 1, "gasto_cv"].sum() / tot * 100.0), 2),
                "pareto_top10_pct_gasto": round(float(g[:n10].sum() / tot * 100.0), 2),
                "corte_top5_ano_min_reais": round(float(sub.loc[sub["top5_cv_ano"] == 1, "gasto_cv"].min()), 2),
                "n_int_cv": int(sub["n_int_cv"].sum()),
                "obito_hosp_cv": int(sub["obito_hosp_cv"].sum()),
            }
        )

    # Pivot por patient_id x ano para transicoes anuais exatas
    piv = painel_df.pivot(index="patient_id", columns="ano", values="top5_cv_ano")
    transicoes_anuais = []
    for a1, a2 in [(2022, 2023), (2023, 2024), (2024, 2025)]:
        s1 = piv[a1].to_numpy()
        s2 = piv[a2].to_numpy()
        n_top_a1 = int((s1 == 1).sum())
        n_pers = int(((s1 == 1) & (s2 == 1)).sum())
        n_saiu = int(((s1 == 1) & (s2 == 0)).sum())
        n_novo = int(((s1 == 0) & (s2 == 1)).sum())
        transicoes_anuais.append(
            {
                "transicao": f"{a1}->{a2}",
                "n_top5_origem": n_top_a1,
                "n_persistente": n_pers,
                "n_saiu_regressao": n_saiu,
                "n_incidente_novo": n_novo,
                "taxa_persistencia_pct": round(n_pers / n_top_a1 * 100.0, 2),
                "taxa_regressao_media_pct": round(n_saiu / n_top_a1 * 100.0, 2),
            }
        )

    soma_anos_top5 = piv.sum(axis=1).value_counts().sort_index().to_dict()
    contagem_anos = {
        f"{int(k)}_anos_no_top5": {"n": int(v), "pct": round(int(v) / len(piv) * 100.0, 3)}
        for k, v in soma_anos_top5.items()
    }

    return {
        "serie_anual_pareto": anos_resumo,
        "transicoes_ano_a_ano": transicoes_anuais,
        "frequencia_anos_no_top5_2022_2025": contagem_anos,
    }


def _softmax_mnlogit(logits: np.ndarray) -> np.ndarray:
    m = np.maximum(0.0, logits.max(axis=1, keepdims=True))
    e0 = np.exp(-m)
    ej = np.exp(logits - m)
    denom = e0 + ej.sum(axis=1, keepdims=True)
    out = np.empty((logits.shape[0], logits.shape[1] + 1), dtype=np.float64)
    out[:, 0] = (e0 / denom).ravel()
    out[:, 1:] = ej / denom
    return out


def _ame_from_chunk_logits(
    Xc: np.ndarray,
    logits: np.ndarray,
    B: np.ndarray,
    B_full: np.ndarray,
    col_specs: list[dict[str, Any]],
    J: int,
) -> np.ndarray:
    P = _softmax_mnlogit(logits)
    sums = np.zeros((len(col_specs), J), dtype=np.float64)
    for i_spec, spec in enumerate(col_specs):
        if spec["type"] == "binary":
            col_idx = spec["idx"]
            x_col = Xc[:, col_idx : col_idx + 1]
            logits_0 = logits - x_col * B[col_idx : col_idx + 1, :]
            logits_1 = logits_0 + B[col_idx : col_idx + 1, :]
            P0 = _softmax_mnlogit(logits_0)
            P1 = _softmax_mnlogit(logits_1)
            sums[i_spec] = (P1 - P0).sum(axis=0)
        elif spec["type"] == "categorical":
            col_idx = spec["idx"]
            logits_ref = logits.copy()
            for gi in spec["group_idxs"]:
                logits_ref -= Xc[:, gi : gi + 1] * B[gi : gi + 1, :]
            logits_tgt = logits_ref + B[col_idx : col_idx + 1, :]
            Pr = _softmax_mnlogit(logits_ref)
            Pt = _softmax_mnlogit(logits_tgt)
            sums[i_spec] = (Pt - Pr).sum(axis=0)
        else:
            col_idx = spec["idx"]
            bk = B_full[col_idx, :]
            p_bar_b = (P * bk).sum(axis=1, keepdims=True)
            sums[i_spec] = (P * (bk - p_bar_b)).sum(axis=0)
    return sums


def _compute_mnlogit_ame_and_jac(
    X: np.ndarray,
    theta: np.ndarray,
    col_specs: list[dict[str, Any]],
    n_alt: int,
    eps: float = 1e-6,
) -> tuple[np.ndarray, np.ndarray]:
    """Calcula AMEs e matriz Jacobiana d(AME)/d(theta) reutilizando logits base por chunk."""
    n_features = X.shape[1]
    J = n_alt + 1
    N = X.shape[0]
    B = theta.reshape((n_features, n_alt), order="F")
    B_full = np.hstack([np.zeros((n_features, 1), dtype=np.float64), B])

    sums_base = np.zeros((len(col_specs), J), dtype=np.float64)
    sums_pert = np.zeros((len(theta), len(col_specs), J), dtype=np.float64)
    chunk = 100_000

    for start in range(0, N, chunk):
        end = min(N, start + chunk)
        Xc = X[start:end]
        logits_base = Xc @ B
        sums_base += _ame_from_chunk_logits(Xc, logits_base, B, B_full, col_specs, J)

        for k in range(len(theta)):
            alt_idx = k // n_features
            feat_idx = k % n_features
            Bp = B.copy()
            Bp[feat_idx, alt_idx] += eps
            Bp_full = B_full.copy()
            Bp_full[feat_idx, alt_idx + 1] += eps
            logits_p = logits_base.copy()
            logits_p[:, alt_idx] += eps * Xc[:, feat_idx]
            sums_pert[k] += _ame_from_chunk_logits(Xc, logits_p, Bp, Bp_full, col_specs, J)

    ame_base = (sums_base / float(N)).ravel()
    jac = ((sums_pert / float(N)).reshape(len(theta), -1).T - ame_base[:, None]) / eps
    return ame_base, jac


def fit_mnlogit_model(df: pd.DataFrame, forbidden: frozenset[str]) -> dict[str, Any]:
    """Modelo 1A: Logit Multinomial (4 trajetorias) com SE clusterizado por UF e AME via Metodo Delta."""
    work = df.copy()
    work["idade_10"] = (work["idade_indice"].astype(float) - 60.0) / 10.0
    work["raca_cor_mod"] = work["raca_cor"].replace(
        {"INDIGENA": "OUTRAS_NAO_DECL", "NAO_DECLARADA": "OUTRAS_NAO_DECL"}
    )
    traj_map = {
        "Estavel_Baixo_Custo": 0,
        "Incidente_Novo_Top5": 1,
        "Transitorio_Saiu": 2,
        "Persistente_Top5": 3,
    }
    inv_traj = {v: k for k, v in traj_map.items()}
    work["traj_code"] = work["out_trajetoria_cv"].map(traj_map).astype(int)

    formula = (
        "traj_code ~ idade_10 + C(sexo, Treatment('FEMININO')) + "
        "C(regiao_res, Treatment('Sudeste')) + C(raca_cor_mod, Treatment('BRANCA')) + "
        "teve_hist_cm_antes_2022 + base_dm + base_obesidade + base_hipertensao + "
        "base_isquemica + base_ic + base_cerebrovasc + base_arterias + "
        "base_drc_ou_dialise + base_oncologia + base_n_grupos_cm + "
        "base_n_int_cv + base_teve_uti_cv + base_upa_frequente_3p + "
        "base_teve_cardiologista + base_teve_ecocardiograma + "
        "base_desloc_intermun_cv + base_ceaf_qualquer_cv"
    )
    preds = extract_predictors_from_formula(formula, set(df.columns))
    validate_predictors_no_leakage(preds, forbidden)

    se_type = "cluster_uf_res"
    try:
        mn = smf.mnlogit(formula, data=work).fit(
            method="lbfgs",
            maxiter=1000,
            disp=False,
            cov_type="cluster",
            cov_kwds={"groups": work["uf_res"]},
        )
    except Exception:
        se_type = "HC1_fallback"
        mn = smf.mnlogit(formula, data=work).fit(
            method="lbfgs",
            maxiter=1000,
            disp=False,
            cov_type="HC1",
        )

    params_df = mn.params  # shape (P, 3) com colunas [0, 1, 2] -> classes 1, 2, 3
    bse_df = mn.bse
    pvals_df = mn.pvalues

    # Coeficientes e RRR (OR relativa a Estavel_Baixo_Custo)
    rrr_por_classe: dict[str, list[dict[str, Any]]] = {}
    for col_idx, traj_code in enumerate([1, 2, 3]):
        traj_name = inv_traj[traj_code]
        rows = []
        traj_key = col_idx if col_idx in params_df.columns else str(traj_code)
        for term in params_df.index:
            beta = float(params_df.loc[term, traj_key])
            se = float(bse_df.loc[term, traj_key])
            pv = float(pvals_df.loc[term, traj_key])
            z = beta / se if se > 0 else 0.0
            ci_l = math.exp(beta - 1.959963984540054 * se)
            ci_u = math.exp(beta + 1.959963984540054 * se)
            rows.append(
                {
                    "termo": str(term),
                    "beta": round(beta, 4),
                    "erro_padrao": round(se, 4),
                    "z": round(z, 3),
                    "rrr_ou_or": round(math.exp(beta), 4),
                    "ic95_inf": round(ci_l, 4),
                    "ic95_sup": round(ci_u, 4),
                    "p_valor": float(f"{pv:.6g}"),
                    "significativo_5pct": bool(pv < 0.05),
                }
            )
        rrr_por_classe[traj_name] = rows

    # AME em pontos percentuais (Delta Method com matriz covariancia clusterizada)
    X = np.asarray(mn.model.exog, dtype=np.float64)
    exog_names = list(mn.model.exog_names)
    # Em statsmodels MNLogit, params.to_numpy() tem shape (P, J-1); ordem Fortran = stacking por coluna
    theta = params_df.to_numpy(dtype=np.float64).ravel(order="F")
    cov_mat = mn.cov_params().to_numpy(dtype=np.float64)

    # Identifica grupos categoricos e variaveis binarias/continuas
    reg_idxs = [i for i, nm in enumerate(exog_names) if nm.startswith("C(regiao_res")]
    raca_idxs = [i for i, nm in enumerate(exog_names) if nm.startswith("C(raca_cor_mod")]
    sexo_idxs = [i for i, nm in enumerate(exog_names) if nm.startswith("C(sexo")]
    col_specs: list[dict[str, Any]] = []
    for i, nm in enumerate(exog_names):
        if nm == "Intercept":
            continue
        if i in reg_idxs:
            col_specs.append({"name": nm, "idx": i, "type": "categorical", "group_idxs": reg_idxs})
        elif i in raca_idxs:
            col_specs.append({"name": nm, "idx": i, "type": "categorical", "group_idxs": raca_idxs})
        elif i in sexo_idxs:
            col_specs.append({"name": nm, "idx": i, "type": "categorical", "group_idxs": sexo_idxs})
        elif nm in {"idade_10", "base_n_grupos_cm", "base_n_int_cv"}:
            col_specs.append({"name": nm, "idx": i, "type": "continuous"})
        else:
            col_specs.append({"name": nm, "idx": i, "type": "binary"})

    ame_base, jac = _compute_mnlogit_ame_and_jac(X, theta, col_specs, n_alt=3)

    ame_cov_diag = np.einsum("ij,jk,ik->i", jac, cov_mat, jac)
    ame_se = np.sqrt(np.maximum(0.0, ame_cov_diag))

    ame_mat = ame_base.reshape((len(col_specs), 4))
    se_mat = ame_se.reshape((len(col_specs), 4))
    ame_results = []
    for r_i, spec in enumerate(col_specs):
        entry: dict[str, Any] = {"termo": spec["name"], "tipo_efeito": spec["type"]}
        for j in range(4):
            tname = inv_traj[j]
            val_pp = float(ame_mat[r_i, j] * 100.0)
            se_pp = float(se_mat[r_i, j] * 100.0)
            z_v = val_pp / se_pp if se_pp > 0 else 0.0
            pv = float(2.0 * (1.0 - stats.norm.cdf(abs(z_v)))) if se_pp > 0 else 1.0
            entry[tname] = {
                "ame_pp": round(val_pp, 4),
                "se_pp": round(se_pp, 4),
                "ic95_inf_pp": round(val_pp - 1.959963984540054 * se_pp, 4),
                "ic95_sup_pp": round(val_pp + 1.959963984540054 * se_pp, 4),
                "p_valor": float(f"{pv:.6g}"),
            }
        ame_results.append(entry)

    return {
        "formula": formula,
        "preditores_linha_de_base": preds,
        "nota_especificacao": (
            "Agrupamento de INDIGENA (n=130, 0 eventos em Persistente_Top5) com NAO_DECLARADA "
            "em OUTRAS_NAO_DECL para evitar separacao quase-completa na verossimilhanca multinomial. "
            "base_gasto_cv e base_top5_cv excluidos do MNLogit global pois definem deterministicamente "
            "o par inicial (Persistente/Transitorio vs Incidente/Estavel)."
        ),
        "n_observacoes": int(mn.nobs),
        "convergencia": bool(mn.mle_retvals.get("converged", False)),
        "iteracoes": int(mn.mle_retvals.get("iterations", 0)),
        "erro_padrao_tipo": se_type,
        "n_clusters_uf": int(work["uf_res"].nunique()),
        "log_likelihood": round(float(mn.llf), 2),
        "log_likelihood_nulo": round(float(mn.llnull), 2),
        "pseudo_r2_mcfadden": round(float(mn.prsquared), 4),
        "aic": round(float(mn.aic), 2),
        "bic": round(float(mn.bic), 2),
        "rrr_por_trajetoria_vs_estavel": rrr_por_classe,
        "ame_pontos_percentuais": ame_results,
    }


def _extract_logit_coefs(model: Any) -> list[dict[str, Any]]:
    conf = model.conf_int()
    rows = []
    for term in model.params.index:
        beta = float(model.params[term])
        se = float(model.bse[term])
        z_v = float(model.tvalues[term])
        pv = float(model.pvalues[term])
        ci_l = math.exp(float(conf.loc[term, 0]))
        ci_u = math.exp(float(conf.loc[term, 1]))
        rows.append(
            {
                "termo": str(term),
                "beta": round(beta, 4),
                "erro_padrao": round(se, 4),
                "z": round(z_v, 3),
                "or_ajustada": round(math.exp(beta), 4),
                "ic95_inf": round(ci_l, 4),
                "ic95_sup": round(ci_u, 4),
                "p_valor": float(f"{pv:.6g}"),
                "significativo_5pct": bool(pv < 0.05),
            }
        )
    return rows


def fit_logit_clustered(
    df: pd.DataFrame,
    outcome_col: str,
    formula_rhs: str,
    cluster_col: str,
    forbidden: frozenset[str],
    freq_weights: np.ndarray | None = None,
) -> tuple[Any, dict[str, Any], str]:
    """Ajusta Logit com erro-padrao clusterizado (ou HC1 fallback) e validacao anti-leakage."""
    formula = f"{outcome_col} ~ {formula_rhs}"
    preds = extract_predictors_from_formula(formula, set(df.columns))
    validate_predictors_no_leakage(preds, forbidden)

    work = df.copy()
    work[outcome_col] = work[outcome_col].astype(int)

    if freq_weights is not None:
        # Usa GLM Binomial com var_weights (pesos continuos IPTW/ATO) e sanduiche robusto HC1
        y_arr = work[outcome_col].to_numpy(dtype=float)
        X_df = dmatrix(formula_rhs, data=work, return_type="dataframe")
        se_type = "HC1_weighted"
        fit = sm.GLM(
            y_arr,
            X_df,
            family=sm.families.Binomial(),
            var_weights=freq_weights,
        ).fit(cov_type="HC1")
        y_pred = np.asarray(fit.predict(X_df), dtype=float)
        summary_dict = {
            "desfecho": outcome_col,
            "formula": formula,
            "n_observacoes": int(len(work)),
            "n_eventos": int(y_arr.sum()),
            "convergencia": bool(fit.converged),
            "erro_padrao_tipo": se_type,
            "auc_roc_in_sample": round(float(roc_auc_score(y_arr, y_pred)), 4),
            "brier_score_in_sample": round(float(brier_score_loss(y_arr, y_pred)), 6),
            "coeficientes": _extract_logit_coefs(fit),
        }
        return fit, summary_dict, se_type

    se_type = f"cluster_{cluster_col}"
    try:
        fit = smf.logit(formula, data=work).fit(
            method="newton",
            maxiter=100,
            disp=False,
            cov_type="cluster",
            cov_kwds={"groups": work[cluster_col]},
        )
    except Exception:
        try:
            fit = smf.logit(formula, data=work).fit(
                method="lbfgs",
                maxiter=500,
                disp=False,
                cov_type="cluster",
                cov_kwds={"groups": work[cluster_col]},
            )
        except Exception:
            se_type = "HC1_fallback"
            fit = smf.logit(formula, data=work).fit(
                method="lbfgs",
                maxiter=500,
                disp=False,
                cov_type="HC1",
            )

    y_true = work[outcome_col].to_numpy(dtype=int)
    y_pred = np.asarray(fit.predict(work), dtype=float)
    summary_dict = {
        "desfecho": outcome_col,
        "formula": formula,
        "preditores_linha_de_base": preds,
        "n_observacoes": int(fit.nobs),
        "n_eventos": int(y_true.sum()),
        "eventos_por_variavel_epv": round(float(y_true.sum() / max(1, int(fit.df_model))), 2),
        "convergencia": bool(fit.mle_retvals.get("converged", True)),
        "erro_padrao_tipo": se_type,
        "log_likelihood": round(float(fit.llf), 2),
        "pseudo_r2_mcfadden": round(float(fit.prsquared), 4),
        "aic": round(float(fit.aic), 2),
        "auc_roc_in_sample": round(float(roc_auc_score(y_true, y_pred)), 4),
        "brier_score_in_sample": round(float(brier_score_loss(y_true, y_pred)), 6),
        "coeficientes": _extract_logit_coefs(fit),
    }
    return fit, summary_dict, se_type


def fit_incident_top5_model(df: pd.DataFrame, forbidden: frozenset[str]) -> dict[str, Any]:
    """Modelo 1B: Logit binario para entrada incidente no Top 5% (base_top5_cv == 0) + validacao 70/30."""
    sub = df[df["base_top5_cv"] == 0].copy()
    sub["idade_10"] = (sub["idade_indice"].astype(float) - 60.0) / 10.0
    sub["log_base_gasto_cv"] = np.log1p(sub["base_gasto_cv"].astype(float))
    sub["raca_cor_mod"] = sub["raca_cor"].replace(
        {"INDIGENA": "OUTRAS_NAO_DECL", "NAO_DECLARADA": "OUTRAS_NAO_DECL"}
    )

    rhs = (
        "idade_10 + C(sexo, Treatment('FEMININO')) + "
        "C(regiao_res, Treatment('Sudeste')) + C(raca_cor_mod, Treatment('BRANCA')) + "
        "teve_hist_cm_antes_2022 + base_dm + base_obesidade + base_hipertensao + "
        "base_isquemica + base_ic + base_cerebrovasc + base_arterias + "
        "base_drc_ou_dialise + base_oncologia + base_n_grupos_cm + "
        "base_n_int_cv + base_teve_uti_cv + base_upa_frequente_3p + "
        "base_teve_cardiologista + base_teve_ecocardiograma + "
        "base_desloc_intermun_cv + base_ceaf_qualquer_cv + log_base_gasto_cv"
    )
    preds = extract_predictors_from_formula(f"out_top5_cv ~ {rhs}", set(df.columns))
    validate_predictors_no_leakage(preds, forbidden)

    # Split estratificado 70/30 fixo seed=42
    train_df, test_df = train_test_split(
        sub,
        test_size=0.30,
        random_state=SEED,
        stratify=sub["out_top5_cv"],
    )
    fit_train = smf.logit(f"out_top5_cv ~ {rhs}", data=train_df).fit(method="lbfgs", maxiter=500, disp=False)
    p_train = np.asarray(fit_train.predict(train_df), dtype=float)
    p_test = np.asarray(fit_train.predict(test_df), dtype=float)
    y_train = train_df["out_top5_cv"].to_numpy(dtype=int)
    y_test = test_df["out_top5_cv"].to_numpy(dtype=int)

    # Calibracao por decis no conjunto de teste
    cal_df = pd.DataFrame({"y": y_test, "p": p_test})
    cal_df["decil"] = pd.qcut(cal_df["p"], 10, labels=False, duplicates="drop") + 1
    cal_decis = []
    for d_id, grp in cal_df.groupby("decil"):
        cal_decis.append(
            {
                "decil": int(d_id),
                "n": int(len(grp)),
                "risco_predito_medio_pct": round(float(grp["p"].mean() * 100.0), 3),
                "risco_observado_pct": round(float(grp["y"].mean() * 100.0), 3),
            }
        )

    # Inferencia na subcoorte completa sob risco (n = 437.595) com cluster UF
    fit_full, summary_full, _ = fit_logit_clustered(sub, "out_top5_cv", rhs, "uf_res", forbidden)

    # AME em pontos percentuais (Delta Method) sobre amostra completa
    X_full = np.asarray(fit_full.model.exog, dtype=np.float64)
    beta = fit_full.params.to_numpy(dtype=np.float64)
    cov_b = fit_full.cov_params().to_numpy(dtype=np.float64)
    p_full = np.asarray(fit_full.predict(sub), dtype=np.float64)
    dp_deta = p_full * (1.0 - p_full)

    ame_list = []
    for idx, nm in enumerate(fit_full.model.exog_names):
        if nm == "Intercept":
            continue
        if nm in {"idade_10", "base_n_grupos_cm", "base_n_int_cv", "log_base_gasto_cv"}:
            ame_v = float(np.mean(dp_deta * beta[idx]))
            # Gradiente de (1/N) sum dp_deta * beta_idx w.r.t beta
            grad = np.mean((dp_deta * (1.0 - 2.0 * p_full) * beta[idx])[:, None] * X_full, axis=0)
            grad[idx] += float(np.mean(dp_deta))
        else:
            # Efeito discreto 0 -> 1 mantendo demais covariaveis fixas
            X1 = X_full.copy()
            X0 = X_full.copy()
            # Se dummy categorica, zera as irmaas no grupo
            for prefix in ("C(regiao_res", "C(raca_cor_mod", "C(sexo"):
                if nm.startswith(prefix):
                    for j_idx, j_nm in enumerate(fit_full.model.exog_names):
                        if j_nm.startswith(prefix):
                            X1[:, j_idx] = 0.0
                            X0[:, j_idx] = 0.0
                    break
            X1[:, idx] = 1.0
            X0[:, idx] = 0.0
            p1 = 1.0 / (1.0 + np.exp(-(X1 @ beta)))
            p0 = 1.0 / (1.0 + np.exp(-(X0 @ beta)))
            ame_v = float(np.mean(p1 - p0))
            dp1 = (p1 * (1.0 - p1))[:, None] * X1
            dp0 = (p0 * (1.0 - p0))[:, None] * X0
            grad = np.mean(dp1 - dp0, axis=0)

        se_v = float(math.sqrt(max(0.0, float(grad @ cov_b @ grad))))
        z_v = ame_v / se_v if se_v > 0 else 0.0
        pv = float(2.0 * (1.0 - stats.norm.cdf(abs(z_v)))) if se_v > 0 else 1.0
        ame_list.append(
            {
                "termo": nm,
                "ame_pp": round(ame_v * 100.0, 4),
                "se_pp": round(se_v * 100.0, 4),
                "ic95_inf_pp": round((ame_v - 1.959963984540054 * se_v) * 100.0, 4),
                "ic95_sup_pp": round((ame_v + 1.959963984540054 * se_v) * 100.0, 4),
                "p_valor": float(f"{pv:.6g}"),
            }
        )

    return {
        "validacao_fora_da_amostra_70_30": {
            "seed": SEED,
            "n_treino": int(len(train_df)),
            "eventos_treino": int(y_train.sum()),
            "n_teste": int(len(test_df)),
            "eventos_teste": int(y_test.sum()),
            "auc_roc_treino": round(float(roc_auc_score(y_train, p_train)), 4),
            "auc_roc_teste": round(float(roc_auc_score(y_test, p_test)), 4),
            "brier_score_treino": round(float(brier_score_loss(y_train, p_train)), 6),
            "brier_score_teste": round(float(brier_score_loss(y_test, p_test)), 6),
            "calibracao_decis_teste": cal_decis,
        },
        "modelo_completo_sob_risco": summary_full,
        "ame_pontos_percentuais": ame_list,
    }


def _select_glm_family_from_park(lam: float) -> tuple[str, Any]:
    dists = {
        "Poisson (lambda=1)": (abs(lam - 1.0), sm.families.Poisson(link=sm.families.links.Log())),
        "Gamma (lambda=2)": (abs(lam - 2.0), sm.families.Gamma(link=sm.families.links.Log())),
        "InverseGaussian (lambda=3)": (abs(lam - 3.0), sm.families.InverseGaussian(link=sm.families.links.Log())),
    }
    best_name = min(dists.keys(), key=lambda k: dists[k][0])
    return best_name, dists[best_name][1]


def fit_two_part_model(
    df: pd.DataFrame,
    outcome_col: str,
    rhs: str,
    cluster_col: str,
    gcomp_vars: list[dict[str, Any]],
    forbidden: frozenset[str],
    n_mc_draws: int = 200,
    compute_calibration: bool = True,
    freq_weights: np.ndarray | None = None,
) -> dict[str, Any]:
    """Modelo em Duas Partes (Deb & Norton, 2018; Manning & Mullahy, 2001) com Park, Pregibon e G-computation."""
    work = df.copy()
    work["_pos_flag"] = (work[outcome_col].astype(float) > 0.0).astype(int)
    preds = extract_predictors_from_formula(f"{outcome_col} ~ {rhs}", set(df.columns))
    validate_predictors_no_leakage(preds, forbidden)

    # Parte 1: Probabilidade de gasto positivo (Logit)
    fit_p1, sum_p1, se_type_p1 = fit_logit_clustered(
        work, "_pos_flag", rhs, cluster_col, forbidden, freq_weights=freq_weights
    )
    sum_p1["desfecho"] = f"{outcome_col} > 0"

    # Parte 2: GLM com ligacao logaritmica sobre y > 0
    pos_mask = work[outcome_col].astype(float) > 0.0
    pos_df = work.loc[pos_mask].copy()
    y_pos = pos_df[outcome_col].to_numpy(dtype=np.float64)
    X_pos_df = dmatrix(rhs, data=pos_df, return_type="dataframe")
    w_pos = freq_weights[pos_mask.to_numpy()] if freq_weights is not None else None

    # Ajuste preliminar Gamma-Log para Teste de Park Modificado
    glm_init = sm.GLM(
        y_pos,
        X_pos_df,
        family=sm.families.Gamma(link=sm.families.links.Log()),
        var_weights=w_pos,
    ).fit()
    mu_init = np.asarray(glm_init.predict(X_pos_df), dtype=np.float64)
    resid2 = (y_pos - mu_init) ** 2
    valid_park = resid2 > 0
    park_df = pd.DataFrame(
        {
            "log_resid2": np.log(resid2[valid_park]),
            "log_mu": np.log(mu_init[valid_park]),
            "cluster": pos_df[cluster_col].to_numpy()[valid_park],
        }
    )
    park_hc1 = smf.ols("log_resid2 ~ log_mu", data=park_df).fit(cov_type="HC1")
    try:
        park_cl = smf.ols("log_resid2 ~ log_mu", data=park_df).fit(
            cov_type="cluster", cov_kwds={"groups": park_df["cluster"]}
        )
        park_primary = park_cl
        park_se_type = f"cluster_{cluster_col}"
    except Exception:
        park_primary = park_hc1
        park_se_type = "HC1"

    lam_est = float(park_primary.params["log_mu"])
    lam_se = float(park_primary.bse["log_mu"])
    lam_ci_l = lam_est - 1.959963984540054 * lam_se
    lam_ci_u = lam_est + 1.959963984540054 * lam_se

    park_tests = {}
    for target, label in [(1.0, "poisson_lambda_1"), (2.0, "gamma_lambda_2"), (3.0, "invgauss_lambda_3")]:
        z_t = (lam_est - target) / lam_se if lam_se > 0 else 0.0
        p_t = float(2.0 * (1.0 - stats.norm.cdf(abs(z_t))))
        park_tests[label] = {"z": round(z_t, 3), "p_valor": float(f"{p_t:.6g}")}

    fam_name, fam_obj = _select_glm_family_from_park(lam_est)

    # Ajuste final da Parte 2 na familia empiricamente selecionada pelo Teste de Park
    if w_pos is not None:
        se_type_p2 = "HC1_weighted"
        glm_p2 = sm.GLM(y_pos, X_pos_df, family=fam_obj, var_weights=w_pos).fit(cov_type="HC1")
    else:
        se_type_p2 = f"cluster_{cluster_col}"
        try:
            glm_p2 = sm.GLM(y_pos, X_pos_df, family=fam_obj).fit(
                cov_type="cluster", cov_kwds={"groups": pos_df[cluster_col]}
            )
        except Exception:
            se_type_p2 = "HC1_fallback"
            glm_p2 = sm.GLM(y_pos, X_pos_df, family=fam_obj).fit(cov_type="HC1")

    # Teste de Pregibon (Link Test: y ~ eta_hat + eta_hat^2)
    mu_final = np.asarray(glm_p2.predict(X_pos_df), dtype=np.float64)
    eta_hat = np.log(np.maximum(1e-12, mu_final))
    preg_df = pd.DataFrame({"y": y_pos, "eta_hat": eta_hat, "eta_hat2": eta_hat**2})
    preg_fit = smf.glm("y ~ eta_hat + eta_hat2", data=preg_df, family=fam_obj).fit()
    preg_res = {
        "eta_hat_coef": round(float(preg_fit.params["eta_hat"]), 4),
        "eta_hat2_coef": round(float(preg_fit.params["eta_hat2"]), 4),
        "eta_hat2_se": round(float(preg_fit.bse["eta_hat2"]), 4),
        "eta_hat2_z": round(float(preg_fit.tvalues["eta_hat2"]), 3),
        "eta_hat2_p_valor": float(f"{float(preg_fit.pvalues['eta_hat2']):.6g}"),
    }

    # Razoes de media (exp(beta)) da Parte 2
    conf2 = glm_p2.conf_int()
    p2_coefs = []
    for term in glm_p2.params.index:
        b = float(glm_p2.params[term])
        se = float(glm_p2.bse[term])
        z_v = float(glm_p2.tvalues[term])
        pv = float(glm_p2.pvalues[term])
        p2_coefs.append(
            {
                "termo": str(term),
                "beta": round(b, 4),
                "erro_padrao": round(se, 4),
                "z": round(z_v, 3),
                "razao_medias_exp_beta": round(math.exp(b), 4),
                "ic95_inf": round(math.exp(float(conf2.loc[term, 0])), 4),
                "ic95_sup": round(math.exp(float(conf2.loc[term, 1])), 4),
                "p_valor": float(f"{pv:.6g}"),
                "significativo_5pct": bool(pv < 0.05),
            }
        )

    # G-computation combinada em Reais (E[Y] = P(Y>0|X) * E[Y|Y>0,X]) sobre toda a amostra (chunked & vetorizado)
    X_all_df = dmatrix(rhs, data=work, return_type="dataframe")
    X_all = X_all_df.to_numpy(dtype=np.float64)
    col_names = list(X_all_df.columns)
    name_to_idx = {nm: i for i, nm in enumerate(col_names)}

    b1 = fit_p1.params.to_numpy(dtype=np.float64)
    v1 = fit_p1.cov_params().to_numpy(dtype=np.float64)
    b2 = glm_p2.params.to_numpy(dtype=np.float64)
    v2 = glm_p2.cov_params().to_numpy(dtype=np.float64)

    rng = np.random.default_rng(SEED)
    b1_draws = rng.multivariate_normal(b1, v1, size=n_mc_draws)  # (D, P)
    b2_draws = rng.multivariate_normal(b2, v2, size=n_mc_draws)  # (D, P)

    N_all = X_all.shape[0]
    if freq_weights is not None:
        obs_w_all = (freq_weights / float(freq_weights.sum())).astype(np.float64)
    else:
        obs_w_all = np.full(N_all, 1.0 / float(N_all), dtype=np.float64)

    valid_specs = [sp for sp in gcomp_vars if sp["col"] in name_to_idx]
    missing_specs = [sp for sp in gcomp_vars if sp["col"] not in name_to_idx]

    ey1_point = np.zeros(len(valid_specs), dtype=np.float64)
    ey0_point = np.zeros(len(valid_specs), dtype=np.float64)
    mc_sums = np.zeros((len(valid_specs), n_mc_draws), dtype=np.float64)

    chunk = 50_000
    b1_T = b1_draws.T  # (P, D)
    b2_T = b2_draws.T  # (P, D)
    for start in range(0, N_all, chunk):
        end = min(N_all, start + chunk)
        Xc = X_all[start:end]
        wc = obs_w_all[start:end]
        wc_col = wc[:, None]

        eta1_pt_base = Xc @ b1
        eta2_pt_base = Xc @ b2
        eta1_mc_base = Xc @ b1_T  # (C, D)
        eta2_mc_base = Xc @ b2_T  # (C, D)

        for i_sp, spec in enumerate(valid_specs):
            col_nm = spec["col"]
            idx = name_to_idx[col_nm]
            kind = spec["kind"]

            if kind == "binary":
                x_c = Xc[:, idx]
                x_c_col = x_c[:, None]
                e1_pt_0 = eta1_pt_base - x_c * b1[idx]
                e1_pt_1 = e1_pt_0 + b1[idx]
                e2_pt_0 = eta2_pt_base - x_c * b2[idx]
                e2_pt_1 = e2_pt_0 + b2[idx]

                e1_mc_0 = eta1_mc_base - x_c_col * b1_T[idx : idx + 1, :]
                e1_mc_1 = e1_mc_0 + b1_T[idx : idx + 1, :]
                e2_mc_0 = eta2_mc_base - x_c_col * b2_T[idx : idx + 1, :]
                e2_mc_1 = e2_mc_0 + b2_T[idx : idx + 1, :]
            elif kind == "categorical":
                g_idxs = [j_idx for j_nm, j_idx in name_to_idx.items() if j_nm.startswith(spec["group_prefix"])]
                e1_pt_0 = eta1_pt_base - Xc[:, g_idxs] @ b1[g_idxs]
                e1_pt_1 = e1_pt_0 + b1[idx]
                e2_pt_0 = eta2_pt_base - Xc[:, g_idxs] @ b2[g_idxs]
                e2_pt_1 = e2_pt_0 + b2[idx]

                e1_mc_0 = eta1_mc_base - Xc[:, g_idxs] @ b1_T[g_idxs, :]
                e1_mc_1 = e1_mc_0 + b1_T[idx : idx + 1, :]
                e2_mc_0 = eta2_mc_base - Xc[:, g_idxs] @ b2_T[g_idxs, :]
                e2_mc_1 = e2_mc_0 + b2_T[idx : idx + 1, :]
            elif kind == "delta":
                delta = float(spec.get("delta", 1.0))
                e1_pt_0 = eta1_pt_base
                e1_pt_1 = eta1_pt_base + delta * b1[idx]
                e2_pt_0 = eta2_pt_base
                e2_pt_1 = eta2_pt_base + delta * b2[idx]

                e1_mc_0 = eta1_mc_base
                e1_mc_1 = eta1_mc_base + delta * b1_T[idx : idx + 1, :]
                e2_mc_0 = eta2_mc_base
                e2_mc_1 = eta2_mc_base + delta * b2_T[idx : idx + 1, :]
            else:
                raise ValueError(f"Tipo gcomp desconhecido: {kind}")

            p1_pt = 1.0 / (1.0 + np.exp(-np.clip(e1_pt_1, -30, 30)))
            p0_pt = 1.0 / (1.0 + np.exp(-np.clip(e1_pt_0, -30, 30)))
            mu1_pt = np.exp(np.clip(e2_pt_1, -20, 20))
            mu0_pt = np.exp(np.clip(e2_pt_0, -20, 20))
            ey1_point[i_sp] += float(np.sum(wc * (p1_pt * mu1_pt)))
            ey0_point[i_sp] += float(np.sum(wc * (p0_pt * mu0_pt)))

            p1_mc = 1.0 / (1.0 + np.exp(-np.clip(e1_mc_1, -30, 30)))
            p0_mc = 1.0 / (1.0 + np.exp(-np.clip(e1_mc_0, -30, 30)))
            mu1_mc = np.exp(np.clip(e2_mc_1, -20, 20))
            mu0_mc = np.exp(np.clip(e2_mc_0, -20, 20))
            mc_sums[i_sp] += np.sum(wc_col * (p1_mc * mu1_mc - p0_mc * mu0_mc), axis=0)

    gcomp_results = []
    for i_sp, spec in enumerate(valid_specs):
        point_est = float(ey1_point[i_sp] - ey0_point[i_sp])
        mc_ests = mc_sums[i_sp]
        ci_l, ci_u = np.percentile(mc_ests, [2.5, 97.5])
        se_mc = float(mc_ests.std(ddof=1))
        z_mc = point_est / se_mc if se_mc > 0 else 0.0
        pv_mc = float(2.0 * (1.0 - stats.norm.cdf(abs(z_mc)))) if se_mc > 0 else 1.0
        gcomp_results.append(
            {
                "termo": spec.get("label", spec["col"]),
                "termo_design": spec["col"],
                "media_predita_exposto_reais": round(float(ey1_point[i_sp]), 2),
                "media_predita_nao_exposto_reais": round(float(ey0_point[i_sp]), 2),
                "efeito_marginal_combinado_reais": round(point_est, 2),
                "erro_padrao_krinsky_robb": round(se_mc, 2),
                "ic95_inf_reais": round(float(ci_l), 2),
                "ic95_sup_reais": round(float(ci_u), 2),
                "p_valor": float(f"{pv_mc:.6g}"),
                "significativo_5pct": bool(pv_mc < 0.05),
            }
        )
    for spec in missing_specs:
        gcomp_results.append({"termo": spec["col"], "erro": "coluna_ausente"})

    # Calibracao por decis combinada do Two-Part Model
    cal_decis = []
    if compute_calibration:
        p_all = 1.0 / (1.0 + np.exp(-np.clip(X_all @ b1, -30, 30)))
        mu_all = np.exp(np.clip(X_all @ b2, -20, 20))
        ey_all = p_all * mu_all
        cal_df = pd.DataFrame({"y": work[outcome_col].to_numpy(dtype=float), "pred": ey_all})
        cal_df["decil"] = pd.qcut(cal_df["pred"], 10, labels=False, duplicates="drop") + 1
        for d_id, grp in cal_df.groupby("decil"):
            cal_decis.append(
                {
                    "decil": int(d_id),
                    "n": int(len(grp)),
                    "gasto_predito_medio_reais": round(float(grp["pred"].mean()), 2),
                    "gasto_observado_medio_reais": round(float(grp["y"].mean()), 2),
                }
            )

    return {
        "desfecho": outcome_col,
        "n_total": int(len(work)),
        "n_positivos": int(len(pos_df)),
        "pct_positivos": round(len(pos_df) / len(work) * 100.0, 2),
        "parte_1_logit": sum_p1,
        "teste_de_park_modificado": {
            "erro_padrao_tipo": park_se_type,
            "lambda_estimado": round(lam_est, 4),
            "erro_padrao_lambda": round(lam_se, 4),
            "ic95_lambda": [round(lam_ci_l, 4), round(lam_ci_u, 4)],
            "lambda_hc1_referencia": round(float(park_hc1.params["log_mu"]), 4),
            "se_hc1_referencia": round(float(park_hc1.bse["log_mu"]), 4),
            "testes_hipotese": park_tests,
            "familia_glm_selecionada": fam_name,
        },
        "teste_de_pregibon": preg_res,
        "parte_2_glm_log": {
            "familia": fam_name,
            "n_observacoes": int(glm_p2.nobs),
            "convergencia": bool(glm_p2.converged),
            "erro_padrao_tipo": se_type_p2,
            "deviance": round(float(glm_p2.deviance), 2),
            "pearson_chi2": round(float(glm_p2.pearson_chi2), 2),
            "aic": round(float(glm_p2.aic), 2),
            "coeficientes": p2_coefs,
        },
        "calibracao_decis_two_part": cal_decis,
        "efeitos_marginais_g_computation": gcomp_results,
        "n_simulacoes_krinsky_robb": int(n_mc_draws),
    }


def _weighted_smd(x: np.ndarray, treat: np.ndarray, weights: np.ndarray | None = None) -> float:
    """Diferenca Media Padronizada (SMD) para covariavel binaria ou continua."""
    t1 = treat == 1
    t0 = treat == 0
    if weights is None:
        m1 = float(x[t1].mean())
        m0 = float(x[t0].mean())
        v1 = float(x[t1].var(ddof=1))
        v0 = float(x[t0].var(ddof=1))
    else:
        w1 = weights[t1]
        w0 = weights[t0]
        m1 = float(np.average(x[t1], weights=w1))
        m0 = float(np.average(x[t0], weights=w0))
        v1 = float(np.average((x[t1] - m1) ** 2, weights=w1))
        v0 = float(np.average((x[t0] - m0) ** 2, weights=w0))
    pooled_sd = math.sqrt(max(1e-12, (v1 + v0) / 2.0))
    return abs(m1 - m0) / pooled_sd


def run_iptw_for_treatment(
    sub: pd.DataFrame,
    treat_col: str,
    ps_rhs: str,
    cluster_col: str,
    forbidden: frozenset[str],
    co_med_col: str | None = None,
    nota_suporte_comum: str | None = None,
) -> dict[str, Any]:
    """Calcula escore de propensao, IPTW estabilizado truncado P1-P99, Overlap Weights (ATO) e desfechos."""
    preds = extract_predictors_from_formula(f"{treat_col} ~ {ps_rhs}", set(sub.columns))
    validate_predictors_no_leakage(preds, forbidden)

    ps_fit = smf.logit(f"{treat_col} ~ {ps_rhs}", data=sub).fit(method="newton", maxiter=100, disp=False)
    e_hat = np.clip(np.asarray(ps_fit.predict(sub), dtype=np.float64), 1e-4, 1.0 - 1e-4)
    treat = sub[treat_col].to_numpy(dtype=int)
    p_treat = float(treat.mean())

    sw_raw = np.where(treat == 1, p_treat / e_hat, (1.0 - p_treat) / (1.0 - e_hat))
    p1_w, p99_w = np.percentile(sw_raw, [1, 99])
    sw_trunc = np.clip(sw_raw, p1_w, p99_w)

    # Pesos de sobreposicao (Overlap Weights / ATO - Li, Morgan & Zaslavsky, 2018)
    ato_w = np.where(treat == 1, 1.0 - e_hat, e_hat)

    # SMD antes, depois IPTW e depois ATO em todas as covariaveis do PS
    X_ps = dmatrix(ps_rhs, data=sub, return_type="dataframe")
    smd_rows = []
    for col in X_ps.columns:
        if col == "Intercept":
            continue
        x_v = X_ps[col].to_numpy(dtype=np.float64)
        smd_before = _weighted_smd(x_v, treat, None)
        smd_after_iptw = _weighted_smd(x_v, treat, sw_trunc)
        smd_after_ato = _weighted_smd(x_v, treat, ato_w)
        smd_rows.append(
            {
                "covariavel": str(col),
                "smd_antes": round(smd_before, 4),
                "smd_depois": round(smd_after_iptw, 4),
                "smd_depois_ato": round(smd_after_ato, 4),
            }
        )
    max_smd_before = max(r["smd_antes"] for r in smd_rows)
    max_smd_after = max(r["smd_depois"] for r in smd_rows)
    max_smd_ato = max(r["smd_depois_ato"] for r in smd_rows)
    pct_bal_010 = sum(1 for r in smd_rows if r["smd_depois"] < 0.10) / len(smd_rows) * 100.0
    pct_bal_ato_010 = sum(1 for r in smd_rows if r["smd_depois_ato"] < 0.10) / len(smd_rows) * 100.0

    def _eval_weighted_outcomes(weights_vec: np.ndarray, label_prefix: str) -> dict[str, Any]:
        mask_inc = (sub["base_top5_cv"] == 0).to_numpy()
        sub_inc = sub.loc[mask_inc].copy()
        w_inc = weights_vec[mask_inc]
        rhs_out = treat_col if co_med_col is None else f"{treat_col} + {co_med_col}"
        _, sum_inc, _ = fit_logit_clustered(
            sub_inc, "out_top5_cv", rhs_out, cluster_col, forbidden, freq_weights=w_inc
        )
        coef_inc = next(c for c in sum_inc["coeficientes"] if c["termo"] == treat_col)

        _, sum_ob, _ = fit_logit_clustered(
            sub, "out_obito_hosp_cv", rhs_out, cluster_col, forbidden, freq_weights=weights_vec
        )
        coef_ob = next(c for c in sum_ob["coeficientes"] if c["termo"] == treat_col)

        tpm_w = fit_two_part_model(
            sub,
            outcome_col="out_gasto_cv",
            rhs=rhs_out,
            cluster_col=cluster_col,
            gcomp_vars=[{"col": treat_col, "kind": "binary", "label": f"{label_prefix} {treat_col}"}],
            forbidden=forbidden,
            n_mc_draws=200,
            compute_calibration=False,
            freq_weights=weights_vec,
        )
        return {
            "entrada_top5_incidente": {
                "n_sob_risco": int(len(sub_inc)),
                "n_eventos": int(sub_inc["out_top5_cv"].sum()),
                **coef_inc,
            },
            "obito_hosp_cv": {
                "n": int(len(sub)),
                "n_eventos": int(sub["out_obito_hosp_cv"].sum()),
                **coef_ob,
            },
            "gasto_cv_two_part": tpm_w["efeitos_marginais_g_computation"][0],
        }

    out_iptw = _eval_weighted_outcomes(sw_trunc, "IPTW")
    out_ato = _eval_weighted_outcomes(ato_w, "ATO")

    return {
        "tratamento": treat_col,
        "n_analisado": int(len(sub)),
        "n_tratados": int(treat.sum()),
        "n_controles": int(len(treat) - treat.sum()),
        "nota_suporte_comum": nota_suporte_comum,
        "auc_propensity_score": round(float(roc_auc_score(treat, e_hat)), 4),
        "pesos_estabilizados_truncados_p1_p99": {
            "p1_corte": round(float(p1_w), 4),
            "p99_corte": round(float(p99_w), 4),
            "media": round(float(sw_trunc.mean()), 4),
            "mediana": round(float(np.median(sw_trunc)), 4),
            "minimo": round(float(sw_trunc.min()), 4),
            "maximo": round(float(sw_trunc.max()), 4),
        },
        "balanco_covariaveis_smd": {
            "max_smd_antes": round(max_smd_before, 4),
            "max_smd_depois": round(max_smd_after, 4),
            "pct_covariaveis_smd_menor_010": round(pct_bal_010, 2),
            "max_smd_depois_ato": round(max_smd_ato, 4),
            "pct_covariaveis_ato_menor_010": round(pct_bal_ato_010, 2),
            "detalhes": smd_rows,
        },
        "desfecho_iptw_entrada_top5_incidente": out_iptw["entrada_top5_incidente"],
        "desfecho_iptw_obito_hosp_cv": out_iptw["obito_hosp_cv"],
        "desfecho_iptw_gasto_cv_two_part": out_iptw["gasto_cv_two_part"],
        "sensibilidade_overlap_weights_ato": out_ato,
    }


def analyze_pharmacoeconomic_subgroup(
    df: pd.DataFrame,
    filter_col: str,
    subgroup_name: str,
    drugs: list[str],
    extra_clinical_terms: list[str],
    forbidden: frozenset[str],
) -> dict[str, Any]:
    """Modelo 3 completo: multivariado ajustado + Two-Part Model + IPTW para subgrupo clinico homogeneo."""
    sub = df[df[filter_col] == 1].copy()
    sub["idade_10"] = (sub["idade_indice"].astype(float) - 60.0) / 10.0
    sub["log_base_gasto_cv"] = np.log1p(sub["base_gasto_cv"].astype(float))
    sub["raca_cor_mod"] = sub["raca_cor"].replace(
        {"INDIGENA": "OUTRAS_NAO_DECL", "NAO_DECLARADA": "OUTRAS_NAO_DECL"}
    )

    base_covs = [
        "idade_10",
        "C(sexo, Treatment('FEMININO'))",
        "C(regiao_res, Treatment('Sudeste'))",
        "C(raca_cor_mod, Treatment('BRANCA'))",
        "teve_hist_cm_antes_2022",
        "base_dm",
        "base_obesidade",
        "base_hipertensao",
        *extra_clinical_terms,
        "base_cerebrovasc",
        "base_arterias",
        "base_drc_ou_dialise",
        "base_oncologia",
        "base_n_grupos_cm",
        "base_n_int_cv",
        "base_teve_uti_cv",
        "base_upa_frequente_3p",
        "base_teve_cardiologista",
        "base_teve_ecocardiograma",
        "base_desloc_intermun_cv",
        "log_base_gasto_cv",
    ]
    rhs_full = " + ".join(drugs + base_covs)
    preds = extract_predictors_from_formula(f"out_obito_hosp_cv ~ {rhs_full}", set(df.columns))
    validate_predictors_no_leakage(preds, forbidden)

    # Descritiva bruta dos farmacos no subgrupo
    desc_drugs = {}
    for dcol in drugs:
        d1 = sub[sub[dcol] == 1]
        d0 = sub[sub[dcol] == 0]
        desc_drugs[dcol] = {
            "expostos_n": int(len(d1)),
            "expostos_pct": round(len(d1) / len(sub) * 100.0, 2),
            "expostos_obito_cv_pct": round(float(d1["out_obito_hosp_cv"].mean() * 100.0), 2),
            "nao_expostos_obito_cv_pct": round(float(d0["out_obito_hosp_cv"].mean() * 100.0), 2),
            "expostos_top5_incidente_pct": round(
                float(d1.loc[d1["base_top5_cv"] == 0, "out_top5_cv"].mean() * 100.0), 2
            ),
            "nao_expostos_top5_incidente_pct": round(
                float(d0.loc[d0["base_top5_cv"] == 0, "out_top5_cv"].mean() * 100.0), 2
            ),
            "expostos_gasto_cv_media": round(float(d1["out_gasto_cv"].mean()), 2),
            "expostos_gasto_cv_mediana": round(float(d1["out_gasto_cv"].median()), 2),
            "expostos_gasto_sih_media": round(float(d1["out_gasto_sih_cv"].mean()), 2),
            "expostos_gasto_sia_media": round(float(d1["out_gasto_sia_cv"].mean()), 2),
            "nao_expostos_gasto_cv_media": round(float(d0["out_gasto_cv"].mean()), 2),
            "nao_expostos_gasto_cv_mediana": round(float(d0["out_gasto_cv"].median()), 2),
            "nao_expostos_gasto_sih_media": round(float(d0["out_gasto_sih_cv"].mean()), 2),
            "nao_expostos_gasto_sia_media": round(float(d0["out_gasto_sia_cv"].mean()), 2),
        }

    # 1) Entrada incidente no Top 5% (base_top5_cv == 0)
    sub_inc = sub[sub["base_top5_cv"] == 0].copy()
    _, mod_inc_top5, _ = fit_logit_clustered(sub_inc, "out_top5_cv", rhs_full, "uf_res", forbidden)

    # 2) Gasto CV (Two-Part Model + G-computation)
    gcomp_specs = [{"col": dcol, "kind": "binary", "label": dcol} for dcol in drugs] + [
        {"col": "base_upa_frequente_3p", "kind": "binary", "label": "base_upa_frequente_3p"},
        {"col": "base_teve_cardiologista", "kind": "binary", "label": "base_teve_cardiologista"},
    ]
    mod_gasto_tpm = fit_two_part_model(
        sub,
        outcome_col="out_gasto_cv",
        rhs=rhs_full,
        cluster_col="uf_res",
        gcomp_vars=gcomp_specs,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=False,
    )

    # 3) Mortalidade intra-hospitalar CV
    _, mod_obito, _ = fit_logit_clustered(sub, "out_obito_hosp_cv", rhs_full, "uf_res", forbidden)

    # 4) IPTW + ATO para cada farmaco (PS sem log_base_gasto_cv para evitar contaminacao por vl_apres > 0 do proprio farmaco)
    ps_base_covs = [c for c in base_covs if c != "log_base_gasto_cv"]
    iptw_results = {}
    for dcol in drugs:
        co_med = [x for x in drugs if x != dcol][0]
        if dcol == "base_ceaf_dapa" and filter_col == "base_ic":
            # Violacao estrutural de positividade em nao diabeticos (0/49.193 tratados quando base_dm == 0)
            n_no_dm = int((sub["base_dm"] == 0).sum())
            n_dapa_no_dm = int(((sub["base_dm"] == 0) & (sub["base_ceaf_dapa"] == 1)).sum())
            sub_cs = sub[sub["base_dm"] == 1].copy()
            ps_covs_cs = [c for c in ps_base_covs if c != "base_dm"]
            ps_rhs = " + ".join([co_med] + ps_covs_cs)
            nota_cs = (
                f"Restrito ao estrato de suporte comum base_dm == 1 (n={len(sub_cs)}), pois entre "
                f"{n_no_dm} pacientes com IC sem diabetes (base_dm == 0), exatamente {n_dapa_no_dm} "
                "receberam Dapagliflozina no CEAF em 2022-2023 (violacao estrutural de positividade pelo PCDT)."
            )
            iptw_results[dcol] = run_iptw_for_treatment(
                sub_cs, dcol, ps_rhs, "uf_res", forbidden, co_med_col=co_med, nota_suporte_comum=nota_cs
            )
        else:
            ps_rhs = " + ".join([co_med] + ps_base_covs)
            iptw_results[dcol] = run_iptw_for_treatment(
                sub, dcol, ps_rhs, "uf_res", forbidden, co_med_col=co_med
            )

    return {
        "subgrupo": subgroup_name,
        "filtro": f"{filter_col} == 1",
        "n_total": int(len(sub)),
        "n_base_top5_cv_0": int(len(sub_inc)),
        "n_obitos_cv": int(sub["out_obito_hosp_cv"].sum()),
        "taxa_obito_cv_pct": round(float(sub["out_obito_hosp_cv"].mean() * 100.0), 2),
        "gasto_cv_distribuicao": compute_distribution_stats(sub["out_gasto_cv"].to_numpy()),
        "descritiva_exposicao_ceaf": desc_drugs,
        "modelo_multivariado_entrada_top5_incidente": mod_inc_top5,
        "modelo_multivariado_gasto_two_part": mod_gasto_tpm,
        "modelo_multivariado_obito_hosp_cv": mod_obito,
        "robustez_iptw": iptw_results,
    }


def run_sensitivities(df: pd.DataFrame, forbidden: frozenset[str]) -> dict[str, Any]:
    """Executa todas as 6 analises de sensibilidade obrigatorias (S1 a S6)."""
    work = df.copy()
    work["idade_10"] = (work["idade_indice"].astype(float) - 60.0) / 10.0
    work["log_base_gasto_cv"] = np.log1p(work["base_gasto_cv"].astype(float))
    work["log_base_gasto_14g"] = np.log1p(work["base_gasto_14g"].astype(float))
    work["raca_cor_mod"] = work["raca_cor"].replace(
        {"INDIGENA": "OUTRAS_NAO_DECL", "NAO_DECLARADA": "OUTRAS_NAO_DECL"}
    )

    rhs_cv = (
        "idade_10 + C(sexo, Treatment('FEMININO')) + "
        "C(regiao_res, Treatment('Sudeste')) + C(raca_cor_mod, Treatment('BRANCA')) + "
        "teve_hist_cm_antes_2022 + base_dm + base_obesidade + base_hipertensao + "
        "base_isquemica + base_ic + base_cerebrovasc + base_arterias + "
        "base_drc_ou_dialise + base_oncologia + base_n_grupos_cm + "
        "base_n_int_cv + base_teve_uti_cv + base_upa_frequente_3p + "
        "base_teve_cardiologista + base_teve_ecocardiograma + "
        "base_desloc_intermun_cv + base_ceaf_qualquer_cv + log_base_gasto_cv"
    )
    gcomp_key_vars = [
        {"col": "base_ceaf_qualquer_cv", "kind": "binary", "label": "CEAF Cardioprotetor (Base)"},
        {"col": "base_upa_frequente_3p", "kind": "binary", "label": "UPA Frequente >=3x"},
        {"col": "base_teve_cardiologista", "kind": "binary", "label": "Consulta Cardiologista"},
        {"col": "base_drc_ou_dialise", "kind": "binary", "label": "DRC ou Dialise (Base)"},
        {"col": "base_isquemica", "kind": "binary", "label": "Doenca Isquemica (I20-I25)"},
        {"col": "base_ic", "kind": "binary", "label": "Insuficiencia Cardiaca (I50)"},
    ]

    # S1: Custo por mes vivo (out_gasto_cv_por_mes_vivo)
    s1_tpm = fit_two_part_model(
        work,
        outcome_col="out_gasto_cv_por_mes_vivo",
        rhs=rhs_cv,
        cluster_col="uf_res",
        gcomp_vars=gcomp_key_vars,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=False,
    )
    s1 = {
        "descricao": "Custo cardiovascular por mes vivo em 2024-2025 (ajuste de censura por obito intra-hospitalar)",
        "distribuicao_geral": compute_distribution_stats(work["out_gasto_cv_por_mes_vivo"].to_numpy()),
        "two_part_model": s1_tpm,
    }

    # S2: Subamostra de sobreviventes (out_obito_hosp_qualquer == 0)
    surv = work[work["out_obito_hosp_qualquer"] == 0].copy()
    surv_inc = surv[surv["base_top5_cv"] == 0].copy()
    _, surv_logit_inc, _ = fit_logit_clustered(surv_inc, "out_top5_cv", rhs_cv, "uf_res", forbidden)
    surv_tpm = fit_two_part_model(
        surv,
        outcome_col="out_gasto_cv",
        rhs=rhs_cv,
        cluster_col="uf_res",
        gcomp_vars=gcomp_key_vars,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=False,
    )
    s2 = {
        "descricao": "Subamostra de sobreviventes sem obito intra-hospitalar em 2024-2025 (out_obito_hosp_qualquer == 0)",
        "n_sobreviventes": int(len(surv)),
        "transicao_bienal": compute_transition_matrix(surv, "base_top5_cv", "out_top5_cv", "base_gasto_cv", "out_gasto_cv"),
        "distribuicao_out_gasto_cv": compute_distribution_stats(surv["out_gasto_cv"].to_numpy()),
        "logit_entrada_top5_incidente": surv_logit_inc,
        "two_part_model": surv_tpm,
    }

    # S3: Subamostra rastreavel (out_ativo_2425 == 1)
    rast = work[work["out_ativo_2425"] == 1].copy()
    rast_inc = rast[rast["base_top5_cv"] == 0].copy()
    _, rast_logit_inc, _ = fit_logit_clustered(rast_inc, "out_top5_cv", rhs_cv, "uf_res", forbidden)
    rast_tpm = fit_two_part_model(
        rast,
        outcome_col="out_gasto_cv",
        rhs=rhs_cv,
        cluster_col="uf_res",
        gcomp_vars=gcomp_key_vars,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=False,
    )
    s3 = {
        "descricao": "Subamostra comprovadamente rastreavel em 2024-2025 (out_ativo_2425 == 1)",
        "n_rastreaveis": int(len(rast)),
        "transicao_bienal": compute_transition_matrix(rast, "base_top5_cv", "out_top5_cv", "base_gasto_cv", "out_gasto_cv"),
        "distribuicao_out_gasto_cv": compute_distribution_stats(rast["out_gasto_cv"].to_numpy()),
        "logit_entrada_top5_incidente": rast_logit_inc,
        "two_part_model": rast_tpm,
    }

    # S4: 14 grupos cardiometabolicos (out_gasto_14g) e sensibilidade cardiorrenal com dialise (out_gasto_cv_mais_dialise)
    rhs_14g = rhs_cv.replace("log_base_gasto_cv", "log_base_gasto_14g")
    tpm_14g = fit_two_part_model(
        work,
        outcome_col="out_gasto_14g",
        rhs=rhs_14g,
        cluster_col="uf_res",
        gcomp_vars=gcomp_key_vars,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=False,
    )
    tpm_dialise = fit_two_part_model(
        work,
        outcome_col="out_gasto_cv_mais_dialise",
        rhs=rhs_cv,
        cluster_col="uf_res",
        gcomp_vars=gcomp_key_vars,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=False,
    )
    s4 = {
        "descricao": "Comparacao entre recorte cardiovascular estrito (I00-I99), 14 grupos cardiometabolicos (out_gasto_14g) e recorte cardiorrenal com dialise (out_gasto_cv_mais_dialise)",
        "distribuicao_out_gasto_14g": compute_distribution_stats(work["out_gasto_14g"].to_numpy()),
        "two_part_model_14g": tpm_14g,
        "distribuicao_out_gasto_cv_mais_dialise": compute_distribution_stats(work["out_gasto_cv_mais_dialise"].to_numpy()),
        "two_part_model_cv_mais_dialise": tpm_dialise,
    }

    # S5: Subcoorte IMC (base_tem_imc == 1, n = 140.803, sem imputacao - MNAR)
    imc_df = work[work["base_tem_imc"] == 1].copy()
    imc_inc = imc_df[imc_df["base_top5_cv"] == 0].copy()
    rhs_imc = rhs_cv + " + C(base_faixa_imc, Treatment('Eutrofico'))"
    _, imc_logit_inc, _ = fit_logit_clustered(imc_inc, "out_top5_cv", rhs_imc, "uf_res", forbidden)
    _, imc_logit_ob, _ = fit_logit_clustered(imc_df, "out_obito_hosp_cv", rhs_imc, "uf_res", forbidden)

    gcomp_imc = [
        {"col": "C(base_faixa_imc, Treatment('Eutrofico'))[T.Baixo_Peso]", "kind": "categorical", "group_prefix": "C(base_faixa_imc", "label": "IMC: Baixo Peso (<18.5 vs Eutrofico)"},
        {"col": "C(base_faixa_imc, Treatment('Eutrofico'))[T.Sobrepeso]", "kind": "categorical", "group_prefix": "C(base_faixa_imc", "label": "IMC: Sobrepeso (25-29.9 vs Eutrofico)"},
        {"col": "C(base_faixa_imc, Treatment('Eutrofico'))[T.Obesidade_I]", "kind": "categorical", "group_prefix": "C(base_faixa_imc", "label": "IMC: Obesidade I (30-34.9 vs Eutrofico)"},
        {"col": "C(base_faixa_imc, Treatment('Eutrofico'))[T.Obesidade_II]", "kind": "categorical", "group_prefix": "C(base_faixa_imc", "label": "IMC: Obesidade II (35-39.9 vs Eutrofico)"},
        {"col": "C(base_faixa_imc, Treatment('Eutrofico'))[T.Obesidade_III]", "kind": "categorical", "group_prefix": "C(base_faixa_imc", "label": "IMC: Obesidade III (>=40 vs Eutrofico)"},
    ]
    imc_tpm = fit_two_part_model(
        imc_df,
        outcome_col="out_gasto_cv",
        rhs=rhs_imc,
        cluster_col="uf_res",
        gcomp_vars=gcomp_imc,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=False,
    )
    imc_desc = []
    for cat in ["Baixo_Peso", "Eutrofico", "Sobrepeso", "Obesidade_I", "Obesidade_II", "Obesidade_III"]:
        g = imc_df[imc_df["base_faixa_imc"] == cat]
        imc_desc.append(
            {
                "faixa_imc": cat,
                "n": int(len(g)),
                "pct": round(len(g) / len(imc_df) * 100.0, 2),
                "incidencia_top5_pct": round(float(g.loc[g["base_top5_cv"] == 0, "out_top5_cv"].mean() * 100.0), 2),
                "obito_hosp_cv_pct": round(float(g["out_obito_hosp_cv"].mean() * 100.0), 2),
                "gasto_cv_media": round(float(g["out_gasto_cv"].mean()), 2),
                "gasto_cv_mediana": round(float(g["out_gasto_cv"].median()), 2),
            }
        )
    s5 = {
        "descricao": "Subanalise dedicada de IMC na subcoorte sia_am (base_tem_imc == 1, sem imputacao por mecanismo MNAR estrutural)",
        "n_subcoorte_imc": int(len(imc_df)),
        "descritiva_faixas_imc": imc_desc,
        "logit_entrada_top5_incidente": imc_logit_inc,
        "logit_obito_hosp_cv": imc_logit_ob,
        "two_part_model_gasto_cv": imc_tpm,
    }

    # S6: Simulacao de Impacto Orcamentario no SUS (BIA) + Sensibilidade externa BPS/CONITEC Dapagliflozina
    inc_df = work[work["out_trajetoria_cv"] == "Incidente_Novo_Top5"]
    est_df = work[work["out_trajetoria_cv"] == "Estavel_Baixo_Custo"]
    n_inc = int(len(inc_df))
    gasto_total_inc = float(inc_df["out_gasto_cv"].sum())
    media_inc = float(inc_df["out_gasto_cv"].mean())
    media_est = float(est_df["out_gasto_cv"].mean())
    delta_evitado_por_paciente = media_inc - media_est

    cenarios_reducao_incidencia = []
    for red_pct in [5.0, 10.0, 20.0]:
        evitados = n_inc * (red_pct / 100.0)
        economia_bruta_top5 = evitados * media_inc
        economia_liquida_contrafactual = evitados * delta_evitado_por_paciente
        cenarios_reducao_incidencia.append(
            {
                "reducao_entrada_top5_pct": red_pct,
                "pacientes_incidentes_evitados": round(evitados, 0),
                "economia_bruta_reais": round(economia_bruta_top5, 2),
                "economia_liquida_vs_estavel_reais": round(economia_liquida_contrafactual, 2),
                "pct_gasto_cv_total_2425_economizado": round(
                    economia_liquida_contrafactual / float(work["out_gasto_cv"].sum()) * 100.0, 2
                ),
            }
        )

    # Sensibilidade externa BPS/CONITEC para Dapagliflozina (Grupo 1A com vl_apres = 0 nativo)
    meses_dapa_base = int(work["base_ceaf_meses_dapa"].sum())
    meses_dapa_out = int(work["out_ceaf_meses_dapa"].sum())
    pac_dapa_base = int((work["base_ceaf_meses_dapa"] > 0).sum())
    pac_dapa_out = int((work["out_ceaf_meses_dapa"] > 0).sum())
    ic_df = work[work["base_ic"] == 1]
    meses_dapa_out_ic = int(ic_df["out_ceaf_meses_dapa"].sum())

    # Parametros externos declarados: Naves et al. (2024) reportam US$ 299,90/ano (~R$ 125/mes em 2023)
    # somados a faixas de compra centralizada/generica BPS/CONITEC (R$ 60/mes, R$ 125/mes e R$ 150/mes).
    cenarios_bps_dapa = []
    for nome_cen, valor_mensal_brl, ref_texto in [
        ("BPS_Generico_Conservador", 60.00, "R$ 2,00/comp. 10mg (30 comp./mes) em compras publicas genericas"),
        ("CONITEC_Naves_2024_Ref", 125.00, "Equivalente mensal de US$ 299,90/ano (Naves et al., Lancet Reg Health Am 2024)"),
        ("Centralizado_Teto_Marca", 150.00, "Teto historico de compra centralizada pre-expiracao de patente"),
    ]:
        custo_base_brl = meses_dapa_base * valor_mensal_brl
        custo_out_brl = meses_dapa_out * valor_mensal_brl
        custo_out_ic_brl = meses_dapa_out_ic * valor_mensal_brl
        cenarios_bps_dapa.append(
            {
                "cenario": nome_cen,
                "parametro_externo_declarado": True,
                "custo_mensal_unitario_reais": valor_mensal_brl,
                "referencia_parametro": ref_texto,
                "gasto_imputado_base_2223_reais": round(custo_base_brl, 2),
                "gasto_imputado_out_2425_reais": round(custo_out_brl, 2),
                "gasto_imputado_out_2425_subgrupo_ic_reais": round(custo_out_ic_brl, 2),
                "acrescimo_pct_sobre_gasto_cv_nativo_2425": round(
                    custo_out_brl / float(work["out_gasto_cv"].sum()) * 100.0, 2
                ),
            }
        )

    s6 = {
        "descricao": "Simulacao de Impacto Orcamentario (BIA) no SUS e sensibilidade externa BPS/CONITEC para Dapagliflozina Grupo 1A",
        "linha_de_base_incidentes": {
            "n_incidentes_top5": n_inc,
            "gasto_total_incidentes_reais": round(gasto_total_inc, 2),
            "gasto_medio_incidente_reais": round(media_inc, 2),
            "gasto_medio_estavel_reais": round(media_est, 2),
            "economia_potencial_por_incidente_evitado_reais": round(delta_evitado_por_paciente, 2),
        },
        "cenarios_reducao_entrada_incidente_top5": cenarios_reducao_incidencia,
        "sensibilidade_externa_bps_dapagliflozina": {
            "nota_metodologica": (
                "Na tabela sia_am do DATASUS, Dapagliflozina (Grupo 1A) possui 100% de vl_apres = 0 por compra "
                "centralizada do Ministerio da Saude. Os valores abaixo sao parametros externos de sensibilidade "
                "aplicados sobre os meses-paciente reais dispensados, nao integrando o desfecho nativo out_gasto_cv."
            ),
            "meses_paciente_dapa_2223": meses_dapa_base,
            "pacientes_dapa_2223": pac_dapa_base,
            "meses_paciente_dapa_2425": meses_dapa_out,
            "pacientes_dapa_2425": pac_dapa_out,
            "meses_paciente_dapa_2425_subgrupo_ic": meses_dapa_out_ic,
            "cenarios_preco_mensal": cenarios_bps_dapa,
        },
    }

    return {
        "S1_custo_por_mes_vivo": s1,
        "S2_subamostra_sobreviventes": s2,
        "S3_subamostra_rastreavel": s3,
        "S4_14_grupos_e_dialise": s4,
        "S5_subcoorte_imc_mnar": s5,
        "S6_impacto_orcamentario_e_bps": s6,
    }


def run_analysis(
    coorte_path: Path = COORTE_PATH,
    painel_path: Path = PAINEL_PATH,
    output_json: Path = OUTPUT_JSON_PATH,
) -> dict[str, Any]:
    """Orquestra toda a analise estatistica e econometrica oficial da Fase 2."""
    t_start = time.time()
    if not coorte_path.exists():
        raise FileNotFoundError(f"Coorte nao encontrada: {coorte_path}")
    if not painel_path.exists():
        raise FileNotFoundError(f"Painel anual nao encontrado: {painel_path}")

    con = duckdb.connect(database=":memory:")
    df = con.execute(f"SELECT * FROM '{coorte_path.as_posix()}'").df()
    painel_df = con.execute(f"SELECT * FROM '{painel_path.as_posix()}'").df()
    con.close()

    assert len(df) == 460_627, f"Esperado n=460627, obtido {len(df)}"
    assert df["patient_id"].nunique() == 460_627, "Duplicidade de patient_id detectada em coorte.parquet"
    assert "cep" not in df.columns, "Violacao LGPD: coluna cep presente em coorte.parquet"

    forbidden = build_forbidden_predictors(df.columns)

    print("[1/6] Calculando descritiva geral, por trajetoria, EB por UF e painel anual...", flush=True)
    total_n = len(df)
    total_base_gasto = float(df["base_gasto_cv"].sum())
    total_out_gasto = float(df["out_gasto_cv"].sum())

    descritiva_trajetorias = {
        "Geral": summarize_trajectory_group(df, total_n, total_base_gasto, total_out_gasto)
    }
    for traj in ["Persistente_Top5", "Incidente_Novo_Top5", "Transitorio_Saiu", "Estavel_Baixo_Custo"]:
        sub_t = df[df["out_trajetoria_cv"] == traj]
        descritiva_trajetorias[traj] = summarize_trajectory_group(
            sub_t, total_n, total_base_gasto, total_out_gasto
        )

    # Controle de variancia (Wilson + Empirical Bayes) por UF
    uf_agg = (
        df.groupby("uf_res", as_index=False)
        .agg(
            n=("patient_id", "count"),
            out_top5_cv=("out_top5_cv", "sum"),
            out_obito_hosp_cv=("out_obito_hosp_cv", "sum"),
        )
        .sort_values("n", ascending=False)
    )
    eb_uf = {
        "top5_cv_2425": empirical_bayes_shrinkage(uf_agg, "out_top5_cv", "taxa_top5"),
        "obito_hosp_cv_2425": empirical_bayes_shrinkage(uf_agg, "out_obito_hosp_cv", "taxa_obito_cv"),
    }

    matriz_cv = compute_transition_matrix(df, "base_top5_cv", "out_top5_cv", "base_gasto_cv", "out_gasto_cv")
    matriz_14g = compute_transition_matrix(df, "base_top5_14g", "out_top5_14g", "base_gasto_14g", "out_gasto_14g")
    dinamica_anual = analyze_annual_panel(painel_df)

    # Distribuicao por regiao na transicao bienal
    reg_trans = []
    for reg, grp in df.groupby("regiao_res"):
        m_reg = compute_transition_matrix(grp, "base_top5_cv", "out_top5_cv", "base_gasto_cv", "out_gasto_cv")
        reg_trans.append({"regiao_res": str(reg), **m_reg})

    print("[2/6] Ajustando Modelo 1 (Logit Multinomial 4 trajetorias + Logit Entrada Incidente 70/30)...", flush=True)
    mnlogit_res = fit_mnlogit_model(df, forbidden)
    incidente_res = fit_incident_top5_model(df, forbidden)

    print("[3/6] Ajustando Modelo 2 (Two-Part Model + Park + Pregibon + G-computation em R$)...", flush=True)
    work_m2 = df.copy()
    work_m2["idade_10"] = (work_m2["idade_indice"].astype(float) - 60.0) / 10.0
    work_m2["log_base_gasto_cv"] = np.log1p(work_m2["base_gasto_cv"].astype(float))
    work_m2["raca_cor_mod"] = work_m2["raca_cor"].replace(
        {"INDIGENA": "OUTRAS_NAO_DECL", "NAO_DECLARADA": "OUTRAS_NAO_DECL"}
    )
    rhs_m2 = (
        "idade_10 + C(sexo, Treatment('FEMININO')) + "
        "C(regiao_res, Treatment('Sudeste')) + C(raca_cor_mod, Treatment('BRANCA')) + "
        "teve_hist_cm_antes_2022 + base_dm + base_obesidade + base_hipertensao + "
        "base_isquemica + base_ic + base_cerebrovasc + base_arterias + "
        "base_drc_ou_dialise + base_oncologia + base_n_grupos_cm + "
        "base_n_int_cv + base_teve_uti_cv + base_upa_frequente_3p + "
        "base_teve_cardiologista + base_teve_ecocardiograma + "
        "base_desloc_intermun_cv + base_ceaf_qualquer_cv + log_base_gasto_cv"
    )
    gcomp_m2 = [
        {"col": "idade_10", "kind": "delta", "delta": 1.0, "label": "Idade (+10 anos)"},
        {"col": "C(sexo, Treatment('FEMININO'))[T.MASCULINO]", "kind": "categorical", "group_prefix": "C(sexo", "label": "Sexo Masculino vs Feminino"},
        {"col": "base_dm", "kind": "binary", "label": "Diabetes Mellitus (E10-E14)"},
        {"col": "base_hipertensao", "kind": "binary", "label": "Hipertensao (I10-I15)"},
        {"col": "base_isquemica", "kind": "binary", "label": "Doenca Isquemica (I20-I25)"},
        {"col": "base_ic", "kind": "binary", "label": "Insuficiencia Cardiaca (I50)"},
        {"col": "base_cerebrovasc", "kind": "binary", "label": "Doenca Cerebrovascular (I60-I69)"},
        {"col": "base_arterias", "kind": "binary", "label": "Doencas Arteriais (I70-I79)"},
        {"col": "base_drc_ou_dialise", "kind": "binary", "label": "DRC ou Dialise (N18/sia_at)"},
        {"col": "base_teve_uti_cv", "kind": "binary", "label": "UTI Cardiovascular Previa"},
        {"col": "base_upa_frequente_3p", "kind": "binary", "label": "Uso Frequente de UPA (>=3x)"},
        {"col": "base_teve_cardiologista", "kind": "binary", "label": "Consulta com Cardiologista"},
        {"col": "base_teve_ecocardiograma", "kind": "binary", "label": "Ecocardiograma previo"},
        {"col": "base_desloc_intermun_cv", "kind": "binary", "label": "Deslocamento Intermunicipal CV"},
        {"col": "base_ceaf_qualquer_cv", "kind": "binary", "label": "Terapia Cardioprotetora CEAF"},
    ]
    two_part_m2 = fit_two_part_model(
        work_m2,
        outcome_col="out_gasto_cv",
        rhs=rhs_m2,
        cluster_col="uf_res",
        gcomp_vars=gcomp_m2,
        forbidden=forbidden,
        n_mc_draws=200,
        compute_calibration=True,
    )

    print("[4/6] Ajustando Modelo 3A (Subgrupo Doenca Isquemica I20-I25 + IPTW)...", flush=True)
    sub_isquemica = analyze_pharmacoeconomic_subgroup(
        df,
        filter_col="base_isquemica",
        subgroup_name="Doenca Isquemica do Coracao (CID-10 I20-I25)",
        drugs=["base_ceaf_atorva", "base_ceaf_clopid"],
        extra_clinical_terms=["base_iam", "base_ic"],
        forbidden=forbidden,
    )

    print("[5/6] Ajustando Modelo 3B (Subgrupo Insuficiencia Cardiaca I50 + IPTW)...", flush=True)
    sub_ic = analyze_pharmacoeconomic_subgroup(
        df,
        filter_col="base_ic",
        subgroup_name="Insuficiencia Cardiaca (CID-10 I50)",
        drugs=["base_ceaf_sacub", "base_ceaf_dapa"],
        extra_clinical_terms=["base_isquemica", "base_iam"],
        forbidden=forbidden,
    )

    print("[6/6] Executando Analises de Sensibilidade Obrigatorias (S1 a S6)...", flush=True)
    sensibilidades = run_sensitivities(df, forbidden)

    elapsed = time.time() - t_start
    resultados: dict[str, Any] = {
        "metadados": {
            "status": "OFICIAL_FASE_2_COORTE_NEXUS",
            "projeto": "Study-a-thon 2026 - Time 03 Coracao Gauderio",
            "gerado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "tempo_execucao_segundos": round(elapsed, 2),
            "fonte_coorte": coorte_path.as_posix(),
            "fonte_painel_anual": painel_path.as_posix(),
            "script": "src/analytics/analise_picot.py",
            "seed_reprodutibilidade": SEED,
            "governanca_anti_leakage": {
                "cheques_assert_executados": LEAKAGE_CHECKS_EXECUTED,
                "prefixos_proibidos": list(FORBIDDEN_PREFIXES),
                "variaveis_proibidas_como_preditores": sorted(forbidden),
                "coluna_cep_presente_na_coorte": False,
            },
            "nota_padrao_erros_e_codificacao": (
                "Todos os modelos primarios utilizam erros-padrao robustos agrupados por uf_res (27 UFs). "
                "Nos modelos de regressao, a categoria raca_cor == 'INDIGENA' (n=130, 0 eventos em Persistente_Top5) "
                "foi agrupada com 'NAO_DECLARADA' em 'OUTRAS_NAO_DECL' para impedir separacao quase-completa, "
                "mantendo-se separada nas tabelas descritivas."
            ),
        },
        "descritiva_e_dinamica_temporal": {
            "n_coorte": int(total_n),
            "distribuicao_geral_out_gasto_cv": compute_distribution_stats(df["out_gasto_cv"].to_numpy()),
            "linha_de_base_e_desfechos_por_trajetoria": descritiva_trajetorias,
            "matriz_transicao_bienal_cv": matriz_cv,
            "matriz_transicao_bienal_14_grupos": matriz_14g,
            "transicao_bienal_por_regiao": reg_trans,
            "dinamica_anual_painel_2022_2025": dinamica_anual,
            "controle_variancia_uf_wilson_eb": eb_uf,
        },
        "modelo_1_trajetorias_e_incidencia": {
            "logit_multinomial_4_trajetorias": mnlogit_res,
            "logit_binario_entrada_incidente_top5": incidente_res,
        },
        "modelo_2_two_part_gasto_cv": two_part_m2,
        "modelo_3_farmacoeconomia_subgrupos": {
            "subgrupo_doenca_isquemica_i20_i25": sub_isquemica,
            "subgrupo_insuficiencia_cardiaca_i50": sub_ic,
        },
        "sensibilidades_obrigatorias": sensibilidades,
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Concluido em {elapsed:.2f}s. JSON exportado para {output_json.as_posix()} ({output_json.stat().st_size / 1024:.1f} KB).")
    return resultados


def print_executive_summary(res: dict[str, Any]) -> None:
    """Imprime sumario numerico para auditoria imediata no terminal."""
    dd = res["descritiva_e_dinamica_temporal"]
    mc = dd["matriz_transicao_bienal_cv"]
    m14 = dd["matriz_transicao_bienal_14_grupos"]
    m1b = res["modelo_1_trajetorias_e_incidencia"]["logit_binario_entrada_incidente_top5"]["validacao_fora_da_amostra_70_30"]
    m2 = res["modelo_2_two_part_gasto_cv"]
    pk = m2["teste_de_park_modificado"]
    pg = m2["teste_de_pregibon"]

    print("=" * 80)
    print("SUMARIO EXECUTIVO FASE 2 - Study-a-thon 2026 (Time 03 Coracao Gauderio)")
    print("=" * 80)
    print(f"Coorte: n = {dd['n_coorte']:,} | Assert anti-leakage executados: {res['metadados']['governanca_anti_leakage']['cheques_assert_executados']}")
    print(
        f"Transicao CV (I00-I99): Persistente={mc['celulas']['Persistente_Top5_1_1']:,} "
        f"({mc['taxa_persistencia_pct']}%) | Regressao a media={mc['taxa_regressao_media_pct']}% | "
        f"Incidentes={mc['celulas']['Incidente_Novo_Top5_0_1']:,} ({mc['gasto_out_incidentes_pct']}% do gasto)"
    )
    print(
        f"Transicao 14G: Persistente={m14['celulas']['Persistente_Top5_1_1']:,} "
        f"({m14['taxa_persistencia_pct']}%) | Regressao a media={m14['taxa_regressao_media_pct']}%"
    )
    print(
        f"Modelo 1B (Entrada Incidente 70/30): AUC-ROC teste={m1b['auc_roc_teste']} | "
        f"Brier teste={m1b['brier_score_teste']}"
    )
    print(
        f"Modelo 2 (Two-Part): Park lambda={pk['lambda_estimado']} (SE={pk['erro_padrao_lambda']}, "
        f"IC95%={pk['ic95_lambda']}) -> Familia={pk['familia_glm_selecionada']} | "
        f"Pregibon eta^2={pg['eta_hat2_coef']} (p={pg['eta_hat2_p_valor']})"
    )
    print("=" * 80)


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=FutureWarning)
    resultados = run_analysis()
    print_executive_summary(resultados)
