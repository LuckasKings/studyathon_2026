"""Camada de leitura e consulta analitica em DuckDB sobre dados/deploy/.

Este modulo le exclusivamente os artefatos agregados leves em dados/deploy/.
"""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
DEPLOY_DIR = REPO_ROOT / "dados" / "deploy"

CUBO_PATH = DEPLOY_DIR / "cubo_superutilizadores.parquet"
QUANTIS_PATH = DEPLOY_DIR / "quantis_superutilizadores.parquet"
CURVA_ANUAL_PATH = DEPLOY_DIR / "curva_anual_persistencia.parquet"
PARETO_PATH = DEPLOY_DIR / "pareto_distribuicao.parquet"
DICIONARIO_PATH = DEPLOY_DIR / "dicionario_variaveis.json"
RESULTADOS_DEPLOY_PATH = DEPLOY_DIR / "resultados_estatisticos.json"

ORDEM_TRAJETORIAS = [
    "Persistente_Top5",
    "Incidente_Novo_Top5",
    "Transitorio_Saiu",
    "Estavel_Baixo_Custo",
]

ROTULOS_TRAJETORIAS = {
    "Persistente_Top5": "Persistente (Top 5% nos dois bienios)",
    "Incidente_Novo_Top5": "Incidente (Novo Top 5% em 2024-2025)",
    "Transitorio_Saiu": "Transitorio (Saiu do Top 5%)",
    "Estavel_Baixo_Custo": "Estavel (Baixo custo nos dois bienios)",
}

ORDEM_FAIXAS = ["18-39", "40-59", "60-74", "75+"]
ORDEM_RACAS = ["BRANCA", "PARDA", "PRETA", "AMARELA", "INDIGENA", "NAO_DECLARADA"]

_DB_LOCK = threading.Lock()
_MEM_CACHE: dict[str, Any] = {"sig": None, "con": None}


@dataclass(frozen=True)
class FiltrosCubo:
    """Conjunto de filtros interativos aplicados ao cubo multidimensional."""

    recorte_clinico: str = "Geral_CV"
    somente_ic_i50: bool = False
    regioes: tuple[str, ...] = ()
    ufs: tuple[str, ...] = ()
    faixas_etarias: tuple[str, ...] = ()
    sexos: tuple[str, ...] = ()
    racas_cores: tuple[str, ...] = ()


def _assinatura_deploy() -> tuple[float, ...]:
    """Retorna mtimes dos parquets padrao de deploy para invalidacao automatica."""
    return tuple(
        p.stat().st_mtime if p.exists() else 0.0
        for p in (CUBO_PATH, QUANTIS_PATH, CURVA_ANUAL_PATH, PARETO_PATH)
    )


def _executar_em_memoria(
    query_fn: Any,
    cubo_path: Path = CUBO_PATH,
    quantis_path: Path = QUANTIS_PATH,
    curva_path: Path = CURVA_ANUAL_PATH,
    pareto_path: Path = PARETO_PATH,
) -> Any:
    """Executa consulta usando tabelas DuckDB em memoria (~1 MB) para resposta < 5ms."""
    usando_padrao = (
        cubo_path == CUBO_PATH
        and quantis_path == QUANTIS_PATH
        and curva_path == CURVA_ANUAL_PATH
        and pareto_path == PARETO_PATH
    )
    if not usando_padrao:
        con = duckdb.connect()
        try:
            refs = {
                "cubo": f"read_parquet('{cubo_path.as_posix()}')",
                "quantis": f"read_parquet('{quantis_path.as_posix()}')",
                "curva_anual": f"read_parquet('{curva_path.as_posix()}')",
                "pareto": f"read_parquet('{pareto_path.as_posix()}')",
            }
            return query_fn(con, refs)
        finally:
            con.close()

    with _DB_LOCK:
        sig = _assinatura_deploy()
        if _MEM_CACHE["con"] is None or _MEM_CACHE["sig"] != sig:
            if _MEM_CACHE["con"] is not None:
                _MEM_CACHE["con"].close()
            con = duckdb.connect(":memory:")
            if CUBO_PATH.exists():
                con.execute(f"CREATE TABLE cubo AS SELECT * FROM read_parquet('{CUBO_PATH.as_posix()}')")
            if QUANTIS_PATH.exists():
                con.execute(f"CREATE TABLE quantis AS SELECT * FROM read_parquet('{QUANTIS_PATH.as_posix()}')")
            if CURVA_ANUAL_PATH.exists():
                con.execute(f"CREATE TABLE curva_anual AS SELECT * FROM read_parquet('{CURVA_ANUAL_PATH.as_posix()}')")
            if PARETO_PATH.exists():
                con.execute(f"CREATE TABLE pareto AS SELECT * FROM read_parquet('{PARETO_PATH.as_posix()}')")
            _MEM_CACHE["con"] = con
            _MEM_CACHE["sig"] = sig

        refs = {
            "cubo": "cubo",
            "quantis": "quantis",
            "curva_anual": "curva_anual",
            "pareto": "pareto",
        }
        return query_fn(_MEM_CACHE["con"], refs)


