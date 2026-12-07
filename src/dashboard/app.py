"""Dashboard interativo (Entrega B): Study-a-thon 2026 (Time 03 Coracao Gauderio).

Le exclusivamente os artefatos agregados leves em dados/deploy/ via DuckDB/Parquet
(e opcionalmente resultados_estatisticos.json), garantindo resposta < 1s.
"""

from __future__ import annotations

import html
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

_CURRENT_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _CURRENT_DIR.parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

ARTIGO_PDF_PATH = _REPO_ROOT / "docs" / "entrega_a_evidencia_picot.pdf"
POSTER_PDF_PATH = _REPO_ROOT / "reports" / "poster" / "poster_studyathon_2026_time03.pdf"
ARTIGO_PREVIEW_PATH = _CURRENT_DIR / "assets" / "artigo_pagina1_preview.png"
POSTER_PREVIEW_PATH = _CURRENT_DIR / "assets" / "poster_preview.png"

from src.dashboard.i18n import (  # noqa: E402
    BULLETS_PECOT_I18N,
    DIMENSOES_GLOSSARIO_I18N,
    EIXOS_EQUIDADE_REGIONAL_I18N,
    ESTRATEGIAS_SIMULADOR_I18N,
    IDIOMA_PADRAO,
    IDIOMAS,
    LEGENDA_PECOT_I18N,
    LIMITACOES_DECLARADAS_I18N,
    METRICAS_GLOSSARIO_I18N,
    NOMES_CURTOS_TRAJ_I18N,
    PAGINAS_DASHBOARD_I18N,
    RECORTES_CLINICOS_I18N,
    ROTULOS_BPS_CENARIO_I18N,
    ROTULOS_RACA_COR_I18N,
    ROTULOS_TABELA_TRAJ_I18N,
    ROTULOS_TERMOS_I18N,
    ROTULOS_TERMOS_JSON_I18N,
    TABELA_COMPARACAO_LITERATURA_I18N,
    TERMOS_GLOSSARIO_ESSENCIAIS_I18N,
    normalizar_idioma,
    obter_eixos_equidade,
    obter_estrategias_simulador,
    obter_paginas_dashboard,
    obter_recortes_clinicos,
    t,
    traduzir_cenario_bps,
    traduzir_familia_glm,
    traduzir_periodo_pareto,
    traduzir_raca_cor,
    traduzir_regiao,
    traduzir_sexo,
    traduzir_termo_econometrico,
    traduzir_termo_json,
)
from src.dashboard.queries import (  # noqa: E402
    CUBO_PATH,
    ORDEM_TRAJETORIAS,
    FiltrosCubo,
    calcular_simulacao_orcamentaria,
    carregar_dicionario,
    carregar_resultados_estatisticos,
    consultar_comparacao_dimensao,
    consultar_curva_anual_persistencia,
    consultar_pareto_distribuicao,
    consultar_proporcionalidade_uf,
    consultar_resumo_kpis,
    consultar_subgrupo_simulador,
    consultar_trajetorias,
    obter_opcoes_filtros,
)

RECORTES_CLINICOS = RECORTES_CLINICOS_I18N[IDIOMA_PADRAO]

CORES_TRAJETORIA = {
    "Persistente_Top5": "#E05252",
    "Incidente_Novo_Top5": "#D97706",
    "Transitorio_Saiu": "#38BDF8",
    "Estavel_Baixo_Custo": "#2E9E6B",
}

CORES_PECOT_ESCURO: dict[str, str] = {
    "P": "#60A5FA",
    "E": "#34D399",
    "C": "#FBBF24",
    "O": "#F87171",
    "T": "#A78BFA",
}

CORES_PECOT_CLARO: dict[str, str] = {
    "P": "#1D4ED8",
    "E": "#047857",
    "C": "#B45309",
    "O": "#B91C1C",
    "T": "#6D28D9",
}

PAGINAS_DASHBOARD: tuple[dict[str, str], ...] = PAGINAS_DASHBOARD_I18N[IDIOMA_PADRAO]


def obter_cores_pecot(modo_escuro: bool = True) -> dict[str, str]:
    """Retorna paleta PECOT adaptada ao tema escuro ou claro."""
    return dict(CORES_PECOT_ESCURO if modo_escuro else CORES_PECOT_CLARO)


def construir_html_pergunta_pecot(
    modo_escuro: bool = True,
    incluir_prefixo: bool = True,
    idioma: str = IDIOMA_PADRAO,
) -> str:
    """Constroi a pergunta de pesquisa em formato natural com destaque colorido por elemento PECOT."""
    lang = normalizar_idioma(idioma)
    cores = obter_cores_pecot(modo_escuro)
    pergunta = t(
        "pecot_pergunta_html",
        lang,
        cP=cores["P"],
        cE=cores["E"],
        cC=cores["C"],
        cO=cores["O"],
        cT=cores["T"],
    )
    if incluir_prefixo:
        prefixo = t("pecot_prefixo", lang)
        return (
            '<p style="font-size: 1.03rem; line-height: 1.55; margin-bottom: 0.65rem;">'
            f"<strong>{prefixo}</strong> {pergunta}</p>"
        )
    return f'<p style="font-size: 0.98rem; line-height: 1.55; margin-bottom: 0.55rem;">{pergunta}</p>'


def construir_html_legenda_pecot(
    modo_escuro: bool = True,
    idioma: str = IDIOMA_PADRAO,
) -> str:
    """Constroi legenda visual compacta explicando o codigo de cores PECOT."""
    lang = normalizar_idioma(idioma)
    cores = obter_cores_pecot(modo_escuro)
    fundo_pill = "rgba(255, 255, 255, 0.05)" if modo_escuro else "rgba(15, 23, 42, 0.04)"
    cor_texto_aux = "#CBD5E1" if modo_escuro else "#475569"
    itens = LEGENDA_PECOT_I18N[lang]
    badges = " ".join(
        f'<span style="display: inline-block; padding: 0.12rem 0.48rem; border-radius: 999px; '
        f'border: 1px solid {cores[letra]}; background-color: {fundo_pill}; '
        f'color: {cores[letra]}; font-size: 0.80rem; font-weight: 600; margin-right: 0.25rem; '
        f'margin-bottom: 0.2rem;">{letra}: {nome}</span>'
        for letra, nome in itens
    )
    return (
        f'<div style="margin: 0.25rem 0 0.65rem 0; line-height: 1.6;">'
        f'<span style="font-size: 0.80rem; color: {cor_texto_aux}; margin-right: 0.4rem;">'
        f'{t("pecot_codigo_cores", lang)}</span>{badges}</div>'
    )


def construir_html_bullets_pecot(
    modo_escuro: bool = True,
    idioma: str = IDIOMA_PADRAO,
) -> str:
    """Constroi os cinco bullets explicativos PECOT em linguagem acessivel e colorida."""
    lang = normalizar_idioma(idioma)
    cores = obter_cores_pecot(modo_escuro)
    itens = BULLETS_PECOT_I18N[lang]
    linhas = "".join(
        f'<li style="border-left: 3px solid {cores[letra]}; padding-left: 0.65rem; '
        f'margin-bottom: 0.52rem; font-size: 0.92rem; line-height: 1.45;">'
        f'<span style="color: {cores[letra]}; font-weight: 700;">{rotulo}:</span> {texto}</li>'
        for letra, rotulo, texto in itens
    )
    return f'<ul style="list-style: none; padding-left: 0; margin: 0.25rem 0 0 0;">{linhas}</ul>'


def construir_html_box_destaques(
    texto_md: str,
    modo_escuro: bool = True,
) -> str:
    """Renderiza caixas explicativas abaixo dos graficos com marcadores em HTML deterministico."""
    if modo_escuro:
        bg = "rgba(30, 58, 138, 0.24)"
        border = "rgba(96, 165, 250, 0.35)"
        accent = "#3B82F6"
        title_color = "#93C5FD"
        text_color = "#E2E8F0"
        strong_color = "#F8FAFC"
        code_bg = "rgba(15, 23, 42, 0.55)"
    else:
        bg = "#EFF6FF"
        border = "#BFDBFE"
        accent = "#2563EB"
        title_color = "#1E3A8A"
        text_color = "#1E293B"
        strong_color = "#0F172A"
        code_bg = "#DBEAFE"

    def _fmt_inline(raw: str) -> str:
        s = html.escape(raw, quote=True)
        s = re.sub(
            r"\*\*(.+?)\*\*",
            rf'<strong style="color: {strong_color}; font-weight: 700;">\1</strong>',
            s,
        )
        s = re.sub(
            r"`([^`]+)`",
            rf'<code style="background: {code_bg}; color: {strong_color}; padding: 0.08rem 0.32rem; border-radius: 4px; font-size: 0.86em;">\1</code>',
            s,
        )
        return s

    linhas = [ln.strip() for ln in str(texto_md).splitlines() if ln.strip()]
    titulo_linhas: list[str] = []
    itens: list[str] = []
    for ln in linhas:
        if ln.startswith(("- ", "* ")):
            itens.append(ln[2:].strip())
        elif not itens:
            if ln.startswith("**") and ln.endswith("**") and ln.count("**") == 2:
                titulo_linhas.append(ln[2:-2].strip())
            else:
                titulo_linhas.append(ln)
        else:
            itens.append(ln)

    partes: list[str] = []
    if titulo_linhas:
        titulo_html = " ".join(html.escape(t_ln, quote=True) for t_ln in titulo_linhas)
        partes.append(
            f'<div style="font-weight: 700; font-size: 0.96rem; color: {title_color}; '
            f'margin-bottom: 0.55rem; line-height: 1.35;">{titulo_html}</div>'
        )

    if itens:
        lis = []
        for idx, item in enumerate(itens):
            mb = "0" if idx == len(itens) - 1 else "0.42rem"
            lis.append(
                f'<li style="margin-bottom: {mb}; line-height: 1.48; font-size: 0.93rem; '
                f'color: {text_color};">{_fmt_inline(item)}</li>'
            )
        partes.append(
            f'<ul style="list-style-type: disc; margin: 0; padding-left: 1.25rem; '
            f'color: {text_color};">{"".join(lis)}</ul>'
        )

    return (
        f'<div class="studyathon-box-destaques" style="background: {bg}; '
        f'border: 1px solid {border}; border-left: 4px solid {accent}; '
        f'border-radius: 10px; padding: 0.9rem 1.15rem; margin: 0.35rem 0 0.85rem 0;">'
        f'{"".join(partes)}</div>'
    )


def _renderizar_box_destaques(texto_md: str, modo_escuro: bool = True) -> None:
    """Exibe caixa explicativa em formato de topicos estilizada para o tema ativo."""
    st.markdown(construir_html_box_destaques(texto_md, modo_escuro=modo_escuro), unsafe_allow_html=True)


NOMES_CURTOS_TRAJ = NOMES_CURTOS_TRAJ_I18N[IDIOMA_PADRAO]

ROTULOS_TABELA_TRAJ = ROTULOS_TABELA_TRAJ_I18N[IDIOMA_PADRAO]

ROTULOS_RACA_COR = ROTULOS_RACA_COR_I18N[IDIOMA_PADRAO]

ESTRATEGIAS_SIMULADOR = ESTRATEGIAS_SIMULADOR_I18N[IDIOMA_PADRAO]

EIXOS_EQUIDADE_REGIONAL = EIXOS_EQUIDADE_REGIONAL_I18N[IDIOMA_PADRAO]

CORES_REGIAO = {
    "Sudeste": "#3B82F6",
    "Sul": "#2E9E6B",
    "Nordeste": "#C85A17",
    "Centro-Oeste": "#E05252",
    "Norte": "#2A9D8F",
}

UFS_DESTAQUE_PROP = {
    "SP",
    "CE",
    "GO",
    "SC",
    "PE",
    "RN",
    "MS",
    "MG",
    "RJ",
    "PR",
    "RS",
    "BA",
    "DF",
    "AM",
    "AP",
}


def fmt_int(valor: int | float, idioma: str = IDIOMA_PADRAO) -> str:
    """Formata inteiro com separador de milhar conforme o idioma."""
    lang = normalizar_idioma(idioma)
    txt = f"{int(round(valor)):,}"
    return txt if lang == "en" else txt.replace(",", ".")


def fmt_pct(valor: float, casas: int = 1, idioma: str = IDIOMA_PADRAO) -> str:
    """Formata percentual com separador decimal adaptado ao idioma."""
    lang = normalizar_idioma(idioma)
    txt = f"{valor:.{casas}f}%"
    return txt if lang == "en" else txt.replace(".", ",")


def fmt_dec(valor: float, casas: int = 1, idioma: str = IDIOMA_PADRAO) -> str:
    """Formata numero decimal conforme o idioma."""
    lang = normalizar_idioma(idioma)
    txt = f"{valor:,.{casas}f}"
    if lang == "en":
        return txt
    return txt.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_brl(valor: float, casas: int = 2, idioma: str = IDIOMA_PADRAO) -> str:
    """Formata valor monetario em reais (R$)."""
    return f"R$ {fmt_dec(valor, casas, idioma=idioma)}"


def fmt_brl_sinal(valor: float, casas: int = 2, idioma: str = IDIOMA_PADRAO) -> str:
    """Formata valor monetario em reais com sinal antes de R$ (ex.: -R$ 1.974,16)."""
    sinal = "-" if valor < 0 else ""
    return f"{sinal}R$ {fmt_dec(abs(valor), casas, idioma=idioma)}"


def fmt_brl_compacto(valor: float, idioma: str = IDIOMA_PADRAO) -> str:
    """Formata grandes valores em reais de forma compacta conforme o idioma."""
    lang = normalizar_idioma(idioma)
    abs_v = abs(valor)
    sinal = "-" if valor < 0 else ""
    if abs_v >= 1_000_000_000:
        return f"{sinal}R$ {fmt_dec(abs_v / 1_000_000_000, 2, idioma=lang)} {t('compacto_bi', lang)}"
    if abs_v >= 1_000_000:
        return f"{sinal}R$ {fmt_dec(abs_v / 1_000_000, 1, idioma=lang)} {t('compacto_mi', lang)}"
    if abs_v >= 1_000:
        return f"{sinal}R$ {fmt_dec(abs_v / 1_000, 1, idioma=lang)} {t('compacto_mil', lang)}"
    return f"{sinal}R$ {fmt_dec(abs_v, 0, idioma=lang)}"


def fmt_pvalor(valor: float | None, idioma: str = IDIOMA_PADRAO) -> str:
    """Formata p-valor clinico conforme o idioma."""
    lang = normalizar_idioma(idioma)
    if valor is None:
        return t("nao_disponivel", lang)
    if valor < 0.0001:
        return "< 0.0001" if lang == "en" else "< 0,0001"
    if valor < 0.001:
        txt = f"{valor:.4f}"
        return txt if lang == "en" else txt.replace(".", ",")
    txt = f"{valor:.3f}"
    return txt if lang == "en" else txt.replace(".", ",")


def _estilo_base_plotly(fig: go.Figure, titulo: str, height: int = 380) -> go.Figure:
    """Aplica estilo limpo e de alto contraste para leitura em video."""
    fig.update_layout(
        title=dict(
            text=titulo,
            x=0.0,
            xanchor="left",
            y=0.97,
            yanchor="top",
            font=dict(size=14),
        ),
        height=height,
        margin=dict(t=64, b=92, l=55, r=24),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
        ),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=12),
    )
    fig.update_yaxes(
        automargin=True,
        showgrid=True,
        gridcolor="rgba(148,163,184,0.18)",
    )
    fig.update_xaxes(showgrid=False, automargin=True)
    return fig


def aplicar_tema_plotly(fig: go.Figure, tema_escuro: bool) -> go.Figure:
    """Adapta cores tipograficas, grades e anotacoes do grafico Plotly ao tema ativo."""
    cor_texto = "#F1F5F9" if tema_escuro else "#0F172A"
    cor_titulo = "#F8FAFC" if tema_escuro else "#0F172A"
    cor_legenda = "#E2E8F0" if tema_escuro else "#0F172A"
    cor_grid = "rgba(148,163,184,0.18)" if tema_escuro else "rgba(15,23,42,0.12)"
    cor_fundo_anot = "rgba(15,23,42,0.88)" if tema_escuro else "rgba(255,255,255,0.92)"
    cor_texto_anot = "#F8FAFC" if tema_escuro else "#0F172A"

    fig.update_layout(
        font=dict(color=cor_texto),
        title_font=dict(color=cor_titulo),
        legend_font=dict(color=cor_legenda),
    )
    fig.update_xaxes(
        tickfont=dict(color=cor_texto),
        title_font=dict(color=cor_texto),
        gridcolor=cor_grid,
    )
    fig.update_yaxes(
        tickfont=dict(color=cor_texto),
        title_font=dict(color=cor_texto),
        gridcolor=cor_grid,
    )

    if fig.layout.annotations:
        for ann in fig.layout.annotations:
            if ann.font is not None:
                ann.font.color = cor_texto_anot
            else:
                ann.font = dict(color=cor_texto_anot)
            if ann.bgcolor is not None:
                ann.bgcolor = cor_fundo_anot
            elif ann.text:
                ann.bgcolor = cor_fundo_anot

    return fig


