# -*- coding: utf-8 -*-
"""Auditoria inicial de dados para o Study-a-thon 2026 (DATASUS / Precision Data).

Inspeciona rapidamente arquivos Parquet ou CSV em `dados/raw/` via DuckDB sem
carregar toda a base em memoria, gerando resumo de qualidade, duplicidade,
subnotificacao e panorama cardiovascular (CID-10 Capitulo IX: I00-I99).

Uso:
  python src/ingestion/auditoria_base.py --entrada dados/raw/base.parquet
  python src/ingestion/auditoria_base.py --entrada dados/raw/
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

BASE_DIR = Path(__file__).resolve().parents[2]
REPORTS_DIR = BASE_DIR / "reports"

IGNORED_TOKENS = ("", "NA", "N/A", "NAN", "NULL", "NONE", "IGN", "IGNORADO", "99", "999", "9999")


def _quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _resolve_source_expr(entrada: Path) -> tuple[str, str]:
    """Retorna (expressao FROM DuckDB, formato detectado)."""
    if not entrada.exists():
        raise FileNotFoundError(f"Caminho nao encontrado: {entrada}")

    if entrada.is_dir():
        parquets = list(entrada.rglob("*.parquet"))
        csvs = list(entrada.rglob("*.csv"))
        if parquets:
            glob_path = str(entrada / "**" / "*.parquet").replace("\\", "/")
            return f"read_parquet('{glob_path}', union_by_name=true)", "parquet_dir"
        if csvs:
            glob_path = str(entrada / "**" / "*.csv").replace("\\", "/")
            return f"read_csv_auto('{glob_path}', union_by_name=true)", "csv_dir"
        raise FileNotFoundError(f"Nenhum arquivo .parquet ou .csv encontrado em {entrada}")

    suffix = entrada.suffix.lower()
    posix_path = str(entrada).replace("\\", "/")
    if suffix == ".parquet":
        return f"read_parquet('{posix_path}')", "parquet"
    if suffix in (".csv", ".txt", ".tsv"):
        return f"read_csv_auto('{posix_path}')", "csv"
    raise ValueError(f"Formato nao suportado diretamente por esta auditoria: {suffix} (converta para Parquet/CSV antes)")


def _find_col(cols_lower: dict[str, str], *candidates: str) -> str | None:
    for cand in candidates:
        if cand.lower() in cols_lower:
            return cols_lower[cand.lower()]
    return None


def _audit_columns(con: duckdb.DuckDBPyConnection, schema_rows: list[tuple[str, str]], total_rows: int) -> list[dict[str, Any]]:
    col_stats: list[dict[str, Any]] = []
    tokens_sql = ", ".join(f"'{t}'" for t in IGNORED_TOKENS)
    for col_name, col_type in schema_rows:
        qcol = _quote_ident(col_name)
        null_cnt, distinct_cnt, ign_cnt = con.execute(
            f"""
            SELECT
                COUNT(*) - COUNT({qcol}) AS nulos,
                APPROX_COUNT_DISTINCT({qcol}) AS distintos_aprox,
                SUM(
                    CASE
                        WHEN {qcol} IS NOT NULL
                         AND UPPER(TRIM(CAST({qcol} AS VARCHAR))) IN ({tokens_sql})
                        THEN 1 ELSE 0
                    END
                ) AS ignorados_ou_vazios
            FROM base_auditoria
            """
        ).fetchone()
        null_pct = (null_cnt / total_rows * 100.0) if total_rows else 0.0
        ign_pct = ((ign_cnt or 0) / total_rows * 100.0) if total_rows else 0.0
        col_stats.append(
            {
                "coluna": col_name,
                "tipo": col_type,
                "nulos": int(null_cnt),
                "pct_nulos": round(null_pct, 2),
                "ignorados_ou_vazios": int(ign_cnt or 0),
                "pct_ignorados": round(ign_pct, 2),
                "distintos_aprox": int(distinct_cnt),
            }
        )
    return col_stats


def _audit_duplicates(con: duckdb.DuckDBPyConnection, cols_lower: dict[str, str], total_rows: int) -> dict[str, Any]:
    col_aih = _find_col(cols_lower, "n_aih", "aih")
    col_dt = _find_col(cols_lower, "dt_inter", "data_internacao")
    col_cnes = _find_col(cols_lower, "cnes", "cod_cnes")

    if not (col_aih and col_dt and col_cnes):
        return {"chave_natural_disponivel": False, "motivo": "Colunas (n_aih, dt_inter, cnes) ausentes"}

    qa, qd, qc = _quote_ident(col_aih), _quote_ident(col_dt), _quote_ident(col_cnes)
    distintos = con.execute(
        f"SELECT COUNT(*) FROM (SELECT DISTINCT {qa}, {qd}, {qc} FROM base_auditoria)"
    ).fetchone()[0]
    duplicados = int(total_rows - distintos)
    return {
        "chave_natural_disponivel": True,
        "colunas_chave": [col_aih, col_dt, col_cnes],
        "registros_unicos": int(distintos),
        "duplicados_exatos_chave": duplicados,
        "pct_duplicados": round((duplicados / total_rows * 100.0) if total_rows else 0.0, 4),
    }


def _audit_cardio_overview(con: duckdb.DuckDBPyConnection, cols_lower: dict[str, str], total_rows: int) -> dict[str, Any]:
    col_cid = _find_col(cols_lower, "diag_princ", "cid_principal", "cid", "cid10", "cid3")
    if not col_cid:
        return {"disponivel": False, "motivo": "Nenhuma coluna de CID principal identificada"}

    qcid = _quote_ident(col_cid)
    col_morte = _find_col(cols_lower, "morte", "obito")
    col_diarias = _find_col(cols_lower, "qt_diarias", "dias_internacao", "permanencia")
    col_mun_res = _find_col(cols_lower, "munic_res")
    col_mun_mov = _find_col(cols_lower, "munic_mov")

    select_parts = [
        "COUNT(*) AS n_cardio",
        f"ROUND(COUNT(*) * 100.0 / {max(total_rows, 1)}, 2) AS pct_total",
    ]
    if col_morte:
        qm = _quote_ident(col_morte)
        select_parts.append(f"ROUND(AVG(CASE WHEN TRY_CAST({qm} AS INTEGER) = 1 THEN 100.0 ELSE 0.0 END), 2) AS taxa_morte_pct")
    if col_diarias:
        qdi = _quote_ident(col_diarias)
        select_parts.append(f"MEDIAN(TRY_CAST({qdi} AS DOUBLE)) AS mediana_diarias")
        select_parts.append(f"ROUND(AVG(CASE WHEN TRY_CAST({qdi} AS DOUBLE) >= 15 THEN 100.0 ELSE 0.0 END), 2) AS pct_longa_15d")
    if col_mun_res and col_mun_mov:
        qres, qmov = _quote_ident(col_mun_res), _quote_ident(col_mun_mov)
        select_parts.append(
            f"ROUND(AVG(CASE WHEN CAST({qres} AS VARCHAR) <> CAST({qmov} AS VARCHAR) THEN 100.0 ELSE 0.0 END), 2) AS pct_transferido_intermun"
        )

    where_cardio = f"UPPER(TRIM(CAST({qcid} AS VARCHAR))) LIKE 'I%'"
    row = con.execute(f"SELECT {', '.join(select_parts)} FROM base_auditoria WHERE {where_cardio}").fetchone()
    cols_out = [d[0] for d in con.description]
    resumo = dict(zip(cols_out, row))

    top_cid3_rows = con.execute(
        f"""
        SELECT
            SUBSTR(UPPER(TRIM(CAST({qcid} AS VARCHAR))), 1, 3) AS cid3,
            COUNT(*) AS n
        FROM base_auditoria
        WHERE {where_cardio}
        GROUP BY 1
        ORDER BY n DESC
        LIMIT 10
        """
    ).fetchall()

    return {
        "disponivel": True,
        "coluna_cid": col_cid,
        "resumo": resumo,
        "top_10_cid3": [{"cid3": r[0], "n": int(r[1])} for r in top_cid3_rows],
    }


def _render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Auditoria Inicial da Base — Study-a-thon 2026",
        "",
        f"- **Executado em (UTC):** `{report['executado_em_utc']}`",
        f"- **Fonte:** `{report['entrada']}` (`{report['formato']}`)",
        f"- **Total de registros:** `{report['total_registros']:,}` · **Total de colunas:** `{report['total_colunas']}`",
        "",
        "## 1. Integridade e Duplicidade",
    ]
    dup = report["duplicidade"]
    if dup.get("chave_natural_disponivel"):
        lines.extend(
            [
                f"- Chave natural avaliada: `{', '.join(dup['colunas_chave'])}`",
                f"- Registros unicos: `{dup['registros_unicos']:,}` · Duplicados na chave: `{dup['duplicados_exatos_chave']:,}` (`{dup['pct_duplicados']}%`)",
            ]
        )
    else:
        lines.append(f"- {dup.get('motivo')}")

    lines.extend(["", "## 2. Panorama Cardiovascular (CID-10 Cap. IX: `I00-I99`)"])
    cardio = report["cardiovascular"]
    if cardio.get("disponivel"):
        lines.append(f"- Coluna CID utilizada: `{cardio['coluna_cid']}`")
        for k, v in cardio["resumo"].items():
            lines.append(f"- **{k}:** `{v}`")
        lines.extend(["", "| CID-3 | Internacoes / Registros |", "| :--- | ---: |"])
        for item in cardio["top_10_cid3"]:
            lines.append(f"| `{item['cid3']}` | {item['n']:,} |")
    else:
        lines.append(f"- {cardio.get('motivo')}")

    lines.extend(
        [
            "",
            "## 3. Qualidade Coluna a Coluna (Nulos e Subnotificacao)",
            "",
            "| Coluna | Tipo | Nulos (%) | Ignorados/Vazios (%) | Distintos (aprox.) |",
            "| :--- | :--- | ---: | ---: | ---: |",
        ]
    )
    for c in report["colunas"]:
        lines.append(
            f"| `{c['coluna']}` | `{c['tipo']}` | {c['pct_nulos']:.2f}% | {c['pct_ignorados']:.2f}% | {c['distintos_aprox']:,} |"
        )
    lines.append("")
    return "\n".join(lines)


def run_audit(entrada: Path, saida_dir: Path) -> tuple[Path, Path]:
    source_expr, fmt = _resolve_source_expr(entrada)
    con = duckdb.connect(database=":memory:")
    con.execute(f"CREATE TEMP VIEW base_auditoria AS SELECT * FROM {source_expr}")

    schema_rows = [(r[0], r[1]) for r in con.execute("DESCRIBE base_auditoria").fetchall()]
    cols_lower = {name.lower(): name for name, _ in schema_rows}
    total_rows = int(con.execute("SELECT COUNT(*) FROM base_auditoria").fetchone()[0])

    report = {
        "executado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "entrada": str(entrada),
        "formato": fmt,
        "total_registros": total_rows,
        "total_colunas": len(schema_rows),
        "duplicidade": _audit_duplicates(con, cols_lower, total_rows),
        "cardiovascular": _audit_cardio_overview(con, cols_lower, total_rows),
        "colunas": _audit_columns(con, schema_rows, total_rows),
    }

    saida_dir.mkdir(parents=True, exist_ok=True)
    json_path = saida_dir / "auditoria_inicial.json"
    md_path = saida_dir / "auditoria_inicial.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(_render_markdown(report), encoding="utf-8")
    return md_path, json_path


def main():
    parser = argparse.ArgumentParser(description="Auditoria inicial via DuckDB para Study-a-thon 2026.")
    parser.add_argument("--entrada", type=Path, required=True, help="Arquivo .parquet/.csv ou diretorio em dados/raw/")
    parser.add_argument("--saida-dir", type=Path, default=REPORTS_DIR, help="Diretorio de saida para os relatorios")
    args = parser.parse_args()

    md_path, json_path = run_audit(args.entrada, args.saida_dir)
    print(f"Auditoria concluida:\n- Markdown: {md_path}\n- JSON:     {json_path}")


if __name__ == "__main__":
    main()
