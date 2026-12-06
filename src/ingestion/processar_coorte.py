# -*- coding: utf-8 -*-
"""Pipeline de ingestao e construcao da coorte Nexus Cardiometabolico (Study-a-thon 2026).

Le os 6 arquivos reais da base Nexus Cardiometabolico em `dados/raw/` via DuckDB
(processamento out-of-core com temp_directory, sem carregar microdados em pandas),
aplica higienizacao, deduplicacao hospitalar por `atendimento_id` e separacao
temporal estrita conforme o Contrato 2 de `docs/contratos.md`, gravando em streaming
via PyArrow:
  - `dados/processed/coorte.parquet` (1 linha por patient_id, n = 460.627)
  - `dados/processed/painel_anual.parquet` (1 linha por patient_id x ano 2022..2025)

Uso:
  .\\.venv\\Scripts\\python.exe src/ingestion/processar_coorte.py
"""

from __future__ import annotations

import argparse
import os
import tempfile
from pathlib import Path
from typing import Any

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_RAW_DIR = BASE_DIR / "dados" / "raw"
DEFAULT_PROCESSED_DIR = BASE_DIR / "dados" / "processed"

UF_REGIAO: dict[str, str] = {
    "AC": "Norte",
    "AL": "Nordeste",
    "AP": "Norte",
    "AM": "Norte",
    "BA": "Nordeste",
    "CE": "Nordeste",
    "DF": "Centro-Oeste",
    "ES": "Sudeste",
    "GO": "Centro-Oeste",
    "MA": "Nordeste",
    "MT": "Centro-Oeste",
    "MS": "Centro-Oeste",
    "MG": "Sudeste",
    "PA": "Norte",
    "PB": "Nordeste",
    "PR": "Sul",
    "PE": "Nordeste",
    "PI": "Nordeste",
    "RJ": "Sudeste",
    "RN": "Nordeste",
    "RS": "Sul",
    "RO": "Norte",
    "RR": "Norte",
    "SC": "Sul",
    "SP": "Sudeste",
    "SE": "Nordeste",
    "TO": "Norte",
}

ESTADO_NOME_UF: dict[str, str] = {
    "ACRE": "AC",
    "ALAGOAS": "AL",
    "AMAPA": "AP",
    "AMAZONAS": "AM",
    "BAHIA": "BA",
    "CEARA": "CE",
    "DISTRITO FEDERAL": "DF",
    "ESPIRITO SANTO": "ES",
    "GOIAS": "GO",
    "MARANHAO": "MA",
    "MATO GROSSO": "MT",
    "MATO GROSSO DO SUL": "MS",
    "MINAS GERAIS": "MG",
    "PARA": "PA",
    "PARAIBA": "PB",
    "PARANA": "PR",
    "PERNAMBUCO": "PE",
    "PIAUI": "PI",
    "RIO DE JANEIRO": "RJ",
    "RIO GRANDE DO NORTE": "RN",
    "RIO GRANDE DO SUL": "RS",
    "RONDONIA": "RO",
    "RORAIMA": "RR",
    "SANTA CATARINA": "SC",
    "SAO PAULO": "SP",
    "SERGIPE": "SE",
    "TOCANTINS": "TO",
}

# Schema exato do Contrato 2 (docs/contratos.md) para coorte.parquet
COORTE_SCHEMA = pa.schema(
    [
        # Id / Demo / Geo
        pa.field("patient_id", pa.int64()),
        pa.field("sexo", pa.string()),
        pa.field("ano_nascimento", pa.int16()),
        pa.field("idade_indice", pa.int16()),
        pa.field("idade_gt_100", pa.int8()),
        pa.field("faixa_etaria", pa.string()),
        pa.field("raca_cor", pa.string()),
        pa.field("uf_res", pa.string()),
        pa.field("regiao_res", pa.string()),
        pa.field("munic_res", pa.string()),
        pa.field("n_cid_cm_antes_2022", pa.int16()),
        pa.field("teve_hist_cm_antes_2022", pa.int8()),
        pa.field("ano_primeiro_registro_nexus", pa.int16()),
        # Clinica Base (22-23)
        pa.field("base_dm", pa.int8()),
        pa.field("base_obesidade", pa.int8()),
        pa.field("base_esteatose_nash", pa.int8()),
        pa.field("base_hipertensao", pa.int8()),
        pa.field("base_isquemica", pa.int8()),
        pa.field("base_iam", pa.int8()),
        pa.field("base_ic", pa.int8()),
        pa.field("base_outras_coracao", pa.int8()),
        pa.field("base_cerebrovasc", pa.int8()),
        pa.field("base_arterias", pa.int8()),
        pa.field("base_drc_ou_dialise", pa.int8()),
        pa.field("base_oncologia", pa.int8()),
        pa.field("base_n_grupos_cm", pa.int8()),
        # Assistencia Base (22-23)
        pa.field("base_n_int_cv", pa.int32()),
        pa.field("base_n_int_total", pa.int32()),
        pa.field("base_teve_uti_cv", pa.int8()),
        pa.field("base_n_upa", pa.int32()),
        pa.field("base_upa_frequente_3p", pa.int8()),
        pa.field("base_teve_cardiologista", pa.int8()),
        pa.field("base_teve_ecocardiograma", pa.int8()),
        pa.field("base_desloc_intermun_cv", pa.int8()),
        # Farmaco Base (22-23)
        pa.field("base_ceaf_dapa", pa.int8()),
        pa.field("base_ceaf_sacub", pa.int8()),
        pa.field("base_ceaf_atorva", pa.int8()),
        pa.field("base_ceaf_clopid", pa.int8()),
        pa.field("base_ceaf_qualquer_cv", pa.int8()),
        pa.field("base_ceaf_meses_dapa", pa.int16()),
        pa.field("base_ceaf_meses_cv", pa.int16()),
        # IMC Base (22-23)
        pa.field("base_tem_imc", pa.int8()),
        pa.field("base_imc_mediano", pa.float32()),
        pa.field("base_faixa_imc", pa.string()),
        # Custos Base (22-23)
        pa.field("base_gasto_cv", pa.float64()),
        pa.field("base_gasto_14g", pa.float64()),
        pa.field("base_gasto_i20_i25", pa.float64()),
        pa.field("base_gasto_i30_i52", pa.float64()),
        pa.field("base_gasto_i50", pa.float64()),
        pa.field("base_top5_cv", pa.int8()),
        pa.field("base_top5_14g", pa.int8()),
        # Desfecho (24-25)
        pa.field("out_ativo_2425", pa.int8()),
        pa.field("out_gasto_cv", pa.float64()),
        pa.field("out_gasto_sih_cv", pa.float64()),
        pa.field("out_gasto_sia_cv", pa.float64()),
        pa.field("out_gasto_14g", pa.float64()),
        pa.field("out_gasto_cv_mais_dialise", pa.float64()),
        pa.field("out_gasto_i20_i25", pa.float64()),
        pa.field("out_gasto_i30_i52", pa.float64()),
        pa.field("out_gasto_i50", pa.float64()),
        pa.field("out_n_int_cv", pa.int32()),
        pa.field("out_diarias_cv", pa.int32()),
        pa.field("out_diarias_uti_cv", pa.int32()),
        pa.field("out_obito_hosp_cv", pa.int8()),
        pa.field("out_obito_hosp_qualquer", pa.int8()),
        pa.field("out_dt_obito_hosp", pa.date32()),
        pa.field("out_meses_vivos_2425", pa.float32()),
        pa.field("out_gasto_cv_por_mes_vivo", pa.float64()),
        pa.field("out_top5_cv", pa.int8()),
        pa.field("out_top5_14g", pa.int8()),
        pa.field("out_trajetoria_cv", pa.string()),
        pa.field("out_trajetoria_14g", pa.string()),
        pa.field("out_ceaf_meses_dapa", pa.int16()),
    ]
)

