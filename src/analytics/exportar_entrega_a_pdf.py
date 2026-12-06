"""Exporta o artigo científico completo da Entrega A para HTML e prepara impressão PDF A4.

Lê `docs/entrega_a_evidencia_picot.md` sem alterar os textos nem os resultados,
converte Markdown (incluindo listas aninhadas, tabelas largas com pipe escapado e
blocos de código inline) para HTML5 com CSS científico A4, e incorpora as quatro
figuras aprovadas em `reports/figures/fig1..fig4.png` nas seções correspondentes.
"""

from __future__ import annotations

import base64
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MD_PATH = ROOT / "docs" / "entrega_a_evidencia_picot.md"
FIG_DIR = ROOT / "reports" / "figures"
SCRATCH_HTML = Path(
    r"C:\Users\llcre\.gemini\antigravity\brain\349dfbb9-5ad3-4447-9e7f-e6b0300b089a\scratch\entrega_a_evidencia_picot.html"
)

FIGURES_AFTER_TABLE = {
    2: (
        "fig1_pareto_transicao.png",
        "Figura 1. Curva de Pareto (I00-I99), gasto e óbito nas quatro trajetórias bienais e persistência anual (2022 a 2025).",
    ),
    4: (
        "fig2_forest_plot_preditores.png",
        "Figura 2. Preditores basais de entrada incidente no Top 5% (Logit 70/30) e efeito marginal combinado em reais (Modelo em Duas Partes).",
    ),
    5: (
        "fig3_farmacoeconomia_subgrupos.png",
        "Figura 3. Associações ajustadas por Overlap Weights (ATO) em I20-I25 e I50 e decomposição de gasto SIH versus SIA por fármaco.",
    ),
    6: (
        "fig4_impacto_orcamentario_sus.png",
        "Figura 4. Simulação de impacto orçamentário no SUS (S6-BIA e sensibilidade externa BPS) e robustez da regressão à média (S1 a S5).",
    ),
}