def carregar_dicionario(path: Path = DICIONARIO_PATH) -> dict[str, Any]:
    """Carrega dicionario_variaveis.json de dados/deploy/."""
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def carregar_resultados_estatisticos(
    deploy_path: Path = RESULTADOS_DEPLOY_PATH,
) -> dict[str, Any] | None:
    """Carrega resultados_estatisticos.json exclusivamente de dados/deploy/."""
    if deploy_path.exists():
        return json.loads(deploy_path.read_text(encoding="utf-8"))
    return None


def obter_opcoes_filtros(cubo_path: Path = CUBO_PATH) -> dict[str, Any]:
    """Retorna os valores distintos ordenados para popular os filtros da interface."""
    if not cubo_path.exists():
        raise FileNotFoundError(f"Cubo nao encontrado em {cubo_path}")

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> dict[str, Any]:
        cubo_tbl = refs["cubo"]
        opcoes: dict[str, Any] = {}
        for col in ("regiao_res", "uf_res", "faixa_etaria", "sexo", "raca_cor"):
            rows = con.execute(f"SELECT DISTINCT {col} FROM {cubo_tbl} ORDER BY 1").fetchall()
            opcoes[col] = [r[0] for r in rows if r[0] is not None]

        opcoes["faixa_etaria"] = sorted(
            opcoes["faixa_etaria"],
            key=lambda x: ORDEM_FAIXAS.index(x) if x in ORDEM_FAIXAS else 99,
        )
        opcoes["raca_cor"] = sorted(
            opcoes["raca_cor"],
            key=lambda x: ORDEM_RACAS.index(x) if x in ORDEM_RACAS else 99,
        )

        uf_reg_rows = con.execute(
            f"SELECT DISTINCT regiao_res, uf_res FROM {cubo_tbl} ORDER BY 1, 2"
        ).fetchall()
        uf_por_regiao: dict[str, list[str]] = {}
        for reg, uf in uf_reg_rows:
            if reg and uf:
                uf_por_regiao.setdefault(reg, []).append(uf)
        opcoes["uf_por_regiao"] = uf_por_regiao
        return opcoes

    return _executar_em_memoria(_run, cubo_path=cubo_path)


def _construir_where(filtros: FiltrosCubo) -> tuple[str, list[Any]]:
    """Constroi clausula WHERE parametrizada para consultas em cubo_superutilizadores.parquet."""
    clauses: list[str] = ["recorte_clinico = ?"]
    params: list[Any] = [filtros.recorte_clinico]

    if filtros.recorte_clinico == "Coracao_IC_I30_I52" and filtros.somente_ic_i50:
        clauses.append("tem_ic_i50 = 1")

    mapeamento: list[tuple[str, tuple[str, ...]]] = [
        ("regiao_res", filtros.regioes),
        ("uf_res", filtros.ufs),
        ("faixa_etaria", filtros.faixas_etarias),
        ("sexo", filtros.sexos),
        ("raca_cor", filtros.racas_cores),
    ]
    for col, values in mapeamento:
        if values:
            placeholders = ", ".join(["?"] * len(values))
            clauses.append(f"{col} IN ({placeholders})")
            params.extend(values)

    return "WHERE " + " AND ".join(clauses), params


def _recorte_para_auxiliares(filtros: FiltrosCubo) -> str:
    """Resolve a chave de recorte usada em quantis, curva anual e pareto."""
    if filtros.recorte_clinico == "Coracao_IC_I30_I52" and filtros.somente_ic_i50:
        return "IC_I50"
    return filtros.recorte_clinico


def _colunas_gasto_cubo(filtros: FiltrosCubo) -> tuple[str, str]:
    """Seleciona colunas de gasto especifico no cubo considerando toggle I50."""
    if filtros.recorte_clinico == "Coracao_IC_I30_I52" and filtros.somente_ic_i50:
        return "soma_gasto_base_i50", "soma_gasto_out_i50"
    return "soma_gasto_base", "soma_gasto_out"


def _quantil_ponderado_celulas(
    df_celulas: pd.DataFrame,
    col_peso: str = "n_pacientes",
) -> tuple[float, float, float]:
    """Calcula quantil ponderado por N de pacientes apenas como fallback multi-filtro."""
    if df_celulas.empty or df_celulas[col_peso].sum() <= 0:
        return 0.0, 0.0, 0.0

    def _wmed(col_val: str) -> float:
        sub = df_celulas[[col_val, col_peso]].dropna()
        if sub.empty or sub[col_peso].sum() <= 0:
            return 0.0
        sub = sub.sort_values(col_val)
        cum_w = np.cumsum(sub[col_peso].to_numpy(dtype=float))
        total_w = cum_w[-1]
        cutoff = 0.5 * total_w
        idx = int(np.searchsorted(cum_w, cutoff, side="left"))
        idx = min(idx, len(sub) - 1)
        return float(sub[col_val].iloc[idx])

    return _wmed("p25_gasto_out"), _wmed("mediana_gasto_out"), _wmed("p75_gasto_out")