# Schema exato do Contrato 2 (docs/contratos.md) para painel_anual.parquet
PAINEL_SCHEMA = pa.schema(
    [
        pa.field("patient_id", pa.int64()),
        pa.field("ano", pa.int16()),
        pa.field("uf_res", pa.string()),
        pa.field("regiao_res", pa.string()),
        pa.field("gasto_cv", pa.float64()),
        pa.field("gasto_14g", pa.float64()),
        pa.field("gasto_i20_i25", pa.float64()),
        pa.field("gasto_i30_i52", pa.float64()),
        pa.field("gasto_i50", pa.float64()),
        pa.field("n_int_cv", pa.int32()),
        pa.field("obito_hosp_cv", pa.int8()),
        pa.field("top5_cv_ano", pa.int8()),
    ]
)


def _posix(path: Path) -> str:
    return str(path.resolve()).replace("\\", "/")


def _case_sql(expr: str, mapping: dict[str, str], default: str) -> str:
    clauses = " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in mapping.items())
    return f"CASE {expr} {clauses} ELSE '{default}' END"


def _trajetoria_sql(base_col: str, out_col: str) -> str:
    return (
        f"CASE "
        f"WHEN {base_col} = 1 AND {out_col} = 1 THEN 'Persistente_Top5' "
        f"WHEN {base_col} = 0 AND {out_col} = 1 THEN 'Incidente_Novo_Top5' "
        f"WHEN {base_col} = 1 AND {out_col} = 0 THEN 'Transitorio_Saiu' "
        f"ELSE 'Estavel_Baixo_Custo' "
        f"END"
    )


def _write_stream_parquet(
    con: duckdb.DuckDBPyConnection,
    query_sql: str,
    schema: pa.Schema,
    saida: Path,
    batch_size: int = 100_000,
) -> int:
    saida.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = saida.with_suffix(".tmp.parquet")
    if tmp_path.exists():
        tmp_path.unlink()

    rel = con.sql(query_sql)
    reader = rel.to_arrow_reader(batch_size=batch_size)
    rows_written = 0

    try:
        with pq.ParquetWriter(tmp_path, schema, compression="zstd") as writer:
            for batch in reader:
                if batch.num_rows == 0:
                    continue
                casted_arrays = [
                    batch.column(field.name).cast(field.type)
                    for field in schema
                ]
                out_batch = pa.RecordBatch.from_arrays(casted_arrays, schema=schema)
                writer.write_batch(out_batch)
                rows_written += out_batch.num_rows
        os.replace(tmp_path, saida)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise

    return rows_written


def _validate_raw_files(raw_dir: Path) -> dict[str, Path]:
    required = [
        "pacientes.parquet",
        "eventos_2022.parquet",
        "eventos_2023.parquet",
        "eventos_2024.parquet",
        "eventos_2025.parquet",
        "peso_altura.parquet",
    ]
    paths: dict[str, Path] = {}
    for fname in required:
        fpath = raw_dir / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Arquivo obrigatorio ausente em {raw_dir}: {fname}")
        paths[fname] = fpath
    return paths