CSS_PRINT = """
@page {
  size: A4 portrait;
  margin: 15mm 13mm 16mm 13mm;
  @bottom-left {
    content: "Study-a-thon 2026 | Time 03 Coração Gaudério | Entrega A (Evidência RWE)";
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #4B5563;
  }
  @bottom-right {
    content: "Página " counter(page) " de " counter(pages);
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #4B5563;
  }
}

* {
  box-sizing: border-box;
}

body {
  font-family: "Segoe UI", Arial, sans-serif;
  font-size: 9.1pt;
  line-height: 1.42;
  color: #111827;
  margin: 0;
  padding: 0;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

header.doc-header {
  background: #010F40;
  color: #FFFFFF;
  padding: 13pt 15pt 12pt 15pt;
  border-left: 5pt solid #1E5BD8;
  border-radius: 3pt;
  margin-bottom: 11pt;
}

header.doc-header h1 {
  font-size: 13.5pt;
  line-height: 1.25;
  margin: 0 0 8pt 0;
  color: #FFFFFF;
  font-weight: 700;
}

header.doc-header .meta-item {
  font-size: 8.3pt;
  line-height: 1.35;
  margin: 2pt 0;
  color: #E5EFFE;
}

header.doc-header .meta-item strong {
  color: #A6E1FF;
}

h2 {
  font-size: 11.4pt;
  color: #010F40;
  border-bottom: 1.4pt solid #1E5BD8;
  padding-bottom: 2.5pt;
  margin: 13pt 0 6pt 0;
  break-after: avoid;
  page-break-after: avoid;
}

h3 {
  font-size: 10pt;
  color: #1B2E68;
  margin: 10pt 0 4.5pt 0;
  break-after: avoid;
  page-break-after: avoid;
}

p {
  margin: 0 0 6pt 0;
  text-align: justify;
  orphans: 3;
  widows: 3;
}

p.table-caption {
  margin: 9pt 0 3.5pt 0;
  font-size: 8.5pt;
  line-height: 1.32;
  color: #010F40;
  text-align: left;
  break-after: avoid;
  page-break-after: avoid;
}

hr {
  border: 0;
  border-top: 0.7pt solid #CBD8EC;
  margin: 9pt 0;
}

blockquote {
  margin: 7pt 0 9pt 0;
  padding: 7pt 10pt;
  background: #EBF6FF;
  border-left: 3.5pt solid #1E5BD8;
  border-radius: 2pt;
  color: #0F172A;
  font-size: 8.9pt;
  text-align: justify;
  break-inside: avoid;
}

blockquote p {
  margin: 0;
}

ul, ol {
  margin: 3pt 0 7pt 0;
  padding-left: 16pt;
}

li {
  margin-bottom: 3.5pt;
  text-align: justify;
}

li > ul, li > ol {
  margin-top: 3pt;
  margin-bottom: 2pt;
}

code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 7.9pt;
  background: #F1F5F9;
  color: #0F172A;
  padding: 0.5pt 2.5pt;
  border-radius: 2pt;
  overflow-wrap: anywhere;
}

table {
  width: 100%;
  border-collapse: collapse;
  table-layout: auto;
  font-size: 6.9pt;
  line-height: 1.24;
  margin: 4pt 0 9pt 0;
}

thead {
  display: table-header-group;
}

tr {
  break-inside: avoid;
  page-break-inside: avoid;
}

th {
  background: #010F40;
  color: #FFFFFF;
  font-weight: 600;
  padding: 3.5pt 4pt;
  border: 0.5pt solid #1B2E68;
  vertical-align: middle;
  overflow-wrap: break-word;
}

td {
  padding: 3pt 4pt;
  border: 0.45pt solid #CBD8EC;
  vertical-align: top;
  overflow-wrap: break-word;
}

tbody tr:nth-child(even) {
  background: #F8FAFC;
}

td code, th code {
  font-size: 6.5pt;
  padding: 0 1.5pt;
  background: rgba(226, 232, 240, 0.55);
}

th code {
  color: #E0F2FE;
  background: rgba(255, 255, 255, 0.14);
}

figure {
  break-inside: avoid;
  page-break-inside: avoid;
  margin: 8pt 0 10pt 0;
  padding: 6pt;
  border: 0.6pt solid #CBD8EC;
  border-radius: 3pt;
  background: #FFFFFF;
  text-align: center;
}

figure img {
  max-width: 100%;
  max-height: 108mm;
  width: auto;
  height: auto;
  display: block;
  margin: 0 auto;
}

figcaption {
  font-size: 7.9pt;
  line-height: 1.3;
  color: #374151;
  margin-top: 4pt;
  text-align: left;
}
"""


def format_inline(text: str) -> str:
    """Converte markdown inline preservando codigo com underscores."""
    code_tokens: list[str] = []

    def _stash_code(match: re.Match[str]) -> str:
        raw_code = match.group(1).replace(r"\|", "|")
        escaped = html.escape(raw_code, quote=False)
        token = f"@@CODE{len(code_tokens)}@@"
        code_tokens.append(f"<code>{escaped}</code>")
        return token

    step1 = re.sub(r"`([^`\n]+)`", _stash_code, text)
    step2 = html.escape(step1, quote=False)
    step3 = re.sub(r"\*\*([^\n]+?)\*\*", r"<strong>\1</strong>", step2)
    step4 = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", step3)

    for idx, replacement in enumerate(code_tokens):
        step4 = step4.replace(f"@@CODE{idx}@@", replacement)
    return step4


def split_table_row(row: str) -> list[str]:
    """Divide uma linha de tabela Markdown respeitando pipes escapados."""
    stripped = row.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith(r"\|"):
        stripped = stripped[:-1]
    cells = re.split(r"(?<!\\)\|", stripped)
    return [cell.strip().replace(r"\|", "|") for cell in cells]


def parse_alignments(sep_row: str, expected_cols: int) -> list[str]:
    """Extrai o alinhamento CSS das colunas a partir da linha separadora."""
    cells = split_table_row(sep_row)
    aligns: list[str] = []
    for cell in cells[:expected_cols]:
        c = cell.strip()
        if c.startswith(":") and c.endswith(":"):
            aligns.append("center")
        elif c.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    while len(aligns) < expected_cols:
        aligns.append("left")
    return aligns