def _construir_css_tema_claro() -> str:
    """Retorna o bloco CSS completo para o modo claro compativel com Streamlit 1.68+."""
    return """
        <style>
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
        }
        [data-testid="stHeader"] {
            background-color: rgba(248, 250, 252, 0.95);
            color: #0F172A;
        }
        [data-testid="stHeader"] button,
        [data-testid="stHeader"] svg {
            color: #0F172A !important;
            fill: #0F172A !important;
        }
        [data-testid="stSidebar"] {
            background-color: #F1F5F9;
            color: #0F172A;
            border-right: 1px solid #CBD5E1;
        }
        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp p, .stApp li, .stApp label,
        [data-testid="stMarkdownContainer"],
        [data-testid="stWidgetLabel"] p {
            color: #0F172A;
        }
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #475569 !important;
        }
        hr {
            border-color: #CBD5E1 !important;
        }
        [data-testid="stMetric"],
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-radius: 0.5rem;
        }
        [data-testid="stMetric"] {
            padding: 0.75rem 0.9rem;
        }
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p,
        [data-testid="stMetricLabel"] label,
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] div {
            color: #0F172A !important;
        }
        [data-testid="stMetricDelta"],
        [data-testid="stMetricDelta"] > div {
            background-color: #EEF2FF !important;
            color: #1E3A8A !important;
            border: 1px solid #C7D2FE !important;
            border-radius: 8px !important;
            padding: 3px 8px !important;
        }
        [data-testid="stMetricDelta"] > div {
            border: none !important;
            padding: 0 !important;
        }
        [data-testid="stMetricDelta"] span,
        [data-testid="stMetricDelta"] div {
            color: #1E3A8A !important;
        }
        [data-testid="stMetricDelta"] svg {
            fill: #1E3A8A !important;
            color: #1E3A8A !important;
        }
        [data-testid="stAlert"] {
            background-color: transparent !important;
            border: none !important;
        }
        [data-testid="stAlertContainer"],
        .stAlertContainer,
        [data-testid="stAlert"] > div {
            background-color: #EFF6FF !important;
            border: 1px solid #93C5FD !important;
            border-radius: 0.5rem !important;
            color: #0F172A !important;
        }
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
            background-color: #EFF6FF !important;
            border-color: #93C5FD !important;
            color: #0F172A !important;
        }
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
            background-color: #FFFBEB !important;
            border-color: #FCD34D !important;
            color: #78350F !important;
        }
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
            background-color: #ECFDF5 !important;
            border-color: #6EE7B7 !important;
            color: #065F46 !important;
        }
        [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
            background-color: #FEF2F2 !important;
            border-color: #FCA5A5 !important;
            color: #991B1B !important;
        }
        [data-testid="stAlertContainer"] p,
        [data-testid="stAlertContainer"] li,
        [data-testid="stAlertContainer"] span,
        [data-testid="stAlertContainer"] strong,
        [data-testid="stAlertContainer"] div,
        [data-testid="stAlertContainer"] a,
        [data-testid="stAlertContainer"] code,
        .stAlertContainer p,
        .stAlertContainer li,
        .stAlertContainer span,
        .stAlertContainer strong,
        .stAlertContainer div,
        .stAlertContainer a,
        .stAlertContainer code {
            color: inherit !important;
        }
        [data-testid="stAlertContainer"] svg,
        .stAlertContainer svg {
            fill: currentColor !important;
            color: inherit !important;
        }
        .studyathon-box-destaques li::marker {
            color: #2563EB;
        }
        [data-testid="stExpander"],
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] summary,
        [data-testid="stExpanderDetails"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stExpander"] {
            border: 1px solid #CBD5E1 !important;
            border-radius: 0.5rem;
        }
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary p {
            color: #0F172A !important;
        }
        [data-testid="stExpander"] svg {
            fill: #334155 !important;
            color: #334155 !important;
        }
        [role="tablist"] {
            border-bottom: 1px solid #CBD5E1;
        }
        [role="tab"] {
            color: #475569 !important;
        }
        [role="tab"][aria-selected="true"] {
            color: #1D4ED8 !important;
            border-bottom-color: #2563EB !important;
        }
        [data-testid="stMultiSelect"] div:has(> [data-testid="stMultiSelectTagsContainer"]),
        [data-testid="stSelectbox"] div:has(> input),
        [data-testid="stTextInputRootElement"],
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div {
            background-color: #FFFFFF !important;
            border-color: #94A3B8 !important;
            color: #0F172A !important;
        }
        [data-testid="stMultiSelect"] div:has(> [data-testid="stMultiSelectTagsContainer"])[data-focus-within],
        [data-testid="stSelectbox"] div:has(> input)[data-focus-within],
        [data-testid="stTextInputRootElement"]:focus-within,
        [data-testid="stTextInputRootElement"][data-focus-within] {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 1px #2563EB !important;
        }
        [data-testid="stMultiSelectTagsContainer"],
        [data-testid="stMultiSelect"] input,
        [data-testid="stSelectbox"] input,
        [data-testid="stTextInputField"],
        [data-baseweb="select"] input,
        [data-baseweb="input"] input {
            background-color: transparent !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            caret-color: #0F172A !important;
        }
        [data-testid="stMultiSelect"] input::placeholder,
        [data-testid="stSelectbox"] input::placeholder,
        [data-testid="stTextInputField"]::placeholder,
        input::placeholder {
            color: #64748B !important;
            -webkit-text-fill-color: #64748B !important;
            opacity: 1 !important;
        }
        [data-testid="stMultiSelect"] button:not([aria-label^="Remove"]),
        [data-testid="stSelectbox"] button,
        [data-testid="stTextInputClearButton"] {
            background-color: transparent !important;
            color: #334155 !important;
            border: none !important;
        }
        [data-testid="stMultiSelect"] button:not([aria-label^="Remove"]) svg,
        [data-testid="stSelectbox"] button svg,
        [data-testid="stTextInputClearButton"] svg,
        [data-testid="stSelectboxIcon"] svg,
        [data-testid="stTextInputIcon"] svg,
        [data-baseweb="select"] svg {
            color: #334155 !important;
            fill: #334155 !important;
        }
        [data-testid="stMultiSelect"] [data-tag],
        [data-baseweb="tag"] {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            border: none !important;
        }
        [data-testid="stMultiSelect"] [data-tag] span,
        [data-testid="stMultiSelect"] [data-tag] button,
        [data-testid="stMultiSelect"] [data-tag] svg,
        [data-baseweb="tag"] span,
        [data-baseweb="tag"] button,
        [data-baseweb="tag"] svg {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
            background-color: transparent !important;
        }
        [data-testid="stMultiSelectDropdown"],
        [data-testid="stSelectboxVirtualDropdown"],
        [data-testid="stMultiSelectDropdown"] [role="listbox"],
        [data-testid="stSelectboxVirtualDropdown"] [role="listbox"],
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [data-baseweb="menu"],
        ul[role="listbox"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border-color: #CBD5E1 !important;
        }
        [data-testid="stMultiSelectDropdown"],
        [data-testid="stSelectboxVirtualDropdown"] {
            border: 1px solid #CBD5E1 !important;
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.14) !important;
        }
        [data-testid="stMultiSelectDropdown"] [role="option"],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"],
        li[role="option"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stMultiSelectDropdown"] [role="option"]:hover,
        [data-testid="stMultiSelectDropdown"] [role="option"][data-hovered],
        [data-testid="stMultiSelectDropdown"] [role="option"][data-focused],
        [data-testid="stMultiSelectDropdown"] [role="option"][aria-selected="true"],
        [data-testid="stMultiSelectDropdown"] [role="option"]:hover [data-item-hl],
        [data-testid="stMultiSelectDropdown"] [role="option"][data-hovered] [data-item-hl],
        [data-testid="stMultiSelectDropdown"] [role="option"][data-focused] [data-item-hl],
        [data-testid="stMultiSelectDropdown"] [role="option"][aria-selected="true"] [data-item-hl],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover,
        [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-hovered],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover [data-item-hl],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-hovered] [data-item-hl],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused] [data-item-hl],
        [data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] [data-item-hl],
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {
            background-color: #EFF6FF !important;
            color: #1D4ED8 !important;
        }
        [data-testid="stRadioOption"] > div > div:first-child,
        [data-baseweb="radio"] > div:first-child {
            background-color: #FFFFFF !important;
            border: 1.5px solid #64748B !important;
        }
        [data-testid="stRadioOption"] > div > div:first-child > div {
            background-color: transparent !important;
        }
        [data-testid="stRadioOption"][data-selected] > div > div:first-child,
        [data-testid="stRadioOption"]:has(input:checked) > div > div:first-child,
        [data-baseweb="radio"]:has(input:checked) > div:first-child {
            background-color: #2563EB !important;
            border-color: #2563EB !important;
        }
        [data-testid="stRadioOption"][data-selected] > div > div:first-child > div,
        [data-testid="stRadioOption"]:has(input:checked) > div > div:first-child > div,
        [data-baseweb="radio"]:has(input:checked) > div:first-child > div {
            background-color: #FFFFFF !important;
        }
        [data-testid="stCheckbox"] label:has(input[role="switch"]) > div:first-of-type,
        [data-testid="stCheckbox"] label > div:first-of-type:has(> div),
        [data-baseweb="checkbox"]:has(> div:first-child > div) > div:first-child {
            background-color: #CBD5E1 !important;
            border: 1px solid #94A3B8 !important;
        }
        [data-testid="stCheckbox"] label[data-selected]:has(input[role="switch"]) > div:first-of-type,
        [data-testid="stCheckbox"] label:has(input[role="switch"]:checked) > div:first-of-type,
        [data-testid="stCheckbox"] label[data-selected] > div:first-of-type:has(> div),
        [data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type:has(> div),
        [data-baseweb="checkbox"]:has(> div:first-child > div):has(input:checked) > div:first-child {
            background-color: #2563EB !important;
            border-color: #2563EB !important;
        }
        [data-testid="stCheckbox"] label:has(input[role="switch"]) > div:first-of-type > div,
        [data-testid="stCheckbox"] label > div:first-of-type:has(> div) > div,
        [data-baseweb="checkbox"]:has(> div:first-child > div) > div:first-child > div {
            background-color: #FFFFFF !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.25) !important;
        }
        [data-testid="stCheckbox"] label:not(:has(input[role="switch"])) > div:first-of-type,
        [data-testid="stCheckbox"] [data-baseweb="checkbox"] > span:first-child {
            background-color: #FFFFFF !important;
            border: 1.5px solid #64748B !important;
        }
        [data-testid="stCheckbox"] label[data-selected]:not(:has(input[role="switch"])) > div:first-of-type,
        [data-testid="stCheckbox"] label:not(:has(input[role="switch"])):has(input:checked) > div:first-of-type,
        [data-testid="stCheckbox"] [data-baseweb="checkbox"]:has(input:checked) > span:first-child {
            background-color: #2563EB !important;
            border-color: #2563EB !important;
        }
        [data-testid="stCheckbox"] label:not(:has(input[role="switch"])) > div:first-of-type svg {
            stroke: #FFFFFF !important;
            color: #FFFFFF !important;
        }
        button[kind="primary"],
        button[data-testid="stBaseButton-primary"],
        button[data-testid="baseButton-primary"],
        [data-testid="stDownloadButton"] button[kind="primary"],
        [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"],
        [data-testid="stDownloadButton"] button[data-testid="baseButton-primary"] {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            border: 1px solid #1D4ED8 !important;
        }
        button[kind="primary"] p,
        button[kind="primary"] span,
        button[data-testid="stBaseButton-primary"] p,
        button[data-testid="stBaseButton-primary"] span,
        button[data-testid="baseButton-primary"] p,
        button[data-testid="baseButton-primary"] span,
        [data-testid="stDownloadButton"] button[kind="primary"] p,
        [data-testid="stDownloadButton"] button[kind="primary"] span,
        [data-testid="stDownloadButton"] button[kind="primary"] svg,
        [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"] p,
        [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"] span,
        [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"] svg,
        [data-testid="stDownloadButton"] button[data-testid="baseButton-primary"] p,
        [data-testid="stDownloadButton"] button[data-testid="baseButton-primary"] span,
        [data-testid="stDownloadButton"] button[data-testid="baseButton-primary"] svg {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }
        button[kind="secondary"],
        button[data-testid="stBaseButton-secondary"],
        [data-testid="baseButton-secondary"],
        [data-testid="stDownloadButton"] button[kind="secondary"],
        [data-testid="stDownloadButton"] button[data-testid="stBaseButton-secondary"],
        [data-testid="stDownloadButton"] button[data-testid="baseButton-secondary"],
        [data-testid="stPopover"] button {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
        }
        [data-testid="stPopover"] button p,
        [data-testid="stPopover"] button span,
        [data-testid="stPopover"] button svg {
            color: #0F172A !important;
            fill: #0F172A !important;
        }
        [data-testid="stPopoverBody"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 0.5rem;
        }
        [data-testid="stPopoverBody"] p,
        [data-testid="stPopoverBody"] label,
        [data-testid="stPopoverBody"] span {
            color: #0F172A !important;
        }
        [data-testid="stPopoverBody"] [data-testid="stCaptionContainer"] p {
            color: #475569 !important;
        }
        [data-testid="stSlider"] p,
        [data-testid="stSlider"] span,
        [data-testid="stThumbValue"],
        [data-testid="stTickBarMin"],
        [data-testid="stTickBarMax"] {
            color: #0F172A !important;
        }
        [data-testid="stDataFrame"] {
            filter: invert(0.92) hue-rotate(180deg);
            border: 1px solid #CBD5E1;
            border-radius: 0.5rem;
        }
        [data-testid="stTooltipIcon"],
        [data-testid="stTooltipIcon"] svg {
            color: #475569 !important;
            fill: #475569 !important;
        }
        [data-testid="stTooltipContent"],
        [data-baseweb="tooltip"] > div {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 8px !important;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.14) !important;
        }
        [data-testid="stTooltipContent"] p,
        [data-testid="stTooltipContent"] span,
        [data-testid="stTooltipContent"] div,
        [data-testid="stTooltipContent"] code,
        [data-testid="stTooltipContent"] strong,
        [data-baseweb="tooltip"] p,
        [data-baseweb="tooltip"] span,
        [data-baseweb="tooltip"] div,
        [data-baseweb="tooltip"] code,
        [data-baseweb="tooltip"] strong {
            background-color: transparent !important;
            color: #0F172A !important;
        }
        </style>
        """


def _aplicar_css_tema_claro() -> None:
    """Injeta CSS limpo para leitura em modo claro mantendo o config base escuro."""
    st.markdown(_construir_css_tema_claro(), unsafe_allow_html=True)


def obter_indice_pagina(chave: str) -> int:
    """Retorna o indice (0 a 5) da pagina correspondente a chave informada."""
    for idx, pagina in enumerate(PAGINAS_DASHBOARD):
        if pagina["chave"] == chave:
            return idx
    return 0


def navegar_para_pagina(chave: str) -> None:
    """Atualiza a pagina ativa no estado da sessao com validacao de chave."""
    chaves_validas = {pagina["chave"] for pagina in PAGINAS_DASHBOARD}
    st.session_state["pagina_ativa"] = chave if chave in chaves_validas else "visao_geral"


def _construir_css_navegacao(modo_escuro: bool) -> str:
    """Gera CSS para a barra de navegacao superior e inferior adaptado ao tema."""
    if modo_escuro:
        sec_bg = "linear-gradient(180deg, #1E2E4A 0%, #152238 100%)"
        sec_border = "#38507A"
        sec_text = "#E2E8F0"
        sec_shadow = "0 2px 8px rgba(2, 6, 23, 0.35)"
        sec_hover_bg = "linear-gradient(180deg, #253A5E 0%, #1B2C4A 100%)"
        sec_hover_border = "#60A5FA"
        sec_hover_text = "#FFFFFF"
        sec_hover_shadow = "0 8px 18px rgba(59, 130, 246, 0.25)"
    else:
        sec_bg = "linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%)"
        sec_border = "#94A3B8"
        sec_text = "#0F172A"
        sec_shadow = "0 2px 6px rgba(15, 23, 42, 0.08)"
        sec_hover_bg = "linear-gradient(180deg, #EFF6FF 0%, #DBEAFE 100%)"
        sec_hover_border = "#2563EB"
        sec_hover_text = "#1D4ED8"
        sec_hover_shadow = "0 8px 18px rgba(37, 99, 235, 0.18)"

    base_sel = '[data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] [data-testid="stButton"] button'
    prim_sels = (
        f'{base_sel}[kind="primary"],\n'
        f'{base_sel}[data-testid="stBaseButton-primary"],\n'
        f'{base_sel}[data-testid="baseButton-primary"]'
    )
    prim_hover_sels = (
        f'{base_sel}[kind="primary"]:hover,\n'
        f'{base_sel}[data-testid="stBaseButton-primary"]:hover,\n'
        f'{base_sel}[data-testid="baseButton-primary"]:hover'
    )
    prim_text_sels = (
        f'{base_sel}[kind="primary"] p,\n'
        f'{base_sel}[kind="primary"] span,\n'
        f'{base_sel}[data-testid="stBaseButton-primary"] p,\n'
        f'{base_sel}[data-testid="stBaseButton-primary"] span,\n'
        f'{base_sel}[data-testid="baseButton-primary"] p,\n'
        f'{base_sel}[data-testid="baseButton-primary"] span'
    )
    sec_sels = (
        f'{base_sel}[kind="secondary"],\n'
        f'{base_sel}[data-testid="stBaseButton-secondary"],\n'
        f'{base_sel}[data-testid="baseButton-secondary"]'
    )
    sec_hover_sels = (
        f'{base_sel}[kind="secondary"]:hover,\n'
        f'{base_sel}[data-testid="stBaseButton-secondary"]:hover,\n'
        f'{base_sel}[data-testid="baseButton-secondary"]:hover'
    )
    sec_text_sels = (
        f'{base_sel}[kind="secondary"] p,\n'
        f'{base_sel}[kind="secondary"] span,\n'
        f'{base_sel}[data-testid="stBaseButton-secondary"] p,\n'
        f'{base_sel}[data-testid="stBaseButton-secondary"] span,\n'
        f'{base_sel}[data-testid="baseButton-secondary"] p,\n'
        f'{base_sel}[data-testid="baseButton-secondary"] span'
    )
    sec_hover_text_sels = (
        f'{base_sel}[kind="secondary"]:hover p,\n'
        f'{base_sel}[kind="secondary"]:hover span,\n'
        f'{base_sel}[data-testid="stBaseButton-secondary"]:hover p,\n'
        f'{base_sel}[data-testid="stBaseButton-secondary"]:hover span,\n'
        f'{base_sel}[data-testid="baseButton-secondary"]:hover p,\n'
        f'{base_sel}[data-testid="baseButton-secondary"]:hover span'
    )

    return f"""
    <style>
    {base_sel} {{
        border-radius: 14px !important;
        min-height: 54px !important;
        font-weight: 700 !important;
        font-size: 0.96rem !important;
        letter-spacing: 0.01em !important;
        transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s ease, background 0.18s ease, border-color 0.18s ease !important;
        padding: 0.5rem 0.85rem !important;
    }}
    {prim_sels} {{
        background: linear-gradient(135deg, #1D4ED8 0%, #2563EB 55%, #0284C7 100%) !important;
        border: 2px solid #60A5FA !important;
        color: #FFFFFF !important;
        box-shadow: 0 8px 20px rgba(37, 99, 235, 0.38) !important;
        transform: translateY(-2px) !important;
    }}
    {prim_hover_sels} {{
        filter: brightness(1.06) !important;
        border-color: #93C5FD !important;
        color: #FFFFFF !important;
        box-shadow: 0 10px 24px rgba(37, 99, 235, 0.45) !important;
        transform: translateY(-3px) !important;
    }}
    {prim_text_sels} {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }}
    {sec_sels} {{
        background: {sec_bg} !important;
        border: 1.5px solid {sec_border} !important;
        color: {sec_text} !important;
        box-shadow: {sec_shadow} !important;
    }}
    {sec_hover_sels} {{
        background: {sec_hover_bg} !important;
        border-color: {sec_hover_border} !important;
        color: {sec_hover_text} !important;
        transform: translateY(-3px) !important;
        box-shadow: {sec_hover_shadow} !important;
    }}
    {sec_text_sels} {{
        color: {sec_text} !important;
        font-weight: 700 !important;
    }}
    {sec_hover_text_sels} {{
        color: {sec_hover_text} !important;
    }}
    {base_sel}:active {{
        transform: translateY(0px) scale(0.98) !important;
    }}
    {base_sel}:disabled {{
        opacity: 0.45 !important;
        cursor: not-allowed !important;
        transform: none !important;
        box-shadow: none !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stImage"] img {{
        border-radius: 8px !important;
        border: 1px solid {("#334155" if modo_escuro else "#CBD5E1")} !important;
        box-shadow: {("0 6px 18px rgba(2, 6, 23, 0.45)" if modo_escuro else "0 6px 18px rgba(15, 23, 42, 0.12)")} !important;
    }}
    </style>
    """


def _aplicar_css_navegacao(modo_escuro: bool) -> None:
    """Injeta o CSS da barra de navegacao por botoes de pagina."""
    st.markdown(_construir_css_navegacao(modo_escuro), unsafe_allow_html=True)


def _renderizar_navegacao_inferior(idx_pagina: int, idioma: str = IDIOMA_PADRAO) -> None:
    """Renderiza barra inferior com botoes Anterior e Proxima para navegar entre paginas."""
    lang = normalizar_idioma(idioma)
    paginas = obter_paginas_dashboard(lang)
    st.divider()
    col_ant, col_centro, col_prox = st.columns([1, 2, 1])
    total_paginas = len(paginas)
    with col_ant:
        if idx_pagina > 0:
            pag_ant = paginas[idx_pagina - 1]
            if st.button(
                t("nav_anterior_prefixo", lang, rotulo=pag_ant["rotulo"]),
                key=f"nav_prev_{pag_ant['chave']}",
                type="secondary",
                use_container_width=True,
                help=t("nav_anterior_help", lang, titulo=pag_ant["titulo"]),
            ):
                navegar_para_pagina(pag_ant["chave"])
                st.rerun()
        else:
            st.button(
                t("nav_anterior_btn", lang),
                key="nav_prev_disabled",
                type="secondary",
                use_container_width=True,
                disabled=True,
            )
    with col_centro:
        st.caption(
            t("nav_pagina_de", lang, idx=idx_pagina + 1, total=total_paginas, rotulo=paginas[idx_pagina]["rotulo"])
        )
    with col_prox:
        if idx_pagina < total_paginas - 1:
            pag_prox = paginas[idx_pagina + 1]
            if st.button(
                t("nav_proxima_prefixo", lang, rotulo=pag_prox["rotulo"]),
                key=f"nav_next_{pag_prox['chave']}",
                type="primary",
                use_container_width=True,
                help=t("nav_proxima_help", lang, titulo=pag_prox["titulo"]),
            ):
                navegar_para_pagina(pag_prox["chave"])
                st.rerun()
        else:
            st.button(
                t("nav_proxima_btn", lang),
                key="nav_next_disabled",
                type="secondary",
                use_container_width=True,
                disabled=True,
            )