def processar_nexus(
    raw_dir: Path,
    processed_dir: Path,
    batch_size: int = 100_000,
) -> dict[str, Any]:
    files = _validate_raw_files(raw_dir)
    p_pac = _posix(files["pacientes.parquet"])
    p_ev22 = _posix(files["eventos_2022.parquet"])
    p_ev23 = _posix(files["eventos_2023.parquet"])
    p_ev24 = _posix(files["eventos_2024.parquet"])
    p_ev25 = _posix(files["eventos_2025.parquet"])
    p_imc = _posix(files["peso_altura.parquet"])

    coorte_out = processed_dir / "coorte.parquet"
    painel_out = processed_dir / "painel_anual.parquet"

    regiao_case = _case_sql("UPPER(TRIM(COALESCE(p.uf_residencia, '')))", UF_REGIAO, "Outros")
    estado_uf_case = _case_sql(
        "UPPER(TRIM(strip_accents(COALESCE(nm_estado_instituicao, ''))))",
        ESTADO_NOME_UF,
        "",
    )

    with tempfile.TemporaryDirectory(prefix="duckdb_nexus_") as tmp_dir:
        tmp_posix = tmp_dir.replace("\\", "/")
        con = duckdb.connect(database=":memory:")
        con.execute(f"PRAGMA temp_directory='{tmp_posix}'")
        con.execute("PRAGMA threads=4")

        # View unica dos 4 anos de eventos
        con.execute(
            f"""
            CREATE TEMP VIEW eventos_all AS
            SELECT * FROM read_parquet(['{p_ev22}', '{p_ev23}', '{p_ev24}', '{p_ev25}']);
            CREATE TEMP VIEW eventos_22_23 AS
            SELECT * FROM read_parquet(['{p_ev22}', '{p_ev23}'])
            WHERE dt_atend BETWEEN DATE '2022-01-01' AND DATE '2023-12-31';
            """
        )

        # 1. Populacao elegivel (adultos ativos em 2022-2023 e sem obito intra-hosp ate 2023-12-31)
        con.execute(
            f"""
            CREATE TEMP TABLE coorte_ids AS
            WITH ativos_22_23 AS (
                SELECT DISTINCT patient_id
                FROM eventos_22_23
            ),
            obitos_ate_2023 AS (
                SELECT DISTINCT patient_id
                FROM eventos_all
                WHERE base = 'sih_sp'
                  AND morte = 'Com óbito'
                  AND dt_atend <= DATE '2023-12-31'
            )
            SELECT
                CAST(p.patient_id AS BIGINT) AS patient_id,
                UPPER(TRIM(COALESCE(p.sexo, ''))) AS sexo,
                CAST(p.ano_nascimento AS SMALLINT) AS ano_nascimento,
                CAST(p.idade_indice AS SMALLINT) AS idade_indice,
                CAST(CASE WHEN p.idade_indice > 100 THEN 1 ELSE 0 END AS TINYINT) AS idade_gt_100,
                CASE
                    WHEN p.idade_indice < 40 THEN '18-39'
                    WHEN p.idade_indice < 60 THEN '40-59'
                    WHEN p.idade_indice < 75 THEN '60-74'
                    ELSE '75+'
                END AS faixa_etaria,
                CASE
                    WHEN UPPER(TRIM(COALESCE(p.raca_cor, ''))) IN ('BRANCA', 'PARDA', 'PRETA', 'AMARELA', 'INDIGENA')
                    THEN UPPER(TRIM(p.raca_cor))
                    ELSE 'NAO_DECLARADA'
                END AS raca_cor,
                UPPER(TRIM(COALESCE(p.uf_residencia, ''))) AS uf_res,
                {regiao_case} AS regiao_res,
                TRIM(CAST(p.municipio_residencia_codigo AS VARCHAR)) AS munic_res,
                UPPER(TRIM(strip_accents(COALESCE(p.municipio_residencia_nome, '')))) AS munic_res_nome_norm,
                CAST(COALESCE(p.n_cid_cardiometabolicos_distintos_antes_2022, 0) AS SMALLINT) AS n_cid_cm_antes_2022,
                CAST(CASE WHEN COALESCE(p.n_cid_cardiometabolicos_distintos_antes_2022, 0) > 0 THEN 1 ELSE 0 END AS TINYINT) AS teve_hist_cm_antes_2022,
                CAST(p.ano_primeiro_registro_nexus AS SMALLINT) AS ano_primeiro_registro_nexus
            FROM read_parquet('{p_pac}') p
            INNER JOIN ativos_22_23 a ON a.patient_id = p.patient_id
            LEFT JOIN obitos_ate_2023 o ON o.patient_id = p.patient_id
            WHERE p.idade_indice >= 18
              AND o.patient_id IS NULL;
            """
        )

        # 2. IMC valido na janela 2022-2023 (sem imputacao)
        con.execute(
            f"""
            CREATE TEMP TABLE imc_base AS
            WITH dedup_pa AS (
                SELECT DISTINCT
                    pa.patient_id,
                    pa.competencia,
                    TRY_CAST(REPLACE(pa.am_peso, ',', '.') AS DOUBLE) AS peso_kg,
                    TRY_CAST(REPLACE(pa.am_altura, ',', '.') AS DOUBLE) AS altura_cm
                FROM read_parquet('{p_imc}') pa
                INNER JOIN coorte_ids c ON c.patient_id = pa.patient_id
                WHERE pa.competencia BETWEEN DATE '2022-01-01' AND DATE '2023-12-31'
            ),
            valid_imc AS (
                SELECT
                    patient_id,
                    peso_kg / POWER(altura_cm / 100.0, 2) AS imc
                FROM dedup_pa
                WHERE peso_kg BETWEEN 30.0 AND 250.0
                  AND altura_cm BETWEEN 120.0 AND 220.0
            )
            SELECT
                patient_id,
                CAST(MEDIAN(imc) AS FLOAT) AS base_imc_mediano
            FROM valid_imc
            WHERE imc BETWEEN 14.0 AND 70.0
            GROUP BY patient_id
            HAVING MEDIAN(imc) BETWEEN 14.0 AND 70.0;
            """
        )

        # 3. SIH deduplicado por atendimento_id (2022-2025) restrito a coorte
        con.execute(
            f"""
            CREATE TEMP TABLE sih_dedup AS
            SELECT
                e.atendimento_id,
                ANY_VALUE(e.patient_id) AS patient_id,
                CAST(EXTRACT(YEAR FROM ANY_VALUE(e.dt_atend)) AS SMALLINT) AS ano,
                ANY_VALUE(e.dt_atend) AS dt_atend,
                ANY_VALUE(e.dt_saida_inter) AS dt_saida_inter,
                UPPER(TRIM(COALESCE(ANY_VALUE(e.cidpri), ''))) AS cid_norm,
                LEFT(UPPER(TRIM(COALESCE(ANY_VALUE(e.cidpri), ''))), 3) AS cid3,
                ANY_VALUE(e.grupo_cardiometabolico) AS grupo_cardiometabolico,
                COALESCE(ANY_VALUE(e.val_tot_internacao), 0.0) AS val_tot_internacao,
                COALESCE(ANY_VALUE(e.qt_diarias), 0) AS qt_diarias,
                COALESCE(ANY_VALUE(e.qt_diarias_uti), 0) AS qt_diarias_uti,
                ANY_VALUE(e.morte) AS morte,
                UPPER(TRIM(strip_accents(COALESCE(ANY_VALUE(e.nm_municipio_instituicao), '')))) AS munic_inst_norm,
                {estado_uf_case.replace('nm_estado_instituicao', 'ANY_VALUE(e.nm_estado_instituicao)')} AS uf_inst
            FROM eventos_all e
            INNER JOIN coorte_ids c ON c.patient_id = e.patient_id
            WHERE e.base = 'sih_sp'
              AND e.dt_atend BETWEEN DATE '2022-01-01' AND DATE '2025-12-31'
            GROUP BY e.atendimento_id;
            """
        )

        # 4. Agregacoes SIA por paciente x ano (2022-2025) + flags clinicas/assistenciais/CEAF
        con.execute(
            """
            CREATE TEMP TABLE sia_anual AS
            SELECT
                e.patient_id,
                CAST(EXTRACT(YEAR FROM e.dt_atend) AS SMALLINT) AS ano,
                SUM(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I00' AND 'I99'
                    THEN COALESCE(TRY_CAST(REPLACE(e.vl_apres, ',', '.') AS DOUBLE), 0.0) ELSE 0.0 END) AS gasto_sia_cv,
                SUM(CASE WHEN e.grupo_cardiometabolico IS NOT NULL
                    THEN COALESCE(TRY_CAST(REPLACE(e.vl_apres, ',', '.') AS DOUBLE), 0.0) ELSE 0.0 END) AS gasto_sia_14g,
                SUM(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I20' AND 'I25'
                    THEN COALESCE(TRY_CAST(REPLACE(e.vl_apres, ',', '.') AS DOUBLE), 0.0) ELSE 0.0 END) AS gasto_sia_i20_i25,
                SUM(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I30' AND 'I52'
                    THEN COALESCE(TRY_CAST(REPLACE(e.vl_apres, ',', '.') AS DOUBLE), 0.0) ELSE 0.0 END) AS gasto_sia_i30_i52,
                SUM(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) = 'I50'
                    THEN COALESCE(TRY_CAST(REPLACE(e.vl_apres, ',', '.') AS DOUBLE), 0.0) ELSE 0.0 END) AS gasto_sia_i50,
                SUM(CASE WHEN e.base = 'sia_at'
                    THEN COALESCE(TRY_CAST(REPLACE(e.vl_apres, ',', '.') AS DOUBLE), 0.0) ELSE 0.0 END) AS gasto_sia_dialise
            FROM eventos_all e
            INNER JOIN coorte_ids c ON c.patient_id = e.patient_id
            WHERE e.base <> 'sih_sp'
              AND e.dt_atend BETWEEN DATE '2022-01-01' AND DATE '2025-12-31'
            GROUP BY 1, 2;
            """
        )

        # 5. Agregacoes de SIH deduplicado por paciente x ano (2022-2025)
        con.execute(
            """
            CREATE TEMP TABLE sih_anual AS
            SELECT
                s.patient_id,
                s.ano,
                SUM(CASE WHEN s.cid3 BETWEEN 'I00' AND 'I99' THEN s.val_tot_internacao ELSE 0.0 END) AS gasto_sih_cv,
                SUM(CASE WHEN s.grupo_cardiometabolico IS NOT NULL THEN s.val_tot_internacao ELSE 0.0 END) AS gasto_sih_14g,
                SUM(CASE WHEN s.cid3 BETWEEN 'I20' AND 'I25' THEN s.val_tot_internacao ELSE 0.0 END) AS gasto_sih_i20_i25,
                SUM(CASE WHEN s.cid3 BETWEEN 'I30' AND 'I52' THEN s.val_tot_internacao ELSE 0.0 END) AS gasto_sih_i30_i52,
                SUM(CASE WHEN s.cid3 = 'I50' THEN s.val_tot_internacao ELSE 0.0 END) AS gasto_sih_i50,
                CAST(COUNT(*) FILTER (WHERE s.cid3 BETWEEN 'I00' AND 'I99') AS INTEGER) AS n_int_cv,
                CAST(COUNT(*) AS INTEGER) AS n_int_total,
                CAST(SUM(CASE WHEN s.cid3 BETWEEN 'I00' AND 'I99' THEN s.qt_diarias ELSE 0 END) AS INTEGER) AS diarias_cv,
                CAST(SUM(CASE WHEN s.cid3 BETWEEN 'I00' AND 'I99' THEN s.qt_diarias_uti ELSE 0 END) AS INTEGER) AS diarias_uti_cv,
                CAST(MAX(CASE WHEN s.cid3 BETWEEN 'I00' AND 'I99' AND s.morte = 'Com óbito' THEN 1 ELSE 0 END) AS TINYINT) AS obito_hosp_cv,
                CAST(MAX(CASE WHEN s.morte = 'Com óbito' THEN 1 ELSE 0 END) AS TINYINT) AS obito_hosp_qualquer,
                MAX(CASE WHEN s.morte = 'Com óbito' THEN s.dt_saida_inter ELSE NULL END) AS dt_obito_hosp
            FROM sih_dedup s
            GROUP BY 1, 2;
            """
        )

        # 6. Flags clinicas, grupos CM distintos, assistencia e CEAF (linha de base 2022-2023 + seguimento 2024-2025)
        con.execute(
            """
            CREATE TEMP TABLE ev_base_flags AS
            SELECT
                e.patient_id,
                -- Clinica base (todos eventos 2022-2023)
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'E10' AND 'E14' THEN 1 ELSE 0 END) AS TINYINT) AS base_dm,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'E65' AND 'E68' THEN 1 ELSE 0 END) AS TINYINT) AS base_obesidade,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 4) IN ('K760', 'K758', 'E282') THEN 1 ELSE 0 END) AS TINYINT) AS base_esteatose_nash,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I10' AND 'I15' THEN 1 ELSE 0 END) AS TINYINT) AS base_hipertensao,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I20' AND 'I25' THEN 1 ELSE 0 END) AS TINYINT) AS base_isquemica,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) = 'I21' THEN 1 ELSE 0 END) AS TINYINT) AS base_iam,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) = 'I50' THEN 1 ELSE 0 END) AS TINYINT) AS base_ic,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I30' AND 'I52' THEN 1 ELSE 0 END) AS TINYINT) AS base_outras_coracao,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I60' AND 'I69' THEN 1 ELSE 0 END) AS TINYINT) AS base_cerebrovasc,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) BETWEEN 'I70' AND 'I79' THEN 1 ELSE 0 END) AS TINYINT) AS base_arterias,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 3) = 'N18' OR e.base = 'sia_at' THEN 1 ELSE 0 END) AS TINYINT) AS base_drc_ou_dialise,
                CAST(MAX(CASE WHEN LEFT(UPPER(TRIM(COALESCE(e.cidpri, ''))), 2) BETWEEN 'C0' AND 'D4' OR e.base IN ('sia_aq', 'sia_ar') THEN 1 ELSE 0 END) AS TINYINT) AS base_oncologia,
                CAST(COUNT(DISTINCT e.grupo_cardiometabolico) AS TINYINT) AS base_n_grupos_cm,
                -- Assistencia ambulatorial base (sia_bi)
                CAST(COUNT(DISTINCT CASE WHEN e.base = 'sia_bi' AND (
                    regexp_matches(UPPER(COALESCE(e.nm_fantasia_instituicao, '')), '(^|[^A-Z])UPA(24H|S)?([^A-Z]|$)')
                    OR regexp_matches(UPPER(COALESCE(e.nm_razao_social_instituicao, '')), '(^|[^A-Z])UPA(24H|S)?([^A-Z]|$)')
                    OR e.nm_fantasia_instituicao ILIKE '%PRONTO ATENDIMENTO%'
                    OR e.nm_razao_social_instituicao ILIKE '%PRONTO ATENDIMENTO%'
                    OR e.nm_proc_id ILIKE '%PRONTO ATENDIMENTO%'
                ) THEN e.atendimento_id ELSE NULL END) AS INTEGER) AS base_n_upa,
                CAST(MAX(CASE WHEN e.base = 'sia_bi' AND e.nm_cboprof ILIKE '%cardiolog%' THEN 1 ELSE 0 END) AS TINYINT) AS base_teve_cardiologista,
                CAST(MAX(CASE WHEN e.base = 'sia_bi' AND e.nm_proc_id ILIKE '%ECOCARDIOGRAFIA%' THEN 1 ELSE 0 END) AS TINYINT) AS base_teve_ecocardiograma,
                -- Farmaco CEAF base (sia_am)
                CAST(MAX(CASE WHEN e.base = 'sia_am' AND e.nm_proc_id ILIKE '%DAPAGLIFLOZINA%' THEN 1 ELSE 0 END) AS TINYINT) AS base_ceaf_dapa,
                CAST(MAX(CASE WHEN e.base = 'sia_am' AND e.nm_proc_id ILIKE '%SACUBITRIL%' THEN 1 ELSE 0 END) AS TINYINT) AS base_ceaf_sacub,
                CAST(MAX(CASE WHEN e.base = 'sia_am' AND e.nm_proc_id ILIKE '%ATORVASTATINA%' THEN 1 ELSE 0 END) AS TINYINT) AS base_ceaf_atorva,
                CAST(MAX(CASE WHEN e.base = 'sia_am' AND e.nm_proc_id ILIKE '%CLOPIDOGREL%' THEN 1 ELSE 0 END) AS TINYINT) AS base_ceaf_clopid,
                CAST(COUNT(DISTINCT CASE WHEN e.base = 'sia_am' AND e.nm_proc_id ILIKE '%DAPAGLIFLOZINA%'
                    THEN DATE_TRUNC('month', e.dt_atend) ELSE NULL END) AS SMALLINT) AS base_ceaf_meses_dapa,
                CAST(COUNT(DISTINCT CASE WHEN e.base = 'sia_am' AND (
                    e.nm_proc_id ILIKE '%DAPAGLIFLOZINA%'
                    OR e.nm_proc_id ILIKE '%SACUBITRIL%'
                    OR e.nm_proc_id ILIKE '%ATORVASTATINA%'
                    OR e.nm_proc_id ILIKE '%CLOPIDOGREL%'
                ) THEN DATE_TRUNC('month', e.dt_atend) ELSE NULL END) AS SMALLINT) AS base_ceaf_meses_cv
            FROM eventos_22_23 e
            INNER JOIN coorte_ids c ON c.patient_id = e.patient_id
            GROUP BY e.patient_id;
            """
        )

        con.execute(
            """
            CREATE TEMP TABLE sih_base_flags AS
            SELECT
                s.patient_id,
                CAST(MAX(CASE WHEN s.cid3 BETWEEN 'I00' AND 'I99' AND s.qt_diarias_uti > 0 THEN 1 ELSE 0 END) AS TINYINT) AS base_teve_uti_cv,
                CAST(MAX(CASE WHEN s.cid3 BETWEEN 'I00' AND 'I99'
                    AND s.munic_inst_norm <> ''
                    AND c.munic_res_nome_norm <> ''
                    AND (s.munic_inst_norm <> c.munic_res_nome_norm OR (s.uf_inst <> '' AND s.uf_inst <> c.uf_res))
                THEN 1 ELSE 0 END) AS TINYINT) AS base_desloc_intermun_cv
            FROM sih_dedup s
            INNER JOIN coorte_ids c ON c.patient_id = s.patient_id
            WHERE s.ano IN (2022, 2023)
            GROUP BY s.patient_id;
            """
        )

        con.execute(
            """
            CREATE TEMP TABLE ev_out_flags AS
            SELECT
                e.patient_id,
                CAST(1 AS TINYINT) AS out_ativo_2425,
                CAST(COUNT(DISTINCT CASE WHEN e.base = 'sia_am' AND e.nm_proc_id ILIKE '%DAPAGLIFLOZINA%'
                    THEN DATE_TRUNC('month', e.dt_atend) ELSE NULL END) AS SMALLINT) AS out_ceaf_meses_dapa
            FROM eventos_all e
            INNER JOIN coorte_ids c ON c.patient_id = e.patient_id
            WHERE e.dt_atend BETWEEN DATE '2024-01-01' AND DATE '2025-12-31'
            GROUP BY e.patient_id;
            """
        )

        # 7. Consolidar coorte.parquet
        coorte_query = """
        WITH base_sih AS (
            SELECT
                patient_id,
                SUM(gasto_sih_cv) AS base_gasto_sih_cv,
                SUM(gasto_sih_14g) AS base_gasto_sih_14g,
                SUM(gasto_sih_i20_i25) AS base_gasto_sih_i20_i25,
                SUM(gasto_sih_i30_i52) AS base_gasto_sih_i30_i52,
                SUM(gasto_sih_i50) AS base_gasto_sih_i50,
                CAST(SUM(n_int_cv) AS INTEGER) AS base_n_int_cv,
                CAST(SUM(n_int_total) AS INTEGER) AS base_n_int_total
            FROM sih_anual
            WHERE ano IN (2022, 2023)
            GROUP BY patient_id
        ),
        base_sia AS (
            SELECT
                patient_id,
                SUM(gasto_sia_cv) AS base_gasto_sia_cv,
                SUM(gasto_sia_14g) AS base_gasto_sia_14g,
                SUM(gasto_sia_i20_i25) AS base_gasto_sia_i20_i25,
                SUM(gasto_sia_i30_i52) AS base_gasto_sia_i30_i52,
                SUM(gasto_sia_i50) AS base_gasto_sia_i50
            FROM sia_anual
            WHERE ano IN (2022, 2023)
            GROUP BY patient_id
        ),
        out_sih AS (
            SELECT
                patient_id,
                SUM(gasto_sih_cv) AS out_gasto_sih_cv,
                SUM(gasto_sih_14g) AS out_gasto_sih_14g,
                SUM(gasto_sih_i20_i25) AS out_gasto_sih_i20_i25,
                SUM(gasto_sih_i30_i52) AS out_gasto_sih_i30_i52,
                SUM(gasto_sih_i50) AS out_gasto_sih_i50,
                CAST(SUM(n_int_cv) AS INTEGER) AS out_n_int_cv,
                CAST(SUM(diarias_cv) AS INTEGER) AS out_diarias_cv,
                CAST(SUM(diarias_uti_cv) AS INTEGER) AS out_diarias_uti_cv,
                CAST(MAX(obito_hosp_cv) AS TINYINT) AS out_obito_hosp_cv,
                CAST(MAX(obito_hosp_qualquer) AS TINYINT) AS out_obito_hosp_qualquer,
                MAX(dt_obito_hosp) AS out_dt_obito_hosp
            FROM sih_anual
            WHERE ano IN (2024, 2025)
            GROUP BY patient_id
        ),
        out_sia AS (
            SELECT
                patient_id,
                SUM(gasto_sia_cv) AS out_gasto_sia_cv,
                SUM(gasto_sia_14g) AS out_gasto_sia_14g,
                SUM(gasto_sia_i20_i25) AS out_gasto_sia_i20_i25,
                SUM(gasto_sia_i30_i52) AS out_gasto_sia_i30_i52,
                SUM(gasto_sia_i50) AS out_gasto_sia_i50,
                SUM(gasto_sia_dialise) AS out_gasto_sia_dialise
            FROM sia_anual
            WHERE ano IN (2024, 2025)
            GROUP BY patient_id
        ),
        assembled AS (
            SELECT
                c.patient_id,
                c.sexo,
                c.ano_nascimento,
                c.idade_indice,
                c.idade_gt_100,
                c.faixa_etaria,
                c.raca_cor,
                c.uf_res,
                c.regiao_res,
                c.munic_res,
                c.n_cid_cm_antes_2022,
                c.teve_hist_cm_antes_2022,
                c.ano_primeiro_registro_nexus,
                -- Clinica Base (22-23)
                COALESCE(ebf.base_dm, 0::TINYINT) AS base_dm,
                COALESCE(ebf.base_obesidade, 0::TINYINT) AS base_obesidade,
                COALESCE(ebf.base_esteatose_nash, 0::TINYINT) AS base_esteatose_nash,
                COALESCE(ebf.base_hipertensao, 0::TINYINT) AS base_hipertensao,
                COALESCE(ebf.base_isquemica, 0::TINYINT) AS base_isquemica,
                COALESCE(ebf.base_iam, 0::TINYINT) AS base_iam,
                COALESCE(ebf.base_ic, 0::TINYINT) AS base_ic,
                COALESCE(ebf.base_outras_coracao, 0::TINYINT) AS base_outras_coracao,
                COALESCE(ebf.base_cerebrovasc, 0::TINYINT) AS base_cerebrovasc,
                COALESCE(ebf.base_arterias, 0::TINYINT) AS base_arterias,
                COALESCE(ebf.base_drc_ou_dialise, 0::TINYINT) AS base_drc_ou_dialise,
                COALESCE(ebf.base_oncologia, 0::TINYINT) AS base_oncologia,
                COALESCE(ebf.base_n_grupos_cm, 0::TINYINT) AS base_n_grupos_cm,
                -- Assistencia Base (22-23)
                COALESCE(bsih.base_n_int_cv, 0) AS base_n_int_cv,
                COALESCE(bsih.base_n_int_total, 0) AS base_n_int_total,
                COALESCE(sbf.base_teve_uti_cv, 0::TINYINT) AS base_teve_uti_cv,
                COALESCE(ebf.base_n_upa, 0) AS base_n_upa,
                CAST(CASE WHEN COALESCE(ebf.base_n_upa, 0) >= 3 THEN 1 ELSE 0 END AS TINYINT) AS base_upa_frequente_3p,
                COALESCE(ebf.base_teve_cardiologista, 0::TINYINT) AS base_teve_cardiologista,
                COALESCE(ebf.base_teve_ecocardiograma, 0::TINYINT) AS base_teve_ecocardiograma,
                COALESCE(sbf.base_desloc_intermun_cv, 0::TINYINT) AS base_desloc_intermun_cv,
                -- Farmaco Base (22-23)
                COALESCE(ebf.base_ceaf_dapa, 0::TINYINT) AS base_ceaf_dapa,
                COALESCE(ebf.base_ceaf_sacub, 0::TINYINT) AS base_ceaf_sacub,
                COALESCE(ebf.base_ceaf_atorva, 0::TINYINT) AS base_ceaf_atorva,
                COALESCE(ebf.base_ceaf_clopid, 0::TINYINT) AS base_ceaf_clopid,
                CAST(CASE WHEN COALESCE(ebf.base_ceaf_dapa, 0) = 1
                            OR COALESCE(ebf.base_ceaf_sacub, 0) = 1
                            OR COALESCE(ebf.base_ceaf_atorva, 0) = 1
                            OR COALESCE(ebf.base_ceaf_clopid, 0) = 1
                     THEN 1 ELSE 0 END AS TINYINT) AS base_ceaf_qualquer_cv,
                COALESCE(ebf.base_ceaf_meses_dapa, 0::SMALLINT) AS base_ceaf_meses_dapa,
                COALESCE(ebf.base_ceaf_meses_cv, 0::SMALLINT) AS base_ceaf_meses_cv,
                -- IMC Base (22-23)
                CAST(CASE WHEN imc.base_imc_mediano IS NOT NULL THEN 1 ELSE 0 END AS TINYINT) AS base_tem_imc,
                imc.base_imc_mediano,
                CASE
                    WHEN imc.base_imc_mediano IS NULL THEN 'Sem_Registro'
                    WHEN imc.base_imc_mediano < 18.5 THEN 'Baixo_Peso'
                    WHEN imc.base_imc_mediano < 25.0 THEN 'Eutrofico'
                    WHEN imc.base_imc_mediano < 30.0 THEN 'Sobrepeso'
                    WHEN imc.base_imc_mediano < 35.0 THEN 'Obesidade_I'
                    WHEN imc.base_imc_mediano < 40.0 THEN 'Obesidade_II'
                    ELSE 'Obesidade_III'
                END AS base_faixa_imc,
                -- Custos Base (22-23)
                COALESCE(bsih.base_gasto_sih_cv, 0.0) + COALESCE(bsia.base_gasto_sia_cv, 0.0) AS base_gasto_cv,
                COALESCE(bsih.base_gasto_sih_14g, 0.0) + COALESCE(bsia.base_gasto_sia_14g, 0.0) AS base_gasto_14g,
                COALESCE(bsih.base_gasto_sih_i20_i25, 0.0) + COALESCE(bsia.base_gasto_sia_i20_i25, 0.0) AS base_gasto_i20_i25,
                COALESCE(bsih.base_gasto_sih_i30_i52, 0.0) + COALESCE(bsia.base_gasto_sia_i30_i52, 0.0) AS base_gasto_i30_i52,
                COALESCE(bsih.base_gasto_sih_i50, 0.0) + COALESCE(bsia.base_gasto_sia_i50, 0.0) AS base_gasto_i50,
                -- Desfechos (24-25)
                COALESCE(eof.out_ativo_2425, 0::TINYINT) AS out_ativo_2425,
                COALESCE(osih.out_gasto_sih_cv, 0.0) + COALESCE(osia.out_gasto_sia_cv, 0.0) AS out_gasto_cv,
                COALESCE(osih.out_gasto_sih_cv, 0.0) AS out_gasto_sih_cv,
                COALESCE(osia.out_gasto_sia_cv, 0.0) AS out_gasto_sia_cv,
                COALESCE(osih.out_gasto_sih_14g, 0.0) + COALESCE(osia.out_gasto_sia_14g, 0.0) AS out_gasto_14g,
                COALESCE(osih.out_gasto_sih_cv, 0.0) + COALESCE(osia.out_gasto_sia_cv, 0.0) + COALESCE(osia.out_gasto_sia_dialise, 0.0) AS out_gasto_cv_mais_dialise,
                COALESCE(osih.out_gasto_sih_i20_i25, 0.0) + COALESCE(osia.out_gasto_sia_i20_i25, 0.0) AS out_gasto_i20_i25,
                COALESCE(osih.out_gasto_sih_i30_i52, 0.0) + COALESCE(osia.out_gasto_sia_i30_i52, 0.0) AS out_gasto_i30_i52,
                COALESCE(osih.out_gasto_sih_i50, 0.0) + COALESCE(osia.out_gasto_sia_i50, 0.0) AS out_gasto_i50,
                COALESCE(osih.out_n_int_cv, 0) AS out_n_int_cv,
                COALESCE(osih.out_diarias_cv, 0) AS out_diarias_cv,
                COALESCE(osih.out_diarias_uti_cv, 0) AS out_diarias_uti_cv,
                COALESCE(osih.out_obito_hosp_cv, 0::TINYINT) AS out_obito_hosp_cv,
                COALESCE(osih.out_obito_hosp_qualquer, 0::TINYINT) AS out_obito_hosp_qualquer,
                osih.out_dt_obito_hosp,
                CAST(
                    CASE
                        WHEN COALESCE(osih.out_obito_hosp_qualquer, 0) = 1
                         AND osih.out_dt_obito_hosp >= DATE '2024-01-01'
                        THEN LEAST(24.0, GREATEST(0.5, DATEDIFF('day', DATE '2024-01-01', osih.out_dt_obito_hosp) / 30.4375))
                        ELSE 24.0
                    END AS FLOAT
                ) AS out_meses_vivos_2425,
                COALESCE(eof.out_ceaf_meses_dapa, 0::SMALLINT) AS out_ceaf_meses_dapa
            FROM coorte_ids c
            LEFT JOIN ev_base_flags ebf ON ebf.patient_id = c.patient_id
            LEFT JOIN sih_base_flags sbf ON sbf.patient_id = c.patient_id
            LEFT JOIN imc_base imc ON imc.patient_id = c.patient_id
            LEFT JOIN base_sih bsih ON bsih.patient_id = c.patient_id
            LEFT JOIN base_sia bsia ON bsia.patient_id = c.patient_id
            LEFT JOIN out_sih osih ON osih.patient_id = c.patient_id
            LEFT JOIN out_sia osia ON osia.patient_id = c.patient_id
            LEFT JOIN ev_out_flags eof ON eof.patient_id = c.patient_id
        ),
        ranked AS (
            SELECT
                *,
                out_gasto_cv / CAST(out_meses_vivos_2425 AS DOUBLE) AS out_gasto_cv_por_mes_vivo,
                CAST(CASE WHEN NTILE(20) OVER (ORDER BY base_gasto_cv DESC, patient_id ASC) = 1 THEN 1 ELSE 0 END AS TINYINT) AS base_top5_cv,
                CAST(CASE WHEN NTILE(20) OVER (ORDER BY base_gasto_14g DESC, patient_id ASC) = 1 THEN 1 ELSE 0 END AS TINYINT) AS base_top5_14g,
                CAST(CASE WHEN NTILE(20) OVER (ORDER BY out_gasto_cv DESC, patient_id ASC) = 1 THEN 1 ELSE 0 END AS TINYINT) AS out_top5_cv,
                CAST(CASE WHEN NTILE(20) OVER (ORDER BY out_gasto_14g DESC, patient_id ASC) = 1 THEN 1 ELSE 0 END AS TINYINT) AS out_top5_14g
            FROM assembled
        )
        SELECT
            patient_id, sexo, ano_nascimento, idade_indice, idade_gt_100, faixa_etaria,
            raca_cor, uf_res, regiao_res, munic_res,
            n_cid_cm_antes_2022, teve_hist_cm_antes_2022, ano_primeiro_registro_nexus,
            base_dm, base_obesidade, base_esteatose_nash, base_hipertensao,
            base_isquemica, base_iam, base_ic, base_outras_coracao,
            base_cerebrovasc, base_arterias, base_drc_ou_dialise, base_oncologia, base_n_grupos_cm,
            base_n_int_cv, base_n_int_total, base_teve_uti_cv,
            base_n_upa, base_upa_frequente_3p, base_teve_cardiologista, base_teve_ecocardiograma,
            base_desloc_intermun_cv,
            base_ceaf_dapa, base_ceaf_sacub, base_ceaf_atorva, base_ceaf_clopid,
            base_ceaf_qualquer_cv, base_ceaf_meses_dapa, base_ceaf_meses_cv,
            base_tem_imc, base_imc_mediano, base_faixa_imc,
            base_gasto_cv, base_gasto_14g, base_gasto_i20_i25, base_gasto_i30_i52, base_gasto_i50,
            base_top5_cv, base_top5_14g,
            out_ativo_2425, out_gasto_cv, out_gasto_sih_cv, out_gasto_sia_cv,
            out_gasto_14g, out_gasto_cv_mais_dialise,
            out_gasto_i20_i25, out_gasto_i30_i52, out_gasto_i50,
            out_n_int_cv, out_diarias_cv, out_diarias_uti_cv,
            out_obito_hosp_cv, out_obito_hosp_qualquer, out_dt_obito_hosp,
            out_meses_vivos_2425, out_gasto_cv_por_mes_vivo,
            out_top5_cv, out_top5_14g,
            """ + _trajetoria_sql("base_top5_cv", "out_top5_cv") + """ AS out_trajetoria_cv,
            """ + _trajetoria_sql("base_top5_14g", "out_top5_14g") + """ AS out_trajetoria_14g,
            out_ceaf_meses_dapa
        FROM ranked
        ORDER BY patient_id
        """

        n_coorte = _write_stream_parquet(con, coorte_query, COORTE_SCHEMA, coorte_out, batch_size=batch_size)

        # 8. Consolidar painel_anual.parquet (460.627 x 4 anos = 1.842.508 linhas)
        painel_query = """
        WITH anos AS (
            SELECT CAST(yr AS SMALLINT) AS ano
            FROM (VALUES (2022), (2023), (2024), (2025)) t(yr)
        ),
        grid AS (
            SELECT
                c.patient_id,
                a.ano,
                c.uf_res,
                c.regiao_res
            FROM coorte_ids c
            CROSS JOIN anos a
        ),
        anual_joined AS (
            SELECT
                g.patient_id,
                g.ano,
                g.uf_res,
                g.regiao_res,
                COALESCE(sh.gasto_sih_cv, 0.0) + COALESCE(sa.gasto_sia_cv, 0.0) AS gasto_cv,
                COALESCE(sh.gasto_sih_14g, 0.0) + COALESCE(sa.gasto_sia_14g, 0.0) AS gasto_14g,
                COALESCE(sh.gasto_sih_i20_i25, 0.0) + COALESCE(sa.gasto_sia_i20_i25, 0.0) AS gasto_i20_i25,
                COALESCE(sh.gasto_sih_i30_i52, 0.0) + COALESCE(sa.gasto_sia_i30_i52, 0.0) AS gasto_i30_i52,
                COALESCE(sh.gasto_sih_i50, 0.0) + COALESCE(sa.gasto_sia_i50, 0.0) AS gasto_i50,
                COALESCE(sh.n_int_cv, 0) AS n_int_cv,
                COALESCE(sh.obito_hosp_cv, 0::TINYINT) AS obito_hosp_cv
            FROM grid g
            LEFT JOIN sih_anual sh ON sh.patient_id = g.patient_id AND sh.ano = g.ano
            LEFT JOIN sia_anual sa ON sa.patient_id = g.patient_id AND sa.ano = g.ano
        )
        SELECT
            patient_id,
            ano,
            uf_res,
            regiao_res,
            gasto_cv,
            gasto_14g,
            gasto_i20_i25,
            gasto_i30_i52,
            gasto_i50,
            n_int_cv,
            obito_hosp_cv,
            CAST(CASE WHEN NTILE(20) OVER (PARTITION BY ano ORDER BY gasto_cv DESC, patient_id ASC) = 1 THEN 1 ELSE 0 END AS TINYINT) AS top5_cv_ano
        FROM anual_joined
        ORDER BY ano, patient_id
        """

        n_painel = _write_stream_parquet(con, painel_query, PAINEL_SCHEMA, painel_out, batch_size=batch_size)
        con.close()

    return {
        "coorte_path": str(coorte_out),
        "coorte_rows": n_coorte,
        "coorte_bytes": coorte_out.stat().st_size,
        "painel_path": str(painel_out),
        "painel_rows": n_painel,
        "painel_bytes": painel_out.stat().st_size,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingestao Nexus Cardiometabolico (Contrato 2).")
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR, help="Diretorio com os 6 parquets Nexus")
    parser.add_argument("--processed-dir", type=Path, default=DEFAULT_PROCESSED_DIR, help="Diretorio de saida")
    parser.add_argument("--batch-size", type=int, default=100_000, help="Tamanho do lote PyArrow")
    args = parser.parse_args()

    resumo = processar_nexus(args.raw_dir, args.processed_dir, batch_size=args.batch_size)
    print("Processamento Nexus concluido com sucesso:")
    print(f"  coorte.parquet:       {resumo['coorte_rows']:,} linhas ({resumo['coorte_bytes'] / 1048576:.2f} MB)")
    print(f"  painel_anual.parquet: {resumo['painel_rows']:,} linhas ({resumo['painel_bytes'] / 1048576:.2f} MB)")


if __name__ == "__main__":
    main()