def _buscar_quantis_exatos(
    con: duckdb.DuckDBPyConnection,
    quantis_tbl: str,
    filtros: FiltrosCubo,
    trajetoria_cv: str = "__TODOS__",
    base_ceaf: str = "__TODOS__",
    base_upa: str = "__TODOS__",
) -> tuple[float, float, float, float, float, float] | None:
    """Busca quantis exatos precomputados quando os filtros correspondem a uma margem."""
    dims_multi = [
        filtros.regioes,
        filtros.ufs,
        filtros.faixas_etarias,
        filtros.sexos,
        filtros.racas_cores,
    ]
    if any(len(v) > 1 for v in dims_multi):
        return None

    recorte_aux = _recorte_para_auxiliares(filtros)
    regiao = filtros.regioes[0] if len(filtros.regioes) == 1 else "__TODOS__"
    uf = filtros.ufs[0] if len(filtros.ufs) == 1 else "__TODOS__"
    faixa = filtros.faixas_etarias[0] if len(filtros.faixas_etarias) == 1 else "__TODOS__"
    sexo = filtros.sexos[0] if len(filtros.sexos) == 1 else "__TODOS__"
    raca = filtros.racas_cores[0] if len(filtros.racas_cores) == 1 else "__TODOS__"

    if uf != "__TODOS__":
        regiao = "__TODOS__"

    row = con.execute(
        f"""
        SELECT
            p25_gasto_out,
            mediana_gasto_out,
            p75_gasto_out,
            p25_gasto_cv_out,
            mediana_gasto_cv_out,
            p75_gasto_cv_out
        FROM {quantis_tbl}
        WHERE recorte_clinico = ?
          AND trajetoria_cv = ?
          AND regiao_res = ?
          AND uf_res = ?
          AND faixa_etaria = ?
          AND sexo = ?
          AND raca_cor = ?
          AND base_ceaf_qualquer_cv = ?
          AND base_upa_frequente_3p = ?
        LIMIT 1
        """,
        [recorte_aux, trajetoria_cv, regiao, uf, faixa, sexo, raca, base_ceaf, base_upa],
    ).fetchone()

    if row is None:
        return None
    return tuple(float(x or 0.0) for x in row)  # type: ignore[return-value]


