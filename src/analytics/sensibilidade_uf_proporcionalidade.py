"""Analise de sensibilidade de proporcionalidade por UF e efeitos fixos estaduais.

Le exclusivamente `dados/processed/coorte.parquet` via DuckDB (n = 460.627),
calcula a tabela proporcional completa das 27 Unidades da Federacao (UFs),
estima correlacoes ecologicas (Spearman e Pearson) entre cobertura basal de
CEAF e desfechos por UF, e reestima o modelo Logit de entrada incidente no
Top 5% substituindo macrorregiao por efeitos fixos para todas as 27 UFs
(`C(uf_res, Treatment('SP'))`, erros-padrao robustos clusterizados por `uf_res`).

Uso:
  .\\.venv\\Scripts\\python.exe src/analytics/sensibilidade_uf_proporcionalidade.py
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.metrics import brier_score_loss, roc_auc_score

COORTE_PATH = Path("dados/processed/coorte.parquet")

FORBIDDEN_PREFIXES = ("out_",)
FORBIDDEN_STATIC = frozenset({"patient_id", "ano_nascimento", "munic_res", "cep"})


def _extract_predictors(formula: str, available_cols: set[str]) -> list[str]:
    """Extrai nomes de colunas utilizados no lado direito da formula Patsy."""
    rhs = formula.split("~", 1)[1]
    return sorted(
        col for col in available_cols if re.search(rf"\b{re.escape(col)}\b", rhs)
    )


def _validate_no_leakage(predictors: list[str], columns: pd.Index) -> None:
    """Garante ausencia de variaveis de desfecho ou identificadores entre preditores."""
    out_cols = {c for c in columns if any(c.startswith(p) for p in FORBIDDEN_PREFIXES)}
    forbidden = FORBIDDEN_STATIC | out_cols
    overlap = sorted(
        p
        for p in predictors
        if p in forbidden or any(p.startswith(px) for px in FORBIDDEN_PREFIXES)
    )
    assert not overlap, f"Violacao anti-leakage detectada: {overlap}"


def compute_uf_proportional_table(coorte_path: Path = COORTE_PATH) -> pd.DataFrame:
    """Calcula a tabela proporcional completa das 27 UFs diretamente via DuckDB."""
    if not coorte_path.exists():
        raise FileNotFoundError(f"Coorte nao encontrada: {coorte_path}")

    con = duckdb.connect(database=":memory:")
    try:
        query = f"""
        WITH base AS (
            SELECT
                uf_res,
                COUNT(*)::BIGINT AS n,
                SUM(out_gasto_cv)::DOUBLE AS gasto_bruto_cv,
                SUM(out_gasto_sih_cv)::DOUBLE AS gasto_bruto_sih_cv,
                SUM(out_gasto_sia_cv)::DOUBLE AS gasto_bruto_sia_cv,
                AVG(out_gasto_cv)::DOUBLE AS gasto_medio_paciente,
                MEDIAN(out_gasto_cv)::DOUBLE AS gasto_mediano_paciente,
                QUANTILE_CONT(out_gasto_cv, 0.75)::DOUBLE
                    - QUANTILE_CONT(out_gasto_cv, 0.25)::DOUBLE AS gasto_iiq_paciente,
                100.0 * SUM(out_gasto_sih_cv) / NULLIF(SUM(out_gasto_cv), 0.0) AS pct_sih_gasto,
                100.0 * AVG(base_ceaf_qualquer_cv::DOUBLE) AS pct_ceaf_base,
                100.0 * AVG(base_upa_frequente_3p::DOUBLE) AS pct_upa_freq,
                100.0 * AVG(out_top5_cv::DOUBLE) AS pct_top5_out,
                100.0 * AVG(CASE WHEN base_top5_cv = 0 THEN out_top5_cv::DOUBLE END) AS pct_incidente_sob_risco,
                100.0 * AVG(CASE WHEN out_trajetoria_cv = 'Incidente_Novo_Top5' THEN 1.0 ELSE 0.0 END) AS pct_incidente_coorte,
                100.0 * AVG(out_obito_hosp_cv::DOUBLE) AS pct_obito_cv,
                100.0 * AVG(out_obito_hosp_qualquer::DOUBLE) AS pct_obito_qualquer
            FROM '{coorte_path.as_posix()}'
            GROUP BY uf_res
        ),
        tot AS (
            SELECT SUM(n)::DOUBLE AS total_n, SUM(gasto_bruto_cv)::DOUBLE AS total_gasto FROM base
        )
        SELECT
            b.*,
            100.0 * b.n / t.total_n AS pct_amostra,
            100.0 * b.gasto_bruto_cv / t.total_gasto AS pct_gasto_bruto,
            RANK() OVER (ORDER BY b.gasto_medio_paciente DESC) AS rank_gasto_medio,
            RANK() OVER (ORDER BY b.gasto_bruto_cv DESC) AS rank_gasto_bruto
        FROM base b
        CROSS JOIN tot t
        ORDER BY b.gasto_medio_paciente DESC
        """
        uf_df = con.execute(query).df()
    finally:
        con.close()

    assert len(uf_df) == 27, f"Esperadas 27 UFs, obtidas {len(uf_df)}"
    assert int(uf_df["n"].sum()) == 460_627, f"Soma amostral inesperada: {uf_df['n'].sum()}"
    return uf_df


def compute_ecological_correlations(uf_df: pd.DataFrame) -> dict[str, Any]:
    """Calcula correlacoes ecologicas Spearman/Pearson entre CEAF basal e desfechos por UF."""
    rho_obito, p_rho_obito = stats.spearmanr(uf_df["pct_ceaf_base"], uf_df["pct_obito_cv"])
    r_obito, p_r_obito = stats.pearsonr(uf_df["pct_ceaf_base"], uf_df["pct_obito_cv"])

    rho_gasto_27, p_rho_gasto_27 = stats.spearmanr(
        uf_df["pct_ceaf_base"], uf_df["gasto_medio_paciente"]
    )
    r_gasto_27, p_r_gasto_27 = stats.pearsonr(
        uf_df["pct_ceaf_base"], uf_df["gasto_medio_paciente"]
    )

    uf_1k = uf_df[uf_df["n"] >= 1000].copy()
    r_gasto_1k, p_r_gasto_1k = stats.pearsonr(
        uf_1k["pct_ceaf_base"], uf_1k["gasto_medio_paciente"]
    )
    rho_gasto_1k, p_rho_gasto_1k = stats.spearmanr(
        uf_1k["pct_ceaf_base"], uf_1k["gasto_medio_paciente"]
    )

    return {
        "n_ufs_total": int(len(uf_df)),
        "n_ufs_n_ge_1000": int(len(uf_1k)),
        "ceaf_vs_obito_cv_27ufs": {
            "spearman_rho": round(float(rho_obito), 4),
            "spearman_p": float(f"{p_rho_obito:.6g}"),
            "pearson_r": round(float(r_obito), 4),
            "pearson_p": float(f"{p_r_obito:.6g}"),
        },
        "ceaf_vs_gasto_medio_27ufs": {
            "spearman_rho": round(float(rho_gasto_27), 4),
            "spearman_p": float(f"{p_rho_gasto_27:.6g}"),
            "pearson_r": round(float(r_gasto_27), 4),
            "pearson_p": float(f"{p_r_gasto_27:.6g}"),
        },
        "ceaf_vs_gasto_medio_ufs_n_ge_1000": {
            "pearson_r": round(float(r_gasto_1k), 4),
            "pearson_p": float(f"{p_r_gasto_1k:.6g}"),
            "spearman_rho": round(float(rho_gasto_1k), 4),
            "spearman_p": float(f"{p_rho_gasto_1k:.6g}"),
        },
    }


def fit_incident_logit_uf_fixed_effects(coorte_path: Path = COORTE_PATH) -> dict[str, Any]:
    """Reestima o Logit de entrada incidente no Top 5% com efeitos fixos para as 27 UFs."""
    con = duckdb.connect(database=":memory:")
    try:
        cols_query = f"""
        SELECT
            out_top5_cv, base_top5_cv, uf_res, idade_indice, sexo, raca_cor,
            teve_hist_cm_antes_2022, base_dm, base_obesidade, base_hipertensao,
            base_isquemica, base_ic, base_cerebrovasc, base_arterias,
            base_drc_ou_dialise, base_oncologia, base_n_grupos_cm,
            base_n_int_cv, base_teve_uti_cv, base_upa_frequente_3p,
            base_teve_cardiologista, base_teve_ecocardiograma,
            base_desloc_intermun_cv, base_ceaf_qualquer_cv, base_gasto_cv
        FROM '{coorte_path.as_posix()}'
        WHERE base_top5_cv = 0
        """
        sub = con.execute(cols_query).df()
    finally:
        con.close()

    sub["idade_10"] = (sub["idade_indice"].astype(float) - 60.0) / 10.0
    sub["log_base_gasto_cv"] = np.log1p(sub["base_gasto_cv"].astype(float))
    sub["raca_cor_mod"] = sub["raca_cor"].replace(
        {"INDIGENA": "OUTRAS_NAO_DECL", "NAO_DECLARADA": "OUTRAS_NAO_DECL"}
    )
    sub["out_top5_cv"] = sub["out_top5_cv"].astype(int)

    rhs = (
        "idade_10 + C(sexo, Treatment('FEMININO')) + "
        "C(uf_res, Treatment('SP')) + C(raca_cor_mod, Treatment('BRANCA')) + "
        "teve_hist_cm_antes_2022 + base_dm + base_obesidade + base_hipertensao + "
        "base_isquemica + base_ic + base_cerebrovasc + base_arterias + "
        "base_drc_ou_dialise + base_oncologia + base_n_grupos_cm + "
        "base_n_int_cv + base_teve_uti_cv + base_upa_frequente_3p + "
        "base_teve_cardiologista + base_teve_ecocardiograma + "
        "base_desloc_intermun_cv + base_ceaf_qualquer_cv + log_base_gasto_cv"
    )
    formula = f"out_top5_cv ~ {rhs}"
    preds = _extract_predictors(formula, set(sub.columns))
    _validate_no_leakage(preds, sub.columns)

    try:
        fit = smf.logit(formula, data=sub).fit(
            method="newton",
            maxiter=100,
            disp=False,
            cov_type="cluster",
            cov_kwds={"groups": sub["uf_res"]},
        )
    except Exception:
        fit = smf.logit(formula, data=sub).fit(
            method="lbfgs",
            maxiter=500,
            disp=False,
            cov_type="cluster",
            cov_kwds={"groups": sub["uf_res"]},
        )

    y_true = sub["out_top5_cv"].to_numpy(dtype=int)
    y_pred = np.asarray(fit.predict(sub), dtype=float)
    conf = fit.conf_int()

    coefs: dict[str, dict[str, Any]] = {}
    for term in fit.params.index:
        beta = float(fit.params[term])
        se = float(fit.bse[term])
        pv = float(fit.pvalues[term])
        coefs[str(term)] = {
            "beta": round(beta, 4),
            "erro_padrao": round(se, 4),
            "or_ajustada": round(math.exp(beta), 4),
            "ic95_inf": round(math.exp(float(conf.loc[term, 0])), 4),
            "ic95_sup": round(math.exp(float(conf.loc[term, 1])), 4),
            "p_valor": float(f"{pv:.6g}"),
        }

    return {
        "n_observacoes": int(fit.nobs),
        "n_eventos": int(y_true.sum()),
        "n_clusters_uf": int(sub["uf_res"].nunique()),
        "convergencia": bool(fit.mle_retvals.get("converged", True)),
        "auc_roc_in_sample": round(float(roc_auc_score(y_true, y_pred)), 4),
        "brier_score_in_sample": round(float(brier_score_loss(y_true, y_pred)), 6),
        "pseudo_r2_mcfadden": round(float(fit.prsquared), 4),
        "coeficientes_chave": {
            k: coefs[k]
            for k in (
                "base_ceaf_qualquer_cv",
                "base_dm",
                "base_upa_frequente_3p",
                "base_ic",
                "base_isquemica",
                "base_arterias",
                "base_drc_ou_dialise",
            )
            if k in coefs
        },
        "todos_coeficientes": coefs,
    }


def run_uf_proportionality_sensitivity(coorte_path: Path = COORTE_PATH) -> dict[str, Any]:
    """Executa todas as etapas da sensibilidade por UF e retorna resumo estruturado."""
    uf_df = compute_uf_proportional_table(coorte_path)
    corrs = compute_ecological_correlations(uf_df)
    logit_uf = fit_incident_logit_uf_fixed_effects(coorte_path)
    return {
        "tabela_27_ufs": uf_df,
        "correlacoes_ecologicas": corrs,
        "logit_entrada_incidente_fe_uf": logit_uf,
    }


def main() -> None:
    res = run_uf_proportionality_sensitivity()
    uf_df: pd.DataFrame = res["tabela_27_ufs"]
    corrs = res["correlacoes_ecologicas"]
    logit_uf = res["logit_entrada_incidente_fe_uf"]

    print("=== TABELA PROPORCIONAL DAS 27 UFs (ORDENADA POR GASTO MEDIO POR PACIENTE) ===")
    cols_show = [
        "rank_gasto_medio",
        "rank_gasto_bruto",
        "uf_res",
        "n",
        "pct_amostra",
        "gasto_bruto_cv",
        "gasto_medio_paciente",
        "pct_sih_gasto",
        "pct_ceaf_base",
        "pct_incidente_sob_risco",
        "pct_incidente_coorte",
        "pct_upa_freq",
        "pct_obito_cv",
    ]
    fmt_df = uf_df[cols_show].copy()
    fmt_df["gasto_bruto_M"] = fmt_df["gasto_bruto_cv"] / 1e6
    print(fmt_df.drop(columns=["gasto_bruto_cv"]).to_string(index=False, float_format=lambda x: f"{x:.2f}"))

    print("\n=== CORRELACOES ECOLOGICAS ===")
    print(corrs)

    print("\n=== LOGIT ENTRADA INCIDENTE TOP 5% COM EFEITOS FIXOS 27 UFs (CLUSTER UF) ===")
    print(
        f"n={logit_uf['n_observacoes']} eventos={logit_uf['n_eventos']} "
        f"clusters={logit_uf['n_clusters_uf']} conv={logit_uf['convergencia']} "
        f"AUC={logit_uf['auc_roc_in_sample']} Brier={logit_uf['brier_score_in_sample']} "
        f"McFadden_R2={logit_uf['pseudo_r2_mcfadden']}"
    )
    for k, v in logit_uf["coeficientes_chave"].items():
        print(f"  {k}: OR={v['or_ajustada']} (IC95% {v['ic95_inf']} a {v['ic95_sup']}), p={v['p_valor']}")


if __name__ == "__main__":
    main()