def is_separator_row(row: str) -> bool:
    """Verifica se uma linha pertence ao separador de cabecalho de tabela."""
    cells = split_table_row(row)
    if not cells:
        return False
    return all(bool(re.fullmatch(r":?-{3,}:?", c.strip())) for c in cells)


def encode_figure_html(fig_index: int) -> str:
    """Codifica a imagem PNG aprovada em base64 para embutimento autonomo no HTML."""
    filename, caption = FIGURES_AFTER_TABLE[fig_index]
    img_path = FIG_DIR / filename
    if not img_path.is_file():
        raise FileNotFoundError(f"Figura obrigatória não encontrada: {img_path}")
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return (
        "<figure>\n"
        f'  <img src="data:image/png;base64,{b64}" alt="{html.escape(caption)}" />\n'
        f"  <figcaption>{format_inline(caption)}</figcaption>\n"
        "</figure>"
    )


def build_table_html(table_lines: list[str]) -> str:
    """Converte bloco de tabela Markdown em HTML5 com cabecalho repetivel."""
    headers = split_table_row(table_lines[0])
    aligns = parse_alignments(table_lines[1], len(headers))
    parts = ["<table>", "  <thead>", "    <tr>"]
    for idx, h in enumerate(headers):
        parts.append(f'      <th style="text-align: {aligns[idx]};">{format_inline(h)}</th>')
    parts.extend(["    </tr>", "  </thead>", "  <tbody>"])

    for row_line in table_lines[2:]:
        cells = split_table_row(row_line)
        parts.append("    <tr>")
        for idx in range(len(headers)):
            val = cells[idx] if idx < len(cells) else ""
            parts.append(f'      <td style="text-align: {aligns[idx]};">{format_inline(val)}</td>')
        parts.append("    </tr>")

    parts.extend(["  </tbody>", "</table>"])
    return "\n".join(parts)


def convert_markdown_to_html(md_text: str) -> tuple[str, int, int]:
    """Converte todo o artigo Markdown para HTML completo e retorna contagens."""
    lines = md_text.splitlines()
    out: list[str] = []

    i = 0
    title_line = ""
    meta_lines: list[str] = []
    if i < len(lines) and lines[i].startswith("# "):
        title_line = lines[i][2:].strip()
        i += 1
        while i < len(lines):
            stripped = lines[i].strip()
            if stripped == "---":
                i += 1
                break
            if stripped:
                meta_lines.append(stripped)
            i += 1

    out.append('<header class="doc-header">')
    out.append(f"  <h1>{format_inline(title_line)}</h1>")
    for m in meta_lines:
        out.append(f'  <div class="meta-item">{format_inline(m)}</div>')
    out.append("</header>")

    table_count = 0
    figure_count = 0
    pending_table_number: int | None = None

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "---":
            out.append("<hr />")
            i += 1
            continue

        if stripped.startswith("## "):
            out.append(f"<h2>{format_inline(stripped[3:].strip())}</h2>")
            i += 1
            continue

        if stripped.startswith("### "):
            out.append(f"<h3>{format_inline(stripped[4:].strip())}</h3>")
            i += 1
            continue

        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip()[1:].strip())
                i += 1
            joined = " ".join(quote_lines)
            out.append(f"<blockquote><p>{format_inline(joined)}</p></blockquote>")
            continue

        if (
            stripped.startswith("|")
            and i + 1 < len(lines)
            and lines[i + 1].strip().startswith("|")
            and is_separator_row(lines[i + 1])
        ):
            table_lines = [lines[i], lines[i + 1]]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            out.append(build_table_html(table_lines))
            table_count += 1
            if pending_table_number in FIGURES_AFTER_TABLE:
                out.append(encode_figure_html(pending_table_number))
                figure_count += 1
            pending_table_number = None
            continue

        if re.match(r"^\d+\.\s+", stripped):
            out.append("<ol>")
            while i < len(lines):
                cur = lines[i]
                cur_s = cur.strip()
                m_ord = re.match(r"^(\d+)\.\s+(.*)$", cur_s)
                if not m_ord:
                    break
                item_html = format_inline(m_ord.group(2))
                i += 1
                sub_items: list[str] = []
                while i < len(lines):
                    nxt = lines[i]
                    m_sub = re.match(r"^\s{2,}[-*]\s+(.*)$", nxt)
                    if not m_sub:
                        break
                    sub_items.append(f"<li>{format_inline(m_sub.group(1))}</li>")
                    i += 1
                if sub_items:
                    out.append(f"  <li>{item_html}\n    <ul>\n      " + "\n      ".join(sub_items) + "\n    </ul>\n  </li>")
                else:
                    out.append(f"  <li>{item_html}</li>")
            out.append("</ol>")
            continue

        if re.match(r"^-\s+", stripped):
            out.append("<ul>")
            while i < len(lines):
                cur_s = lines[i].strip()
                m_ul = re.match(r"^-\s+(.*)$", cur_s)
                if not m_ul:
                    break
                out.append(f"  <li>{format_inline(m_ul.group(1))}</li>")
                i += 1
            out.append("</ul>")
            continue

        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt_s = lines[i].strip()
            if (
                not nxt_s
                or nxt_s == "---"
                or nxt_s.startswith("#")
                or nxt_s.startswith(">")
                or nxt_s.startswith("|")
                or re.match(r"^\d+\.\s+", nxt_s)
                or re.match(r"^-\s+", nxt_s)
            ):
                break
            para_lines.append(nxt_s)
            i += 1

        para_text = " ".join(para_lines)
        m_tab = re.match(r"^\*\*Tabela\s+(\d+)\.\*\*", para_text)
        if m_tab:
            pending_table_number = int(m_tab.group(1))
            out.append(f'<p class="table-caption">{format_inline(para_text)}</p>')
        else:
            out.append(f"<p>{format_inline(para_text)}</p>")

    html_doc = (
        "<!DOCTYPE html>\n"
        '<html lang="pt-BR">\n'
        "<head>\n"
        '  <meta charset="utf-8" />\n'
        "  <title>Entrega A: Evidência Científica (PECOT) - Study-a-thon 2026</title>\n"
        f"  <style>{CSS_PRINT}</style>\n"
        "</head>\n"
        "<body>\n"
        + "\n".join(out)
        + "\n</body>\n</html>\n"
    )
    return html_doc, table_count, figure_count


