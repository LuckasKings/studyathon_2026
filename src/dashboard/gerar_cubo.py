"""Gera o cubo analitico compacto e os artefatos de deploy em dados/deploy/.

Consome dados/processed/coorte.parquet e dados/processed/painel_anual.parquet
via DuckDB (somente leitura) e produz:
- dados/deploy/cubo_superutilizadores.parquet (Contrato 3 de docs/contratos.md)
- dados/deploy/quantis_superutilizadores.parquet (quantis exatos por margem/estrato)
- dados/deploy/curva_anual_persistencia.parquet (serie 2022-2025 Pareto + persistencia)
- dados/deploy/pareto_distribuicao.parquet (curva cumulativa de concentracao)
- dados/deploy/dicionario_variaveis.json
- Opcionalmente copia src/analytics/resultados_estatisticos.json para dados/deploy/
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import duckdb

REPO_ROOT = Path(__file__).resolve().parents[2]
COORTE_PATH = REPO_ROOT / "dados" / "processed" / "coorte.parquet"
PAINEL_PATH = REPO_ROOT / "dados" / "processed" / "painel_anual.parquet"
DEPLOY_DIR = REPO_ROOT / "dados" / "deploy"

CUBO_PATH = DEPLOY_DIR / "cubo_superutilizadores.parquet"
QUANTIS_PATH = DEPLOY_DIR / "quantis_superutilizadores.parquet"
CURVA_ANUAL_PATH = DEPLOY_DIR / "curva_anual_persistencia.parquet"
PARETO_PATH = DEPLOY_DIR / "pareto_distribuicao.parquet"
DICIONARIO_PATH = DEPLOY_DIR / "dicionario_variaveis.json"

RESULTADOS_SRC_PATH = REPO_ROOT / "src" / "analytics" / "resultados_estatisticos.json"
RESULTADOS_DEPLOY_PATH = DEPLOY_DIR / "resultados_estatisticos.json"

MAX_DEPLOY_SIZE_MB = 15.0

DIMENSOES_CUBO = [
    "recorte_clinico",
    "tem_ic_i50",
    "trajetoria_cv",
    "regiao_res",
    "uf_res",
    "faixa_etaria",
    "sexo",
    "raca_cor",
    "base_ceaf_qualquer_cv",
    "base_upa_frequente_3p",
]

RECORTES_SQL = [
    (
        "Geral_CV",
        "1 = 1",
        "base_gasto_cv",
        "out_gasto_cv",
    ),
    (
        "Isquemica_I20_I25",
        "(base_isquemica = 1 OR out_gasto_i20_i25 > 0)",
        "base_gasto_i20_i25",
        "out_gasto_i20_i25",
    ),
    (
        "Coracao_IC_I30_I52",
        "(base_outras_coracao = 1 OR base_ic = 1 OR out_gasto_i30_i52 > 0)",
        "base_gasto_i30_i52",
        "out_gasto_i30_i52",
    ),
]


def _cte_base_recortes(coorte_sql: str) -> str:
    """Constroi CTE SQL unificando os 3 recortes clinicos sem duplicacao interna."""
    blocos: list[str] = []
    for nome_recorte, filtro_sql, col_base, col_out in RECORTES_SQL:
        blocos.append(
            f"""
            SELECT
                '{nome_recorte}' AS recorte_clinico,
                CASE WHEN base_ic = 1 OR out_gasto_i50 > 0 THEN 1 ELSE 0 END::TINYINT AS tem_ic_i50,
                out_trajetoria_cv AS trajetoria_cv,
                regiao_res,
                uf_res,
                faixa_etaria,
                sexo,
                raca_cor,
                base_ceaf_qualquer_cv,
                base_upa_frequente_3p,
                {col_base}::DOUBLE AS gasto_base_recorte,
                {col_out}::DOUBLE AS gasto_out_recorte,
                base_gasto_cv::DOUBLE AS base_gasto_cv,
                out_gasto_cv::DOUBLE AS out_gasto_cv,
                out_gasto_sih_cv::DOUBLE AS out_gasto_sih_cv,
                out_gasto_sia_cv::DOUBLE AS out_gasto_sia_cv,
                base_gasto_i50::DOUBLE AS base_gasto_i50,
                out_gasto_i50::DOUBLE AS out_gasto_i50,
                out_meses_vivos_2425::DOUBLE AS out_meses_vivos_2425,
                out_n_int_cv::BIGINT AS out_n_int_cv,
                out_diarias_cv::BIGINT AS out_diarias_cv,
                out_diarias_uti_cv::BIGINT AS out_diarias_uti_cv,
                out_obito_hosp_cv::BIGINT AS out_obito_hosp_cv,
                out_obito_hosp_qualquer::BIGINT AS out_obito_hosp_qualquer,
                out_ativo_2425::BIGINT AS out_ativo_2425
            FROM read_parquet('{coorte_sql}')
            WHERE {filtro_sql}
            """
        )
    return " UNION ALL ".join(blocos)


def gerar_cubo_superutilizadores(
    con: duckdb.DuckDBPyConnection,
    coorte_path: Path = COORTE_PATH,
    cubo_path: Path = CUBO_PATH,
) -> dict[str, object]:
    """Gera cubo_superutilizadores.parquet e valida consistencia exata contra coorte.parquet."""
    coorte_sql = coorte_path.as_posix()
    cubo_sql = cubo_path.as_posix()
    dims_sql = ", ".join(DIMENSOES_CUBO)
    cte_sql = _cte_base_recortes(coorte_sql)

    orig_geral = con.execute(
        f"""
        SELECT
            COUNT(*)::BIGINT AS n_pacientes,
            COALESCE(SUM(out_obito_hosp_cv), 0)::BIGINT AS n_obitos_cv,
            COALESCE(SUM(out_gasto_cv), 0.0)::DOUBLE AS soma_gasto_out,
            COALESCE(SUM(base_gasto_cv), 0.0)::DOUBLE AS soma_gasto_base,
            COALESCE(SUM(out_n_int_cv), 0)::BIGINT AS n_int_cv,
            COALESCE(SUM(out_diarias_uti_cv), 0)::BIGINT AS n_diarias_uti_cv
        FROM read_parquet('{coorte_sql}')
        """
    ).fetchone()

    orig_recortes = con.execute(
        f"""
        SELECT
            SUM(CASE WHEN base_isquemica = 1 OR out_gasto_i20_i25 > 0 THEN 1 ELSE 0 END)::BIGINT,
            SUM(CASE WHEN base_outras_coracao = 1 OR base_ic = 1 OR out_gasto_i30_i52 > 0 THEN 1 ELSE 0 END)::BIGINT,
            SUM(CASE WHEN base_ic = 1 OR out_gasto_i50 > 0 THEN 1 ELSE 0 END)::BIGINT
        FROM read_parquet('{coorte_sql}')
        """
    ).fetchone()

    con.execute(
        f"""
        COPY (
            WITH base_recortes AS (
                {cte_sql}
            )
            SELECT
                {dims_sql},
                COUNT(*)::BIGINT AS n_pacientes,
                COALESCE(SUM(out_obito_hosp_cv), 0)::BIGINT AS n_obitos_cv_2425,
                COALESCE(SUM(out_obito_hosp_qualquer), 0)::BIGINT AS n_obitos_qualquer_2425,
                COALESCE(SUM(out_ativo_2425), 0)::BIGINT AS n_ativos_2425,
                COALESCE(SUM(gasto_base_recorte), 0.0)::DOUBLE AS soma_gasto_base,
                COALESCE(SUM(gasto_out_recorte), 0.0)::DOUBLE AS soma_gasto_out,
                COALESCE(SUM(base_gasto_cv), 0.0)::DOUBLE AS soma_gasto_base_cv,
                COALESCE(SUM(out_gasto_cv), 0.0)::DOUBLE AS soma_gasto_out_cv,
                COALESCE(SUM(out_gasto_sih_cv), 0.0)::DOUBLE AS soma_gasto_sih_out,
                COALESCE(SUM(out_gasto_sia_cv), 0.0)::DOUBLE AS soma_gasto_sia_out,
                COALESCE(SUM(base_gasto_i50), 0.0)::DOUBLE AS soma_gasto_base_i50,
                COALESCE(SUM(out_gasto_i50), 0.0)::DOUBLE AS soma_gasto_out_i50,
                COALESCE(SUM(out_meses_vivos_2425), 0.0)::DOUBLE AS soma_meses_vivos,
                COALESCE(SUM(out_n_int_cv), 0)::BIGINT AS n_int_cv_2425,
                COALESCE(SUM(out_diarias_cv), 0)::BIGINT AS n_diarias_cv_2425,
                COALESCE(SUM(out_diarias_uti_cv), 0)::BIGINT AS n_diarias_uti_cv_2425,
                QUANTILE_CONT(gasto_out_recorte, 0.25)::DOUBLE AS p25_gasto_out,
                QUANTILE_CONT(gasto_out_recorte, 0.50)::DOUBLE AS mediana_gasto_out,
                QUANTILE_CONT(gasto_out_recorte, 0.75)::DOUBLE AS p75_gasto_out,
                QUANTILE_CONT(out_gasto_cv, 0.25)::DOUBLE AS p25_gasto_cv_out,
                QUANTILE_CONT(out_gasto_cv, 0.50)::DOUBLE AS mediana_gasto_cv_out,
                QUANTILE_CONT(out_gasto_cv, 0.75)::DOUBLE AS p75_gasto_cv_out
            FROM base_recortes
            GROUP BY {dims_sql}
            ORDER BY {dims_sql}
        ) TO '{cubo_sql}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """
    )

    valid_geral = con.execute(
        f"""
        SELECT
            COALESCE(SUM(n_pacientes), 0)::BIGINT,
            COALESCE(SUM(n_obitos_cv_2425), 0)::BIGINT,
            COALESCE(SUM(soma_gasto_out), 0.0)::DOUBLE,
            COALESCE(SUM(soma_gasto_base), 0.0)::DOUBLE,
            COALESCE(SUM(n_int_cv_2425), 0)::BIGINT,
            COALESCE(SUM(n_diarias_uti_cv_2425), 0)::BIGINT
        FROM read_parquet('{cubo_sql}')
        WHERE recorte_clinico = 'Geral_CV'
        """
    ).fetchone()

    valid_counts = con.execute(
        f"""
        SELECT
            COUNT(*)::BIGINT AS n_celulas,
            COALESCE(SUM(CASE WHEN recorte_clinico = 'Isquemica_I20_I25' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
            COALESCE(SUM(CASE WHEN recorte_clinico = 'Coracao_IC_I30_I52' THEN n_pacientes ELSE 0 END), 0)::BIGINT,
            COALESCE(SUM(CASE WHEN recorte_clinico = 'Coracao_IC_I30_I52' AND tem_ic_i50 = 1 THEN n_pacientes ELSE 0 END), 0)::BIGINT
        FROM read_parquet('{cubo_sql}')
        """
    ).fetchone()

    if valid_geral[0] != orig_geral[0]:
        raise AssertionError(f"Divergencia n_pacientes Geral_CV: {valid_geral[0]} vs {orig_geral[0]}")
    if valid_geral[1] != orig_geral[1]:
        raise AssertionError(f"Divergencia n_obitos_cv Geral_CV: {valid_geral[1]} vs {orig_geral[1]}")
    if abs(valid_geral[2] - orig_geral[2]) > 0.05:
        raise AssertionError(f"Divergencia soma_gasto_out Geral_CV: {valid_geral[2]} vs {orig_geral[2]}")
    if abs(valid_geral[3] - orig_geral[3]) > 0.05:
        raise AssertionError(f"Divergencia soma_gasto_base Geral_CV: {valid_geral[3]} vs {orig_geral[3]}")
    if valid_geral[4] != orig_geral[4]:
        raise AssertionError(f"Divergencia n_int_cv Geral_CV: {valid_geral[4]} vs {orig_geral[4]}")
    if valid_geral[5] != orig_geral[5]:
        raise AssertionError(f"Divergencia n_diarias_uti_cv Geral_CV: {valid_geral[5]} vs {orig_geral[5]}")
    if valid_counts[1] != orig_recortes[0]:
        raise AssertionError(f"Divergencia Isquemica_I20_I25: {valid_counts[1]} vs {orig_recortes[0]}")
    if valid_counts[2] != orig_recortes[1]:
        raise AssertionError(f"Divergencia Coracao_IC_I30_I52: {valid_counts[2]} vs {orig_recortes[1]}")
    if valid_counts[3] != orig_recortes[2]:
        raise AssertionError(f"Divergencia IC_I50: {valid_counts[3]} vs {orig_recortes[2]}")

    return {
        "n_celulas_cubo": int(valid_counts[0]),
        "n_geral_cv": int(valid_geral[0]),
        "n_isquemica": int(valid_counts[1]),
        "n_coracao_ic": int(valid_counts[2]),
        "n_ic_i50": int(valid_counts[3]),
        "n_obitos_cv_geral": int(valid_geral[1]),
        "soma_gasto_base_geral": float(valid_geral[3]),
        "soma_gasto_out_geral": float(valid_geral[2]),
    }