def consultar_resumo_kpis(
    filtros: FiltrosCubo,
    cubo_path: Path = CUBO_PATH,
    quantis_path: Path = QUANTIS_PATH,
) -> dict[str, Any]:
    """Calcula KPIs exatos com denominadores explicitos e quantis sem media de medianas."""
    where_sql, params = _construir_where(filtros)
    col_base, col_out = _colunas_gasto_cubo(filtros)

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> dict[str, Any]:
        cubo_tbl = refs["cubo"]
        quantis_tbl = refs["quantis"]

        row = con.execute(
            f"""
            SELECT
                COALESCE(SUM(n_pacientes), 0)::BIGINT AS n_pacientes,
                COALESCE(SUM(n_ativos_2425), 0)::BIGINT AS n_ativos_2425,
                COALESCE(SUM(n_obitos_cv_2425), 0)::BIGINT AS n_obitos_cv_2425,
                COALESCE(SUM(n_obitos_qualquer_2425), 0)::BIGINT AS n_obitos_qualquer_2425,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Persistente_Top5' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Incidente_Novo_Top5' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Transitorio_Saiu' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Estavel_Baixo_Custo' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM({col_base}), 0.0)::DOUBLE,
                COALESCE(SUM({col_out}), 0.0)::DOUBLE,
                COALESCE(SUM(soma_gasto_base_cv), 0.0)::DOUBLE,
                COALESCE(SUM(soma_gasto_out_cv), 0.0)::DOUBLE,
                COALESCE(SUM(soma_gasto_sih_out), 0.0)::DOUBLE,
                COALESCE(SUM(soma_gasto_sia_out), 0.0)::DOUBLE,
                COALESCE(SUM(soma_meses_vivos), 0.0)::DOUBLE,
                COALESCE(SUM(n_int_cv_2425), 0)::BIGINT,
                COALESCE(SUM(n_diarias_cv_2425), 0)::BIGINT,
                COALESCE(SUM(n_diarias_uti_cv_2425), 0)::BIGINT,
                COUNT(*)::BIGINT
            FROM {cubo_tbl}
            {where_sql}
            """,
            params,
        ).fetchone()

        quantis = (
            _buscar_quantis_exatos(con, quantis_tbl, filtros)
            if quantis_path.exists()
            else None
        )
        if quantis is not None:
            p25_out, med_out, p75_out, p25_cv, med_cv, p75_cv = quantis
            fonte_quantil = "exato"
        else:
            df_cel = con.execute(
                f"""
                SELECT
                    n_pacientes,
                    p25_gasto_out,
                    mediana_gasto_out,
                    p75_gasto_out,
                    p25_gasto_cv_out,
                    mediana_gasto_cv_out,
                    p75_gasto_cv_out
                FROM {cubo_tbl}
                {where_sql}
                """,
                params,
            ).df()
            p25_out, med_out, p75_out = _quantil_ponderado_celulas(df_cel)
            df_cv_clean = df_cel[
                ["n_pacientes", "p25_gasto_cv_out", "mediana_gasto_cv_out", "p75_gasto_cv_out"]
            ].copy()
            df_cv_clean.columns = ["n_pacientes", "p25_gasto_out", "mediana_gasto_out", "p75_gasto_out"]
            p25_cv, med_cv, p75_cv = _quantil_ponderado_celulas(df_cv_clean)
            fonte_quantil = "ponderado_celulas"

        return {
            "row": row,
            "p25_out": p25_out,
            "med_out": med_out,
            "p75_out": p75_out,
            "p25_cv": p25_cv,
            "med_cv": med_cv,
            "p75_cv": p75_cv,
            "fonte_quantil": fonte_quantil,
        }

    res = _executar_em_memoria(_run, cubo_path=cubo_path, quantis_path=quantis_path)
    (
        n_pac,
        n_ativos,
        n_ob_cv,
        n_ob_q,
        n_pers,
        n_inc,
        n_trans,
        n_est,
        g_base,
        g_out,
        g_base_cv,
        g_out_cv,
        g_sih_out,
        g_sia_out,
        meses_vivos,
        n_int,
        n_diarias,
        n_uti,
        n_celulas,
    ) = res["row"]

    n_pac = int(n_pac)
    n_pers = int(n_pers)
    n_inc = int(n_inc)
    n_trans = int(n_trans)
    n_est = int(n_est)
    n_top5_base = n_pers + n_trans
    n_top5_out = n_pers + n_inc
    n_nao_top5_base = n_inc + n_est

    g_out_cv = float(g_out_cv)
    g_sih_out = float(g_sih_out)
    g_sia_out = float(g_sia_out)

    return {
        "n_pacientes": n_pac,
        "n_ativos_2425": int(n_ativos),
        "n_obitos_cv_2425": int(n_ob_cv),
        "n_obitos_qualquer_2425": int(n_ob_q),
        "n_top5_base": n_top5_base,
        "n_top5_out": n_top5_out,
        "n_persistentes_top5": n_pers,
        "n_incidentes_top5": n_inc,
        "n_transitorios_saiu": n_trans,
        "n_estaveis_baixo_custo": n_est,
        "taxa_persistencia_pct": (100.0 * n_pers / n_top5_base) if n_top5_base > 0 else 0.0,
        "taxa_regressao_pct": (100.0 * n_trans / n_top5_base) if n_top5_base > 0 else 0.0,
        "taxa_entrada_incidente_pct": (100.0 * n_inc / n_nao_top5_base) if n_nao_top5_base > 0 else 0.0,
        "soma_gasto_base": float(g_base),
        "soma_gasto_out": float(g_out),
        "soma_gasto_base_cv": float(g_base_cv),
        "soma_gasto_out_cv": g_out_cv,
        "soma_gasto_sih_out": g_sih_out,
        "soma_gasto_sia_out": g_sia_out,
        "pct_sih_out": (100.0 * g_sih_out / g_out_cv) if g_out_cv > 0 else 0.0,
        "pct_sia_out": (100.0 * g_sia_out / g_out_cv) if g_out_cv > 0 else 0.0,
        "gasto_medio_out": (float(g_out) / n_pac) if n_pac > 0 else 0.0,
        "gasto_medio_cv_out": (g_out_cv / n_pac) if n_pac > 0 else 0.0,
        "gasto_por_mes_vivo_out": (g_out_cv / float(meses_vivos)) if meses_vivos > 0 else 0.0,
        "soma_meses_vivos": float(meses_vivos),
        "p25_gasto_out": res["p25_out"],
        "mediana_gasto_out": res["med_out"],
        "p75_gasto_out": res["p75_out"],
        "iiq_gasto_out": max(0.0, res["p75_out"] - res["p25_out"]),
        "p25_gasto_cv_out": res["p25_cv"],
        "mediana_gasto_cv_out": res["med_cv"],
        "p75_gasto_cv_out": res["p75_cv"],
        "fonte_quantil": res["fonte_quantil"],
        "taxa_mortalidade_cv_pct": (100.0 * int(n_ob_cv) / n_pac) if n_pac > 0 else 0.0,
        "n_int_cv_2425": int(n_int),
        "int_por_100_pac": (100.0 * int(n_int) / n_pac) if n_pac > 0 else 0.0,
        "n_diarias_cv_2425": int(n_diarias),
        "n_diarias_uti_cv_2425": int(n_uti),
        "n_celulas": int(n_celulas),
    }