def construir_grafico_pareto(
    df_pareto: pd.DataFrame,
    titulo_recorte: str,
    regiao_label: str,
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Cria curva cumulativa de concentracao Pareto (2022-2023 vs. 2024-2025)."""
    lang = normalizar_idioma(idioma)
    fig = go.Figure()
    if df_pareto.empty:
        return _estilo_base_plotly(fig, t("grafico_pareto_vazio", lang))

    cores_periodo = {
        "2022-2023 (Linha de Base)": "#3B82F6",
        "2024-2025 (Seguimento)": "#C85A17",
    }

    for periodo, sub in df_pareto.groupby("periodo"):
        sub_ord = sub.sort_values("pct_populacao")
        x_vals = [0] + sub_ord["pct_populacao"].tolist()
        y_vals = [0.0] + sub_ord["pct_gasto_acumulado"].tolist()
        periodo_bruto = str(periodo)
        nome_periodo = traduzir_periodo_pareto(periodo_bruto, lang)
        fig.add_trace(
            go.Scatter(
                x=x_vals,
                y=y_vals,
                mode="lines+markers",
                name=nome_periodo,
                line=dict(color=cores_periodo.get(periodo_bruto, "#333333"), width=3),
                marker=dict(size=6),
                hovertemplate=t("grafico_pareto_hover", lang, periodo=nome_periodo),
            )
        )

    fig.add_trace(
        go.Scatter(
            x=[0, 100],
            y=[0, 100],
            mode="lines",
            name=t("grafico_pareto_igualdade", lang),
            line=dict(color="#94A3B8", width=1.5, dash="dash"),
            hoverinfo="skip",
        )
    )
    fig.add_vline(x=5, line_width=1.5, line_dash="dot", line_color="#E05252")

    top5_seg = df_pareto[
        (df_pareto["periodo"] == "2024-2025 (Seguimento)") & (df_pareto["pct_populacao"] == 5)
    ]
    if not top5_seg.empty:
        y_top5 = float(top5_seg.iloc[0]["pct_gasto_acumulado"])
        fig.add_annotation(
            x=5,
            y=y_top5,
            text=t("grafico_pareto_anot_top5", lang, pct=fmt_pct(y_top5, idioma=lang)),
            showarrow=True,
            arrowhead=2,
            ax=60,
            ay=24,
            bgcolor="rgba(15, 23, 42, 0.88)",
            bordercolor="#F87171",
            font=dict(color="#F8FAFC", size=11),
        )

    fig.update_xaxes(title_text=t("grafico_pareto_eixo_x", lang), range=[0, 100])
    fig.update_yaxes(title_text=t("grafico_pareto_eixo_y", lang), range=[0, 105])
    fig = _estilo_base_plotly(
        fig,
        t("grafico_pareto_titulo", lang, recorte=titulo_recorte, regiao=traduzir_regiao(regiao_label, lang)),
    )
    fig.update_layout(margin=dict(t=68, b=95, l=55, r=25))
    return fig


def construir_grafico_composicao_sih_sia(
    df_traj: pd.DataFrame,
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Cria grafico empilhado da composicao hospitalar (SIH) vs. ambulatorial (SIA) por trajetoria."""
    lang = normalizar_idioma(idioma)
    if df_traj.empty:
        return _estilo_base_plotly(go.Figure(), t("grafico_comp_vazio", lang))

    nomes_curtos = NOMES_CURTOS_TRAJ_I18N[lang]
    df_plot = df_traj.copy()
    df_plot["nome_traj"] = df_plot["trajetoria_cv"].map(lambda k: nomes_curtos.get(k, k))
    df_plot["sih_mi"] = df_plot["soma_gasto_sih_out"] / 1_000_000.0
    df_plot["sia_mi"] = df_plot["soma_gasto_sia_out"] / 1_000_000.0

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=t("grafico_comp_sih_nome", lang),
            x=df_plot["nome_traj"],
            y=df_plot["sih_mi"],
            marker_color="#3B82F6",
            text=df_plot["pct_sih_out"].map(lambda v: t("grafico_comp_sih_txt", lang, pct=fmt_pct(v, idioma=lang))),
            textposition="inside",
            customdata=df_plot[["soma_gasto_sih_out", "n_pacientes"]],
            hovertemplate=t("grafico_comp_sih_hover", lang),
        )
    )
    fig.add_trace(
        go.Bar(
            name=t("grafico_comp_sia_nome", lang),
            x=df_plot["nome_traj"],
            y=df_plot["sia_mi"],
            marker_color="#2A9D8F",
            text=df_plot["pct_sia_out"].map(
                lambda v: t("grafico_comp_sia_txt", lang, pct=fmt_pct(v, idioma=lang)) if v >= 8 else ""
            ),
            textposition="inside",
            customdata=df_plot[["soma_gasto_sia_out", "n_pacientes"]],
            hovertemplate=t("grafico_comp_sia_hover", lang),
        )
    )
    fig = _estilo_base_plotly(fig, t("grafico_comp_titulo", lang))
    fig.update_layout(
        barmode="stack",
        margin=dict(t=64, b=96, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text=t("grafico_comp_eixo_y", lang))
    fig.update_xaxes(title_text=t("grafico_comp_eixo_x", lang))
    return fig


def construir_grafico_trajetorias_gasto(
    df_traj: pd.DataFrame,
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Compara gasto medio por paciente na linha de base vs. seguimento (regressao a media)."""
    lang = normalizar_idioma(idioma)
    if df_traj.empty:
        return _estilo_base_plotly(go.Figure(), t("grafico_traj_gasto_vazio", lang))

    nomes_curtos = NOMES_CURTOS_TRAJ_I18N[lang]
    df_plot = df_traj.copy()
    df_plot["nome_traj"] = df_plot["trajetoria_cv"].map(lambda k: nomes_curtos.get(k, k))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=t("grafico_traj_gasto_base", lang),
            x=df_plot["nome_traj"],
            y=df_plot["gasto_medio_base_cv"],
            marker_color="#94A3B8",
            text=df_plot["gasto_medio_base_cv"].map(lambda v: fmt_brl_compacto(v, idioma=lang)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_pacientes"]],
            hovertemplate=t("grafico_traj_gasto_base_hover", lang),
        )
    )
    fig.add_trace(
        go.Bar(
            name=t("grafico_traj_gasto_seg", lang),
            x=df_plot["nome_traj"],
            y=df_plot["gasto_medio_out_cv"],
            marker_color="#C85A17",
            text=df_plot["gasto_medio_out_cv"].map(lambda v: fmt_brl_compacto(v, idioma=lang)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_pacientes", "mediana_gasto_cv_out"]],
            hovertemplate=t("grafico_traj_gasto_seg_hover", lang),
        )
    )
    max_y = max(
        float(df_plot["gasto_medio_base_cv"].max()),
        float(df_plot["gasto_medio_out_cv"].max()),
        500.0,
    )
    fig = _estilo_base_plotly(fig, t("grafico_traj_gasto_titulo", lang))
    fig.update_layout(
        barmode="group",
        margin=dict(t=64, b=96, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text=t("grafico_traj_gasto_eixo_y", lang), range=[0, max_y * 1.18])
    fig.update_xaxes(title_text=t("grafico_traj_gasto_eixo_x", lang))
    return fig


def construir_grafico_trajetorias_mortalidade(
    df_traj: pd.DataFrame,
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Mostra mortalidade intra-hospitalar CV (%) e internacoes por paciente nas 4 trajetorias."""
    lang = normalizar_idioma(idioma)
    if df_traj.empty:
        return _estilo_base_plotly(go.Figure(), t("grafico_traj_mort_vazio", lang))

    nomes_curtos = NOMES_CURTOS_TRAJ_I18N[lang]
    df_plot = df_traj.copy()
    df_plot["nome_traj"] = df_plot["trajetoria_cv"].map(lambda k: nomes_curtos.get(k, k))
    cores = [CORES_TRAJETORIA.get(t_key, "#3B82F6") for t_key in df_plot["trajetoria_cv"]]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df_plot["nome_traj"],
            y=df_plot["taxa_mortalidade_cv_pct"],
            marker_color=cores,
            text=df_plot.apply(
                lambda r: f"{fmt_pct(r['taxa_mortalidade_cv_pct'], idioma=lang)} ({fmt_int(r['n_obitos_cv_2425'], idioma=lang)})",
                axis=1,
            ),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_obitos_cv_2425", "n_pacientes", "int_por_paciente"]],
            hovertemplate=t("grafico_traj_mort_hover", lang),
        )
    )
    max_y = max(float(df_plot["taxa_mortalidade_cv_pct"].max()), 5.0)
    fig.update_yaxes(title_text=t("grafico_traj_mort_eixo_y", lang), range=[0, max_y * 1.22])
    fig.update_xaxes(title_text=t("grafico_traj_mort_eixo_x", lang))
    return _estilo_base_plotly(fig, t("grafico_traj_mort_titulo", lang))