def validate_rendered_html(html_doc: str, table_count: int, figure_count: int) -> None:
    """Executa verificacoes programaticas de fidelidade e estilo no HTML gerado."""
    assert table_count == 7, f"Esperadas 7 tabelas (PECOT + Tabelas 1..6), encontradas {table_count}"
    assert figure_count == 4, f"Esperadas 4 figuras (fig1..fig4), encontradas {figure_count}"

    # Remove base64 de imagens antes de checar marcacoes residuais e caracteres proibidos
    html_no_img = re.sub(r"data:image/png;base64,[A-Za-z0-9+/=]+", "", html_doc)
    body_only = html_no_img.split("<body>", 1)[1]
    text_only = re.sub(r"<[^>]+>", " ", body_only)

    assert "**" not in text_only, "Marcação '**' residual detectada no HTML renderizado"
    assert "`" not in text_only, "Marcação '`' residual detectada no HTML renderizado"
    assert r"\|" not in text_only, "Pipe escapado residual detectado no HTML renderizado"
    assert "E[Y | Y &gt; 0]" in body_only, "Cabeçalho esperado 'E[Y | Y > 0]' ausente na Tabela 4"

    emoji_re = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")
    assert html_no_img.count("\u2014") == 0, "Travessão longo detectado no HTML"
    assert html_no_img.count("\u2013") == 0, "Travessão médio detectado no HTML"
    assert len(emoji_re.findall(html_no_img)) == 0, "Emoji detectado no HTML"


def main() -> None:
    md_text = MD_PATH.read_text(encoding="utf-8")
    html_doc, table_count, figure_count = convert_markdown_to_html(md_text)
    validate_rendered_html(html_doc, table_count, figure_count)

    SCRATCH_HTML.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH_HTML.write_text(html_doc, encoding="utf-8")
    print(
        f"HTML_OK path={SCRATCH_HTML} bytes={SCRATCH_HTML.stat().st_size} "
        f"tables={table_count} figures={figure_count}"
    )


if __name__ == "__main__":
    main()