def consultar_trajetorias(
    filtros: FiltrosCubo,
    cubo_path: Path = CUBO_PATH,
    quantis_path: Path = QUANTIS_PATH,
) -> pd.DataFrame:
    """Agrega as 4 trajetorias economicas com gasto, mortalidade, SIH/SIA e quantis."""
    where_sql, params = _construir_where(filtros)
    col_base, col_out = _colunas_gasto_cubo(filtros)

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> pd.DataFrame:
        cubo_tbl = refs["cubo"]
        quantis_tbl = refs["quantis"]
        df = con.execute(
            f"""
            SELECT
                trajetoria_cv,
                SUM(n_pacientes)::BIGINT AS n_pacientes,
                SUM(n_obitos_cv_2425)::BIGINT AS n_obitos_cv_2425,
                SUM(n_ativos_2425)::BIGINT AS n_ativos_2425,
                SUM({col_base})::DOUBLE AS soma_gasto_base,
                SUM({col_out})::DOUBLE AS soma_gasto_out,
                SUM(soma_gasto_base_cv)::DOUBLE AS soma_gasto_base_cv,
                SUM(soma_gasto_out_cv)::DOUBLE AS soma_gasto_out_cv,
                SUM(soma_gasto_sih_out)::DOUBLE AS soma_gasto_sih_out,
                SUM(soma_gasto_sia_out)::DOUBLE AS soma_gasto_sia_out,
                SUM(soma_meses_vivos)::DOUBLE AS soma_meses_vivos,
                SUM(n_int_cv_2425)::BIGINT AS n_int_cv_2425,
                SUM(n_diarias_uti_cv_2425)::BIGINT AS n_diarias_uti_cv_2425
            FROM {cubo_tbl}
            {where_sql}
            GROUP BY trajetoria_cv
            """,
            params,
        ).df()
        if df.empty:
            return df

        quantis_rows: list[dict[str, Any]] = []
        for traj in df["trajetoria_cv"].tolist():
            q = (
                _buscar_quantis_exatos(con, quantis_tbl, filtros, trajetoria_cv=traj)
                if quantis_path.exists()
                else None
            )
            if q is not None:
                quantis_rows.append(
                    {
                        "trajetoria_cv": traj,
                        "p25_gasto_out": q[0],
                        "mediana_gasto_out": q[1],
                        "p75_gasto_out": q[2],
                        "mediana_gasto_cv_out": q[4],
                    }
                )
            else:
                df_c = con.execute(
                    f"""
                    SELECT n_pacientes, p25_gasto_out, mediana_gasto_out, p75_gasto_out, mediana_gasto_cv_out
                    FROM {cubo_tbl}
                    {where_sql} AND trajetoria_cv = ?
                    """,
                    [*params, traj],
                ).df()
                p25_w, med_w, p75_w = _quantil_ponderado_celulas(df_c)
                df_c_cv = df_c[["n_pacientes", "p25_gasto_out", "mediana_gasto_cv_out", "p75_gasto_out"]].copy()
                df_c_cv.columns = ["n_pacientes", "p25_gasto_out", "mediana_gasto_out", "p75_gasto_out"]
                _, med_cv_w, _ = _quantil_ponderado_celulas(df_c_cv)
                quantis_rows.append(
                    {
                        "trajetoria_cv": traj,
                        "p25_gasto_out": p25_w,
                        "mediana_gasto_out": med_w,
                        "p75_gasto_out": p75_w,
                        "mediana_gasto_cv_out": med_cv_w,
                    }
                )
        return df.merge(pd.DataFrame(quantis_rows), on="trajetoria_cv", how="left")

    df = _executar_em_memoria(_run, cubo_path=cubo_path, quantis_path=quantis_path)
    if df.empty:
        return df

    total_pac = max(int(df["n_pacientes"].sum()), 1)
    total_gasto_cv = max(float(df["soma_gasto_out_cv"].sum()), 1e-9)

    df["rotulo_trajetoria"] = df["trajetoria_cv"].map(lambda k: ROTULOS_TRAJETORIAS.get(k, k))
    df["pct_pacientes"] = 100.0 * df["n_pacientes"] / total_pac
    df["pct_gasto_cv_out"] = 100.0 * df["soma_gasto_out_cv"] / total_gasto_cv
    df["taxa_mortalidade_cv_pct"] = 100.0 * df["n_obitos_cv_2425"] / df["n_pacientes"].clip(lower=1)
    df["gasto_medio_base_cv"] = df["soma_gasto_base_cv"] / df["n_pacientes"].clip(lower=1)
    df["gasto_medio_out_cv"] = df["soma_gasto_out_cv"] / df["n_pacientes"].clip(lower=1)
    df["gasto_medio_base"] = df["soma_gasto_base"] / df["n_pacientes"].clip(lower=1)
    df["gasto_medio_out"] = df["soma_gasto_out"] / df["n_pacientes"].clip(lower=1)
    df["gasto_por_mes_vivo_cv"] = df["soma_gasto_out_cv"] / df["soma_meses_vivos"].clip(lower=1.0)
    df["int_por_paciente"] = df["n_int_cv_2425"] / df["n_pacientes"].clip(lower=1)
    df["pct_sih_out"] = 100.0 * df["soma_gasto_sih_out"] / df["soma_gasto_out_cv"].clip(lower=1e-9)
    df["pct_sia_out"] = 100.0 * df["soma_gasto_sia_out"] / df["soma_gasto_out_cv"].clip(lower=1e-9)

    df["ordem"] = df["trajetoria_cv"].map(
        lambda x: ORDEM_TRAJETORIAS.index(x) if x in ORDEM_TRAJETORIAS else 99
    )
    return df.sort_values("ordem").drop(columns=["ordem"]).reset_index(drop=True)