def construir_grafico_serie_anual(
    df_anual: pd.DataFrame,
    titulo_recorte: str,
    regiao_label: str,
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Plota serie anual 2022-2025 de concentracao Pareto e persistencia ano a ano."""
    lang = normalizar_idioma(idioma)
    fig = go.Figure()
    if df_anual.empty:
        return _estilo_base_plotly(fig, t("grafico_anual_vazio", lang))

    df_plot = df_anual.sort_values("ano").copy()
    anos_str = df_plot["ano"].astype(str).tolist()

    fig.add_trace(
        go.Scatter(
            x=anos_str,
            y=df_plot["share_top10_pct"],
            mode="lines+markers",
            name=t("grafico_anual_top10", lang),
            line=dict(color="#94A3B8", width=2, dash="dot"),
            marker=dict(size=7),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=anos_str,
            y=df_plot["share_top5_pct"],
            mode="lines+markers+text",
            name=t("grafico_anual_top5", lang),
            line=dict(color="#3B82F6", width=3),
            marker=dict(size=8),
            text=df_plot["share_top5_pct"].map(lambda v: fmt_pct(v, 1, idioma=lang)),
            textposition="top center",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=anos_str,
            y=df_plot["share_top1_pct"],
            mode="lines+markers",
            name=t("grafico_anual_top1", lang),
            line=dict(color="#C85A17", width=2.5),
            marker=dict(size=7),
        )
    )

    df_pers = df_plot.dropna(subset=["taxa_persistencia_prox_ano_pct"]).copy()
    if not df_pers.empty:
        df_pers["transicao_lbl"] = df_pers["ano"].astype(str)
        fig.add_trace(
            go.Bar(
                x=df_pers["transicao_lbl"],
                y=df_pers["taxa_persistencia_prox_ano_pct"],
                name=t("grafico_anual_pers", lang),
                marker_color="rgba(158, 42, 43, 0.72)",
                text=df_pers["taxa_persistencia_prox_ano_pct"].map(lambda v: fmt_pct(v, 1, idioma=lang)),
                textposition="outside",
                hovertemplate=t("grafico_anual_pers_hover", lang),
            )
        )

    fig = _estilo_base_plotly(
        fig,
        t("grafico_anual_titulo", lang, recorte=titulo_recorte, regiao=traduzir_regiao(regiao_label, lang)),
    )
    fig.update_layout(
        margin=dict(t=64, b=104, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text=t("grafico_anual_eixo_y", lang), range=[0, 112])
    fig.update_xaxes(title_text=t("grafico_anual_eixo_x", lang))
    return fig


def construir_grafico_equidade_ceaf(
    df_dim: pd.DataFrame,
    dimensao: str,
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Compara entrada incidente no Top 5% e mortalidade CV por regiao, raca/cor ou CEAF."""
    lang = normalizar_idioma(idioma)
    if df_dim.empty:
        return _estilo_base_plotly(go.Figure(), t("grafico_eq_vazio", lang))

    df_plot = df_dim.copy()
    if dimensao == "base_ceaf_qualquer_cv":
        df_plot["eixo_lbl"] = df_plot[dimensao].map(
            {0: t("grafico_eq_ceaf_0", lang), 1: t("grafico_eq_ceaf_1", lang)}
        )
    elif dimensao == "base_upa_frequente_3p":
        df_plot["eixo_lbl"] = df_plot[dimensao].map(
            {0: t("grafico_eq_upa_0", lang), 1: t("grafico_eq_upa_1", lang)}
        )
    elif dimensao == "raca_cor":
        df_plot["eixo_lbl"] = df_plot[dimensao].astype(str).map(
            lambda k: traduzir_raca_cor(k, lang)
        )
    elif dimensao == "regiao_res":
        df_plot["eixo_lbl"] = df_plot[dimensao].astype(str).map(
            lambda k: traduzir_regiao(k, lang)
        )
    else:
        df_plot["eixo_lbl"] = df_plot[dimensao].astype(str)

    eixos = obter_eixos_equidade(lang)
    eixo_titulo = eixos.get(dimensao, dimensao)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=t("grafico_eq_inc", lang),
            x=df_plot["eixo_lbl"],
            y=df_plot["taxa_incidente_pct"],
            marker_color="#D97706",
            text=df_plot["taxa_incidente_pct"].map(lambda v: fmt_pct(v, 1, idioma=lang)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_incidentes", "n_nao_top5_base"]],
            hovertemplate=t("grafico_eq_inc_hover", lang),
        )
    )
    fig.add_trace(
        go.Bar(
            name=t("grafico_eq_mort", lang),
            x=df_plot["eixo_lbl"],
            y=df_plot["taxa_mortalidade_cv_pct"],
            marker_color="#3B82F6",
            text=df_plot["taxa_mortalidade_cv_pct"].map(lambda v: fmt_pct(v, 1, idioma=lang)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_obitos_cv_2425", "n_pacientes"]],
            hovertemplate=t("grafico_eq_mort_hover", lang),
        )
    )
    max_y = max(
        float(df_plot["taxa_incidente_pct"].max()),
        float(df_plot["taxa_mortalidade_cv_pct"].max()),
        5.0,
    )
    fig = _estilo_base_plotly(
        fig,
        t("grafico_eq_titulo", lang, eixo=eixo_titulo),
    )
    fig.update_layout(
        barmode="group",
        margin=dict(t=64, b=100, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text=t("grafico_eq_eixo_y", lang), range=[0, max_y * 1.25])
    fig.update_xaxes(title_text=eixo_titulo)
    return fig


def construir_grafico_proporcionalidade_uf(
    df_uf: pd.DataFrame,
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Cria grafico de bolhas comparando gasto medio por paciente vs. cobertura basal de CEAF por UF."""
    lang = normalizar_idioma(idioma)
    if df_uf.empty:
        fig_vazia = _estilo_base_plotly(
            go.Figure(),
            t("grafico_uf_vazio", lang),
            height=470,
        )
        fig_vazia.update_layout(
            margin=dict(t=68, b=105, l=60, r=24),
            legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="center", x=0.5),
        )
        return fig_vazia

    df_plot = df_uf.copy()
    raizes = df_plot["n_pacientes"].clip(lower=1).astype(float) ** 0.5
    r_min = float(raizes.min())
    r_max = float(raizes.max())
    if r_max > r_min:
        df_plot["tamanho_px"] = 10.0 + 28.0 * (raizes - r_min) / (r_max - r_min)
    else:
        df_plot["tamanho_px"] = 22.0

    rotular_todas = len(df_plot) <= 10
    df_plot["rotulo_uf"] = df_plot["uf_res"].where(
        rotular_todas | df_plot["uf_res"].isin(UFS_DESTAQUE_PROP),
        "",
    )

    total_pac = max(float(df_plot["n_pacientes"].sum()), 1.0)
    media_gasto = float(df_plot["soma_gasto_out_cv"].sum() / total_pac)
    media_ceaf = float((df_plot["pct_ceaf_base"] * df_plot["n_pacientes"]).sum() / total_pac)

    fig = go.Figure()
    regioes_ordenadas = [
        r for r in ("Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte")
        if r in set(df_plot["regiao_res"].astype(str))
    ]
    for reg_extra in sorted(set(df_plot["regiao_res"].astype(str))):
        if reg_extra not in regioes_ordenadas:
            regioes_ordenadas.append(reg_extra)

    for regiao in regioes_ordenadas:
        sub = df_plot[df_plot["regiao_res"].astype(str) == regiao]
        custom = [
            [
                str(row["uf_res"]),
                traduzir_regiao(str(row["regiao_res"]), lang),
                fmt_int(row["n_pacientes"], idioma=lang),
                fmt_pct(row["share_amostra_pct"], 1, idioma=lang),
                fmt_brl(row["gasto_medio_cv_out"], 0, idioma=lang),
                t("grafico_uf_gasto_bruto", lang, valor=fmt_dec(row["gasto_bruto_mi"], 1, idioma=lang)),
                fmt_pct(row["pct_sih_out"], 1, idioma=lang),
                fmt_pct(row["pct_ceaf_base"], 1, idioma=lang),
                fmt_pct(row["taxa_incidente_pct"], 1, idioma=lang),
                fmt_pct(row["taxa_mortalidade_cv_pct"], 2, idioma=lang),
            ]
            for _, row in sub.iterrows()
        ]
        fig.add_trace(
            go.Scatter(
                x=sub["pct_ceaf_base"],
                y=sub["gasto_medio_cv_out"],
                mode="markers+text",
                name=traduzir_regiao(regiao, lang),
                text=sub["rotulo_uf"],
                textposition="top center",
                textfont=dict(size=10),
                marker=dict(
                    size=sub["tamanho_px"],
                    sizemode="diameter",
                    sizeref=1.0,
                    sizemin=10,
                    color=CORES_REGIAO.get(regiao, "#94A3B8"),
                    opacity=0.84,
                    line=dict(width=1.2, color="#FFFFFF"),
                ),
                customdata=custom,
                hovertemplate=t("grafico_uf_hover", lang),
            )
        )

    fig.add_hline(
        y=media_gasto,
        line_width=1.5,
        line_dash="dash",
        line_color="#94A3B8",
        annotation_text=t("grafico_uf_media_gasto", lang, valor=fmt_brl(media_gasto, 0, idioma=lang)),
        annotation_position="bottom right",
        annotation_font=dict(size=11, color="#F8FAFC"),
        annotation_bgcolor="rgba(15, 23, 42, 0.88)",
    )
    fig.add_vline(
        x=media_ceaf,
        line_width=1.5,
        line_dash="dash",
        line_color="#94A3B8",
        annotation_text=t("grafico_uf_media_ceaf", lang, valor=fmt_pct(media_ceaf, 1, idioma=lang)),
        annotation_position="top right",
        annotation_font=dict(size=11, color="#F8FAFC"),
        annotation_bgcolor="rgba(15, 23, 42, 0.88)",
    )

    max_x = max(float(df_plot["pct_ceaf_base"].max()), media_ceaf, 5.0)
    max_y = max(float(df_plot["gasto_medio_cv_out"].max()), media_gasto, 500.0)

    fig = _estilo_base_plotly(
        fig,
        t("grafico_uf_titulo", lang),
        height=470,
    )
    fig.update_layout(
        margin=dict(t=68, b=105, l=60, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="center", x=0.5),
    )
    fig.update_xaxes(
        title_text=t("grafico_uf_eixo_x", lang),
        range=[-1.5, max_x * 1.22],
        showgrid=True,
        gridcolor="rgba(148,163,184,0.14)",
    )
    fig.update_yaxes(
        title_text=t("grafico_uf_eixo_y", lang),
        range=[0, max_y * 1.22],
    )
    return fig


def construir_grafico_simulador(
    sim: dict[str, float],
    idioma: str = IDIOMA_PADRAO,
) -> go.Figure:
    """Gera comparativo visual do simulador de impacto orcamentario no SUS."""
    lang = normalizar_idioma(idioma)
    categorias = [
        t("grafico_sim_cat1", lang),
        t("grafico_sim_cat2", lang),
        t("grafico_sim_cat3", lang),
    ]
    valores_mi = [
        sim["economia_bruta"] / 1_000_000.0,
        sim["custo_programa"] / 1_000_000.0,
        sim["economia_liquida"] / 1_000_000.0,
    ]
    cores = [
        "#3B82F6",
        "#94A3B8",
        "#2E9E6B" if sim["economia_liquida"] >= 0 else "#E05252",
    ]
    textos = [
        fmt_brl_compacto(sim["economia_bruta"], idioma=lang),
        fmt_brl_compacto(sim["custo_programa"], idioma=lang),
        fmt_brl_compacto(sim["economia_liquida"], idioma=lang),
    ]

    fig = go.Figure(
        data=[
            go.Bar(
                x=categorias,
                y=valores_mi,
                marker_color=cores,
                text=textos,
                textposition="outside",
                cliponaxis=False,
                hovertemplate=t("grafico_sim_hover", lang),
            )
        ]
    )
    fig.add_hline(y=0, line_width=1, line_color="#94A3B8")
    min_v = min(valores_mi + [0.0])
    max_v = max(valores_mi + [1.0])
    fig = _estilo_base_plotly(
        fig,
        t("grafico_sim_titulo", lang),
        height=360,
    )
    fig.update_yaxes(
        title_text=t("grafico_sim_eixo_y", lang),
        range=[min_v * 1.25 if min_v < 0 else 0, max_v * 1.22],
    )
    return fig


def construir_tabela_comparacao_literatura(idioma: str = IDIOMA_PADRAO) -> pd.DataFrame:
    """Retorna tabela estruturada com 8 eixos comparando benchmarks da literatura com achados da coorte Nexus."""
    lang = normalizar_idioma(idioma)
    return pd.DataFrame([dict(item) for item in TABELA_COMPARACAO_LITERATURA_I18N[lang]])


def construir_grafico_benchmark_literatura(idioma: str = IDIOMA_PADRAO) -> go.Figure:
    """Cria grafico comparativo entre literatura internacional (Wammes et al., 2018) e coorte SUS Nexus CV."""
    lang = normalizar_idioma(idioma)
    categorias = [
        t("grafico_lit_cat1", lang),
        t("grafico_lit_cat2", lang),
    ]
    fig = go.Figure(
        data=[
            go.Bar(
                name=t("grafico_lit_intl_nome", lang),
                x=[36.0, 55.0],
                y=categorias,
                orientation="h",
                marker_color="#94A3B8",
                text=[t("grafico_lit_intl_txt1", lang), fmt_pct(55.0, 1, idioma=lang)],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    t("grafico_lit_intl_cd1", lang),
                    t("grafico_lit_intl_cd2", lang),
                ],
                hovertemplate=t("grafico_lit_hover", lang),
            ),
            go.Bar(
                name=t("grafico_lit_sus_nome", lang),
                x=[7.2, 64.6],
                y=categorias,
                orientation="h",
                marker_color="#3B82F6",
                text=[t("grafico_lit_sus_txt1", lang), fmt_pct(64.6, 1, idioma=lang)],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    t("grafico_lit_sus_cd1", lang),
                    t("grafico_lit_sus_cd2", lang),
                ],
                hovertemplate=t("grafico_lit_hover", lang),
            ),
        ]
    )
    _estilo_base_plotly(
        fig,
        t("grafico_lit_titulo", lang),
        height=340,
    )
    fig.update_layout(
        barmode="group",
        margin=dict(t=64, b=88, l=180, r=60),
        legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5),
    )
    fig.update_xaxes(
        range=[0, 92],
        title_text=t("grafico_lit_eixo_x", lang),
        showgrid=True,
        gridcolor="rgba(148,163,184,0.18)",
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def construir_grafico_benchmark_farmaco(idioma: str = IDIOMA_PADRAO) -> go.Figure:
    """Compara estimativas ATO (OR) da coorte SUS Nexus com ensaios clinicos pivo e meta-analises."""
    lang = normalizar_idioma(idioma)
    categorias = [
        t("grafico_farm_cat1", lang),
        t("grafico_farm_cat2", lang),
        t("grafico_farm_cat3", lang),
        t("grafico_farm_cat4", lang),
        t("grafico_farm_cat5", lang),
    ]
    fig = go.Figure(
        data=[
            go.Bar(
                name=t("grafico_farm_trials_nome", lang),
                x=[0.70, 0.80, 0.82, 0.80, 0.79],
                y=categorias,
                orientation="h",
                marker_color="#94A3B8",
                text=[
                    t("grafico_farm_trials_txt1", lang),
                    fmt_dec(0.80, 2, idioma=lang),
                    t("grafico_farm_trials_txt3", lang),
                    fmt_dec(0.80, 2, idioma=lang),
                    fmt_dec(0.79, 2, idioma=lang),
                ],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    t("grafico_farm_trials_cd1", lang),
                    t("grafico_farm_trials_cd2", lang),
                    t("grafico_farm_trials_cd3", lang),
                    t("grafico_farm_trials_cd4", lang),
                    t("grafico_farm_trials_cd5", lang),
                ],
                hovertemplate=t("grafico_farm_hover", lang),
            ),
            go.Bar(
                name=t("grafico_farm_sus_nome", lang),
                x=[1.327, 0.226, 0.879, 0.826, 0.797],
                y=categorias,
                orientation="h",
                marker_color="#3B82F6",
                text=[
                    t("grafico_farm_sus_txt1", lang),
                    t("grafico_farm_sus_txt2", lang),
                    t("grafico_farm_sus_txt3", lang),
                    t("grafico_farm_sus_txt4", lang),
                    t("grafico_farm_sus_txt5", lang),
                ],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    t("grafico_farm_sus_cd1", lang),
                    t("grafico_farm_sus_cd2", lang),
                    t("grafico_farm_sus_cd3", lang),
                    t("grafico_farm_sus_cd4", lang),
                    t("grafico_farm_sus_cd5", lang),
                ],
                hovertemplate=t("grafico_farm_hover", lang),
            ),
        ]
    )
    _estilo_base_plotly(
        fig,
        t("grafico_farm_titulo", lang),
        height=405,
    )
    fig.update_layout(
        barmode="group",
        margin=dict(t=82, b=88, l=180, r=60),
        legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5),
    )
    fig.add_vline(
        x=1.0,
        line_dash="dash",
        line_color="#C0392B",
    )
    fig.add_annotation(
        x=1.0,
        y=1.03,
        xref="x",
        yref="paper",
        text=t("grafico_farm_nulidade", lang),
        showarrow=False,
        xanchor="center",
        yanchor="bottom",
        font=dict(size=11, color="#F8FAFC"),
        bgcolor="rgba(15, 23, 42, 0.88)",
    )
    fig.update_xaxes(
        range=[0, 2.35],
        title_text=t("grafico_farm_eixo_x", lang),
        showgrid=True,
        gridcolor="rgba(148,163,184,0.18)",
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


_ROTULOS_TERMOS = ROTULOS_TERMOS_I18N[IDIOMA_PADRAO]

_ROTULOS_TERMOS_JSON = ROTULOS_TERMOS_JSON_I18N[IDIOMA_PADRAO]

_ROTULOS_BPS_CENARIO = ROTULOS_BPS_CENARIO_I18N[IDIOMA_PADRAO]

_TERMOS_CHAVE_M1 = [
    "base_isquemica",
    "base_ic",
    "base_arterias",
    "base_drc_ou_dialise",
    "base_dm",
    "base_teve_uti_cv",
    "base_n_int_cv",
    "base_upa_frequente_3p",
    "base_teve_ecocardiograma",
    "base_teve_cardiologista",
    "base_ceaf_qualquer_cv",
    "C(sexo, Treatment('FEMININO'))[T.MASCULINO]",
    "C(regiao_res, Treatment('Sudeste'))[T.Sul]",
    "C(raca_cor_mod, Treatment('BRANCA'))[T.PARDA]",
    "C(raca_cor_mod, Treatment('BRANCA'))[T.PRETA]",
    "idade_10",
]


def _rotulo_termo_econometrico(termo: str, idioma: str = IDIOMA_PADRAO) -> str:
    """Converte termos statsmodels/patsy em rotulos clinicos legiveis."""
    return traduzir_termo_econometrico(termo, idioma)


def _formatar_ic(
    inf: Any,
    sup: Any,
    casas: int = 2,
    prefixo: str = "",
    sufixo: str = "",
    idioma: str = IDIOMA_PADRAO,
) -> str:
    """Formata intervalo de confianca 95% no padrao do idioma selecionado."""
    lang = normalizar_idioma(idioma)
    if not isinstance(inf, (int, float)) or not isinstance(sup, (int, float)):
        return t("nao_disponivel", lang)
    lig = t("ligacao_a", lang)
    return (
        f"{prefixo}{fmt_dec(float(inf), casas, idioma=lang)}{sufixo}{lig}"
        f"{prefixo}{fmt_dec(float(sup), casas, idioma=lang)}{sufixo}"
    )


def construir_tabelas_bia_bps(
    resultados: dict[str, Any],
    idioma: str = IDIOMA_PADRAO,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Extrai cenarios oficiais de Impacto Orcamentario (BIA) e Sensibilidade BPS (S6)."""
    lang = normalizar_idioma(idioma)
    col_red = t("bia_col_red", lang)
    col_evit = t("bia_col_evit", lang)
    col_bruta = t("bia_col_bruta", lang)
    col_liq = t("bia_col_liq", lang)
    col_pct = t("bia_col_pct", lang)
    cols_bia = [col_red, col_evit, col_bruta, col_liq, col_pct]

    col_cen = t("bps_col_cen", lang)
    col_mensal = t("bps_col_mensal", lang)
    col_imp_base = t("bps_col_imp_base", lang)
    col_imp_seg = t("bps_col_imp_seg", lang)
    col_imp_ic = t("bps_col_imp_ic", lang)
    col_acres = t("bps_col_acres", lang)
    col_ref = t("bps_col_ref", lang)
    cols_bps = [col_cen, col_mensal, col_imp_base, col_imp_seg, col_imp_ic, col_acres, col_ref]

    s6 = resultados.get("sensibilidades_obrigatorias", {}).get("S6_impacto_orcamentario_e_bps", {})
    if not isinstance(s6, dict) or not s6:
        return pd.DataFrame(columns=cols_bia), pd.DataFrame(columns=cols_bps)

    linhas_bia: list[dict[str, str]] = []
    for item in s6.get("cenarios_reducao_entrada_incidente_top5", []):
        if not isinstance(item, dict):
            continue
        linhas_bia.append(
            {
                col_red: fmt_pct(float(item["reducao_entrada_top5_pct"]), 0, idioma=lang),
                col_evit: fmt_int(float(item["pacientes_incidentes_evitados"]), idioma=lang),
                col_bruta: fmt_brl_compacto(float(item["economia_bruta_reais"]), idioma=lang),
                col_liq: fmt_brl_compacto(float(item["economia_liquida_vs_estavel_reais"]), idioma=lang),
                col_pct: fmt_pct(float(item["pct_gasto_cv_total_2425_economizado"]), 1, idioma=lang),
            }
        )

    bps = s6.get("sensibilidade_externa_bps_dapagliflozina", {})
    linhas_bps: list[dict[str, str]] = []
    for item in bps.get("cenarios_preco_mensal", []):
        if not isinstance(item, dict):
            continue
        cen_raw = str(item["cenario"])
        linhas_bps.append(
            {
                col_cen: traduzir_cenario_bps(cen_raw, lang),
                col_mensal: fmt_brl(float(item["custo_mensal_unitario_reais"]), 2, idioma=lang),
                col_imp_base: fmt_brl_compacto(float(item["gasto_imputado_base_2223_reais"]), idioma=lang),
                col_imp_seg: fmt_brl_compacto(float(item["gasto_imputado_out_2425_reais"]), idioma=lang),
                col_imp_ic: fmt_brl_compacto(float(item["gasto_imputado_out_2425_subgrupo_ic_reais"]), idioma=lang),
                col_acres: f"+{fmt_pct(float(item['acrescimo_pct_sobre_gasto_cv_nativo_2425']), 2, idioma=lang)}",
                col_ref: str(item.get("referencia_parametro", "")),
            }
        )

    return pd.DataFrame(linhas_bia, columns=cols_bia), pd.DataFrame(linhas_bps, columns=cols_bps)


def _extrair_coeficientes_mapa(lista_coefs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Indexa lista de coeficientes por termo."""
    return {
        str(c["termo"]): c
        for c in lista_coefs
        if isinstance(c, dict) and "termo" in c
    }


def _adicionar_linha_park_pregibon(
    linhas_spec: list[dict[str, str]],
    modelo_nome: str,
    bloco_tp: dict[str, Any],
    idioma: str = IDIOMA_PADRAO,
) -> None:
    """Extrai metricas de Parte 1, Teste de Park Modificado e Pregibon de um Two-Part Model."""
    lang = normalizar_idioma(idioma)
    c_mod = t("spec_col_mod", lang)
    c_teste = t("spec_col_teste", lang)
    c_est = t("spec_col_est", lang)
    c_p = t("spec_col_p", lang)
    c_interp = t("spec_col_interp", lang)

    p1 = bloco_tp.get("parte_1_logit", {})
    if p1:
        linhas_spec.append(
            {
                c_mod: modelo_nome,
                c_teste: t("spec_p1_metrica", lang),
                c_est: t(
                    "spec_p1_est",
                    lang,
                    auc=fmt_dec(float(p1["auc_roc_in_sample"]), 4, idioma=lang),
                    brier=fmt_dec(float(p1["brier_score_in_sample"]), 4, idioma=lang),
                    r2=fmt_dec(float(p1["pseudo_r2_mcfadden"]), 4, idioma=lang),
                ),
                c_p: t("nao_aplicavel", lang),
                c_interp: t(
                    "spec_p1_interp",
                    lang,
                    n=fmt_int(int(p1["n_observacoes"]), idioma=lang),
                    ev=fmt_int(int(p1["n_eventos"]), idioma=lang),
                ),
            }
        )

    park = bloco_tp.get("teste_de_park_modificado", {})
    if park:
        ic_l = park.get("ic95_lambda", [])
        ic_txt = _formatar_ic(ic_l[0], ic_l[1], 4, idioma=lang) if len(ic_l) == 2 else t("nao_disponivel", lang)
        p_gamma = park.get("testes_hipotese", {}).get("gamma_lambda_2", {}).get("p_valor")
        linhas_spec.append(
            {
                c_mod: modelo_nome,
                c_teste: t("spec_park_metrica", lang),
                c_est: t(
                    "spec_park_est",
                    lang,
                    lam=fmt_dec(float(park["lambda_estimado"]), 4, idioma=lang),
                    se=fmt_dec(float(park["erro_padrao_lambda"]), 4, idioma=lang),
                    ic=ic_txt,
                ),
                c_p: fmt_pvalor(p_gamma, idioma=lang) if isinstance(p_gamma, (int, float)) else t("nao_disponivel", lang),
                c_interp: t(
                    "spec_park_interp",
                    lang,
                    fam=traduzir_familia_glm(park.get("familia_glm_selecionada", t("nao_disponivel", lang)), lang),
                ),
            }
        )

    preg = bloco_tp.get("teste_de_pregibon", {})
    if preg:
        linhas_spec.append(
            {
                c_mod: modelo_nome,
                c_teste: t("spec_preg_metrica", lang),
                c_est: t(
                    "spec_preg_est",
                    lang,
                    eta=fmt_dec(float(preg["eta_hat2_coef"]), 4, idioma=lang),
                    z=fmt_dec(float(preg["eta_hat2_z"]), 3, idioma=lang),
                ),
                c_p: fmt_pvalor(preg.get("eta_hat2_p_valor"), idioma=lang),
                c_interp: t("spec_preg_interp", lang),
            }
        )


def construir_tabelas_econometricas(
    resultados: dict[str, Any],
    idioma: str = IDIOMA_PADRAO,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Extrai tabelas executivas reais de especificacao (Park, Pregibon, AUC, Brier) e modelos."""
    lang = normalizar_idioma(idioma)
    c_mod = t("spec_col_mod", lang)
    c_teste = t("spec_col_teste", lang)
    c_est = t("spec_col_est", lang)
    c_p = t("spec_col_p", lang)
    c_interp = t("spec_col_interp", lang)
    cols_spec = [c_mod, c_teste, c_est, c_p, c_interp]

    m_sub = t("mod_col_sub", lang)
    m_var = t("mod_col_var", lang)
    m_est = t("mod_col_est", lang)
    m_ic = t("mod_col_ic", lang)
    m_p = t("mod_col_p", lang)
    m_obs = t("mod_col_obs", lang)
    cols_mod = [m_sub, m_var, m_est, m_ic, m_p, m_obs]

    linhas_spec: list[dict[str, str]] = []
    linhas_mod: list[dict[str, str]] = []

    # --- Bloco 1: Modelo 1 (Logit Multinomial e Logit Binario Entrada Top 5%) ---
    m1 = resultados.get("modelo_1_trajetorias_e_incidencia", {})
    m1_multi = m1.get("logit_multinomial_4_trajetorias", {})
    if m1_multi:
        linhas_spec.append(
            {
                c_mod: t("spec_m1a_mod", lang),
                c_teste: t("spec_m1a_met", lang),
                c_est: t(
                    "spec_m1a_est",
                    lang,
                    r2=fmt_dec(float(m1_multi["pseudo_r2_mcfadden"]), 4, idioma=lang),
                    aic=fmt_dec(float(m1_multi["aic"]), 1, idioma=lang),
                ),
                c_p: t("nao_aplicavel", lang),
                c_interp: t(
                    "spec_m1a_interp",
                    lang,
                    n=fmt_int(int(m1_multi["n_observacoes"]), idioma=lang),
                    cl=int(m1_multi.get("n_clusters_uf", 27)),
                    conv=t("sim", lang) if m1_multi.get("convergencia") else t("nao", lang),
                ),
            }
        )
        ame_multi_map = _extrair_coeficientes_mapa(m1_multi.get("ame_pontos_percentuais", []))
        for termo in _TERMOS_CHAVE_M1:
            item = ame_multi_map.get(termo)
            if not item:
                continue
            for classe, rotulo_cls in (
                ("Incidente_Novo_Top5", t("mod_m1a_cls_inc", lang)),
                ("Persistente_Top5", t("mod_m1a_cls_pers", lang)),
            ):
                bl = item.get(classe)
                if not isinstance(bl, dict):
                    continue
                linhas_mod.append(
                    {
                        m_sub: t("mod_m1a_sub", lang),
                        m_var: f"{_rotulo_termo_econometrico(termo, lang)} -> {rotulo_cls}",
                        m_est: f"{fmt_dec(float(bl['ame_pp']), 2, idioma=lang)} p.p.",
                        m_ic: _formatar_ic(bl.get("ic95_inf_pp"), bl.get("ic95_sup_pp"), 2, sufixo=" p.p.", idioma=lang),
                        m_p: fmt_pvalor(bl.get("p_valor"), idioma=lang),
                        m_obs: t("mod_m1a_obs", lang, se=fmt_dec(float(bl["se_pp"]), 2, idioma=lang)),
                    }
                )

    m1_bin = m1.get("logit_binario_entrada_incidente_top5", {})
    m1_val = m1_bin.get("validacao_fora_da_amostra_70_30", {})
    if m1_val:
        linhas_spec.append(
            {
                c_mod: t("spec_m1b_holdout_mod", lang),
                c_teste: t("spec_m1b_holdout_met", lang),
                c_est: t(
                    "spec_m1b_holdout_est",
                    lang,
                    auc=fmt_dec(float(m1_val["auc_roc_teste"]), 4, idioma=lang),
                    brier=fmt_dec(float(m1_val["brier_score_teste"]), 4, idioma=lang),
                ),
                c_p: t("nao_aplicavel", lang),
                c_interp: t(
                    "spec_m1b_holdout_interp",
                    lang,
                    n=fmt_int(int(m1_val["n_teste"]), idioma=lang),
                    ev=fmt_int(int(m1_val["eventos_teste"]), idioma=lang),
                    auc_tr=fmt_dec(float(m1_val["auc_roc_treino"]), 4, idioma=lang),
                ),
            }
        )
    m1_comp = m1_bin.get("modelo_completo_sob_risco", {})
    if m1_comp:
        linhas_spec.append(
            {
                c_mod: t("spec_m1b_sob_mod", lang),
                c_teste: t("spec_m1b_sob_met", lang),
                c_est: t(
                    "spec_m1b_sob_est",
                    lang,
                    auc=fmt_dec(float(m1_comp["auc_roc_in_sample"]), 4, idioma=lang),
                    brier=fmt_dec(float(m1_comp["brier_score_in_sample"]), 4, idioma=lang),
                    epv=fmt_dec(float(m1_comp["eventos_por_variavel_epv"]), 1, idioma=lang),
                ),
                c_p: t("nao_aplicavel", lang),
                c_interp: t(
                    "spec_m1b_sob_interp",
                    lang,
                    n=fmt_int(int(m1_comp["n_observacoes"]), idioma=lang),
                    ev=fmt_int(int(m1_comp["n_eventos"]), idioma=lang),
                ),
            }
        )
        or_map = _extrair_coeficientes_mapa(m1_comp.get("coeficientes", []))
        ame_bin_map = _extrair_coeficientes_mapa(m1_bin.get("ame_pontos_percentuais", []))
        for termo in _TERMOS_CHAVE_M1:
            c_or = or_map.get(termo)
            if not c_or:
                continue
            ame_info = ame_bin_map.get(termo)
            obs_txt = (
                f"AME {fmt_dec(float(ame_info['ame_pp']), 2, idioma=lang)} p.p."
                if isinstance(ame_info, dict) and "ame_pp" in ame_info
                else t("mod_m1b_obs_or", lang)
            )
            linhas_mod.append(
                {
                    m_sub: t("mod_m1b_sub", lang),
                    m_var: _rotulo_termo_econometrico(termo, lang),
                    m_est: f"OR {fmt_dec(float(c_or['or_ajustada']), 3, idioma=lang)}",
                    m_ic: _formatar_ic(c_or.get("ic95_inf"), c_or.get("ic95_sup"), 3, idioma=lang),
                    m_p: fmt_pvalor(c_or.get("p_valor"), idioma=lang),
                    m_obs: obs_txt,
                }
            )

    # --- Bloco 2: Modelo 2 (Two-Part Model Gasto CV + G-computation) ---
    m2 = resultados.get("modelo_2_two_part_gasto_cv", {})
    if m2:
        _adicionar_linha_park_pregibon(linhas_spec, t("spec_m2_mod", lang), m2, idioma=lang)
        p2 = m2.get("parte_2_glm_log", {})
        if p2:
            linhas_spec.append(
                {
                    c_mod: t("spec_m2_mod", lang),
                    c_teste: t("spec_m2_p2_met", lang),
                    c_est: t(
                        "spec_m2_p2_est",
                        lang,
                        dev=fmt_dec(float(p2["deviance"]), 0, idioma=lang),
                        aic=fmt_dec(float(p2["aic"]), 0, idioma=lang),
                    ),
                    c_p: t("nao_aplicavel", lang),
                    c_interp: t(
                        "spec_m2_p2_interp",
                        lang,
                        fam=traduzir_familia_glm(p2.get("familia", "Gamma"), lang),
                        n=fmt_int(int(p2["n_observacoes"]), idioma=lang),
                    ),
                }
            )
        for g in m2.get("efeitos_marginais_g_computation", []):
            if not isinstance(g, dict):
                continue
            termo_raw = str(g.get("termo", ""))
            linhas_mod.append(
                {
                    m_sub: t("mod_m2_sub", lang),
                    m_var: traduzir_termo_json(termo_raw, lang),
                    m_est: fmt_brl(float(g["efeito_marginal_combinado_reais"]), 2, idioma=lang),
                    m_ic: _formatar_ic(g.get("ic95_inf_reais"), g.get("ic95_sup_reais"), 2, prefixo="R$ ", idioma=lang),
                    m_p: fmt_pvalor(g.get("p_valor"), idioma=lang),
                    m_obs: t(
                        "mod_m2_obs",
                        lang,
                        exp=fmt_brl(float(g["media_predita_exposto_reais"]), 0, idioma=lang),
                        nexp=fmt_brl(float(g["media_predita_nao_exposto_reais"]), 0, idioma=lang),
                    ),
                }
            )

    # --- Bloco 3: Modelo 3 (Farmacoeconomia Estratificada I20-I25 e I50 com IPTW e ATO) ---
    m3 = resultados.get("modelo_3_farmacoeconomia_subgrupos", {})
    subgrupos_cfg = [
        (
            "subgrupo_doenca_isquemica_i20_i25",
            t("sg_i20_i25", lang),
            [("base_ceaf_clopid", t("drug_clopid", lang)), ("base_ceaf_atorva", t("drug_atorva", lang))],
        ),
        (
            "subgrupo_insuficiencia_cardiaca_i50",
            t("sg_i50", lang),
            [("base_ceaf_sacub", t("drug_sacub", lang)), ("base_ceaf_dapa", t("drug_dapa", lang))],
        ),
    ]
    for sg_key, sg_label, farmacos in subgrupos_cfg:
        sg = m3.get(sg_key, {})
        if not isinstance(sg, dict) or not sg:
            continue

        tp_sg = sg.get("modelo_multivariado_gasto_two_part", {})
        if tp_sg:
            _adicionar_linha_park_pregibon(linhas_spec, t("spec_m3_mod", lang, sg=sg_label), tp_sg, idioma=lang)

        mod_ent = sg.get("modelo_multivariado_entrada_top5_incidente", {})
        mod_obt = sg.get("modelo_multivariado_obito_hosp_cv", {})
        if mod_ent or mod_obt:
            linhas_spec.append(
                {
                    c_mod: t("spec_m3_mod", lang, sg=sg_label),
                    c_teste: t("spec_m3_met", lang),
                    c_est: t(
                        "spec_m3_est",
                        lang,
                        auc_ent=fmt_dec(float(mod_ent.get("auc_roc_in_sample", 0.0)), 4, idioma=lang),
                        auc_obt=fmt_dec(float(mod_obt.get("auc_roc_in_sample", 0.0)), 4, idioma=lang),
                    ),
                    c_p: t("nao_aplicavel", lang),
                    c_interp: t(
                        "spec_m3_interp",
                        lang,
                        n=fmt_int(int(sg["n_total"]), idioma=lang),
                        obt=fmt_int(int(sg["n_obitos_cv"]), idioma=lang),
                        taxa=fmt_pct(float(sg["taxa_obito_cv_pct"]), 2, idioma=lang),
                    ),
                }
            )

        or_ent_map = _extrair_coeficientes_mapa(mod_ent.get("coeficientes", []))
        or_obt_map = _extrair_coeficientes_mapa(mod_obt.get("coeficientes", []))
        gcomp_sg_map = {
            str(g.get("termo_design", g.get("termo"))): g
            for g in tp_sg.get("efeitos_marginais_g_computation", [])
            if isinstance(g, dict)
        }
        iptw_root = sg.get("robustez_iptw", {})

        for fk, f_label in farmacos:
            rob = iptw_root.get(fk, {})
            if rob:
                bal = rob.get("balanco_covariaveis_smd", {})
                suporte_nota = t("spec_m3_ps_suporte", lang) if rob.get("nota_suporte_comum") else ""
                linhas_spec.append(
                    {
                        c_mod: t("spec_m3_ps_mod", lang, sg=sg_label, drug=f_label),
                        c_teste: t("spec_m3_ps_met", lang),
                        c_est: t(
                            "spec_m3_ps_est",
                            lang,
                            auc=fmt_dec(float(rob["auc_propensity_score"]), 4, idioma=lang),
                            antes=fmt_dec(float(bal["max_smd_antes"]), 3, idioma=lang),
                            iptw=fmt_dec(float(bal["max_smd_depois"]), 3, idioma=lang),
                            ato=fmt_dec(float(bal["max_smd_depois_ato"]), 3, idioma=lang),
                        ),
                        c_p: t("nao_aplicavel", lang),
                        c_interp: t(
                            "spec_m3_ps_interp",
                            lang,
                            n=fmt_int(int(rob["n_analisado"]), idioma=lang),
                            trat=fmt_int(int(rob["n_tratados"]), idioma=lang),
                            pct=fmt_pct(float(bal["pct_covariaveis_ato_menor_010"]), 1, idioma=lang),
                            nota=suporte_nota,
                        ),
                    }
                )

            c_ent = or_ent_map.get(fk)
            if c_ent:
                linhas_mod.append(
                    {
                        m_sub: sg_label,
                        m_var: t("mod_m3_ent_mv", lang, drug=f_label),
                        m_est: f"OR {fmt_dec(float(c_ent['or_ajustada']), 3, idioma=lang)}",
                        m_ic: _formatar_ic(c_ent.get("ic95_inf"), c_ent.get("ic95_sup"), 3, idioma=lang),
                        m_p: fmt_pvalor(c_ent.get("p_valor"), idioma=lang),
                        m_obs: t("mod_m3_ent_mv_obs", lang, n=fmt_int(int(mod_ent["n_observacoes"]), idioma=lang)),
                    }
                )
            c_obt = or_obt_map.get(fk)
            if c_obt:
                linhas_mod.append(
                    {
                        m_sub: sg_label,
                        m_var: t("mod_m3_obt_mv", lang, drug=f_label),
                        m_est: f"OR {fmt_dec(float(c_obt['or_ajustada']), 3, idioma=lang)}",
                        m_ic: _formatar_ic(c_obt.get("ic95_inf"), c_obt.get("ic95_sup"), 3, idioma=lang),
                        m_p: fmt_pvalor(c_obt.get("p_valor"), idioma=lang),
                        m_obs: f"N = {fmt_int(int(mod_obt['n_observacoes']), idioma=lang)}",
                    }
                )
            g_sg = gcomp_sg_map.get(fk)
            if g_sg:
                linhas_mod.append(
                    {
                        m_sub: sg_label,
                        m_var: t("mod_m3_tp_mv", lang, drug=f_label),
                        m_est: fmt_brl(float(g_sg["efeito_marginal_combinado_reais"]), 2, idioma=lang),
                        m_ic: _formatar_ic(g_sg.get("ic95_inf_reais"), g_sg.get("ic95_sup_reais"), 2, prefixo="R$ ", idioma=lang),
                        m_p: fmt_pvalor(g_sg.get("p_valor"), idioma=lang),
                        m_obs: "G-computation Krinsky-Robb",
                    }
                )

            if rob:
                nota_obs = t("mod_m3_obs_suporte", lang) if rob.get("nota_suporte_comum") else f"N={fmt_int(int(rob['n_analisado']), idioma=lang)}"
                for metodo, chave_ent, chave_obt, chave_tp in (
                    (
                        "IPTW",
                        rob.get("desfecho_iptw_entrada_top5_incidente", {}),
                        rob.get("desfecho_iptw_obito_hosp_cv", {}),
                        rob.get("desfecho_iptw_gasto_cv_two_part", {}),
                    ),
                    (
                        "ATO (Overlap Weights)",
                        rob.get("sensibilidade_overlap_weights_ato", {}).get("entrada_top5_incidente", {}),
                        rob.get("sensibilidade_overlap_weights_ato", {}).get("obito_hosp_cv", {}),
                        rob.get("sensibilidade_overlap_weights_ato", {}).get("gasto_cv_two_part", {}),
                    ),
                ):
                    if chave_ent:
                        linhas_mod.append(
                            {
                                m_sub: sg_label,
                                m_var: t("mod_m3_ent_met", lang, drug=f_label, met=metodo),
                                m_est: f"OR {fmt_dec(float(chave_ent['or_ajustada']), 3, idioma=lang)}",
                                m_ic: _formatar_ic(chave_ent.get("ic95_inf"), chave_ent.get("ic95_sup"), 3, idioma=lang),
                                m_p: fmt_pvalor(chave_ent.get("p_valor"), idioma=lang),
                                m_obs: nota_obs,
                            }
                        )
                    if chave_obt:
                        linhas_mod.append(
                            {
                                m_sub: sg_label,
                                m_var: t("mod_m3_obt_met", lang, drug=f_label, met=metodo),
                                m_est: f"OR {fmt_dec(float(chave_obt['or_ajustada']), 3, idioma=lang)}",
                                m_ic: _formatar_ic(chave_obt.get("ic95_inf"), chave_obt.get("ic95_sup"), 3, idioma=lang),
                                m_p: fmt_pvalor(chave_obt.get("p_valor"), idioma=lang),
                                m_obs: nota_obs,
                            }
                        )
                    if chave_tp:
                        linhas_mod.append(
                            {
                                m_sub: sg_label,
                                m_var: t("mod_m3_tp_met", lang, drug=f_label, met=metodo),
                                m_est: fmt_brl(float(chave_tp["efeito_marginal_combinado_reais"]), 2, idioma=lang),
                                m_ic: _formatar_ic(chave_tp.get("ic95_inf_reais"), chave_tp.get("ic95_sup_reais"), 2, prefixo="R$ ", idioma=lang),
                                m_p: fmt_pvalor(chave_tp.get("p_valor"), idioma=lang),
                                m_obs: nota_obs,
                            }
                        )

    # --- Bloco 4: Sensibilidades Obrigatorias S1-S6 ---
    sens = resultados.get("sensibilidades_obrigatorias", {})
    sens_tp_cfg = [
        ("S1_custo_por_mes_vivo", "two_part_model", t("sens_s1_lbl", lang), "CEAF Cardioprotetor (Base)"),
        ("S2_subamostra_sobreviventes", "two_part_model", t("sens_s2_lbl", lang), "CEAF Cardioprotetor (Base)"),
        ("S3_subamostra_rastreavel", "two_part_model", t("sens_s3_lbl", lang), "CEAF Cardioprotetor (Base)"),
        ("S4_14_grupos_e_dialise", "two_part_model_14g", t("sens_s4a_lbl", lang), "CEAF Cardioprotetor (Base)"),
        ("S4_14_grupos_e_dialise", "two_part_model_cv_mais_dialise", t("sens_s4b_lbl", lang), "CEAF Cardioprotetor (Base)"),
    ]
    for s_key, tp_key, s_label, termo_alvo in sens_tp_cfg:
        s_blk = sens.get(s_key, {})
        tp_s = s_blk.get(tp_key, {}) if isinstance(s_blk, dict) else {}
        if not tp_s:
            continue
        park_s = tp_s.get("teste_de_park_modificado", {})
        p1_s = tp_s.get("parte_1_logit", {})
        if park_s or p1_s:
            linhas_spec.append(
                {
                    c_mod: s_label,
                    c_teste: t("spec_sens_met", lang),
                    c_est: t(
                        "spec_sens_est",
                        lang,
                        lam=fmt_dec(float(park_s.get("lambda_estimado", 0.0)), 4, idioma=lang),
                        auc=fmt_dec(float(p1_s.get("auc_roc_in_sample", 0.0)), 4, idioma=lang),
                    ),
                    c_p: fmt_pvalor(park_s.get("testes_hipotese", {}).get("gamma_lambda_2", {}).get("p_valor"), idioma=lang),
                    c_interp: (
                        f"{traduzir_familia_glm(park_s.get('familia_glm_selecionada', t('nao_disponivel', lang)), lang)} | "
                        f"N = {fmt_int(int(tp_s.get('n_total', 0)), idioma=lang)}"
                    ),
                }
            )
        for g in tp_s.get("efeitos_marginais_g_computation", []):
            if not isinstance(g, dict):
                continue
            if str(g.get("termo", "")) not in (termo_alvo, "DRC ou Dialise (Base)", "Insuficiencia Cardiaca (I50)"):
                continue
            termo_raw = str(g["termo"])
            linhas_mod.append(
                {
                    m_sub: t("mod_sens_sub", lang, lbl=s_label),
                    m_var: traduzir_termo_json(termo_raw, lang),
                    m_est: fmt_brl(float(g["efeito_marginal_combinado_reais"]), 2, idioma=lang),
                    m_ic: _formatar_ic(g.get("ic95_inf_reais"), g.get("ic95_sup_reais"), 2, prefixo="R$ ", idioma=lang),
                    m_p: fmt_pvalor(g.get("p_valor"), idioma=lang),
                    m_obs: f"Two-Part {tp_s.get('desfecho', '')}",
                }
            )

    s2_tr = sens.get("S2_subamostra_sobreviventes", {}).get("transicao_bienal", {})
    if s2_tr:
        linhas_mod.append(
            {
                m_sub: t("mod_sens_s2_sub", lang),
                m_var: t("mod_sens_s2_var", lang),
                m_est: fmt_pct(float(s2_tr["taxa_persistencia_pct"]), 2, idioma=lang),
                m_ic: t("nao_aplicavel", lang),
                m_p: t("nao_aplicavel", lang),
                m_obs: t(
                    "mod_sens_s2_obs",
                    lang,
                    reg=fmt_pct(float(s2_tr["taxa_regressao_media_pct"]), 2, idioma=lang),
                    n=fmt_int(int(s2_tr["n_total"]), idioma=lang),
                ),
            }
        )

    s3_tr = sens.get("S3_subamostra_rastreavel", {}).get("transicao_bienal", {})
    if s3_tr:
        linhas_mod.append(
            {
                m_sub: t("mod_sens_s3_sub", lang),
                m_var: t("mod_sens_s3_var", lang),
                m_est: fmt_pct(float(s3_tr["taxa_persistencia_pct"]), 2, idioma=lang),
                m_ic: t("nao_aplicavel", lang),
                m_p: t("nao_aplicavel", lang),
                m_obs: t(
                    "mod_sens_s2_obs",
                    lang,
                    reg=fmt_pct(float(s3_tr["taxa_regressao_media_pct"]), 2, idioma=lang),
                    n=fmt_int(int(s3_tr["n_total"]), idioma=lang),
                ),
            }
        )

    s5 = sens.get("S5_subcoorte_imc_mnar", {})
    if isinstance(s5, dict) and s5:
        tp_s5 = s5.get("two_part_model_gasto_cv", {})
        l_ent_s5 = s5.get("logit_entrada_top5_incidente", {})
        l_obt_s5 = s5.get("logit_obito_hosp_cv", {})
        if tp_s5:
            park_s5 = tp_s5.get("teste_de_park_modificado", {})
            linhas_spec.append(
                {
                    c_mod: t("spec_s5_mod", lang),
                    c_teste: t("spec_s5_met", lang),
                    c_est: t(
                        "spec_s5_est",
                        lang,
                        lam=fmt_dec(float(park_s5.get("lambda_estimado", 0.0)), 4, idioma=lang),
                        auc_ent=fmt_dec(float(l_ent_s5.get("auc_roc_in_sample", 0.0)), 4, idioma=lang),
                        auc_obt=fmt_dec(float(l_obt_s5.get("auc_roc_in_sample", 0.0)), 4, idioma=lang),
                    ),
                    c_p: fmt_pvalor(park_s5.get("testes_hipotese", {}).get("poisson_lambda_1", {}).get("p_valor"), idioma=lang),
                    c_interp: t(
                        "spec_s5_interp",
                        lang,
                        fam=traduzir_familia_glm(park_s5.get("familia_glm_selecionada", "Poisson"), lang),
                        n=fmt_int(int(s5["n_subcoorte_imc"]), idioma=lang),
                    ),
                }
            )
            for g in tp_s5.get("efeitos_marginais_g_computation", []):
                if not isinstance(g, dict):
                    continue
                termo_raw = str(g["termo"])
                linhas_mod.append(
                    {
                        m_sub: t("mod_sens_s5_sub", lang),
                        m_var: traduzir_termo_json(termo_raw, lang),
                        m_est: fmt_brl(float(g["efeito_marginal_combinado_reais"]), 2, idioma=lang),
                        m_ic: _formatar_ic(g.get("ic95_inf_reais"), g.get("ic95_sup_reais"), 2, prefixo="R$ ", idioma=lang),
                        m_p: fmt_pvalor(g.get("p_valor"), idioma=lang),
                        m_obs: t("mod_sens_s5_obs", lang, n=fmt_int(int(s5["n_subcoorte_imc"]), idioma=lang)),
                    }
                )

    df_bia, df_bps = construir_tabelas_bia_bps(resultados, idioma=lang)
    col_red = t("bia_col_red", lang)
    col_evit = t("bia_col_evit", lang)
    col_bruta = t("bia_col_bruta", lang)
    col_liq = t("bia_col_liq", lang)
    col_pct = t("bia_col_pct", lang)
    for _, r in df_bia.iterrows():
        linhas_mod.append(
            {
                m_sub: t("mod_sens_s6_bia_sub", lang),
                m_var: t("mod_sens_s6_bia_var", lang, red=r[col_red]),
                m_est: r[col_liq],
                m_ic: t("mod_sens_s6_bia_ic", lang, bruta=r[col_bruta]),
                m_p: t("nao_aplicavel", lang),
                m_obs: t("mod_sens_s6_bia_obs", lang, evit=r[col_evit], pct=r[col_pct]),
            }
        )
    col_cen = t("bps_col_cen", lang)
    col_mensal = t("bps_col_mensal", lang)
    col_imp_seg = t("bps_col_imp_seg", lang)
    col_imp_ic = t("bps_col_imp_ic", lang)
    col_acres = t("bps_col_acres", lang)
    col_ref = t("bps_col_ref", lang)
    for _, r in df_bps.iterrows():
        linhas_mod.append(
            {
                m_sub: t("mod_sens_s6_bps_sub", lang),
                m_var: t("mod_sens_s6_bps_var", lang, cen=r[col_cen], mensal=r[col_mensal]).replace("/mês", t("sufixo_mes", lang)),
                m_est: r[col_imp_seg],
                m_ic: t("mod_sens_s6_bps_ic", lang, ic_val=r[col_imp_ic]),
                m_p: t("nao_aplicavel", lang),
                m_obs: t("mod_sens_s6_bps_obs", lang, acr=r[col_acres], ref=r[col_ref]),
            }
        )

    return (
        pd.DataFrame(linhas_spec, columns=cols_spec),
        pd.DataFrame(linhas_mod, columns=cols_mod),
    )


def construir_resumos_assistenciais(
    resumo: dict[str, Any],
    df_traj: pd.DataFrame,
    resultados: dict[str, Any] | None,
    recorte_sel: str = "Geral_CV",
    somente_ic_i50: bool = False,
    idioma: str = IDIOMA_PADRAO,
) -> list[dict[str, str]]:
    """Constroi 3 destaques clinico-assistenciais objetivos para o topo do painel."""
    lang = normalizar_idioma(idioma)
    regressao_pct = float(resumo.get("taxa_regressao_pct", 0.0))
    persistencia_pct = float(resumo.get("taxa_persistencia_pct", 0.0))
    taxa_entrada_pct = float(resumo.get("taxa_entrada_incidente_pct", 0.0))

    inc_rows = (
        df_traj[df_traj["trajetoria_cv"] == "Incidente_Novo_Top5"]
        if not df_traj.empty and "trajetoria_cv" in df_traj.columns
        else pd.DataFrame()
    )
    if not inc_rows.empty:
        n_inc = int(inc_rows.iloc[0]["n_pacientes"])
        pct_gasto_inc = float(inc_rows.iloc[0]["pct_gasto_cv_out"])
        soma_gasto_inc = float(inc_rows.iloc[0]["soma_gasto_out_cv"])
    else:
        n_inc = int(resumo.get("n_incidentes_top5", 0))
        pct_gasto_inc = 0.0
        soma_gasto_inc = 0.0

    trans_rows = (
        df_traj[df_traj["trajetoria_cv"] == "Transitorio_Saiu"]
        if not df_traj.empty and "trajetoria_cv" in df_traj.columns
        else pd.DataFrame()
    )
    if not trans_rows.empty:
        gasto_trans_base = float(trans_rows.iloc[0]["gasto_medio_base_cv"])
        gasto_trans_out = float(trans_rows.iloc[0]["gasto_medio_out_cv"])
        mediana_trans_out = float(trans_rows.iloc[0]["mediana_gasto_cv_out"])
    else:
        gasto_trans_base = 19806.0
        gasto_trans_out = 949.0
        mediana_trans_out = 10.0

    n_pac_total = int(resumo.get("n_pacientes", 0))
    media_geral_cv = (
        float(resumo.get("soma_gasto_out_cv", 0.0)) / n_pac_total
        if n_pac_total > 0
        else 2001.0
    )

    res_dict = resultados if isinstance(resultados, dict) else {}
    traj_desc = res_dict.get("descritiva_e_dinamica_temporal", {}).get(
        "linha_de_base_e_desfechos_por_trajetoria", {}
    )
    ceaf_inc_pct = float(
        traj_desc.get("Incidente_Novo_Top5", {})
        .get("variaveis_clinicas_assistenciais_ceaf_base", {})
        .get("base_ceaf_qualquer_cv", {})
        .get("pct", 9.3)
    )

    m3 = res_dict.get("modelo_3_farmacoeconomia_subgrupos", {})
    ato_clop = (
        m3.get("subgrupo_doenca_isquemica_i20_i25", {})
        .get("robustez_iptw", {})
        .get("base_ceaf_clopid", {})
        .get("sensibilidade_overlap_weights_ato", {})
    )
    or_clop_top5 = float(ato_clop.get("entrada_top5_incidente", {}).get("or_ajustada", 0.2259))
    or_clop_obt = float(ato_clop.get("obito_hosp_cv", {}).get("or_ajustada", 0.3985))
    gasto_clop = float(
        ato_clop.get("gasto_cv_two_part", {}).get("efeito_marginal_combinado_reais", -1974.16)
    )

    ato_sacub = (
        m3.get("subgrupo_insuficiencia_cardiaca_i50", {})
        .get("robustez_iptw", {})
        .get("base_ceaf_sacub", {})
        .get("sensibilidade_overlap_weights_ato", {})
    )
    or_sacub_top5 = float(ato_sacub.get("entrada_top5_incidente", {}).get("or_ajustada", 0.7968))
    or_sacub_obt = float(ato_sacub.get("obito_hosp_cv", {}).get("or_ajustada", 0.8256))

    econ_inc = float(
        res_dict.get("sensibilidades_obrigatorias", {})
        .get("S6_impacto_orcamentario_e_bps", {})
        .get("linha_de_base_incidentes", {})
        .get("economia_potencial_por_incidente_evitado_reais", 25008.09)
    )

    if recorte_sel == "Geral_CV":
        ceaf_obs = t("res_ceaf_recorte", lang, pct=fmt_pct(ceaf_inc_pct, 1, idioma=lang))
    else:
        ceaf_obs = t("res_ceaf_nacional", lang, pct=fmt_pct(ceaf_inc_pct, 1, idioma=lang))

    gbase_fmt = fmt_brl(gasto_trans_base, 0, idioma=lang)
    gout_fmt = fmt_brl(gasto_trans_out, 0, idioma=lang)
    reg_fmt = fmt_pct(regressao_pct, 2, idioma=lang)
    pers_fmt = fmt_pct(persistencia_pct, 2, idioma=lang)

    cartao_1 = {
        "titulo": t("res_c1_titulo", lang),
        "destaque": t("res_c1_destaque", lang, reg=reg_fmt, gbase=gbase_fmt, gout=gout_fmt),
        "corpo": t(
            "res_c1_corpo",
            lang,
            pers=pers_fmt,
            gbase=gbase_fmt,
            gout=gout_fmt,
            med=fmt_brl(mediana_trans_out, 0, idioma=lang),
            gmedia=fmt_brl(media_geral_cv, 0, idioma=lang),
            n_inc=fmt_int(n_inc, idioma=lang),
            pct_inc=fmt_pct(pct_gasto_inc, 2, idioma=lang),
            soma_inc=fmt_brl_compacto(soma_gasto_inc, idioma=lang),
            ceaf_obs=ceaf_obs,
        ),
        "rodape": t("res_c1_rodape", lang),
    }

    txt_clop = t(
        "res_txt_clop",
        lang,
        or_top5=fmt_dec(or_clop_top5, 4, idioma=lang),
        or_obt=fmt_dec(or_clop_obt, 4, idioma=lang),
        gasto=fmt_brl_sinal(gasto_clop, 2, idioma=lang),
    )
    txt_sacub = t(
        "res_txt_sacub",
        lang,
        or_top5=fmt_dec(or_sacub_top5, 4, idioma=lang),
        or_obt=fmt_dec(or_sacub_obt, 4, idioma=lang),
    )
    if recorte_sel == "Coracao_IC_I30_I52":
        sub_label = "I50" if somente_ic_i50 else "I30-I52 / I50"
        destaque_2 = t(
            "res_c2_destaque_ic",
            lang,
            or_sacub=fmt_dec(or_sacub_top5, 4, idioma=lang),
            or_clop=fmt_dec(or_clop_top5, 4, idioma=lang),
        )
        corpo_2 = t("res_c2_corpo_ic", lang, sub=sub_label, sacub=txt_sacub, clop=txt_clop)
    else:
        destaque_2 = t(
            "res_c2_destaque_geral",
            lang,
            or_clop=fmt_dec(or_clop_top5, 4, idioma=lang),
            or_sacub=fmt_dec(or_sacub_top5, 4, idioma=lang),
        )
        corpo_2 = t("res_c2_corpo_geral", lang, clop=txt_clop, sacub=txt_sacub)

    cartao_2 = {
        "titulo": t("res_c2_titulo", lang),
        "destaque": destaque_2,
        "corpo": corpo_2,
        "rodape": t("res_c2_rodape", lang),
    }

    cartao_3 = {
        "titulo": t("res_c3_titulo", lang),
        "destaque": t("res_c3_destaque", lang),
        "corpo": t(
            "res_c3_corpo",
            lang,
            n_inc=fmt_int(n_inc, idioma=lang),
            taxa=fmt_pct(taxa_entrada_pct, 1, idioma=lang),
            econ=fmt_brl(econ_inc, 0, idioma=lang),
        ),
        "rodape": t("res_c3_rodape", lang),
    }

    return [cartao_1, cartao_2, cartao_3]


def construir_cartoes_econometricos(
    resultados: dict[str, Any],
    idioma: str = IDIOMA_PADRAO,
) -> list[dict[str, str]]:
    """Traduz os principais resultados econometricos em 3 cartoes executivos."""
    lang = normalizar_idioma(idioma)
    m1 = resultados.get("modelo_1_trajetorias_e_incidencia", {})
    m1_val = m1.get("logit_binario_entrada_incidente_top5", {}).get(
        "validacao_fora_da_amostra_70_30", {}
    )
    auc_teste = float(m1_val.get("auc_roc_teste", 0.7059))
    brier_teste = float(m1_val.get("brier_score_teste", 0.0453))
    cal_decis = m1_val.get("calibracao_decis_teste", [])
    if isinstance(cal_decis, list) and len(cal_decis) >= 10:
        obs_d1 = float(cal_decis[0].get("risco_observado_pct", 0.913))
        obs_d10 = float(cal_decis[-1].get("risco_observado_pct", 11.913))
        pred_d10 = float(cal_decis[-1].get("risco_predito_medio_pct", 12.051))
    else:
        obs_d1 = 0.913
        obs_d10 = 11.913
        pred_d10 = 12.051
    razao_decis = int(round(obs_d10 / obs_d1)) if obs_d1 > 0 else 13

    m2 = resultados.get("modelo_2_two_part_gasto_cv", {})
    park = m2.get("teste_de_park_modificado", {})
    preg = m2.get("teste_de_pregibon", {})
    lambda_park = float(park.get("lambda_estimado", 1.8449))
    familia_park = traduzir_familia_glm(str(park.get("familia_glm_selecionada", "Gamma (lambda=2)")), lang)
    eta2_preg = float(preg.get("eta_hat2_coef", -0.0627))
    p_preg = preg.get("eta_hat2_p_valor")

    m3 = resultados.get("modelo_3_farmacoeconomia_subgrupos", {})
    rob_clop = (
        m3.get("subgrupo_doenca_isquemica_i20_i25", {})
        .get("robustez_iptw", {})
        .get("base_ceaf_clopid", {})
    )
    rob_sacub = (
        m3.get("subgrupo_insuficiencia_cardiaca_i50", {})
        .get("robustez_iptw", {})
        .get("base_ceaf_sacub", {})
    )
    max_smd_ato = max(
        float(rob_clop.get("balanco_covariaveis_smd", {}).get("max_smd_depois_ato", 0.0)),
        float(rob_sacub.get("balanco_covariaveis_smd", {}).get("max_smd_depois_ato", 0.0)),
    )
    max_smd_antes = max(
        float(rob_clop.get("balanco_covariaveis_smd", {}).get("max_smd_antes", 1.1341)),
        float(rob_sacub.get("balanco_covariaveis_smd", {}).get("max_smd_antes", 0.7797)),
    )
    or_clop_top5 = float(
        rob_clop.get("sensibilidade_overlap_weights_ato", {})
        .get("entrada_top5_incidente", {})
        .get("or_ajustada", 0.2259)
    )
    or_clop_obt = float(
        rob_clop.get("sensibilidade_overlap_weights_ato", {})
        .get("obito_hosp_cv", {})
        .get("or_ajustada", 0.3985)
    )
    gasto_clop = float(
        rob_clop.get("sensibilidade_overlap_weights_ato", {})
        .get("gasto_cv_two_part", {})
        .get("efeito_marginal_combinado_reais", -1974.16)
    )
    or_sacub_top5 = float(
        rob_sacub.get("sensibilidade_overlap_weights_ato", {})
        .get("entrada_top5_incidente", {})
        .get("or_ajustada", 0.7968)
    )
    or_sacub_obt = float(
        rob_sacub.get("sensibilidade_overlap_weights_ato", {})
        .get("obito_hosp_cv", {})
        .get("or_ajustada", 0.8256)
    )

    sens = resultados.get("sensibilidades_obrigatorias", {})
    n_coorte = int(resultados.get("descritiva_e_dinamica_temporal", {}).get("n_coorte", 460627))
    s2_tr = sens.get("S2_subamostra_sobreviventes", {}).get("transicao_bienal", {})
    s3_tr = sens.get("S3_subamostra_rastreavel", {}).get("transicao_bienal", {})
    n_s2 = int(s2_tr.get("n_total", 443135))
    reg_s2 = float(s2_tr.get("taxa_regressao_media_pct", 93.95))
    n_s3 = int(s3_tr.get("n_total", 443302))
    pers_s3 = float(s3_tr.get("taxa_persistencia_pct", 8.01))
    pct_rastreavel = (100.0 * n_s3 / n_coorte) if n_coorte > 0 else 96.24

    smd_fmt = fmt_dec(max_smd_ato, 4, idioma=lang)
    lam_fmt = fmt_dec(lambda_park, 4, idioma=lang)
    auc_fmt = fmt_dec(auc_teste, 4, idioma=lang)
    pct_rast_fmt = fmt_pct(pct_rastreavel, 2, idioma=lang)
    n_s3_fmt = fmt_int(n_s3, idioma=lang)

    return [
        {
            "titulo": t("econ_c1_titulo", lang),
            "destaque": t("econ_c1_destaque", lang, smd=smd_fmt),
            "corpo": t(
                "econ_c1_corpo",
                lang,
                smd_antes=fmt_dec(max_smd_antes, 3, idioma=lang),
                smd=smd_fmt,
                or_clop_top5=fmt_dec(or_clop_top5, 4, idioma=lang),
                or_clop_obt=fmt_dec(or_clop_obt, 4, idioma=lang),
                gasto_clop=fmt_brl_sinal(gasto_clop, 2, idioma=lang),
                or_sacub_top5=fmt_dec(or_sacub_top5, 4, idioma=lang),
                or_sacub_obt=fmt_dec(or_sacub_obt, 4, idioma=lang),
            ),
            "rodape": t("econ_c1_rodape", lang),
        },
        {
            "titulo": t("econ_c2_titulo", lang),
            "destaque": t("econ_c2_destaque", lang, lam=lam_fmt, fam=familia_park.split(" ")[0], auc=auc_fmt),
            "corpo": t(
                "econ_c2_corpo",
                lang,
                lam=lam_fmt,
                fam_full=familia_park,
                eta2=fmt_dec(eta2_preg, 4, idioma=lang),
                p_preg=fmt_pvalor(p_preg, idioma=lang),
                auc=auc_fmt,
                brier=fmt_dec(brier_teste, 4, idioma=lang),
                razao=razao_decis,
                d1=fmt_pct(obs_d1, 2, idioma=lang),
                d10=fmt_pct(obs_d10, 2, idioma=lang),
                pred10=fmt_pct(pred_d10, 2, idioma=lang),
            ),
            "rodape": t("econ_c2_rodape", lang),
        },
        {
            "titulo": t("econ_c3_titulo", lang),
            "destaque": t("econ_c3_destaque", lang, pct_rast=pct_rast_fmt, n_s3=n_s3_fmt),
            "corpo": t(
                "econ_c3_corpo",
                lang,
                n_s2=fmt_int(n_s2, idioma=lang),
                reg_s2=fmt_pct(reg_s2, 2, idioma=lang),
                pct_rast=pct_rast_fmt,
                pers_s3=fmt_pct(pers_s3, 2, idioma=lang),
            ),
            "rodape": t("econ_c3_rodape", lang),
        },
    ]


def _renderizar_cartoes_destaque(cartoes: list[dict[str, str]]) -> None:
    """Renderiza grade de 3 cartoes executivos com borda e hierarquia clara."""
    if not cartoes:
        return
    cols = st.columns(len(cartoes))
    for col, cartao in zip(cols, cartoes):
        with col:
            with st.container(border=True):
                st.markdown(f"**{cartao['titulo']}**")
                st.markdown(f":blue[**{cartao['destaque']}**]")
                st.markdown(cartao["corpo"])
                st.caption(cartao["rodape"])


@st.cache_data(show_spinner=False)
def _carregar_metadados() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    """Carrega opcoes de filtros, dicionario e resultados estatisticos opcionais."""
    opcoes = obter_opcoes_filtros(CUBO_PATH)
    dicionario = carregar_dicionario()
    resultados = carregar_resultados_estatisticos()
    return opcoes, dicionario, resultados


def _renderizar_bloco_econometrico(
    resultados: dict[str, Any] | None,
    modo_escuro: bool = True,
    idioma: str = IDIOMA_PADRAO,
) -> None:
    """Exibe selo nacional, 3 cartoes executivos, comparacao com a literatura e 4 expanders tecnicos."""
    lang = normalizar_idioma(idioma)
    st.info(t("p5_info_escopo", lang))
    st.subheader(t("p5_subheader", lang))
    if not resultados:
        st.info(t("p5_info_aguardando", lang))
        return

    df_spec, df_mod = construir_tabelas_econometricas(resultados, idioma=lang)
    if df_spec.empty and df_mod.empty:
        st.info(t("p5_info_sem_chaves", lang))
        return

    cartoes_econ = construir_cartoes_econometricos(resultados, idioma=lang)
    _renderizar_cartoes_destaque(cartoes_econ)

    st.markdown(t("p5_subtitulo_lit", lang))
    st.caption(t("p5_caption_lit", lang))
    col_lit_1, col_lit_2 = st.columns(2)
    with col_lit_1:
        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_benchmark_literatura(idioma=lang), modo_escuro),
            use_container_width=True,
        )
    with col_lit_2:
        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_benchmark_farmaco(idioma=lang), modo_escuro),
            use_container_width=True,
        )
    col_exp_1, col_exp_2 = st.columns(2)
    with col_exp_1:
        _renderizar_box_destaques(t("p5_info_lit_1", lang), modo_escuro=modo_escuro)
    with col_exp_2:
        _renderizar_box_destaques(t("p5_info_lit_2", lang), modo_escuro=modo_escuro)
    st.dataframe(construir_tabela_comparacao_literatura(idioma=lang), use_container_width=True, hide_index=True)

    col_mod = df_mod.columns[0]
    df_m1_m2 = df_mod[df_mod[col_mod].str.startswith((t("prefix_m1", lang), t("prefix_m2", lang)))]
    df_m3 = df_mod[df_mod[col_mod].str.startswith(t("prefix_subgrupo", lang))]
    df_sens = df_mod[df_mod[col_mod].str.startswith(t("prefix_sensibilidade", lang))]

    with st.expander(t("p5_exp_spec", lang, n=len(df_spec)), expanded=False):
        st.caption(t("p5_cap_spec", lang))
        st.dataframe(df_spec, use_container_width=True, hide_index=True, height=380)

    with st.expander(t("p5_exp_m1_m2", lang, n=len(df_m1_m2)), expanded=False):
        st.caption(t("p5_cap_m1_m2", lang))
        st.dataframe(df_m1_m2, use_container_width=True, hide_index=True, height=380)

    with st.expander(t("p5_exp_m3", lang, n=len(df_m3)), expanded=False):
        st.caption(t("p5_cap_m3", lang))
        st.dataframe(df_m3, use_container_width=True, hide_index=True, height=380)

    with st.expander(t("p5_exp_sens", lang, n=len(df_sens)), expanded=False):
        st.caption(t("p5_cap_sens", lang))
        st.dataframe(df_sens, use_container_width=True, hide_index=True, height=380)