def gerar_quantis_auxiliares(
    con: duckdb.DuckDBPyConnection,
    coorte_path: Path = COORTE_PATH,
    quantis_path: Path = QUANTIS_PATH,
) -> int:
    """Precomputa quantis exatos (Q1, mediana, Q3) em margens principais para evitar media de medianas."""
    coorte_sql = coorte_path.as_posix()
    quantis_sql = quantis_path.as_posix()

    cte_sql = (
        _cte_base_recortes(coorte_sql)
        + f"""
        UNION ALL
        SELECT
            'IC_I50' AS recorte_clinico,
            1::TINYINT AS tem_ic_i50,
            out_trajetoria_cv AS trajetoria_cv,
            regiao_res,
            uf_res,
            faixa_etaria,
            sexo,
            raca_cor,
            base_ceaf_qualquer_cv,
            base_upa_frequente_3p,
            base_gasto_i50::DOUBLE AS gasto_base_recorte,
            out_gasto_i50::DOUBLE AS gasto_out_recorte,
            base_gasto_cv::DOUBLE AS base_gasto_cv,
            out_gasto_cv::DOUBLE AS out_gasto_cv,
            out_gasto_sih_cv::DOUBLE AS out_gasto_sih_cv,
            out_gasto_sia_cv::DOUBLE AS out_gasto_sia_cv,
            base_gasto_i50::DOUBLE AS base_gasto_i50,
            out_gasto_i50::DOUBLE AS out_gasto_i50,
            out_meses_vivos_2425::DOUBLE AS out_meses_vivos_2425,
            out_n_int_cv::BIGINT AS out_n_int_cv,
            out_diarias_cv::BIGINT AS out_diarias_cv,
            out_diarias_uti_cv::BIGINT AS out_diarias_uti_cv,
            out_obito_hosp_cv::BIGINT AS out_obito_hosp_cv,
            out_obito_hosp_qualquer::BIGINT AS out_obito_hosp_qualquer,
            out_ativo_2425::BIGINT AS out_ativo_2425
        FROM read_parquet('{coorte_sql}')
        WHERE base_ic = 1 OR out_gasto_i50 > 0
        """
    )

    con.execute(
        f"""
        COPY (
            WITH base_recortes AS (
                {cte_sql}
            )
            SELECT
                recorte_clinico,
                COALESCE(trajetoria_cv, '__TODOS__') AS trajetoria_cv,
                COALESCE(regiao_res, '__TODOS__') AS regiao_res,
                COALESCE(uf_res, '__TODOS__') AS uf_res,
                COALESCE(faixa_etaria, '__TODOS__') AS faixa_etaria,
                COALESCE(sexo, '__TODOS__') AS sexo,
                COALESCE(raca_cor, '__TODOS__') AS raca_cor,
                COALESCE(CAST(base_ceaf_qualquer_cv AS VARCHAR), '__TODOS__') AS base_ceaf_qualquer_cv,
                COALESCE(CAST(base_upa_frequente_3p AS VARCHAR), '__TODOS__') AS base_upa_frequente_3p,
                COUNT(*)::BIGINT AS n_pacientes,
                QUANTILE_CONT(gasto_out_recorte, 0.25)::DOUBLE AS p25_gasto_out,
                QUANTILE_CONT(gasto_out_recorte, 0.50)::DOUBLE AS mediana_gasto_out,
                QUANTILE_CONT(gasto_out_recorte, 0.75)::DOUBLE AS p75_gasto_out,
                QUANTILE_CONT(out_gasto_cv, 0.25)::DOUBLE AS p25_gasto_cv_out,
                QUANTILE_CONT(out_gasto_cv, 0.50)::DOUBLE AS mediana_gasto_cv_out,
                QUANTILE_CONT(out_gasto_cv, 0.75)::DOUBLE AS p75_gasto_cv_out
            FROM base_recortes
            GROUP BY GROUPING SETS (
                (recorte_clinico),
                (recorte_clinico, trajetoria_cv),
                (recorte_clinico, regiao_res),
                (recorte_clinico, regiao_res, trajetoria_cv),
                (recorte_clinico, uf_res),
                (recorte_clinico, uf_res, trajetoria_cv),
                (recorte_clinico, faixa_etaria),
                (recorte_clinico, faixa_etaria, trajetoria_cv),
                (recorte_clinico, sexo),
                (recorte_clinico, sexo, trajetoria_cv),
                (recorte_clinico, raca_cor),
                (recorte_clinico, raca_cor, trajetoria_cv),
                (recorte_clinico, base_ceaf_qualquer_cv),
                (recorte_clinico, base_ceaf_qualquer_cv, trajetoria_cv),
                (recorte_clinico, base_upa_frequente_3p),
                (recorte_clinico, base_upa_frequente_3p, trajetoria_cv),
                (recorte_clinico, regiao_res, faixa_etaria),
                (recorte_clinico, regiao_res, sexo),
                (recorte_clinico, regiao_res, raca_cor),
                (recorte_clinico, regiao_res, base_ceaf_qualquer_cv),
                (recorte_clinico, faixa_etaria, sexo)
            )
            ORDER BY 1, 2, 3, 4, 5, 6, 7, 8, 9
        ) TO '{quantis_sql}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """
    )
    n_rows = con.execute(f"SELECT COUNT(*)::BIGINT FROM read_parquet('{quantis_sql}')").fetchone()[0]
    return int(n_rows)