def consultar_comparacao_dimensao(
    filtros: FiltrosCubo,
    dimensao: str,
    cubo_path: Path = CUBO_PATH,
    quantis_path: Path = QUANTIS_PATH,
) -> pd.DataFrame:
    """Agrega metricas por uma dimensao (regiao_res, uf_res, raca_cor, base_ceaf_qualquer_cv, etc.)."""
    dimensoes_validas = {
        "regiao_res",
        "uf_res",
        "faixa_etaria",
        "sexo",
        "raca_cor",
        "base_ceaf_qualquer_cv",
        "base_upa_frequente_3p",
    }
    if dimensao not in dimensoes_validas:
        raise ValueError(f"Dimensao invalida: {dimensao}")

    where_sql, params = _construir_where(filtros)
    col_base, col_out = _colunas_gasto_cubo(filtros)

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> pd.DataFrame:
        cubo_tbl = refs["cubo"]
        df = con.execute(
            f"""
            SELECT
                {dimensao},
                SUM(n_pacientes)::BIGINT AS n_pacientes,
                SUM(n_obitos_cv_2425)::BIGINT AS n_obitos_cv_2425,
                SUM(CASE WHEN trajetoria_cv = 'Persistente_Top5' THEN n_pacientes ELSE 0 END)::BIGINT AS n_persistentes,
                SUM(CASE WHEN trajetoria_cv = 'Incidente_Novo_Top5' THEN n_pacientes ELSE 0 END)::BIGINT AS n_incidentes,
                SUM(CASE WHEN trajetoria_cv IN ('Persistente_Top5', 'Transitorio_Saiu') THEN n_pacientes ELSE 0 END)::BIGINT AS n_top5_base,
                SUM(CASE WHEN trajetoria_cv IN ('Persistente_Top5', 'Incidente_Novo_Top5') THEN n_pacientes ELSE 0 END)::BIGINT AS n_top5_out,
                SUM(CASE WHEN trajetoria_cv IN ('Incidente_Novo_Top5', 'Estavel_Baixo_Custo') THEN n_pacientes ELSE 0 END)::BIGINT AS n_nao_top5_base,
                SUM({col_base})::DOUBLE AS soma_gasto_base,
                SUM({col_out})::DOUBLE AS soma_gasto_out,
                SUM(soma_gasto_base_cv)::DOUBLE AS soma_gasto_base_cv,
                SUM(soma_gasto_out_cv)::DOUBLE AS soma_gasto_out_cv,
                SUM(soma_gasto_sih_out)::DOUBLE AS soma_gasto_sih_out,
                SUM(soma_gasto_sia_out)::DOUBLE AS soma_gasto_sia_out,
                SUM(soma_meses_vivos)::DOUBLE AS soma_meses_vivos,
                SUM(n_int_cv_2425)::BIGINT AS n_int_cv_2425,
                SUM(n_diarias_uti_cv_2425)::BIGINT AS n_diarias_uti_cv_2425
            FROM {cubo_tbl}
            {where_sql}
            GROUP BY {dimensao}
            ORDER BY n_pacientes DESC
            """,
            params,
        ).df()
        return df

    df = _executar_em_memoria(_run, cubo_path=cubo_path, quantis_path=quantis_path)
    if df.empty:
        return df

    df["taxa_mortalidade_cv_pct"] = 100.0 * df["n_obitos_cv_2425"] / df["n_pacientes"].clip(lower=1)
    df["taxa_top5_out_pct"] = 100.0 * df["n_top5_out"] / df["n_pacientes"].clip(lower=1)
    df["taxa_persistencia_pct"] = np.where(
        df["n_top5_base"] > 0,
        100.0 * df["n_persistentes"] / df["n_top5_base"],
        0.0,
    )
    df["taxa_incidente_pct"] = np.where(
        df["n_nao_top5_base"] > 0,
        100.0 * df["n_incidentes"] / df["n_nao_top5_base"],
        0.0,
    )
    df["gasto_medio_cv_out"] = df["soma_gasto_out_cv"] / df["n_pacientes"].clip(lower=1)
    df["gasto_medio_out"] = df["soma_gasto_out"] / df["n_pacientes"].clip(lower=1)
    df["int_por_100_pac"] = 100.0 * df["n_int_cv_2425"] / df["n_pacientes"].clip(lower=1)
    df["pct_sih_out"] = 100.0 * df["soma_gasto_sih_out"] / df["soma_gasto_out_cv"].clip(lower=1e-9)

    if dimensao == "faixa_etaria":
        df["ordem"] = df["faixa_etaria"].map(lambda x: ORDEM_FAIXAS.index(x) if x in ORDEM_FAIXAS else 99)
        df = df.sort_values("ordem").drop(columns=["ordem"])
    elif dimensao == "raca_cor":
        df["ordem"] = df["raca_cor"].map(lambda x: ORDEM_RACAS.index(x) if x in ORDEM_RACAS else 99)
        df = df.sort_values("ordem").drop(columns=["ordem"])

    return df.reset_index(drop=True)