_TERMOS_GLOSSARIO_ESSENCIAIS = TERMOS_GLOSSARIO_ESSENCIAIS_I18N[IDIOMA_PADRAO]


def _normalizar_texto_busca(texto: str) -> str:
    """Normaliza espacos, caixa e acentos para pesquisa tolerante no glossario."""
    texto_limpo = " ".join(str(texto).split()).casefold()
    decomposed = unicodedata.normalize("NFKD", texto_limpo)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def construir_tabela_glossario(
    dicionario: dict[str, Any],
    idioma: str = IDIOMA_PADRAO,
) -> pd.DataFrame:
    """Constroi DataFrame unificado com termos essenciais, dimensoes e metricas do cubo."""
    lang = normalizar_idioma(idioma)
    col_cat = t("glos_col_cat", lang)
    col_termo = t("glos_col_termo", lang)
    col_exp = t("glos_col_exp", lang)

    linhas: list[dict[str, str]] = [dict(item) for item in TERMOS_GLOSSARIO_ESSENCIAIS_I18N[lang]]
    dic = dicionario or {}
    dim_i18n = DIMENSOES_GLOSSARIO_I18N.get(lang, {})
    met_i18n = METRICAS_GLOSSARIO_I18N.get(lang, {})

    for chave, definicao in dic.get("dimensoes", {}).items():
        linhas.append(
            {
                col_cat: t("glos_cat_dim", lang),
                col_termo: str(chave),
                col_exp: str(dim_i18n.get(str(chave), definicao)),
            }
        )
    for chave, definicao in dic.get("metricas", {}).items():
        linhas.append(
            {
                col_cat: t("glos_cat_met", lang),
                col_termo: str(chave),
                col_exp: str(met_i18n.get(str(chave), definicao)),
            }
        )
    return pd.DataFrame(linhas, columns=[col_cat, col_termo, col_exp])