def gerar_curva_anual_e_pareto(
    con: duckdb.DuckDBPyConnection,
    coorte_path: Path = COORTE_PATH,
    painel_path: Path = PAINEL_PATH,
    curva_path: Path = CURVA_ANUAL_PATH,
    pareto_path: Path = PARETO_PATH,
) -> tuple[int, int]:
    """Gera curva_anual_persistencia.parquet (2022-2025) e pareto_distribuicao.parquet."""
    coorte_sql = coorte_path.as_posix()
    painel_sql = painel_path.as_posix()
    curva_sql = curva_path.as_posix()
    pareto_sql = pareto_path.as_posix()

    recortes_painel = [
        ("Geral_CV", "1 = 1", "gasto_cv", "base_gasto_cv", "out_gasto_cv"),
        ("Isquemica_I20_I25", "(c.base_isquemica = 1 OR c.out_gasto_i20_i25 > 0)", "gasto_i20_i25", "base_gasto_i20_i25", "out_gasto_i20_i25"),
        ("Coracao_IC_I30_I52", "(c.base_outras_coracao = 1 OR c.base_ic = 1 OR c.out_gasto_i30_i52 > 0)", "gasto_i30_i52", "base_gasto_i30_i52", "out_gasto_i30_i52"),
        ("IC_I50", "(c.base_ic = 1 OR c.out_gasto_i50 > 0)", "gasto_i50", "base_gasto_i50", "out_gasto_i50"),
    ]

    blocos_anual: list[str] = []
    blocos_pareto: list[str] = []

    for nome, cond, col_anual, col_base, col_out in recortes_painel:
        blocos_anual.append(
            f"""
            SELECT
                '{nome}' AS recorte_clinico,
                p.regiao_res AS regiao_res,
                p.ano::SMALLINT AS ano,
                p.patient_id,
                p.{col_anual}::DOUBLE AS gasto
            FROM read_parquet('{painel_sql}') p
            JOIN read_parquet('{coorte_sql}') c USING (patient_id)
            WHERE {cond}
            UNION ALL
            SELECT
                '{nome}' AS recorte_clinico,
                'Brasil' AS regiao_res,
                p.ano::SMALLINT AS ano,
                p.patient_id,
                p.{col_anual}::DOUBLE AS gasto
            FROM read_parquet('{painel_sql}') p
            JOIN read_parquet('{coorte_sql}') c USING (patient_id)
            WHERE {cond}
            """
        )

        blocos_pareto.append(
            f"""
            SELECT
                '{nome}' AS recorte_clinico,
                regiao_res,
                '2022-2023 (Linha de Base)' AS periodo,
                patient_id,
                {col_base}::DOUBLE AS gasto
            FROM read_parquet('{coorte_sql}') c
            WHERE {cond}
            UNION ALL
            SELECT
                '{nome}' AS recorte_clinico,
                'Brasil' AS regiao_res,
                '2022-2023 (Linha de Base)' AS periodo,
                patient_id,
                {col_base}::DOUBLE AS gasto
            FROM read_parquet('{coorte_sql}') c
            WHERE {cond}
            UNION ALL
            SELECT
                '{nome}' AS recorte_clinico,
                regiao_res,
                '2024-2025 (Seguimento)' AS periodo,
                patient_id,
                {col_out}::DOUBLE AS gasto
            FROM read_parquet('{coorte_sql}') c
            WHERE {cond}
            UNION ALL
            SELECT
                '{nome}' AS recorte_clinico,
                'Brasil' AS regiao_res,
                '2024-2025 (Seguimento)' AS periodo,
                patient_id,
                {col_out}::DOUBLE AS gasto
            FROM read_parquet('{coorte_sql}') c
            WHERE {cond}
            """
        )

    union_anual = " UNION ALL ".join(blocos_anual)
    con.execute(
        f"""
        COPY (
            WITH base_anual AS (
                {union_anual}
            ),
            ranked AS (
                SELECT
                    recorte_clinico,
                    regiao_res,
                    ano,
                    patient_id,
                    gasto,
                    NTILE(100) OVER (PARTITION BY recorte_clinico, regiao_res, ano ORDER BY gasto DESC, patient_id) AS b100,
                    NTILE(20) OVER (PARTITION BY recorte_clinico, regiao_res, ano ORDER BY gasto DESC, patient_id) AS b20,
                    NTILE(10) OVER (PARTITION BY recorte_clinico, regiao_res, ano ORDER BY gasto DESC, patient_id) AS b10
                FROM base_anual
            ),
            resumo_ano AS (
                SELECT
                    recorte_clinico,
                    regiao_res,
                    ano,
                    COUNT(*)::BIGINT AS n_pacientes_slice,
                    SUM(CASE WHEN gasto > 0 THEN 1 ELSE 0 END)::BIGINT AS n_ativos_gasto_pos,
                    COALESCE(SUM(gasto), 0.0)::DOUBLE AS gasto_total,
                    SUM(CASE WHEN b20 = 1 THEN 1 ELSE 0 END)::BIGINT AS n_top5_ano,
                    MIN(CASE WHEN b20 = 1 THEN gasto ELSE NULL END)::DOUBLE AS corte_top5_reais,
                    ROUND(100.0 * SUM(CASE WHEN b100 = 1 THEN gasto ELSE 0.0 END) / NULLIF(SUM(gasto), 0.0), 2)::DOUBLE AS share_top1_pct,
                    ROUND(100.0 * SUM(CASE WHEN b20 = 1 THEN gasto ELSE 0.0 END) / NULLIF(SUM(gasto), 0.0), 2)::DOUBLE AS share_top5_pct,
                    ROUND(100.0 * SUM(CASE WHEN b10 = 1 THEN gasto ELSE 0.0 END) / NULLIF(SUM(gasto), 0.0), 2)::DOUBLE AS share_top10_pct
                FROM ranked
                GROUP BY 1, 2, 3
            ),
            transicoes AS (
                SELECT
                    a.recorte_clinico,
                    a.regiao_res,
                    a.ano,
                    SUM(CASE WHEN a.b20 = 1 AND b.b20 = 1 THEN 1 ELSE 0 END)::BIGINT AS n_persistentes_prox_ano
                FROM ranked a
                JOIN ranked b
                  ON a.recorte_clinico = b.recorte_clinico
                 AND a.regiao_res = b.regiao_res
                 AND a.patient_id = b.patient_id
                 AND b.ano = a.ano + 1
                GROUP BY 1, 2, 3
            )
            SELECT
                r.recorte_clinico,
                r.regiao_res,
                r.ano,
                r.n_pacientes_slice,
                r.n_ativos_gasto_pos,
                r.gasto_total,
                r.n_top5_ano,
                r.corte_top5_reais,
                r.share_top1_pct,
                r.share_top5_pct,
                r.share_top10_pct,
                t.n_persistentes_prox_ano,
                ROUND(100.0 * t.n_persistentes_prox_ano / NULLIF(r.n_top5_ano, 0), 2)::DOUBLE AS taxa_persistencia_prox_ano_pct,
                ROUND(100.0 * (r.n_top5_ano - t.n_persistentes_prox_ano) / NULLIF(r.n_top5_ano, 0), 2)::DOUBLE AS taxa_regressao_prox_ano_pct
            FROM resumo_ano r
            LEFT JOIN transicoes t
              ON r.recorte_clinico = t.recorte_clinico
             AND r.regiao_res = t.regiao_res
             AND r.ano = t.ano
            ORDER BY 1, 2, 3
        ) TO '{curva_sql}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """
    )

    union_pareto = " UNION ALL ".join(blocos_pareto)
    con.execute(
        f"""
        COPY (
            WITH base_p AS (
                {union_pareto}
            ),
            ranked AS (
                SELECT
                    recorte_clinico,
                    regiao_res,
                    periodo,
                    gasto,
                    NTILE(100) OVER (PARTITION BY recorte_clinico, regiao_res, periodo ORDER BY gasto DESC, patient_id) AS pct_grupo
                FROM base_p
            ),
            bins AS (
                SELECT
                    recorte_clinico,
                    regiao_res,
                    periodo,
                    pct_grupo,
                    COUNT(*)::BIGINT AS n_pac_bin,
                    SUM(gasto)::DOUBLE AS gasto_bin
                FROM ranked
                GROUP BY 1, 2, 3, 4
            ),
            cumulativo AS (
                SELECT
                    recorte_clinico,
                    regiao_res,
                    periodo,
                    pct_grupo AS pct_populacao,
                    SUM(n_pac_bin) OVER (PARTITION BY recorte_clinico, regiao_res, periodo ORDER BY pct_grupo) AS n_pac_acum,
                    SUM(gasto_bin) OVER (PARTITION BY recorte_clinico, regiao_res, periodo ORDER BY pct_grupo) AS gasto_acum,
                    SUM(gasto_bin) OVER (PARTITION BY recorte_clinico, regiao_res, periodo) AS gasto_total
                FROM bins
            )
            SELECT
                recorte_clinico,
                regiao_res,
                periodo,
                pct_populacao::INTEGER AS pct_populacao,
                n_pac_acum::BIGINT AS n_pacientes_acum,
                ROUND(gasto_acum, 2)::DOUBLE AS gasto_acumulado,
                ROUND(100.0 * gasto_acum / NULLIF(gasto_total, 0.0), 2)::DOUBLE AS pct_gasto_acumulado
            FROM cumulativo
            WHERE pct_populacao IN (1, 2, 3, 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100)
            ORDER BY 1, 2, 3, 4
        ) TO '{pareto_sql}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """
    )

    n_curva = con.execute(f"SELECT COUNT(*)::BIGINT FROM read_parquet('{curva_sql}')").fetchone()[0]
    n_pareto = con.execute(f"SELECT COUNT(*)::BIGINT FROM read_parquet('{pareto_sql}')").fetchone()[0]
    return int(n_curva), int(n_pareto)