def consultar_curva_anual_persistencia(
    recorte_clinico: str,
    regiao: str = "Brasil",
    somente_ic_i50: bool = False,
    curva_path: Path = CURVA_ANUAL_PATH,
) -> pd.DataFrame:
    """Consulta serie anual 2022-2025 de concentracao Pareto e persistencia."""
    if not curva_path.exists():
        raise FileNotFoundError(f"Curva anual nao encontrada em {curva_path}")
    recorte_aux = "IC_I50" if (recorte_clinico == "Coracao_IC_I30_I52" and somente_ic_i50) else recorte_clinico

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> pd.DataFrame:
        return con.execute(
            f"""
            SELECT *
            FROM {refs['curva_anual']}
            WHERE recorte_clinico = ? AND regiao_res = ?
            ORDER BY ano
            """,
            [recorte_aux, regiao],
        ).df()

    return _executar_em_memoria(_run, curva_path=curva_path)


def consultar_pareto_distribuicao(
    recorte_clinico: str,
    regiao: str = "Brasil",
    somente_ic_i50: bool = False,
    pareto_path: Path = PARETO_PATH,
) -> pd.DataFrame:
    """Consulta pontos cumulativos da curva de Pareto para 2022-2023 e 2024-2025."""
    if not pareto_path.exists():
        raise FileNotFoundError(f"Pareto nao encontrado em {pareto_path}")
    recorte_aux = "IC_I50" if (recorte_clinico == "Coracao_IC_I30_I52" and somente_ic_i50) else recorte_clinico

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> pd.DataFrame:
        return con.execute(
            f"""
            SELECT *
            FROM {refs['pareto']}
            WHERE recorte_clinico = ? AND regiao_res = ?
            ORDER BY periodo, pct_populacao
            """,
            [recorte_aux, regiao],
        ).df()

    return _executar_em_memoria(_run, pareto_path=pareto_path)


def consultar_subgrupo_simulador(
    filtros: FiltrosCubo,
    estrategia: str,
    cubo_path: Path = CUBO_PATH,
) -> dict[str, float | int]:
    """Extrai base real de pacientes elegiveis e taxa incidente para o simulador orcamentario."""
    where_sql, params = _construir_where(filtros)
    filtro_estrategia = {
        "upa_sem_ceaf": "AND base_upa_frequente_3p = 1 AND base_ceaf_qualquer_cv = 0",
        "sem_ceaf": "AND base_ceaf_qualquer_cv = 0",
        "todos_nao_top5": "",
    }.get(estrategia, "")

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> tuple[Any, Any]:
        cubo_tbl = refs["cubo"]
        row_alvo = con.execute(
            f"""
            SELECT
                COALESCE(SUM(CASE WHEN trajetoria_cv IN ('Incidente_Novo_Top5', 'Estavel_Baixo_Custo') THEN n_pacientes ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Incidente_Novo_Top5' THEN n_pacientes ELSE 0 END), 0)::BIGINT
            FROM {cubo_tbl}
            {where_sql}
            {filtro_estrategia}
            """,
            params,
        ).fetchone()

        row_custos = con.execute(
            f"""
            SELECT
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Incidente_Novo_Top5' THEN soma_gasto_out_cv ELSE 0 END), 0.0)::DOUBLE,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Incidente_Novo_Top5' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Incidente_Novo_Top5' THEN n_int_cv_2425 ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Estavel_Baixo_Custo' THEN soma_gasto_out_cv ELSE 0 END), 0.0)::DOUBLE,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Estavel_Baixo_Custo' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
                COALESCE(SUM(CASE WHEN trajetoria_cv = 'Estavel_Baixo_Custo' THEN n_int_cv_2425 ELSE 0 END), 0)::BIGINT
            FROM {cubo_tbl}
            {where_sql}
            """,
            params,
        ).fetchone()
        return row_alvo, row_custos

    row_alvo, row_custos = _executar_em_memoria(_run, cubo_path=cubo_path)

    n_alvo = int(row_alvo[0])
    n_inc_alvo = int(row_alvo[1])
    g_inc, n_inc_tot, int_inc, g_est, n_est_tot, int_est = row_custos

    custo_inc = (float(g_inc) / n_inc_tot) if n_inc_tot > 0 else 0.0
    custo_est = (float(g_est) / n_est_tot) if n_est_tot > 0 else 0.0
    int_por_inc = (int_inc / n_inc_tot) if n_inc_tot > 0 else 0.0
    int_por_est = (int_est / n_est_tot) if n_est_tot > 0 else 0.0

    return {
        "n_elegiveis_alvo": n_alvo,
        "n_incidentes_alvo": n_inc_alvo,
        "custo_incremental_incidente": max(0.0, custo_inc - custo_est),
        "internacoes_incrementais_por_incidente": max(0.0, int_por_inc - int_por_est),
        "custo_medio_incidente": custo_inc,
        "custo_medio_estavel": custo_est,
    }