def filtrar_glossario(df_glossario: pd.DataFrame, termo_busca: str) -> pd.DataFrame:
    """Filtra o glossario de forma case-insensitive e tolerante a espacos e acentos."""
    if df_glossario is None or df_glossario.empty:
        cols = list(df_glossario.columns) if df_glossario is not None and len(df_glossario.columns) == 3 else ["Categoria", "Termo / Sigla", "Explicação"]
        return pd.DataFrame(columns=cols)
    consulta_norm = _normalizar_texto_busca(termo_busca or "")
    if not consulta_norm:
        return df_glossario.copy().reset_index(drop=True)
    tokens = consulta_norm.split()
    texto_combinado = df_glossario.astype(str).agg(" ".join, axis=1).map(_normalizar_texto_busca)
    mascara = texto_combinado.map(lambda s: all(tok in s for tok in tokens))
    return df_glossario.loc[mascara].copy().reset_index(drop=True)


def _renderizar_conclusao_nexus(idioma: str = IDIOMA_PADRAO) -> None:
    """Exibe quadro sintese de conclusao e beneficios da metodologia Nexus antes dos blocos finais."""
    lang = normalizar_idioma(idioma)
    st.subheader(t("conc_subtitulo", lang))
    with st.container(border=True):
        col_conc1, col_conc2 = st.columns(2)
        with col_conc1:
            st.markdown(t("conc_sintese_titulo", lang))
            st.markdown(t("conc_sintese_md", lang))
        with col_conc2:
            st.markdown(t("conc_beneficios_titulo", lang))
            st.markdown(t("conc_beneficios_md", lang))