def gerar_dicionario(
    stats: dict[str, object],
    dicionario_path: Path = DICIONARIO_PATH,
) -> None:
    """Escreve dicionario_variaveis.json com regras Nexus, PICOT e limites declarados."""
    dicionario = {
        "contrato": "Contrato 3: Schema do Cubo de Deploy (Study-a-thon 2026)",
        "status": "PRODUCAO_FASE_2 (Coorte Real Nexus Cardiometabolico)",
        "citacao_obrigatoria": (
            "Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. "
            "Pharmacoepidemiol Drug Saf. 2026;35(6):e70391. doi:10.1002/pds.70391"
        ),
        "pergunta_picot_resumo": {
            "P": (
                "460.627 adultos (idade >= 18 anos) da coorte Nexus Cardiometabolico ativos no "
                "bienio de linha de base (2022 a 2023) e vivos ao final de 2023 (excluidos 6.348 "
                "obitos intra-hospitalares ocorridos ate 31/12/2023)."
            ),
            "I": (
                "Fatores clinicos, assistenciais (uso reativo de UPA, consulta com cardiologista, "
                "ecocardiograma), equidade (regiao/UF, raca/cor) e terapias cardioprotetoras no CEAF "
                "(sia_am: Dapagliflozina, Sacubitril/Valsartana, Atorvastatina, Clopidogrel) "
                "medidos estritamente em 2022 a 2023, avaliados de forma estratificada em I20-I25 e I50."
            ),
            "C": (
                "Quatro trajetorias economicas longitudinais (Persistente_Top5, Incidente_Novo_Top5, "
                "Transitorio_Saiu, Estavel_Baixo_Custo) e uso vs. nao uso de terapia cardioprotetora "
                "no CEAF dentro dos subgrupos clinicos homogeneos."
            ),
            "O": (
                "Transicao ou permanencia no Top 5% de gasto cardiovascular (I00-I99), gasto "
                "cardiovascular longitudinal em reais sob perspectiva do pagador SUS e mortalidade "
                "intra-hospitalar em 2024 a 2025."
            ),
            "T": "Bienal (2022-2023 linha de base vs. 2024-2025 seguimento prospectivo) e serie anual (2022 a 2025).",
        },
        "resumo_coorte_cubo": stats,
        "regra_anti_leakage": (
            "Separacao temporal estrita por dt_atend: todas as covariaveis base_* foram "
            "construidas exclusivamente com eventos entre 2022-01-01 e 2023-12-31, e todos os "
            "desfechos out_* exclusivamente com eventos entre 2024-01-01 e 2025-12-31. "
            "Internacoes hospitalares (sih_sp) foram previamente deduplicadas por atendimento_id "
            "(media de 21,67 linhas por internacao), evitando inflacao de 37,8x no gasto e 35,2x nos obitos."
        ),
        "limitacoes_declaradas": [
            "Ausencia da Atencao Primaria a Saude (APS / e-SUS / SISAB): a Nexus reune SIA de alta complexidade e SIH pareados, sem consultas de UBS ou Farmacia Popular.",
            "Ausencia do Sistema de Informacoes sobre Mortalidade (SIM): morte captura exclusivamente obitos intra-hospitalares em internacoes pareadas; parte da queda de gasto no seguimento (10,46% sem registro no Top 5% basal vs. 3,41% nos 95% restantes) reflete obitos extra-hospitalares.",
            "Concentracao geografica em Sao Paulo: Sao Paulo responde por 40,37% dos pacientes da base total (40,21% da coorte elegivel) e 34,61% do gasto SUS registrado.",
            "Grupo 1A e 1B do CEAF com vl_apres = 0: dispensacoes de Dapagliflozina (100% zeradas), Atorvastatina e Clopidogrel contabilizam custo zero no faturamento ambulatorial por regra de compra centralizada do Ministerio da Saude, exigindo sensibilidade de valoracao pelo Banco de Precos em Saude (BPS).",
            "Diagnostico secundario inutilizavel (cidsec): 100% nulo no SIA e 100% '0000' no SIH em 2022 a 2025; comorbidades basais derivadas longitudinalmente de cidpri e subsistemas especificos.",
            "Atrito etario da heuristica Nexus (alpha = 40): reducao de 39,2% em idosos de 65+ anos na construcao do pareamento deterministico por CEP, data de nascimento e sexo, alem de exclusao de individuos sem CEP unico.",
            "Subnotificacao e erro de codificacao de raca/cor: categoria NAO_DECLARADA e cerca de tres vezes mais frequente no Centro-Oeste, Norte e Nordeste do que no Sul e Sudeste, e a categoria AMARELA apresenta sobrerrepresentacao atipica em estados especificos.",
            "Mecanismo MNAR em peso e altura: 100% dos registros antropometricos pertencem a usuarios de sia_am (CEAF) e 0% a nao usuarios, restringindo a analise de IMC a subcoorte sia_am.",
        ],
        "dimensoes": {
            "recorte_clinico": "Recorte clinico selecionado: Geral_CV (I00-I99), Isquemica_I20_I25 (I20-I25) ou Coracao_IC_I30_I52 (I30-I52 / I50).",
            "tem_ic_i50": "Indicador (0/1) de registro de Insuficiencia Cardiaca (CID-10 I50) na linha de base ou seguimento.",
            "trajetoria_cv": "Trajetoria economica Top 5% CV entre 2022-2023 e 2024-2025 (Persistente_Top5, Incidente_Novo_Top5, Transitorio_Saiu, Estavel_Baixo_Custo).",
            "regiao_res": "Macrorregiao de residencia do paciente.",
            "uf_res": "Unidade da Federacao de residencia do paciente.",
            "faixa_etaria": "Faixa etaria no primeiro evento cardiometabolico (18-39, 40-59, 60-74, 75+).",
            "sexo": "Sexo registrado (FEMININO, MASCULINO).",
            "raca_cor": "Raca/cor registrada com categoria explicita NAO_DECLARADA.",
            "base_ceaf_qualquer_cv": "Indicador (0/1) de dispensacao de ao menos uma terapia cardioprotetora no CEAF (Dapagliflozina, Sacubitril/Valsartana, Atorvastatina ou Clopidogrel) em 2022-2023.",
            "base_upa_frequente_3p": "Indicador (0/1) de uso frequente de UPA/Pronto Atendimento (>= 3 atendimentos em 2022-2023).",
        },
        "metricas": {
            "n_pacientes": "Numero de pacientes unicos no estrato (INT64).",
            "n_obitos_cv_2425": "Obitos intra-hospitalares com causa principal CV (I00-I99) em 2024-2025 (INT64).",
            "soma_gasto_base": "Soma do gasto especifico do recorte clinico em 2022-2023 (FLOAT64).",
            "soma_gasto_out": "Soma do gasto especifico do recorte clinico em 2024-2025 (FLOAT64).",
            "soma_gasto_base_cv": "Soma do gasto cardiovascular total (I00-I99) do subgrupo em 2022-2023 (FLOAT64).",
            "soma_gasto_out_cv": "Soma do gasto cardiovascular total (I00-I99) do subgrupo em 2024-2025 (FLOAT64).",
            "soma_gasto_sih_out": "Parcela hospitalar (sih_sp deduplicada por atendimento_id) do gasto CV em 2024-2025 (FLOAT64).",
            "soma_gasto_sia_out": "Parcela ambulatorial (sia_*) do gasto CV em 2024-2025 (FLOAT64).",
            "soma_meses_vivos": "Soma de meses vivos observados em 2024-2025 (censura em obito intra-hospitalar) (FLOAT64).",
            "n_int_cv_2425": "Internacoes hospitalares unicas CV (I00-I99) em 2024-2025 (INT64).",
            "n_diarias_uti_cv_2425": "Diarias de UTI em internacoes CV (I00-I99) em 2024-2025 (INT64).",
            "p25_gasto_out": "Percentil 25 (Q1) do gasto de seguimento (2024-2025) na celula ou margem exata.",
            "mediana_gasto_out": "Mediana (Q2) do gasto de seguimento (2024-2025) na celula ou margem exata.",
            "p75_gasto_out": "Percentil 75 (Q3) do gasto de seguimento (2024-2025) na celula ou margem exata.",
        },
    }
    dicionario_path.parent.mkdir(parents=True, exist_ok=True)
    dicionario_path.write_text(
        json.dumps(dicionario, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def sincronizar_resultados_estatisticos(
    src_path: Path = RESULTADOS_SRC_PATH,
    dst_path: Path = RESULTADOS_DEPLOY_PATH,
) -> bool:
    """Copia resultados_estatisticos.json para dados/deploy/ se existir em src/analytics/."""
    if src_path.exists():
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, dst_path)
        return True
    return False


def verificar_tamanho_deploy(deploy_dir: Path = DEPLOY_DIR) -> float:
    """Verifica que a soma de todos os artefatos em dados/deploy/ nao ultrapassa 15 MB."""
    total_bytes = sum(
        p.stat().st_size
        for p in deploy_dir.iterdir()
        if p.is_file() and p.name != ".gitkeep"
    )
    total_mb = total_bytes / (1024 * 1024)
    if total_mb > MAX_DEPLOY_SIZE_MB:
        raise AssertionError(
            f"Tamanho total em dados/deploy/ excedeu o limite ({total_mb:.2f} MB > {MAX_DEPLOY_SIZE_MB} MB)"
        )
    return total_mb


def main() -> int:
    if not COORTE_PATH.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {COORTE_PATH}")
    if not PAINEL_PATH.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {PAINEL_PATH}")

    DEPLOY_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    try:
        stats = gerar_cubo_superutilizadores(con)
        n_quantis = gerar_quantis_auxiliares(con)
        n_curva, n_pareto = gerar_curva_anual_e_pareto(con)
    finally:
        con.close()

    stats["n_linhas_quantis_exatos"] = n_quantis
    stats["n_linhas_curva_anual"] = n_curva
    stats["n_linhas_pareto_distribuicao"] = n_pareto

    gerar_dicionario(stats)
    copiado = sincronizar_resultados_estatisticos()
    total_mb = verificar_tamanho_deploy()

    print(f"[OK] Cubo gerado em: {CUBO_PATH}")
    print(f"     Celulas do cubo: {stats['n_celulas_cubo']}")
    print(f"     Geral_CV pacientes: {stats['n_geral_cv']} | Obitos CV 24-25: {stats['n_obitos_cv_geral']}")
    print(f"     Isquemica_I20_I25 pacientes: {stats['n_isquemica']}")
    print(f"     Coracao_IC_I30_I52 pacientes: {stats['n_coracao_ic']} (IC I50: {stats['n_ic_i50']})")
    print(f"[OK] Quantis exatos: {QUANTIS_PATH} ({n_quantis} linhas)")
    print(f"[OK] Curva anual: {CURVA_ANUAL_PATH} ({n_curva} linhas)")
    print(f"[OK] Pareto distribuicao: {PARETO_PATH} ({n_pareto} linhas)")
    print(f"[OK] Dicionario: {DICIONARIO_PATH}")
    print(f"[OK] Tamanho total dados/deploy/: {total_mb:.4f} MB (limite {MAX_DEPLOY_SIZE_MB} MB)")
    if copiado:
        print(f"[OK] Resultados estatisticos copiados para: {RESULTADOS_DEPLOY_PATH}")
    else:
        print("[INFO] src/analytics/resultados_estatisticos.json ainda nao existe; painel exibira fallback gracioso.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