def calcular_simulacao_orcamentaria(
    base_simulador: dict[str, float | int],
    reducao_incidente_pct: float,
    custo_mensal_navegacao: float,
    meses_programa: int = 12,
) -> dict[str, float]:
    """Calcula impacto orcamentario liquido e internacoes evitaveis para o SUS."""
    n_alvo = float(base_simulador["n_elegiveis_alvo"])
    n_inc_esp = float(base_simulador["n_incidentes_alvo"])
    delta_custo = float(base_simulador["custo_incremental_incidente"])
    delta_int = float(base_simulador["internacoes_incrementais_por_incidente"])

    casos_evitados = n_inc_esp * (reducao_incidente_pct / 100.0)
    internacoes_evitaveis = casos_evitados * delta_int
    economia_bruta = casos_evitados * delta_custo
    custo_programa = n_alvo * custo_mensal_navegacao * float(meses_programa)
    economia_liquida = economia_bruta - custo_programa
    roi_razao = (economia_bruta / custo_programa) if custo_programa > 0 else 0.0
    custo_mensal_equilibrio = (
        economia_bruta / (n_alvo * float(meses_programa))
        if (n_alvo > 0 and meses_programa > 0)
        else 0.0
    )

    return {
        "n_elegiveis_alvo": n_alvo,
        "n_incidentes_esperados": n_inc_esp,
        "casos_top5_evitados": casos_evitados,
        "internacoes_evitaveis": internacoes_evitaveis,
        "economia_bruta": economia_bruta,
        "custo_programa": custo_programa,
        "economia_liquida": economia_liquida,
        "roi_razao": roi_razao,
        "custo_mensal_equilibrio": custo_mensal_equilibrio,
    }


def consultar_proporcionalidade_uf(
    filtros: FiltrosCubo,
    cubo_path: Path = CUBO_PATH,
) -> pd.DataFrame:
    """Agrega gasto proporcional, gasto bruto e cobertura basal de CEAF por UF e regiao."""
    where_sql, params = _construir_where(filtros)

    def _run(con: duckdb.DuckDBPyConnection, refs: dict[str, str]) -> pd.DataFrame:
        cubo_tbl = refs["cubo"]
        return con.execute(
            f"""
            SELECT
                uf_res,
                regiao_res,
                SUM(n_pacientes)::BIGINT AS n_pacientes,
                SUM(soma_gasto_out_cv)::DOUBLE AS soma_gasto_out_cv,
                SUM(soma_gasto_sih_out)::DOUBLE AS soma_gasto_sih_out,
                SUM(CASE WHEN base_ceaf_qualquer_cv = 1 THEN n_pacientes ELSE 0 END)::BIGINT AS n_ceaf_base,
                SUM(CASE WHEN base_upa_frequente_3p = 1 THEN n_pacientes ELSE 0 END)::BIGINT AS n_upa_freq,
                SUM(CASE WHEN trajetoria_cv = 'Incidente_Novo_Top5' THEN n_pacientes ELSE 0 END)::BIGINT AS n_incidentes,
                SUM(CASE WHEN trajetoria_cv IN ('Incidente_Novo_Top5', 'Estavel_Baixo_Custo') THEN n_pacientes ELSE 0 END)::BIGINT AS n_nao_top5_base,
                SUM(n_obitos_cv_2425)::BIGINT AS n_obitos_cv_2425
            FROM {cubo_tbl}
            {where_sql}
            GROUP BY uf_res, regiao_res
            """,
            params,
        ).df()

    df = _executar_em_memoria(_run, cubo_path=cubo_path)
    if df.empty:
        return df

    total_pac = max(int(df["n_pacientes"].sum()), 1)
    n_pac_safe = df["n_pacientes"].clip(lower=1)

    df["share_amostra_pct"] = 100.0 * df["n_pacientes"] / total_pac
    df["gasto_bruto_mi"] = df["soma_gasto_out_cv"] / 1e6
    df["gasto_medio_cv_out"] = df["soma_gasto_out_cv"] / n_pac_safe
    df["pct_sih_out"] = 100.0 * df["soma_gasto_sih_out"] / df["soma_gasto_out_cv"].clip(lower=1e-9)
    df["pct_ceaf_base"] = 100.0 * df["n_ceaf_base"] / n_pac_safe
    df["pct_upa_freq"] = 100.0 * df["n_upa_freq"] / n_pac_safe
    df["taxa_incidente_pct"] = np.where(
        df["n_nao_top5_base"] > 0,
        100.0 * df["n_incidentes"] / df["n_nao_top5_base"],
        0.0,
    )
    df["taxa_mortalidade_cv_pct"] = 100.0 * df["n_obitos_cv_2425"] / n_pac_safe

    colunas_saida = [
        "uf_res",
        "regiao_res",
        "n_pacientes",
        "share_amostra_pct",
        "soma_gasto_out_cv",
        "gasto_bruto_mi",
        "gasto_medio_cv_out",
        "pct_sih_out",
        "pct_ceaf_base",
        "pct_upa_freq",
        "n_incidentes",
        "n_nao_top5_base",
        "taxa_incidente_pct",
        "taxa_mortalidade_cv_pct",
    ]
    return (
        df[colunas_saida]
        .sort_values("gasto_medio_cv_out", ascending=False)
        .reset_index(drop=True)
    )