def _renderizar_metodologia_geral(
    dicionario: dict[str, Any],
    expanded: bool = True,
    idioma: str = IDIOMA_PADRAO,
) -> None:
    """Exibe metodologia geral, base de dados Nexus, higiene temporal e estrategia estatistica."""
    lang = normalizar_idioma(idioma)
    with st.expander(t("met_expander_titulo", lang), expanded=expanded):
        citacao = (dicionario or {}).get(
            "citacao_obrigatoria",
            "Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Pharmacoepidemiol Drug Saf. 2026;35(6):e70391. doi:10.1002/pds.70391",
        )
        st.markdown(t("met_p1_titulo", lang))
        st.markdown(t("met_p1_md", lang, citacao=citacao))
        st.markdown(t("met_p2_titulo", lang))
        st.markdown(t("met_p2_md", lang))
        st.markdown(t("met_p3_titulo", lang))
        st.markdown(t("met_p3_md", lang))


def _renderizar_limitacoes_estruturais(
    dicionario: dict[str, Any],
    expanded: bool = True,
    idioma: str = IDIOMA_PADRAO,
    modo_escuro: bool = True,
) -> None:
    """Exibe limitacoes estruturais dos sistemas SIH/SIA e do recorte Nexus."""
    lang = normalizar_idioma(idioma)
    with st.expander(t("lim_expander_titulo", lang), expanded=expanded):
        st.markdown(t("lim_intro", lang))
        itens = LIMITACOES_DECLARADAS_I18N.get(
            lang,
            (dicionario or {}).get("limitacoes_declaradas", []),
        )
        for item in itens:
            st.markdown(f"- {item}")
        _renderizar_box_destaques(t("lim_info_uf", lang), modo_escuro=modo_escuro)


def _renderizar_glossario_pesquisavel(
    df_glossario: pd.DataFrame,
    expanded: bool = True,
    idioma: str = IDIOMA_PADRAO,
) -> None:
    """Exibe glossario pesquisavel unificado na aba de metodologia e glossario."""
    lang = normalizar_idioma(idioma)
    with st.expander(t("glos_expander_titulo", lang), expanded=expanded):
        busca_rodape = st.text_input(
            t("glos_label_busca", lang),
            key="busca_glossario_rodape",
            placeholder=t("glos_placeholder_busca", lang),
        )
        df_filtrado = filtrar_glossario(df_glossario, busca_rodape)
        st.caption(
            t("glos_caption_count", lang, n=len(df_filtrado), total=len(df_glossario))
        )
        st.dataframe(df_filtrado, use_container_width=True, hide_index=True, height=360)


def _renderizar_glossario_e_limites(
    dicionario: dict[str, Any],
    idioma: str = IDIOMA_PADRAO,
) -> None:
    """Wrapper compativel que renderiza metodologia geral, limitacoes e glossario em blocos separados."""
    lang = normalizar_idioma(idioma)
    _renderizar_metodologia_geral(dicionario, idioma=lang)
    _renderizar_limitacoes_estruturais(dicionario, idioma=lang)
    _renderizar_glossario_pesquisavel(construir_tabela_glossario(dicionario, idioma=lang), idioma=lang)


def _renderizar_contexto_pecot(
    modo_escuro: bool = True,
    usar_expander: bool = False,
    idioma: str = IDIOMA_PADRAO,
) -> None:
    """Exibe contexto fiscal do SUS, hipoteses H1/H2 e estrutura PECOT."""
    lang = normalizar_idioma(idioma)

    def _conteudo() -> None:
        col_ctx1, col_ctx2 = st.columns([1.0, 1.3])
        with col_ctx1:
            with st.container(border=True):
                st.markdown(t("ctx_restricao_titulo", lang))
                st.markdown(t("ctx_restricao_b1", lang))
                st.markdown(t("ctx_restricao_b2", lang))
                st.markdown(t("ctx_hipoteses_titulo", lang))
                st.markdown(t("ctx_h1", lang))
                st.markdown(t("ctx_h2", lang))
        with col_ctx2:
            with st.container(border=True):
                st.markdown(t("ctx_pecot_titulo", lang))
                st.markdown(
                    construir_html_pergunta_pecot(modo_escuro=modo_escuro, incluir_prefixo=False, idioma=lang),
                    unsafe_allow_html=True,
                )
                st.markdown(
                    construir_html_legenda_pecot(modo_escuro=modo_escuro, idioma=lang),
                    unsafe_allow_html=True,
                )
                st.markdown(
                    construir_html_bullets_pecot(modo_escuro=modo_escuro, idioma=lang),
                    unsafe_allow_html=True,
                )

    if usar_expander:
        with st.expander(t("ctx_expander_titulo", lang), expanded=True):
            _conteudo()
    else:
        st.subheader(t("ctx_subtitulo", lang))
        _conteudo()


@st.cache_data(show_spinner=False)
def _carregar_bytes_pdf(caminho_str: str) -> bytes | None:
    """Le os bytes de um arquivo PDF local para disponibilizacao via st.download_button."""
    caminho = Path(caminho_str)
    if not caminho.is_file():
        return None
    return caminho.read_bytes()


@st.cache_data(show_spinner=False)
def _carregar_bytes_imagem(caminho_str: str) -> bytes | None:
    """Le os bytes de uma miniatura PNG local para exibicao nas caixas de download."""
    caminho = Path(caminho_str)
    if not caminho.is_file():
        return None
    return caminho.read_bytes()


def _renderizar_downloads_documentos(idioma: str = IDIOMA_PADRAO) -> None:
    """Renderiza os cartoes de download do artigo cientifico e do poster A0 com previa visual."""
    lang = normalizar_idioma(idioma)
    st.subheader(t("dl_subtitulo", lang))
    col_art, col_pos = st.columns(2)

    with col_art:
        with st.container(border=True):
            c_img, c_info = st.columns([1.0, 1.35], vertical_alignment="center")
            with c_img:
                art_preview = _carregar_bytes_imagem(str(ARTIGO_PREVIEW_PATH))
                if art_preview is not None:
                    st.image(
                        art_preview,
                        caption=t("dl_artigo_preview_cap", lang),
                        use_container_width=True,
                    )
            with c_info:
                st.markdown(f"**{t('dl_artigo_titulo', lang)}**")
                st.caption(t("dl_artigo_desc", lang))
                artigo_bytes = _carregar_bytes_pdf(str(ARTIGO_PDF_PATH))
                if artigo_bytes is not None:
                    st.download_button(
                        label=t("dl_artigo_btn", lang),
                        data=artigo_bytes,
                        file_name="Studyathon_2026_Time03_Artigo_Cientifico.pdf",
                        mime="application/pdf",
                        type="primary",
                        use_container_width=True,
                        key="dl_pdf_artigo",
                    )
                else:
                    st.info(t("dl_artigo_indisp", lang))

    with col_pos:
        with st.container(border=True):
            c_img, c_info = st.columns([1.0, 1.35], vertical_alignment="center")
            with c_img:
                pos_preview = _carregar_bytes_imagem(str(POSTER_PREVIEW_PATH))
                if pos_preview is not None:
                    st.image(
                        pos_preview,
                        caption=t("dl_poster_preview_cap", lang),
                        use_container_width=True,
                    )
            with c_info:
                st.markdown(f"**{t('dl_poster_titulo', lang)}**")
                st.caption(t("dl_poster_desc", lang))
                poster_bytes = _carregar_bytes_pdf(str(POSTER_PDF_PATH))
                if poster_bytes is not None:
                    st.download_button(
                        label=t("dl_poster_btn", lang),
                        data=poster_bytes,
                        file_name="Studyathon_2026_Time03_Poster_A0.pdf",
                        mime="application/pdf",
                        type="primary",
                        use_container_width=True,
                        key="dl_pdf_poster",
                    )
                else:
                    st.info(t("dl_poster_indisp", lang))


def main() -> None:
    """Renderiza o fluxo narrativo unico do Dashboard Study-a-thon 2026."""
    st.session_state.setdefault("idioma_ativo", IDIOMA_PADRAO)
    idioma_inicial = normalizar_idioma(st.session_state.get("idioma_ativo", IDIOMA_PADRAO))
    st.set_page_config(
        page_title=t("page_title", idioma_inicial),
        layout="wide",
    )

    if not CUBO_PATH.exists():
        st.error(t("msg_erro_cubo_nao_encontrado", idioma_inicial, path=CUBO_PATH))
        st.stop()

    opcoes, dicionario, resultados = _carregar_metadados()

    # --- Sidebar de Idioma e Filtros ---
    with st.sidebar:
        idioma = st.selectbox(
            t("label_idioma", idioma_inicial),
            options=list(IDIOMAS.keys()),
            format_func=lambda k: IDIOMAS[k],
            key="idioma_ativo",
            help=t("help_idioma", idioma_inicial),
        )
        idioma = normalizar_idioma(idioma)
        df_glossario = construir_tabela_glossario(dicionario, idioma=idioma)

        modo_escuro = st.toggle(
            t("toggle_tema_escuro", idioma),
            value=True,
            help=t("help_tema_escuro", idioma),
        )
        if not modo_escuro:
            _aplicar_css_tema_claro()

        st.header(t("header_filtros", idioma))
        if st.button(
            t("btn_limpar_filtros", idioma),
            use_container_width=True,
            help=t("help_limpar_filtros", idioma),
        ):
            for key in ("filtro_regiao", "filtro_uf", "filtro_faixa", "filtro_sexo", "filtro_raca"):
                st.session_state[key] = []
            st.rerun()

        regioes_sel = st.multiselect(
            t("label_filtro_regiao", idioma),
            options=opcoes["regiao_res"],
            default=[],
            format_func=lambda k: traduzir_regiao(k, idioma),
            key="filtro_regiao",
            help=t("help_filtro_regiao", idioma),
        )
        if regioes_sel:
            ufs_disp = sorted(
                {uf for reg in regioes_sel for uf in opcoes["uf_por_regiao"].get(reg, [])}
            )
        else:
            ufs_disp = opcoes["uf_res"]

        ufs_sel = st.multiselect(
            t("label_filtro_uf", idioma),
            options=ufs_disp,
            default=[],
            key="filtro_uf",
            help=t("help_filtro_uf", idioma),
        )
        faixas_sel = st.multiselect(
            t("label_filtro_faixa", idioma),
            options=opcoes["faixa_etaria"],
            default=[],
            key="filtro_faixa",
            help=t("help_filtro_faixa", idioma),
        )
        sexos_sel = st.multiselect(
            t("label_filtro_sexo", idioma),
            options=opcoes["sexo"],
            default=[],
            format_func=lambda k: traduzir_sexo(k, idioma),
            key="filtro_sexo",
            help=t("help_filtro_sexo", idioma),
        )
        racas_sel = st.multiselect(
            t("label_filtro_raca", idioma),
            options=opcoes["raca_cor"],
            default=[],
            format_func=lambda k: traduzir_raca_cor(k, idioma),
            key="filtro_raca",
            help=t("help_filtro_raca", idioma),
        )
        st.caption(t("caption_sidebar_dados", idioma))
        st.divider()
        with st.popover(
            t("popover_glossario", idioma),
            use_container_width=True,
            help=t("help_popover_glossario", idioma),
        ):
            busca_popup = st.text_input(
                t("label_busca_glossario_popup", idioma),
                key="busca_glossario_popup",
                placeholder=t("placeholder_busca_glossario_popup", idioma),
            )
            df_pop = filtrar_glossario(df_glossario, busca_popup)
            st.caption(t("caption_termos_encontrados", idioma, n=len(df_pop)))
            st.dataframe(df_pop, use_container_width=True, hide_index=True, height=280)

    # --- Cabecalho Clinico Compacto + Seletor Principal no Topo ---
    st.title(t("titulo_principal", idioma))
    recortes_idioma = obter_recortes_clinicos(idioma)

    col_sel1, col_sel2 = st.columns([3, 1.5])
    with col_sel1:
        recorte_sel = st.radio(
            t("label_recorte_principal", idioma),
            options=list(recortes_idioma.keys()),
            format_func=lambda k: recortes_idioma[k],
            horizontal=True,
            help=t("help_recorte_principal", idioma),
        )
    with col_sel2:
        somente_ic_i50 = False
        if recorte_sel == "Coracao_IC_I30_I52":
            somente_ic_i50 = st.checkbox(
                t("label_checkbox_i50", idioma),
                value=False,
                help=t("help_checkbox_i50", idioma),
            )

    filtros = FiltrosCubo(
        recorte_clinico=recorte_sel,
        somente_ic_i50=somente_ic_i50,
        regioes=tuple(regioes_sel),
        ufs=tuple(ufs_sel),
        faixas_etarias=tuple(faixas_sel),
        sexos=tuple(sexos_sel),
        racas_cores=tuple(racas_sel),
    )

    resumo = consultar_resumo_kpis(filtros)
    n_pac = int(resumo["n_pacientes"])
    titulo_recorte = (
        t("titulo_recorte_i50", idioma)
        if (recorte_sel == "Coracao_IC_I30_I52" and somente_ic_i50)
        else recortes_idioma[recorte_sel]
    )
    regiao_anual = regioes_sel[0] if len(regioes_sel) == 1 and not ufs_sel else "Brasil"
    regiao_anual_lbl = traduzir_regiao(regiao_anual, idioma)
    filtro_demo_ou_uf_ativo = bool(ufs_sel or faixas_sel or sexos_sel or racas_sel or len(regioes_sel) > 1)

    paginas = obter_paginas_dashboard(idioma)
    st.session_state.setdefault("pagina_ativa", "visao_geral")
    chaves_validas = {p["chave"] for p in paginas}
    if st.session_state.get("pagina_ativa") not in chaves_validas:
        st.session_state["pagina_ativa"] = "visao_geral"

    _aplicar_css_navegacao(modo_escuro)

    nav_cols = st.columns(len(paginas))
    for col, p in zip(nav_cols, paginas):
        with col:
            ativa = st.session_state["pagina_ativa"] == p["chave"]
            if st.button(
                p["rotulo"],
                key=f"nav_btn_{p['chave']}",
                type="primary" if ativa else "secondary",
                use_container_width=True,
                help=p["descricao"],
            ):
                if not ativa:
                    navegar_para_pagina(p["chave"])
                    st.rerun()

    chave_ativa = st.session_state["pagina_ativa"]
    idx_pagina = obter_indice_pagina(chave_ativa)
    pagina_atual = paginas[idx_pagina]
    st.markdown(
        t("subtitulo_pagina_atual", idioma, idx=idx_pagina + 1, total=len(paginas), titulo=pagina_atual["titulo"])
    )
    st.caption(pagina_atual["descricao"])
    st.divider()

    if n_pac == 0:
        if chave_ativa in ("visao_geral", "trajetorias", "geografia", "simulador"):
            st.warning(t("msg_nenhum_paciente", idioma))
        elif chave_ativa == "evidencias":
            _renderizar_bloco_econometrico(resultados, modo_escuro=modo_escuro, idioma=idioma)
        elif chave_ativa == "metodologia":
            st.caption(t("caption_escopo_documental_fixo", idioma))
            _renderizar_downloads_documentos(idioma=idioma)
            _renderizar_contexto_pecot(modo_escuro=modo_escuro, usar_expander=False, idioma=idioma)
            _renderizar_conclusao_nexus(idioma=idioma)
            _renderizar_metodologia_geral(dicionario, expanded=True, idioma=idioma)
            _renderizar_limitacoes_estruturais(dicionario, expanded=True, idioma=idioma, modo_escuro=modo_escuro)
            _renderizar_glossario_pesquisavel(df_glossario, expanded=True, idioma=idioma)
        _renderizar_navegacao_inferior(idx_pagina, idioma=idioma)
        return

    if chave_ativa in ("visao_geral", "trajetorias"):
        df_traj = consultar_trajetorias(filtros)
        regressao_pct = float(resumo.get("taxa_regressao_pct", 0.0))
        persistencia_pct = float(resumo.get("taxa_persistencia_pct", 0.0))
        inc_rows = (
            df_traj[df_traj["trajetoria_cv"] == "Incidente_Novo_Top5"]
            if not df_traj.empty and "trajetoria_cv" in df_traj.columns
            else pd.DataFrame()
        )
        n_inc_vivo = int(inc_rows.iloc[0]["n_pacientes"]) if not inc_rows.empty else int(resumo.get("n_incidentes_top5", 0))
        pct_gasto_inc_vivo = float(inc_rows.iloc[0]["pct_gasto_cv_out"]) if not inc_rows.empty else 0.0

        trans_info = (
            df_traj[df_traj["trajetoria_cv"] == "Transitorio_Saiu"]
            if not df_traj.empty and "trajetoria_cv" in df_traj.columns
            else pd.DataFrame()
        )
        if not trans_info.empty:
            g_trans_base = float(trans_info.iloc[0]["gasto_medio_base_cv"])
            g_trans_out = float(trans_info.iloc[0]["gasto_medio_out_cv"])
            med_trans_out = float(trans_info.iloc[0]["mediana_gasto_cv_out"])
        else:
            g_trans_base, g_trans_out, med_trans_out = 19806.0, 949.0, 10.0
        g_media_geral = float(resumo["soma_gasto_out_cv"]) / n_pac if n_pac > 0 else 2001.0

    # =========================================================================
    # PAGINA 1: VISAO GERAL
    # =========================================================================
    if chave_ativa == "visao_geral":
        resumos_assistenciais = construir_resumos_assistenciais(
            resumo=resumo,
            df_traj=df_traj,
            resultados=resultados,
            recorte_sel=recorte_sel,
            somente_ic_i50=somente_ic_i50,
            idioma=idioma,
        )
        df_pareto = consultar_pareto_distribuicao(recorte_sel, regiao=regiao_anual, somente_ic_i50=somente_ic_i50)

        or_ceaf_m1 = 0.5144
        if isinstance(resultados, dict):
            coefs_m1 = (
                resultados.get("modelo_1_trajetorias_e_incidencia", {})
                .get("logit_binario_entrada_incidente_top5", {})
                .get("modelo_completo_sob_risco", {})
                .get("coeficientes", [])
            )
            for coef in coefs_m1:
                if isinstance(coef, dict) and coef.get("termo") == "base_ceaf_qualquer_cv":
                    or_ceaf_m1 = float(coef.get("or_ajustada", 0.5144))
                    break

        econ_inc_s6 = float(
            (resultados or {})
            .get("sensibilidades_obrigatorias", {})
            .get("S6_impacto_orcamentario_e_bps", {})
            .get("linha_de_base_incidentes", {})
            .get("economia_potencial_por_incidente_evitado_reais", 25008.09)
        )

        st.caption(t("caption_escopo_dinamico", idioma))

        # --- 3 Caixas Destacadas lado a lado ---
        box1, box2, box3 = st.columns(3)
        with box1:
            with st.container(border=True):
                st.markdown(f"**{t('box1_titulo', idioma)}**")
                st.markdown(
                    construir_html_pergunta_pecot(modo_escuro=modo_escuro, incluir_prefixo=False, idioma=idioma),
                    unsafe_allow_html=True,
                )
                st.markdown(
                    construir_html_legenda_pecot(modo_escuro=modo_escuro, idioma=idioma),
                    unsafe_allow_html=True,
                )
                st.caption(t("box1_caption", idioma))
        with box2:
            with st.container(border=True):
                st.markdown(f"**{t('box2_titulo', idioma)}**")
                st.markdown(f":blue[**{resumos_assistenciais[0]['destaque']}**]")
                st.markdown(
                    t(
                        "box2_corpo",
                        idioma,
                        reg=fmt_pct(regressao_pct, 2, idioma=idioma),
                        gbase=fmt_brl(g_trans_base, 0, idioma=idioma),
                        gout=fmt_brl(g_trans_out, 0, idioma=idioma),
                        pers=fmt_pct(persistencia_pct, 2, idioma=idioma),
                        pct_inc=fmt_pct(pct_gasto_inc_vivo, 2, idioma=idioma),
                        n_inc=fmt_int(n_inc_vivo, idioma=idioma),
                        or_ceaf=fmt_dec(or_ceaf_m1, 2, idioma=idioma),
                    )
                )
                st.caption(resumos_assistenciais[1]["destaque"])
        with box3:
            with st.container(border=True):
                st.markdown(f"**{t('box3_titulo', idioma)}**")
                st.markdown(f":blue[**{resumos_assistenciais[2]['destaque']}**]")
                st.markdown(
                    t(
                        "box3_corpo",
                        idioma,
                        n_inc=fmt_int(n_inc_vivo, idioma=idioma),
                        econ=fmt_brl(econ_inc_s6, 0, idioma=idioma),
                    )
                )
                st.caption(resumos_assistenciais[2]["rodape"])

        # --- 4 KPI Cards com Denominador Explicito ---
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            pct_ativos = 100.0 * resumo["n_ativos_2425"] / n_pac if n_pac > 0 else 0.0
            st.metric(
                label=t("kpi1_label", idioma),
                value=fmt_int(n_pac, idioma=idioma),
                delta=t(
                    "kpi1_delta",
                    idioma,
                    pct=fmt_pct(pct_ativos, idioma=idioma),
                    ativos=fmt_int(resumo["n_ativos_2425"], idioma=idioma),
                    total=fmt_int(n_pac, idioma=idioma),
                ),
                delta_color="off",
                help=t("kpi1_help", idioma),
            )
        with k2:
            st.metric(
                label=t("kpi2_label", idioma),
                value=t("kpi2_value", idioma, pct=fmt_pct(float(resumo["taxa_regressao_pct"]), idioma=idioma)),
                delta=t(
                    "kpi2_delta",
                    idioma,
                    pers=fmt_pct(float(resumo["taxa_persistencia_pct"]), idioma=idioma),
                    n_pers=fmt_int(resumo["n_persistentes_top5"], idioma=idioma),
                    n_top5=fmt_int(resumo["n_top5_base"], idioma=idioma),
                    n_inc=fmt_int(resumo["n_incidentes_top5"], idioma=idioma),
                ),
                delta_color="off",
                help=t("kpi2_help", idioma),
            )
        with k3:
            rotulo_quantil = t("kpi3_rotulo_exato", idioma) if resumo["fonte_quantil"] == "exato" else t("kpi3_rotulo_ponderado", idioma)
            valor_gasto_kpi = fmt_brl_compacto(float(resumo["soma_gasto_out"]), idioma=idioma)
            if recorte_sel == "Geral_CV":
                detalhe_gasto = t(
                    "kpi3_detalhe_geral",
                    idioma,
                    med=fmt_brl(float(resumo["mediana_gasto_out"]), 0, idioma=idioma),
                    iiq=fmt_brl(float(resumo["iiq_gasto_out"]), 0, idioma=idioma),
                    rot=rotulo_quantil,
                    sih=fmt_pct(float(resumo["pct_sih_out"]), idioma=idioma),
                )
            else:
                detalhe_gasto = t(
                    "kpi3_detalhe_subgrupo",
                    idioma,
                    cv=fmt_brl_compacto(float(resumo["soma_gasto_out_cv"]), idioma=idioma),
                    med=fmt_brl(float(resumo["mediana_gasto_out"]), 0, idioma=idioma),
                    rot=rotulo_quantil,
                )
            st.metric(
                label=t("kpi3_label", idioma, recorte=titulo_recorte.split("(")[0].strip()),
                value=valor_gasto_kpi,
                delta=detalhe_gasto,
                delta_color="off",
                help=t("kpi3_help", idioma),
            )
        with k4:
            st.metric(
                label=t("kpi4_label", idioma),
                value=fmt_pct(float(resumo["taxa_mortalidade_cv_pct"]), 2, idioma=idioma),
                delta=t(
                    "kpi4_delta",
                    idioma,
                    obitos=fmt_int(resumo["n_obitos_cv_2425"], idioma=idioma),
                    total=fmt_int(n_pac, idioma=idioma),
                    aihs=fmt_dec(float(resumo["int_por_100_pac"]), 1, idioma=idioma),
                ),
                delta_color="off",
                help=t("kpi4_help", idioma),
            )

        st.caption(
            t(
                "caption_resumo_kpis",
                idioma,
                recorte=titulo_recorte,
                n_top5=fmt_int(resumo["n_top5_base"], idioma=idioma),
                n_inc=fmt_int(resumo["n_incidentes_top5"], idioma=idioma),
                pct_inc=fmt_pct(float(resumo["taxa_entrada_incidente_pct"]), idioma=idioma),
                uti=fmt_int(resumo["n_diarias_uti_cv_2425"], idioma=idioma),
            )
        )

        # --- 2 Graficos de Sintese lado a lado ---
        st.subheader(t("subtitulo_pareto_composicao", idioma))
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_pareto(df_pareto, titulo_recorte, regiao_anual, idioma=idioma), modo_escuro),
                use_container_width=True,
            )
        with c2:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_composicao_sih_sia(df_traj, idioma=idioma), modo_escuro),
                use_container_width=True,
            )
        _renderizar_box_destaques(t("info_pareto_composicao", idioma), modo_escuro=modo_escuro)

    # =========================================================================
    # PAGINA 2: TRAJETORIA DOS PACIENTES
    # =========================================================================
    elif chave_ativa == "trajetorias":
        df_anual = consultar_curva_anual_persistencia(recorte_sel, regiao=regiao_anual, somente_ic_i50=somente_ic_i50)

        st.caption(t("p2_caption_escopo", idioma))
        st.subheader(t("p2_subtitulo_dinamica", idioma))
        t1, t2 = st.columns(2)
        with t1:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_trajetorias_gasto(df_traj, idioma=idioma), modo_escuro),
                use_container_width=True,
            )
        with t2:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_trajetorias_mortalidade(df_traj, idioma=idioma), modo_escuro),
                use_container_width=True,
            )

        _renderizar_box_destaques(
            t(
                "p2_info_trajetorias",
                idioma,
                reg=fmt_pct(float(resumo["taxa_regressao_pct"]), 1, idioma=idioma),
                pers=fmt_pct(float(resumo["taxa_persistencia_pct"]), 1, idioma=idioma),
                gbase=fmt_brl(g_trans_base, 0, idioma=idioma),
                gout=fmt_brl(g_trans_out, 0, idioma=idioma),
                med=fmt_brl(med_trans_out, 0, idioma=idioma),
                gmedia=fmt_brl(g_media_geral, 0, idioma=idioma),
                pct_inc=fmt_pct(pct_gasto_inc_vivo, 1, idioma=idioma),
            ),
            modo_escuro=modo_escuro,
        )

        if not df_traj.empty:
            rot_tab_traj = ROTULOS_TABELA_TRAJ_I18N[idioma]
            df_traj_tab = pd.DataFrame(
                {
                    t("tab_traj_col_traj", idioma): df_traj["trajetoria_cv"].map(lambda k: rot_tab_traj.get(k, str(k))),
                    t("tab_traj_col_pac", idioma): df_traj["n_pacientes"].map(lambda v: fmt_int(v, idioma=idioma)),
                    t("tab_traj_col_pct_coorte", idioma): df_traj["pct_pacientes"].map(lambda v: fmt_pct(v, 2, idioma=idioma)),
                    t("tab_traj_col_gasto_base", idioma): df_traj["gasto_medio_base_cv"].map(lambda v: fmt_brl(v, 0, idioma=idioma)),
                    t("tab_traj_col_gasto_out", idioma): df_traj["gasto_medio_out_cv"].map(lambda v: fmt_brl(v, 0, idioma=idioma)),
                    t("tab_traj_col_mediana", idioma): df_traj["mediana_gasto_cv_out"].map(lambda v: fmt_brl(v, 0, idioma=idioma)),
                    t("tab_traj_col_pct_gasto", idioma): df_traj["pct_gasto_cv_out"].map(lambda v: fmt_pct(v, 1, idioma=idioma)),
                    t("tab_traj_col_obitos", idioma): df_traj["n_obitos_cv_2425"].map(lambda v: fmt_int(v, idioma=idioma)),
                    t("tab_traj_col_mort", idioma): df_traj["taxa_mortalidade_cv_pct"].map(lambda v: fmt_pct(v, 2, idioma=idioma)),
                    t("tab_traj_col_aihs", idioma): df_traj["int_por_paciente"].map(lambda v: fmt_dec(v, 2, idioma=idioma)),
                }
            )
            st.dataframe(df_traj_tab, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader(t("p2_subtitulo_anual", idioma))
        s1, s2 = st.columns(2)
        with s1:
            if filtro_demo_ou_uf_ativo:
                st.caption(t("p2_caption_serie_uf", idioma, regiao=regiao_anual_lbl))
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_serie_anual(df_anual, titulo_recorte, regiao_anual, idioma=idioma), modo_escuro),
                use_container_width=True,
            )
        with s2:
            eixos_idioma = obter_eixos_equidade(idioma)
            eixo_sel = st.selectbox(
                t("p2_label_eixo", idioma),
                options=list(eixos_idioma.keys()),
                format_func=lambda k: eixos_idioma[k],
                index=2,
                help=t("p2_help_eixo", idioma),
            )
            df_dim = consultar_comparacao_dimensao(filtros, dimensao=eixo_sel)
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_equidade_ceaf(df_dim, eixo_sel, idioma=idioma), modo_escuro),
                use_container_width=True,
            )
        _renderizar_box_destaques(t("p2_info_anual", idioma), modo_escuro=modo_escuro)

    # =========================================================================
    # PAGINA 3: ANALISE GEOGRAFICA (UFS)
    # =========================================================================
    elif chave_ativa == "geografia":
        st.caption(t("p3_caption_escopo", idioma))
        df_uf_prop = consultar_proporcionalidade_uf(filtros)
        st.subheader(t("p3_subtitulo", idioma))
        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_proporcionalidade_uf(df_uf_prop, idioma=idioma), modo_escuro),
            use_container_width=True,
        )
        _renderizar_box_destaques(t("p3_info", idioma), modo_escuro=modo_escuro)

    # =========================================================================
    # PAGINA 4: SIMULADOR FINANCEIRO
    # =========================================================================
    elif chave_ativa == "simulador":
        st.caption(t("p4_caption_escopo", idioma))
        st.subheader(t("p4_subtitulo", idioma))
        st.caption(t("p4_caption_como_usar", idioma))
        estrategias_idioma = obter_estrategias_simulador(idioma)
        sim_col1, sim_col2, sim_col3, sim_col4 = st.columns([1.8, 1, 1, 1])
        with sim_col1:
            estrategia_sel = st.selectbox(
                t("p4_label_estrategia", idioma),
                options=list(estrategias_idioma.keys()),
                format_func=lambda k: estrategias_idioma[k],
                index=0,
                help=t("p4_help_estrategia", idioma),
            )
        with sim_col2:
            reducao_pct = st.slider(
                t("p4_label_reducao", idioma),
                min_value=5,
                max_value=50,
                value=20,
                step=5,
                help=t("p4_help_reducao", idioma),
            )
        with sim_col3:
            custo_mensal = st.slider(
                t("p4_label_custo", idioma),
                min_value=15,
                max_value=250,
                value=50,
                step=5,
                help=t("p4_help_custo", idioma),
            )
        with sim_col4:
            meses_prog = st.slider(
                t("p4_label_meses", idioma),
                min_value=6,
                max_value=24,
                value=12,
                step=6,
                help=t("p4_help_meses", idioma),
            )

        base_sim = consultar_subgrupo_simulador(filtros, estrategia_sel)
        sim = calcular_simulacao_orcamentaria(
            base_sim,
            reducao_incidente_pct=float(reducao_pct),
            custo_mensal_navegacao=float(custo_mensal),
            meses_programa=int(meses_prog),
        )

        sc1, sc2, sc3, sc4 = st.columns(4)
        with sc1:
            st.metric(
                t("p4_kpi1_titulo", idioma),
                fmt_int(sim["n_elegiveis_alvo"], idioma=idioma),
                delta=t("p4_kpi1_delta", idioma, n=fmt_int(sim["n_incidentes_esperados"], idioma=idioma)),
                delta_color="off",
                help=t("p4_kpi1_help", idioma),
            )
        with sc2:
            st.metric(
                t("p4_kpi2_titulo", idioma),
                fmt_int(sim["casos_top5_evitados"], idioma=idioma),
                delta=t("p4_kpi2_delta", idioma, n=fmt_int(sim["internacoes_evitaveis"], idioma=idioma)),
                delta_color="off",
                help=t("p4_kpi2_help", idioma),
            )
        with sc3:
            st.metric(
                t("p4_kpi3_titulo", idioma),
                fmt_brl_compacto(sim["economia_bruta"], idioma=idioma),
                delta=t(
                    "p4_kpi3_delta",
                    idioma,
                    custo=fmt_brl_compacto(sim["custo_programa"], idioma=idioma),
                    roi=fmt_dec(sim["roi_razao"], 2, idioma=idioma),
                ),
                delta_color="off",
                help=t("p4_kpi3_help", idioma),
            )
        with sc4:
            st.metric(
                t("p4_kpi4_titulo", idioma),
                fmt_brl_compacto(sim["economia_liquida"], idioma=idioma),
                delta=t("p4_kpi4_delta", idioma, eq=fmt_brl(sim["custo_mensal_equilibrio"], 2, idioma=idioma)),
                delta_color="normal" if sim["economia_liquida"] >= 0 else "inverse",
                help=t("p4_kpi4_help", idioma),
            )

        _renderizar_box_destaques(
            t(
                "p4_info_economia",
                idioma,
                inc=fmt_brl(float(base_sim["custo_incremental_incidente"]), 2, idioma=idioma),
                alvo=fmt_int(sim["n_elegiveis_alvo"], idioma=idioma),
                custo_mes=fmt_brl(float(custo_mensal), 2, idioma=idioma),
                eq=fmt_brl(sim["custo_mensal_equilibrio"], 2, idioma=idioma),
            ),
            modo_escuro=modo_escuro,
        )

        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_simulador(sim, idioma=idioma), modo_escuro),
            use_container_width=True,
        )

        if resultados:
            df_bia, df_bps = construir_tabelas_bia_bps(resultados, idioma=idioma)
            if not df_bia.empty or not df_bps.empty:
                with st.expander(t("p4_expander_s6", idioma), expanded=False):
                    st.caption(t("p4_caption_escopo_s6", idioma))
                    s6_base = (
                        resultados.get("sensibilidades_obrigatorias", {})
                        .get("S6_impacto_orcamentario_e_bps", {})
                        .get("linha_de_base_incidentes", {})
                    )
                    if s6_base:
                        st.caption(
                            t(
                                "p4_caption_base_s6",
                                idioma,
                                g_inc=fmt_brl(float(s6_base["gasto_medio_incidente_reais"]), 2, idioma=idioma),
                                g_est=fmt_brl(float(s6_base["gasto_medio_estavel_reais"]), 2, idioma=idioma),
                                econ=fmt_brl(float(s6_base["economia_potencial_por_incidente_evitado_reais"]), 2, idioma=idioma),
                            )
                        )
                    col_b1, col_b2 = st.columns(2)
                    with col_b1:
                        st.markdown(t("p4_subtitulo_bia", idioma))
                        if not df_bia.empty:
                            st.dataframe(df_bia, use_container_width=True, hide_index=True)
                    with col_b2:
                        st.markdown(t("p4_subtitulo_bps", idioma))
                        if not df_bps.empty:
                            st.dataframe(df_bps, use_container_width=True, hide_index=True)

    # =========================================================================
    # PAGINA 5: EVIDENCIAS E LITERATURA
    # =========================================================================
    elif chave_ativa == "evidencias":
        _renderizar_bloco_econometrico(resultados, modo_escuro=modo_escuro, idioma=idioma)

    # =========================================================================
    # PAGINA 6: METODOLOGIA E GLOSSARIO
    # =========================================================================
    elif chave_ativa == "metodologia":
        st.caption(t("p6_caption_escopo", idioma))
        _renderizar_downloads_documentos(idioma=idioma)
        _renderizar_contexto_pecot(modo_escuro=modo_escuro, usar_expander=False, idioma=idioma)
        _renderizar_conclusao_nexus(idioma=idioma)
        _renderizar_metodologia_geral(dicionario, expanded=True, idioma=idioma)
        _renderizar_limitacoes_estruturais(dicionario, expanded=True, idioma=idioma, modo_escuro=modo_escuro)
        _renderizar_glossario_pesquisavel(df_glossario, expanded=True, idioma=idioma)

    _renderizar_navegacao_inferior(idx_pagina, idioma=idioma)


if __name__ == "__main__":
    main()
