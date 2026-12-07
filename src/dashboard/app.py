"""Dashboard interativo (Entrega B): Study-a-thon 2026 (Time 03 Coracao Gauderio).

Le exclusivamente os artefatos agregados leves em dados/deploy/ via DuckDB/Parquet
(e opcionalmente resultados_estatisticos.json), garantindo resposta < 1s.
"""

from __future__ import annotations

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

RECORTES_CLINICOS = {
    "Geral_CV": "Geral Cardiovascular (I00-I99)",
    "Isquemica_I20_I25": "Doença Isquêmica (I20-I25)",
    "Coracao_IC_I30_I52": "Outras Doenças do Coração e IC (I30-I52 / I50)",
}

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

PAGINAS_DASHBOARD: tuple[dict[str, str], ...] = (
    {
        "chave": "visao_geral",
        "rotulo": "1. Visão Geral",
        "titulo": "Visão Geral: Pergunta, Achados e Síntese",
        "descricao": "Responde às três perguntas centrais e resume os indicadores principais.",
    },
    {
        "chave": "trajetorias",
        "rotulo": "2. Trajetórias",
        "titulo": "Trajetória dos Pacientes (2022-2025)",
        "descricao": "Compara estabilidade, saída do Top 5%, novos entrantes e evolução anual.",
    },
    {
        "chave": "geografia",
        "rotulo": "3. Análise por UF",
        "titulo": "Análise Geográfica e Proporcionalidade por UF",
        "descricao": "Contrasta gasto bruto vs. gasto médio por paciente e cobertura de CEAF nos 27 estados.",
    },
    {
        "chave": "simulador",
        "rotulo": "4. Simulador SUS",
        "titulo": "Simulador Interativo de Impacto Orçamentário",
        "descricao": "Permite testar públicos-alvo, redução de casos, custo mensal e ponto de equilíbrio.",
    },
    {
        "chave": "evidencias",
        "rotulo": "5. Evidências",
        "titulo": "Evidências Estatísticas e Comparação com a Literatura",
        "descricao": "Resultados ajustados na coorte completa, benchmarks internacionais e detalhamento técnico.",
    },
    {
        "chave": "metodologia",
        "rotulo": "6. Metodologia",
        "titulo": "Metodologia Nexus, Limitações e Glossário",
        "descricao": "Detalha a pergunta PECOT, os benefícios da metodologia Nexus, limitações e glossário.",
    },
)


def obter_cores_pecot(modo_escuro: bool = True) -> dict[str, str]:
    """Retorna paleta PECOT adaptada ao tema escuro ou claro."""
    return dict(CORES_PECOT_ESCURO if modo_escuro else CORES_PECOT_CLARO)


def construir_html_pergunta_pecot(modo_escuro: bool = True, incluir_prefixo: bool = True) -> str:
    """Constroi a pergunta de pesquisa em formato natural com destaque colorido por elemento PECOT."""
    cores = obter_cores_pecot(modo_escuro)
    pergunta = (
        f'Em <span style="color: {cores["P"]}; font-weight: 600;">(P) adultos do SUS com doenças '
        f'cardiometabólicas</span>, como '
        f'<span style="color: {cores["E"]}; font-weight: 600;">(E) o acesso prévio à farmácia de alto '
        f'custo (CEAF) e ao cuidado ambulatorial</span>, '
        f'<span style="color: {cores["C"]}; font-weight: 600;">(C) em comparação a pacientes sem esse '
        f'acompanhamento</span>, associam-se '
        f'<span style="color: {cores["O"]}; font-weight: 600;">(O) ao risco de entrar nos 5% maiores '
        f'gastos cardiovasculares, ao custo total e ao óbito hospitalar</span> '
        f'<span style="color: {cores["T"]}; font-weight: 600;">(T) nos dois anos seguintes '
        f'(2024-2025 vs. 2022-2023)</span>?'
    )
    if incluir_prefixo:
        return f'<p style="font-size: 1.03rem; line-height: 1.55; margin-bottom: 0.65rem;"><strong>Pergunta de Pesquisa (PECOT):</strong> {pergunta}</p>'
    return f'<p style="font-size: 0.98rem; line-height: 1.55; margin-bottom: 0.55rem;">{pergunta}</p>'


def construir_html_legenda_pecot(modo_escuro: bool = True) -> str:
    """Constroi legenda visual compacta explicando o codigo de cores PECOT."""
    cores = obter_cores_pecot(modo_escuro)
    fundo_pill = "rgba(255, 255, 255, 0.05)" if modo_escuro else "rgba(15, 23, 42, 0.04)"
    cor_texto_aux = "#CBD5E1" if modo_escuro else "#475569"
    itens = [
        ("P", "População"),
        ("E", "Exposição"),
        ("C", "Comparação"),
        ("O", "Desfecho"),
        ("T", "Tempo"),
    ]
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
        f'Código de cores:</span>{badges}</div>'
    )


def construir_html_bullets_pecot(modo_escuro: bool = True) -> str:
    """Constroi os cinco bullets explicativos PECOT em linguagem acessivel e colorida."""
    cores = obter_cores_pecot(modo_escuro)
    itens = [
        (
            "P",
            "P (População)",
            "460.627 adultos (18 anos ou mais) acompanhados no SUS por condições cardiometabólicas "
            "entre 2022 e 2023 e vivos ao final de 2023.",
        ),
        (
            "E",
            "E (Exposição)",
            "Acesso prévio (2022-2023) a medicamentos cardioprotetores na farmácia de alto custo do SUS "
            "(CEAF: Dapagliflozina, Sacubitril/Valsartana, Atorvastatina e Clopidogrel), consulta com "
            "cardiologista, ecocardiograma, uso frequente de pronto atendimento (UPA) e perfil clínico e regional.",
        ),
        (
            "C",
            "C (Comparação)",
            "Quatro perfis de evolução de gasto (quem permanece nos 5% maiores gastos, quem entra como "
            "caso novo, quem sai do topo após evento agudo e quem segue em baixo custo), além da "
            "comparação entre usuários e não usuários do CEAF na Doença Isquêmica (I20-I25) e na "
            "Insuficiência Cardíaca (I50).",
        ),
        (
            "O",
            "O (Desfecho)",
            "(1) Risco de permanecer ou entrar nos 5% maiores gastos cardiovasculares; (2) gasto total "
            "do SUS com internações hospitalares e atendimentos ambulatoriais; e (3) óbitos ocorridos "
            "durante internações cardiovasculares em 2024-2025.",
        ),
        (
            "T",
            "T (Tempo)",
            "Acompanhamento em dois períodos consecutivos e separados (2022-2023 como ponto de partida "
            "e 2024-2025 para avaliação dos desfechos), complementado pela série anual de 2022 a 2025.",
        ),
    ]
    linhas = "".join(
        f'<li style="border-left: 3px solid {cores[letra]}; padding-left: 0.65rem; '
        f'margin-bottom: 0.52rem; font-size: 0.92rem; line-height: 1.45;">'
        f'<span style="color: {cores[letra]}; font-weight: 700;">{rotulo}:</span> {texto}</li>'
        for letra, rotulo, texto in itens
    )
    return f'<ul style="list-style: none; padding-left: 0; margin: 0.25rem 0 0 0;">{linhas}</ul>'

NOMES_CURTOS_TRAJ = {
    "Persistente_Top5": "Persistente Top 5%",
    "Incidente_Novo_Top5": "Incidente (Novo Top 5%)",
    "Transitorio_Saiu": "Transitório (Saiu)",
    "Estavel_Baixo_Custo": "Estável (Baixo Custo)",
}

ROTULOS_TABELA_TRAJ = {
    "Persistente_Top5": "Persistente (Top 5% nos dois biênios)",
    "Incidente_Novo_Top5": "Incidente (Novo Top 5% em 2024-2025)",
    "Transitorio_Saiu": "Transitório (Saiu do Top 5%)",
    "Estavel_Baixo_Custo": "Estável (Baixo custo nos dois biênios)",
}

ROTULOS_RACA_COR = {
    "BRANCA": "Branca",
    "PARDA": "Parda",
    "PRETA": "Preta",
    "AMARELA": "Amarela",
    "INDIGENA": "Indígena",
    "NAO_DECLARADA": "Não Declarada",
}

ESTRATEGIAS_SIMULADOR = {
    "upa_sem_ceaf": "Alto risco: UPA frequente (>= 3) sem CEAF (não-Top5 basal)",
    "sem_ceaf": "Lacuna farmacológica: Todos sem CEAF cardioprotetor (não-Top5 basal)",
    "todos_nao_top5": "Cobertura ampla: Todos os pacientes não-Top5 na linha de base",
}

EIXOS_EQUIDADE_REGIONAL = {
    "regiao_res": "Macrorregião de Residência",
    "raca_cor": "Raça/Cor (Equidade)",
    "base_ceaf_qualquer_cv": "Acesso a Terapia Cardioprotetora no CEAF (2022-2023)",
    "base_upa_frequente_3p": "Uso Reativo de UPA >= 3 atendimentos (2022-2023)",
    "faixa_etaria": "Faixa Etária",
}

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


def fmt_int(valor: int | float) -> str:
    """Formata inteiro com separador de milhar brasileiro."""
    return f"{int(round(valor)):,}".replace(",", ".")


def fmt_pct(valor: float, casas: int = 1) -> str:
    """Formata percentual com virgula decimal."""
    return f"{valor:.{casas}f}%".replace(".", ",")


def fmt_dec(valor: float, casas: int = 1) -> str:
    """Formata numero decimal no padrao brasileiro."""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_brl(valor: float, casas: int = 2) -> str:
    """Formata valor monetario em reais (R$)."""
    return f"R$ {fmt_dec(valor, casas)}"


def fmt_brl_sinal(valor: float, casas: int = 2) -> str:
    """Formata valor monetario em reais com sinal antes de R$ (ex.: -R$ 1.974,16)."""
    sinal = "-" if valor < 0 else ""
    return f"{sinal}R$ {fmt_dec(abs(valor), casas)}"


def fmt_brl_compacto(valor: float) -> str:
    """Formata grandes valores em reais de forma compacta (Mi ou Bi)."""
    abs_v = abs(valor)
    sinal = "-" if valor < 0 else ""
    if abs_v >= 1_000_000_000:
        return f"{sinal}R$ {fmt_dec(abs_v / 1_000_000_000, 2)} bi"
    if abs_v >= 1_000_000:
        return f"{sinal}R$ {fmt_dec(abs_v / 1_000_000, 1)} mi"
    if abs_v >= 1_000:
        return f"{sinal}R$ {fmt_dec(abs_v / 1_000, 1)} mil"
    return f"{sinal}R$ {fmt_dec(abs_v, 0)}"


def fmt_pvalor(valor: float | None) -> str:
    """Formata p-valor clinico no padrao brasileiro."""
    if valor is None:
        return "N/D"
    if valor < 0.0001:
        return "< 0,0001"
    if valor < 0.001:
        return f"{valor:.4f}".replace(".", ",")
    return f"{valor:.3f}".replace(".", ",")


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
        button[data-testid="baseButton-primary"] {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            border: 1px solid #1D4ED8 !important;
        }
        button[kind="primary"] p,
        button[kind="primary"] span,
        button[data-testid="stBaseButton-primary"] p,
        button[data-testid="stBaseButton-primary"] span,
        button[data-testid="baseButton-primary"] p,
        button[data-testid="baseButton-primary"] span {
            color: #FFFFFF !important;
        }
        button[kind="secondary"],
        button[data-testid="stBaseButton-secondary"],
        [data-testid="baseButton-secondary"],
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
    </style>
    """


def _aplicar_css_navegacao(modo_escuro: bool) -> None:
    """Injeta o CSS da barra de navegacao por botoes de pagina."""
    st.markdown(_construir_css_navegacao(modo_escuro), unsafe_allow_html=True)


def _renderizar_navegacao_inferior(idx_pagina: int) -> None:
    """Renderiza barra inferior com botoes Anterior e Proxima para navegar entre paginas."""
    st.divider()
    col_ant, col_centro, col_prox = st.columns([1, 2, 1])
    total_paginas = len(PAGINAS_DASHBOARD)
    with col_ant:
        if idx_pagina > 0:
            pag_ant = PAGINAS_DASHBOARD[idx_pagina - 1]
            if st.button(
                f"Anterior: {pag_ant['rotulo']}",
                key=f"nav_prev_{pag_ant['chave']}",
                type="secondary",
                use_container_width=True,
                help=f"Voltar para {pag_ant['titulo']}",
            ):
                navegar_para_pagina(pag_ant["chave"])
                st.rerun()
        else:
            st.button(
                "Anterior",
                key="nav_prev_disabled",
                type="secondary",
                use_container_width=True,
                disabled=True,
            )
    with col_centro:
        st.caption(
            f"Página {idx_pagina + 1} de {total_paginas}: {PAGINAS_DASHBOARD[idx_pagina]['rotulo']}"
        )
    with col_prox:
        if idx_pagina < total_paginas - 1:
            pag_prox = PAGINAS_DASHBOARD[idx_pagina + 1]
            if st.button(
                f"Próxima: {pag_prox['rotulo']}",
                key=f"nav_next_{pag_prox['chave']}",
                type="primary",
                use_container_width=True,
                help=f"Avançar para {pag_prox['titulo']}",
            ):
                navegar_para_pagina(pag_prox["chave"])
                st.rerun()
        else:
            st.button(
                "Próxima",
                key="nav_next_disabled",
                type="secondary",
                use_container_width=True,
                disabled=True,
            )


def construir_grafico_pareto(df_pareto: pd.DataFrame, titulo_recorte: str, regiao_label: str) -> go.Figure:
    """Cria curva cumulativa de concentracao Pareto (2022-2023 vs. 2024-2025)."""
    fig = go.Figure()
    if df_pareto.empty:
        return _estilo_base_plotly(fig, "Curva de Pareto (sem dados disponíveis)")

    cores_periodo = {
        "2022-2023 (Linha de Base)": "#3B82F6",
        "2024-2025 (Seguimento)": "#C85A17",
    }

    for periodo, sub in df_pareto.groupby("periodo"):
        sub_ord = sub.sort_values("pct_populacao")
        x_vals = [0] + sub_ord["pct_populacao"].tolist()
        y_vals = [0.0] + sub_ord["pct_gasto_acumulado"].tolist()
        fig.add_trace(
            go.Scatter(
                x=x_vals,
                y=y_vals,
                mode="lines+markers",
                name=str(periodo),
                line=dict(color=cores_periodo.get(str(periodo), "#333333"), width=3),
                marker=dict(size=6),
                hovertemplate=(
                    f"<b>{periodo}</b><br>"
                    "Top %{x}% dos pacientes<br>"
                    "Concentram %{y:.1f}% do gasto<extra></extra>"
                ),
            )
        )

    fig.add_trace(
        go.Scatter(
            x=[0, 100],
            y=[0, 100],
            mode="lines",
            name="Igualdade teórica",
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
            text=f"Top 5% = {fmt_pct(y_top5)}",
            showarrow=True,
            arrowhead=2,
            ax=60,
            ay=24,
            bgcolor="rgba(15, 23, 42, 0.88)",
            bordercolor="#F87171",
            font=dict(color="#F8FAFC", size=11),
        )

    fig.update_xaxes(title_text="Percentual acumulado de pacientes mais custosos (%)", range=[0, 100])
    fig.update_yaxes(title_text="Percentual acumulado do gasto (%)", range=[0, 105])
    fig = _estilo_base_plotly(
        fig,
        f"Curva de Pareto: {titulo_recorte} ({regiao_label})",
    )
    fig.update_layout(margin=dict(t=68, b=95, l=55, r=25))
    return fig


def construir_grafico_composicao_sih_sia(df_traj: pd.DataFrame) -> go.Figure:
    """Cria grafico empilhado da composicao hospitalar (SIH) vs. ambulatorial (SIA) por trajetoria."""
    if df_traj.empty:
        return _estilo_base_plotly(go.Figure(), "Composição Hospitalar vs. Ambulatorial")

    df_plot = df_traj.copy()
    df_plot["nome_traj"] = df_plot["trajetoria_cv"].map(lambda k: NOMES_CURTOS_TRAJ.get(k, k))
    df_plot["sih_mi"] = df_plot["soma_gasto_sih_out"] / 1_000_000.0
    df_plot["sia_mi"] = df_plot["soma_gasto_sia_out"] / 1_000_000.0

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Hospitalar (SIH/SP deduplicado)",
            x=df_plot["nome_traj"],
            y=df_plot["sih_mi"],
            marker_color="#3B82F6",
            text=df_plot["pct_sih_out"].map(lambda v: f"{fmt_pct(v)} SIH"),
            textposition="inside",
            customdata=df_plot[["soma_gasto_sih_out", "n_pacientes"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Gasto Hospitalar (SIH): R$ %{customdata[0]:,.2f}<br>"
                "Pacientes (N): %{customdata[1]:,}<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Bar(
            name="Ambulatorial (SIA alta complexidade)",
            x=df_plot["nome_traj"],
            y=df_plot["sia_mi"],
            marker_color="#2A9D8F",
            text=df_plot["pct_sia_out"].map(lambda v: f"{fmt_pct(v)} SIA" if v >= 8 else ""),
            textposition="inside",
            customdata=df_plot[["soma_gasto_sia_out", "n_pacientes"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Gasto Ambulatorial (SIA): R$ %{customdata[0]:,.2f}<br>"
                "Pacientes (N): %{customdata[1]:,}<extra></extra>"
            ),
        )
    )
    fig = _estilo_base_plotly(fig, "Composição do Gasto CV (2024-2025): Hospitalar vs. Ambulatorial")
    fig.update_layout(
        barmode="stack",
        margin=dict(t=64, b=96, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text="Gasto Cardiovascular 2024-2025 (R$ milhões)")
    fig.update_xaxes(title_text="Trajetória Econômica (2022-2023 -> 2024-2025)")
    return fig


def construir_grafico_trajetorias_gasto(df_traj: pd.DataFrame) -> go.Figure:
    """Compara gasto medio por paciente na linha de base vs. seguimento (regressao a media)."""
    if df_traj.empty:
        return _estilo_base_plotly(go.Figure(), "Dinâmica das Trajetórias: Gasto Médio")

    df_plot = df_traj.copy()
    df_plot["nome_traj"] = df_plot["trajetoria_cv"].map(lambda k: NOMES_CURTOS_TRAJ.get(k, k))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Linha de Base (2022-2023)",
            x=df_plot["nome_traj"],
            y=df_plot["gasto_medio_base_cv"],
            marker_color="#94A3B8",
            text=df_plot["gasto_medio_base_cv"].map(lambda v: fmt_brl_compacto(v)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_pacientes"]],
            hovertemplate="<b>%{x}</b><br>Base (2022-2023): R$ %{y:,.2f}/pac<br>N = %{customdata[0]:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Seguimento (2024-2025)",
            x=df_plot["nome_traj"],
            y=df_plot["gasto_medio_out_cv"],
            marker_color="#C85A17",
            text=df_plot["gasto_medio_out_cv"].map(lambda v: fmt_brl_compacto(v)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_pacientes", "mediana_gasto_cv_out"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Seguimento médio (2024-2025): R$ %{y:,.2f}/pac<br>"
                "Mediana exata CV: R$ %{customdata[1]:,.2f}/pac<br>"
                "N = %{customdata[0]:,}<extra></extra>"
            ),
        )
    )
    max_y = max(
        float(df_plot["gasto_medio_base_cv"].max()),
        float(df_plot["gasto_medio_out_cv"].max()),
        500.0,
    )
    fig = _estilo_base_plotly(fig, "Regressão à Média e Transição: Gasto Médio CV por Paciente")
    fig.update_layout(
        barmode="group",
        margin=dict(t=64, b=96, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text="Gasto CV médio por paciente (R$)", range=[0, max_y * 1.18])
    fig.update_xaxes(title_text="Trajetória Longitudinal")
    return fig


def construir_grafico_trajetorias_mortalidade(df_traj: pd.DataFrame) -> go.Figure:
    """Mostra mortalidade intra-hospitalar CV (%) e internacoes por paciente nas 4 trajetorias."""
    if df_traj.empty:
        return _estilo_base_plotly(go.Figure(), "Mortalidade Intra-Hospitalar por Trajetória")

    df_plot = df_traj.copy()
    df_plot["nome_traj"] = df_plot["trajetoria_cv"].map(lambda k: NOMES_CURTOS_TRAJ.get(k, k))
    cores = [CORES_TRAJETORIA.get(t, "#3B82F6") for t in df_plot["trajetoria_cv"]]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df_plot["nome_traj"],
            y=df_plot["taxa_mortalidade_cv_pct"],
            marker_color=cores,
            text=df_plot.apply(
                lambda r: f"{fmt_pct(r['taxa_mortalidade_cv_pct'])} ({fmt_int(r['n_obitos_cv_2425'])})",
                axis=1,
            ),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_obitos_cv_2425", "n_pacientes", "int_por_paciente"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Mortalidade CV intra-hosp: %{y:.2f}%<br>"
                "Óbitos / Pacientes: %{customdata[0]:,} / %{customdata[1]:,}<br>"
                "Internações/paciente: %{customdata[2]:.2f}<extra></extra>"
            ),
        )
    )
    max_y = max(float(df_plot["taxa_mortalidade_cv_pct"].max()), 5.0)
    fig.update_yaxes(title_text="Mortalidade Intra-Hospitalar CV (%)", range=[0, max_y * 1.22])
    fig.update_xaxes(title_text="Trajetória Longitudinal")
    return _estilo_base_plotly(fig, "Mortalidade Intra-Hospitalar CV (2024-2025) por Trajetória")


def construir_grafico_serie_anual(df_anual: pd.DataFrame, titulo_recorte: str, regiao_label: str) -> go.Figure:
    """Plota serie anual 2022-2025 de concentracao Pareto e persistencia ano a ano."""
    fig = go.Figure()
    if df_anual.empty:
        return _estilo_base_plotly(fig, "Série Anual (sem dados)")

    df_plot = df_anual.sort_values("ano").copy()
    anos_str = df_plot["ano"].astype(str).tolist()

    fig.add_trace(
        go.Scatter(
            x=anos_str,
            y=df_plot["share_top10_pct"],
            mode="lines+markers",
            name="Concentração Top 10% (%)",
            line=dict(color="#94A3B8", width=2, dash="dot"),
            marker=dict(size=7),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=anos_str,
            y=df_plot["share_top5_pct"],
            mode="lines+markers+text",
            name="Concentração Top 5% (%)",
            line=dict(color="#3B82F6", width=3),
            marker=dict(size=8),
            text=df_plot["share_top5_pct"].map(lambda v: fmt_pct(v, 1)),
            textposition="top center",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=anos_str,
            y=df_plot["share_top1_pct"],
            mode="lines+markers",
            name="Concentração Top 1% (%)",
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
                name="Persistência Top 5% no ano seguinte (%)",
                marker_color="rgba(158, 42, 43, 0.72)",
                text=df_pers["taxa_persistencia_prox_ano_pct"].map(lambda v: f"{fmt_pct(v, 1)}"),
                textposition="outside",
                hovertemplate=(
                    "Ano origem: %{x}<br>"
                    "Persistência no Top 5% no ano seguinte: %{y:.1f}%<extra></extra>"
                ),
            )
        )

    fig = _estilo_base_plotly(
        fig,
        f"Série Anual (2022-2025): Concentração Pareto vs. Persistência ({titulo_recorte}, {regiao_label})",
    )
    fig.update_layout(
        margin=dict(t=64, b=104, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text="Percentual (%)", range=[0, 112])
    fig.update_xaxes(title_text="Ano de competência (2022 a 2025)")
    return fig


def construir_grafico_equidade_ceaf(df_dim: pd.DataFrame, dimensao: str) -> go.Figure:
    """Compara entrada incidente no Top 5% e mortalidade CV por regiao, raca/cor ou CEAF."""
    if df_dim.empty:
        return _estilo_base_plotly(go.Figure(), "Comparação por Estrato")

    df_plot = df_dim.copy()
    if dimensao == "base_ceaf_qualquer_cv":
        df_plot["eixo_lbl"] = df_plot[dimensao].map(
            {0: "Sem CEAF Cardioprotetor", 1: "Com CEAF Cardioprotetor"}
        )
    elif dimensao == "base_upa_frequente_3p":
        df_plot["eixo_lbl"] = df_plot[dimensao].map(
            {0: "Menos de 3 UPAs (2022-2023)", 1: "Uso Frequente UPA >= 3"}
        )
    elif dimensao == "raca_cor":
        df_plot["eixo_lbl"] = df_plot[dimensao].astype(str).map(
            lambda k: ROTULOS_RACA_COR.get(k, k)
        )
    else:
        df_plot["eixo_lbl"] = df_plot[dimensao].astype(str)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Entrada Incidente no Top 5% (%)",
            x=df_plot["eixo_lbl"],
            y=df_plot["taxa_incidente_pct"],
            marker_color="#D97706",
            text=df_plot["taxa_incidente_pct"].map(lambda v: fmt_pct(v, 1)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_incidentes", "n_nao_top5_base"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Incidente Top 5%: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Bar(
            name="Mortalidade Intra-Hospitalar CV (%)",
            x=df_plot["eixo_lbl"],
            y=df_plot["taxa_mortalidade_cv_pct"],
            marker_color="#3B82F6",
            text=df_plot["taxa_mortalidade_cv_pct"].map(lambda v: fmt_pct(v, 1)),
            textposition="outside",
            cliponaxis=False,
            customdata=df_plot[["n_obitos_cv_2425", "n_pacientes"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Mortalidade CV: %{y:.2f}% (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>"
            ),
        )
    )
    max_y = max(
        float(df_plot["taxa_incidente_pct"].max()),
        float(df_plot["taxa_mortalidade_cv_pct"].max()),
        5.0,
    )
    fig = _estilo_base_plotly(
        fig,
        f"Risco Incidente no Top 5% e Mortalidade por {EIXOS_EQUIDADE_REGIONAL.get(dimensao, dimensao)}",
    )
    fig.update_layout(
        barmode="group",
        margin=dict(t=64, b=100, l=55, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text="Taxa (%)", range=[0, max_y * 1.25])
    fig.update_xaxes(title_text=EIXOS_EQUIDADE_REGIONAL.get(dimensao, dimensao))
    return fig


def construir_grafico_proporcionalidade_uf(df_uf: pd.DataFrame) -> go.Figure:
    """Cria grafico de bolhas comparando gasto medio por paciente vs. cobertura basal de CEAF por UF."""
    if df_uf.empty:
        fig_vazia = _estilo_base_plotly(
            go.Figure(),
            "Proporcionalidade por UF: Gasto Médio por Paciente vs. Cobertura Basal de CEAF",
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
                str(row["regiao_res"]),
                fmt_int(row["n_pacientes"]),
                fmt_pct(row["share_amostra_pct"], 1),
                fmt_brl(row["gasto_medio_cv_out"], 0),
                f"R$ {fmt_dec(row['gasto_bruto_mi'], 1)} mi",
                fmt_pct(row["pct_sih_out"], 1),
                fmt_pct(row["pct_ceaf_base"], 1),
                fmt_pct(row["taxa_incidente_pct"], 1),
                fmt_pct(row["taxa_mortalidade_cv_pct"], 2),
            ]
            for _, row in sub.iterrows()
        ]
        fig.add_trace(
            go.Scatter(
                x=sub["pct_ceaf_base"],
                y=sub["gasto_medio_cv_out"],
                mode="markers+text",
                name=regiao,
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
                hovertemplate=(
                    "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                    "Pacientes: %{customdata[2]} (%{customdata[3]} da amostra)<br>"
                    "Gasto Médio por Paciente: %{customdata[4]}<br>"
                    "Gasto Bruto (2024-2025): %{customdata[5]}<br>"
                    "Parcela Hospitalar (SIH): %{customdata[6]}<br>"
                    "Cobertura Basal CEAF: %{customdata[7]}<br>"
                    "Incidência Top 5%: %{customdata[8]}<br>"
                    "Mortalidade CV: %{customdata[9]}<extra></extra>"
                ),
            )
        )

    fig.add_hline(
        y=media_gasto,
        line_width=1.5,
        line_dash="dash",
        line_color="#94A3B8",
        annotation_text=f"Média nacional ponderada: {fmt_brl(media_gasto, 0)}/pac",
        annotation_position="bottom right",
        annotation_font=dict(size=11, color="#F8FAFC"),
        annotation_bgcolor="rgba(15, 23, 42, 0.88)",
    )
    fig.add_vline(
        x=media_ceaf,
        line_width=1.5,
        line_dash="dash",
        line_color="#94A3B8",
        annotation_text=f"Média nacional CEAF: {fmt_pct(media_ceaf, 1)}",
        annotation_position="top right",
        annotation_font=dict(size=11, color="#F8FAFC"),
        annotation_bgcolor="rgba(15, 23, 42, 0.88)",
    )

    max_x = max(float(df_plot["pct_ceaf_base"].max()), media_ceaf, 5.0)
    max_y = max(float(df_plot["gasto_medio_cv_out"].max()), media_gasto, 500.0)

    fig = _estilo_base_plotly(
        fig,
        "Proporcionalidade por UF: Gasto Médio por Paciente vs. Cobertura Basal de CEAF (tamanho = raiz de N)",
        height=470,
    )
    fig.update_layout(
        margin=dict(t=68, b=105, l=60, r=24),
        legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="center", x=0.5),
    )
    fig.update_xaxes(
        title_text="Cobertura Basal de CEAF Cardioprotetor (%)",
        range=[-1.5, max_x * 1.22],
        showgrid=True,
        gridcolor="rgba(148,163,184,0.14)",
    )
    fig.update_yaxes(
        title_text="Gasto Cardiovascular Médio por Paciente (R$)",
        range=[0, max_y * 1.22],
    )
    return fig


def construir_grafico_simulador(sim: dict[str, float]) -> go.Figure:
    """Gera comparativo visual do simulador de impacto orcamentario no SUS."""
    categorias = [
        "Economia Bruta (Gastos Evitados)",
        "Custo da Intervenção / Navegação",
        "Economia Líquida Estimada",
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
        fmt_brl_compacto(sim["economia_bruta"]),
        fmt_brl_compacto(sim["custo_programa"]),
        fmt_brl_compacto(sim["economia_liquida"]),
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
                hovertemplate="<b>%{x}</b><br>Valor: %{text}<extra></extra>",
            )
        ]
    )
    fig.add_hline(y=0, line_width=1, line_color="#94A3B8")
    min_v = min(valores_mi + [0.0])
    max_v = max(valores_mi + [1.0])
    fig = _estilo_base_plotly(
        fig,
        "Balanço Financeiro Potencial Estimado (Cenário Simulado no SUS)",
        height=360,
    )
    fig.update_yaxes(
        title_text="Impacto Financeiro Potencial (R$ milhões)",
        range=[min_v * 1.25 if min_v < 0 else 0, max_v * 1.22],
    )
    return fig


def construir_tabela_comparacao_literatura() -> pd.DataFrame:
    """Retorna tabela estruturada com 8 eixos comparando benchmarks da literatura com achados da coorte Nexus."""
    linhas = [
        {
            "Eixo do Achado": "Concentração no Top 5%",
            "Referência Verificada": "Wammes et al. (BMJ Open, 2018; doi:10.1136/bmjopen-2018-023113)",
            "Benchmark na Literatura": "Top 5% concentra ~55% do gasto total em saúde",
            "Achado na Coorte SUS (Nexus)": "Top 5% concentra 64,58% do gasto CV (82,18% hospitalar no SIH)",
            "Leitura para Políticas Públicas": "Alta complexidade cardiovascular no SUS concentra ainda mais dispêndios no topo.",
        },
        {
            "Eixo do Achado": "Persistência e Regressão à Média",
            "Referência Verificada": "Wammes et al. (2018) e Finkelstein et al. (N Engl J Med, 2020; doi:10.1056/NEJMsa1906848)",
            "Benchmark na Literatura": "Persistência de 24% a 48% com APS; queda de ~38 pp em Camden por regressão à média",
            "Achado na Coorte SUS (Nexus)": "92,83% deixam o Top 5% (gasto médio cai de R$ 19.806 para R$ 949/pac; mediana R$ 10); 59,70% do gasto vem de 21.380 novos entrantes",
            "Leitura para Políticas Públicas": "Sair do Top 5% reflete retorno real ao padrão de baixo custo; listas históricas alcançam < 5% do gasto futuro.",
        },
        {
            "Eixo do Achado": "Predição de Entrada Incidente",
            "Referência Verificada": "Tamang et al. (BMJ Open, 2017; doi:10.1136/bmjopen-2016-011580) e Chechulin et al. (Healthc Policy, 2014)",
            "Benchmark na Literatura": "Predição de picos de gasto com dados administrativos completos e APS (C-statistic ~0,865)",
            "Achado na Coorte SUS (Nexus)": "AUC-ROC = 0,7059 (Brier = 0,0453; risco observado cresce 13x do 1º decil [0,91%] ao 10º [11,91%] vs. 12,05% predito) e 0,7139 com efeitos fixos por UF sem APS",
            "Leitura para Políticas Públicas": "Mesmo sem prontuário ou APS, registros do SIA+SIH já estratificam e calibram risco antes da UTI.",
        },
        {
            "Eixo do Achado": "Sacubitril/Valsartana em IC (I50)",
            "Referência Verificada": "PARADIGM-HF, McMurray et al. (N Engl J Med, 2014; doi:10.1056/NEJMoa1409077)",
            "Benchmark na Literatura": "Hospitalização por IC HR = 0,79 e óbito CV HR = 0,80 vs. enalapril",
            "Achado na Coorte SUS (Nexus)": "ATO em I50: OR = 0,7968 (Top 5%), OR = 0,8256 (óbito CV) e -26,1% no gasto hospitalar SIH bruto",
            "Leitura para Políticas Públicas": "No SUS, associou-se a menor internação e óbito de forma alinhada ao ensaio clínico; gasto total sobe apenas pelo faturamento CEAF.",
        },
        {
            "Eixo do Achado": "Clopidogrel em Doença Isquêmica (I20-I25)",
            "Referência Verificada": "CURE Trial, Yusuf et al. (N Engl J Med, 2001; doi:10.1056/NEJMoa010746)",
            "Benchmark na Literatura": "Risco 20% menor de eventos CV maiores (RR = 0,80)",
            "Achado na Coorte SUS (Nexus)": "ATO em I20-I25: OR = 0,2259 (Top 5%), OR = 0,3985 (óbito CV) e -R$ 1.974,16",
            "Leitura para Políticas Públicas": "Associação mais intensa no mundo real une o efeito do fármaco à vinculação ambulatorial contínua.",
        },
        {
            "Eixo do Achado": "Atorvastatina em Doença Isquêmica (I20-I25)",
            "Referência Verificada": "CTT Collaboration (Lancet, 2010; doi:10.1016/S0140-6736(10)61350-5)",
            "Benchmark na Literatura": "Risco 15% a 22% menor (RR ~0,78 a 0,85) por mmol/L de LDL-C em eventos maiores",
            "Achado na Coorte SUS (Nexus)": "ATO em I20-I25: OR = 0,8792 (Top 5%) e OR = 0,8517 (óbito CV; p = 0,064)",
            "Leitura para Políticas Públicas": "Magnitude associada no SUS converge estreitamente com a meta-análise de 170 mil participantes.",
        },
        {
            "Eixo do Achado": "Dapagliflozina em IC e Custo Grupo 1A",
            "Referência Verificada": "DAPA-HF (NEJM, 2019; doi:10.1056/NEJMoa1911303) e Naves et al. (Lancet Reg Health Am, 2024; doi:10.1016/j.lana.2024.100968)",
            "Benchmark na Literatura": "HR = 0,70 em piora de IC (com e sem DM2); custo SUS ~R$ 125/mês (US$ 299,90/ano)",
            "Achado na Coorte SUS (Nexus)": "0/49.193 sem DM2 em 2022-23 (PCDT); OR = 1,33 n.s. em IC+DM2; R$ 154,08M em S6 BPS",
            "Leitura para Políticas Públicas": "Revela lacuna de implementação do PCDT em 2022-23 e exige valoração externa BPS fora do SIA.",
        },
        {
            "Eixo do Achado": "Seguimento Clínico, UFs e Restrição Fiscal",
            "Referência Verificada": "Hernandez et al. (JAMA, 2010; doi:10.1001/jama.2010.533), Oliveira GMM et al. (Arq Bras Cardiol, 2024) e Castro/Funcia (2019)",
            "Benchmark na Literatura": "Seguimento precoce associa-se a menos reinternações; IC/IAM/AVC pressionam SIH sob EC nº 95 e LC nº 200",
            "Achado na Coorte SUS (Nexus)": "Consulta com cardiologista associou-se a gasto positivo 21,9% menor; SP vs. SC/PE/RN; cenário simulado (-10% entrantes) estima R$ 53,47M",
            "Leitura para Políticas Públicas": "Alocar prevenção pelo gasto proporcional e cobertura CEAF (farmácia de alto custo) potencializa alívio fiscal estimado no SUS.",
        },
    ]
    return pd.DataFrame(linhas)


def construir_grafico_benchmark_literatura() -> go.Figure:
    """Cria grafico comparativo entre literatura internacional (Wammes et al., 2018) e coorte SUS Nexus CV."""
    categorias = [
        "Persistência no Top 5% (%)",
        "Concentração de Gasto no Top 5% (%)",
    ]
    fig = go.Figure(
        data=[
            go.Bar(
                name="Literatura Internacional (Wammes et al., 2018)",
                x=[36.0, 55.0],
                y=categorias,
                orientation="h",
                marker_color="#94A3B8",
                text=["36,0% (faixa 24% a 48% com APS)", "55,0%"],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    "Ponto médio da faixa de 24% a 48% em redes com APS",
                    "Concentração de referência no Top 5% com APS",
                ],
                hovertemplate="<b>%{fullData.name}</b><br>%{y}: %{x:.1f}%<br>%{customdata}<extra></extra>",
            ),
            go.Bar(
                name="Coorte SUS Nexus CV (SIA+SIH)",
                x=[7.2, 64.6],
                y=categorias,
                orientation="h",
                marker_color="#3B82F6",
                text=["7,2% (sem APS)", "64,6%"],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    "Persistência bienal (7,17%) em alta complexidade (SIA+SIH sem APS)",
                    "Concentração do gasto CV (64,58%) no Top 5%",
                ],
                hovertemplate="<b>%{fullData.name}</b><br>%{y}: %{x:.1f}%<br>%{customdata}<extra></extra>",
            ),
        ]
    )
    _estilo_base_plotly(
        fig,
        "Coorte SUS (Nexus CV) vs. Benchmark Internacional (Wammes et al., 2018)",
        height=340,
    )
    fig.update_layout(
        barmode="group",
        margin=dict(t=64, b=88, l=180, r=60),
        legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5),
    )
    fig.update_xaxes(
        range=[0, 92],
        title_text="Percentual (%)",
        showgrid=True,
        gridcolor="rgba(148,163,184,0.18)",
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def construir_grafico_benchmark_farmaco() -> go.Figure:
    """Compara estimativas ATO (OR) da coorte SUS Nexus com ensaios clínicos pivô e meta-análises."""
    categorias = [
        "Dapagliflozina (I50): Piora / Top 5%",
        "Clopidogrel (I20-I25): Eventos / Top 5%",
        "Atorvastatina (I20-I25): Eventos / Top 5%",
        "Sacubitril/Vals. (I50): Óbito CV",
        "Sacubitril/Vals. (I50): Hosp. / Top 5%",
    ]
    fig = go.Figure(
        data=[
            go.Bar(
                name="Ensaios Clínicos / Meta-análises (HR ou RR)",
                x=[0.70, 0.80, 0.82, 0.80, 0.79],
                y=categorias,
                orientation="h",
                marker_color="#94A3B8",
                text=[
                    "0,70 (com/sem DM2)",
                    "0,80",
                    "0,82 (faixa 0,78 a 0,85)",
                    "0,80",
                    "0,79",
                ],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    "DAPA-HF (McMurray et al., NEJM 2019): piora de IC ou morte CV",
                    "CURE Trial (Yusuf et al., NEJM 2001): eventos CV maiores",
                    "CTT Collaboration (Lancet 2010): menor risco por mmol/L de LDL-C",
                    "PARADIGM-HF (McMurray et al., NEJM 2014): morte cardiovascular",
                    "PARADIGM-HF (McMurray et al., NEJM 2014): hospitalização por IC",
                ],
                hovertemplate="<b>%{fullData.name}</b><br>%{y}: %{x:.2f}<br>%{customdata}<extra></extra>",
            ),
            go.Bar(
                name="Coorte SUS Nexus (OR Overlap Weights ATO)",
                x=[1.327, 0.226, 0.879, 0.826, 0.797],
                y=categorias,
                orientation="h",
                marker_color="#3B82F6",
                text=[
                    "1,33 (inconclusivo; IC 0,80 a 2,19)",
                    "0,23 (IC 0,20 a 0,26)",
                    "0,88 (IC 0,79 a 0,98)",
                    "0,83 (IC 0,72 a 0,95)",
                    "0,80 (IC 0,71 a 0,89)",
                ],
                textposition="outside",
                cliponaxis=False,
                customdata=[
                    "Subgrupo I50 + DM2 em 2022-23 (IC 95%: 0,80 a 2,19; p = 0,27, inconclusivo; 131 eventos; 0/49.193 sem DM2 no PCDT 22-23)",
                    "Subgrupo I20-I25 (Razão de Chances OR = 0,2259 para Top 5%; associação combinada ao seguimento)",
                    "Subgrupo I20-I25 (OR = 0,8792 para Top 5%; OR óbito CV = 0,8517)",
                    "Subgrupo I50 (OR = 0,8256 para óbito cardiovascular intra-hospitalar)",
                    "Subgrupo I50 (OR = 0,7968 para entrada/permanência no Top 5%)",
                ],
                hovertemplate="<b>%{fullData.name}</b><br>%{y}: %{x:.3f}<br>%{customdata}<extra></extra>",
            ),
        ]
    )
    _estilo_base_plotly(
        fig,
        "Farmacoeconomia no SUS vs. Ensaios Clínicos Pivô",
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
        text="Nulidade (1,0)",
        showarrow=False,
        xanchor="center",
        yanchor="bottom",
        font=dict(size=11, color="#F8FAFC"),
        bgcolor="rgba(15, 23, 42, 0.88)",
    )
    fig.update_xaxes(
        range=[0, 2.35],
        title_text="Razão de Risco / Chance (HR, RR ou OR)",
        showgrid=True,
        gridcolor="rgba(148,163,184,0.18)",
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


_ROTULOS_TERMOS = {
    "idade_10": "Idade (+10 anos)",
    "teve_hist_cm_antes_2022": "Histórico cardiometabólico antes de 2022",
    "base_dm": "Diabetes Mellitus (E10-E14)",
    "base_obesidade": "Obesidade registrada (E65-E68)",
    "base_hipertensao": "Hipertensão (I10-I15)",
    "base_isquemica": "Doença Isquêmica (I20-I25)",
    "base_ic": "Insuficiência Cardíaca (I50)",
    "base_cerebrovasc": "Doença Cerebrovascular (I60-I69)",
    "base_arterias": "Doenças Arteriais (I70-I79)",
    "base_drc_ou_dialise": "DRC ou Diálise (N18 / sia_at)",
    "base_oncologia": "Comorbidade Oncológica",
    "base_n_grupos_cm": "Número de grupos cardiometabólicos (multimorbidade)",
    "base_n_int_cv": "Internações CV prévias (por AIH)",
    "base_teve_uti_cv": "UTI Cardiovascular Prévia",
    "base_upa_frequente_3p": "Uso Frequente de UPA (>=3x)",
    "base_teve_cardiologista": "Consulta com Cardiologista",
    "base_teve_ecocardiograma": "Ecocardiograma prévio",
    "base_desloc_intermun_cv": "Deslocamento Intermunicipal CV",
    "base_ceaf_qualquer_cv": "Terapia Cardioprotetora CEAF (Base)",
    "base_ceaf_atorva": "Atorvastatina (CEAF)",
    "base_ceaf_clopid": "Clopidogrel (CEAF)",
    "base_ceaf_sacub": "Sacubitril/Valsartana (CEAF)",
    "base_ceaf_dapa": "Dapagliflozina (CEAF)",
    "log_base_gasto_cv": "Log do Gasto CV Basal (2022-2023)",
    "C(sexo, Treatment('FEMININO'))[T.MASCULINO]": "Sexo Masculino (vs. Feminino)",
    "C(regiao_res, Treatment('Sudeste'))[T.Sul]": "Região Sul (vs. Sudeste)",
    "C(regiao_res, Treatment('Sudeste'))[T.Nordeste]": "Região Nordeste (vs. Sudeste)",
    "C(regiao_res, Treatment('Sudeste'))[T.Centro-Oeste]": "Região Centro-Oeste (vs. Sudeste)",
    "C(regiao_res, Treatment('Sudeste'))[T.Norte]": "Região Norte (vs. Sudeste)",
    "C(raca_cor_mod, Treatment('BRANCA'))[T.PARDA]": "Raça/Cor Parda (vs. Branca)",
    "C(raca_cor_mod, Treatment('BRANCA'))[T.PRETA]": "Raça/Cor Preta (vs. Branca)",
    "C(raca_cor_mod, Treatment('BRANCA'))[T.AMARELA]": "Raça/Cor Amarela (vs. Branca)",
    "C(raca_cor_mod, Treatment('BRANCA'))[T.OUTRAS_NAO_DECL]": "Raça/Cor Outras / Não Declarada (vs. Branca)",
}

_ROTULOS_TERMOS_JSON = {
    "Hipertensao (I10-I15)": "Hipertensão (I10-I15)",
    "Doenca Isquemica (I20-I25)": "Doença Isquêmica (I20-I25)",
    "Insuficiencia Cardiaca (I50)": "Insuficiência Cardíaca (I50)",
    "Doenca Cerebrovascular (I60-I69)": "Doença Cerebrovascular (I60-I69)",
    "Doencas Arteriais (I70-I79)": "Doenças Arteriais (I70-I79)",
    "DRC ou Dialise (N18/sia_at)": "DRC ou Diálise (N18/sia_at)",
    "DRC ou Dialise (Base)": "DRC ou Diálise (Base)",
    "UTI Cardiovascular Previa": "UTI Cardiovascular Prévia",
    "Ecocardiograma previo": "Ecocardiograma prévio",
}

_ROTULOS_BPS_CENARIO = {
    "BPS_Generico_Conservador": "BPS Genérico Conservador",
    "CONITEC_Naves_2024_Ref": "CONITEC Naves 2024 Ref.",
    "Centralizado_Teto_Marca": "Centralizado Teto Marca",
}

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


def _rotulo_termo_econometrico(termo: str) -> str:
    """Converte termos statsmodels/patsy em rotulos clinicos legiveis."""
    return _ROTULOS_TERMOS.get(termo, termo)


def _formatar_ic(
    inf: Any,
    sup: Any,
    casas: int = 2,
    prefixo: str = "",
    sufixo: str = "",
) -> str:
    """Formata intervalo de confianca 95% no padrao brasileiro."""
    if not isinstance(inf, (int, float)) or not isinstance(sup, (int, float)):
        return "N/D"
    return f"{prefixo}{fmt_dec(float(inf), casas)}{sufixo} a {prefixo}{fmt_dec(float(sup), casas)}{sufixo}"


def construir_tabelas_bia_bps(
    resultados: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Extrai cenarios oficiais de Impacto Orcamentario (BIA) e Sensibilidade BPS (S6)."""
    cols_bia = [
        "Redução Incidente Top 5%",
        "Entrantes Evitados (N)",
        "Economia Bruta (R$)",
        "Economia Líquida vs. Estável (R$)",
        "% do Gasto CV 24-25",
    ]
    cols_bps = [
        "Cenário de Preço (Dapagliflozina 1A)",
        "Custo Mensal (R$)",
        "Imputado Base 22-23 (R$)",
        "Imputado Seg. 24-25 (R$)",
        "Imputado IC I50 24-25 (R$)",
        "Acréscimo sobre CV Nativo",
        "Referência Externa",
    ]
    s6 = resultados.get("sensibilidades_obrigatorias", {}).get("S6_impacto_orcamentario_e_bps", {})
    if not isinstance(s6, dict) or not s6:
        return pd.DataFrame(columns=cols_bia), pd.DataFrame(columns=cols_bps)

    linhas_bia: list[dict[str, str]] = []
    for item in s6.get("cenarios_reducao_entrada_incidente_top5", []):
        if not isinstance(item, dict):
            continue
        linhas_bia.append(
            {
                "Redução Incidente Top 5%": fmt_pct(float(item["reducao_entrada_top5_pct"]), 0),
                "Entrantes Evitados (N)": fmt_int(float(item["pacientes_incidentes_evitados"])),
                "Economia Bruta (R$)": fmt_brl_compacto(float(item["economia_bruta_reais"])),
                "Economia Líquida vs. Estável (R$)": fmt_brl_compacto(float(item["economia_liquida_vs_estavel_reais"])),
                "% do Gasto CV 24-25": fmt_pct(float(item["pct_gasto_cv_total_2425_economizado"]), 1),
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
                "Cenário de Preço (Dapagliflozina 1A)": _ROTULOS_BPS_CENARIO.get(cen_raw, cen_raw.replace("_", " ")),
                "Custo Mensal (R$)": fmt_brl(float(item["custo_mensal_unitario_reais"]), 2),
                "Imputado Base 22-23 (R$)": fmt_brl_compacto(float(item["gasto_imputado_base_2223_reais"])),
                "Imputado Seg. 24-25 (R$)": fmt_brl_compacto(float(item["gasto_imputado_out_2425_reais"])),
                "Imputado IC I50 24-25 (R$)": fmt_brl_compacto(float(item["gasto_imputado_out_2425_subgrupo_ic_reais"])),
                "Acréscimo sobre CV Nativo": f"+{fmt_pct(float(item['acrescimo_pct_sobre_gasto_cv_nativo_2425']), 2)}",
                "Referência Externa": str(item.get("referencia_parametro", "")),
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
) -> None:
    """Extrai metricas de Parte 1, Teste de Park Modificado e Pregibon de um Two-Part Model."""
    p1 = bloco_tp.get("parte_1_logit", {})
    if p1:
        linhas_spec.append(
            {
                "Modelo / Etapa": modelo_nome,
                "Teste / Métrica": "Parte 1 Logit (Prob. Gasto > 0)",
                "Estatística": (
                    f"AUC-ROC {fmt_dec(float(p1['auc_roc_in_sample']), 4)} | "
                    f"Brier {fmt_dec(float(p1['brier_score_in_sample']), 4)} | "
                    f"Pseudo-R2 {fmt_dec(float(p1['pseudo_r2_mcfadden']), 4)}"
                ),
                "p-valor": "N/A",
                "Interpretação": (
                    f"N = {fmt_int(int(p1['n_observacoes']))} "
                    f"({fmt_int(int(p1['n_eventos']))} com gasto > 0)"
                ),
            }
        )

    park = bloco_tp.get("teste_de_park_modificado", {})
    if park:
        ic_l = park.get("ic95_lambda", [])
        ic_txt = _formatar_ic(ic_l[0], ic_l[1], 4) if len(ic_l) == 2 else "N/D"
        p_gamma = park.get("testes_hipotese", {}).get("gamma_lambda_2", {}).get("p_valor")
        linhas_spec.append(
            {
                "Modelo / Etapa": modelo_nome,
                "Teste / Métrica": "Teste de Park Modificado",
                "Estatística": (
                    f"lambda = {fmt_dec(float(park['lambda_estimado']), 4)} "
                    f"(EP {fmt_dec(float(park['erro_padrao_lambda']), 4)}; IC 95%: {ic_txt})"
                ),
                "p-valor": fmt_pvalor(p_gamma) if isinstance(p_gamma, (int, float)) else "N/D",
                "Interpretação": f"Família selecionada: {park.get('familia_glm_selecionada', 'N/D')} (cluster UF)",
            }
        )

    preg = bloco_tp.get("teste_de_pregibon", {})
    if preg:
        linhas_spec.append(
            {
                "Modelo / Etapa": modelo_nome,
                "Teste / Métrica": "Teste de Pregibon (Link Log)",
                "Estatística": (
                    f"eta^2 = {fmt_dec(float(preg['eta_hat2_coef']), 4)} "
                    f"(z = {fmt_dec(float(preg['eta_hat2_z']), 3)})"
                ),
                "p-valor": fmt_pvalor(preg.get("eta_hat2_p_valor")),
                "Interpretação": "Diagnóstico de especificação da função de ligação log na Parte 2 GLM",
            }
        )


def construir_tabelas_econometricas(
    resultados: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Extrai tabelas executivas reais de especificacao (Park, Pregibon, AUC, Brier) e modelos."""
    cols_spec = ["Modelo / Etapa", "Teste / Métrica", "Estatística", "p-valor", "Interpretação"]
    cols_mod = ["Modelo / Subgrupo", "Variável / Contraste", "Estimativa", "IC 95%", "p-valor", "Observação"]

    linhas_spec: list[dict[str, str]] = []
    linhas_mod: list[dict[str, str]] = []

    # --- Bloco 1: Modelo 1 (Logit Multinomial e Logit Binario Entrada Top 5%) ---
    m1 = resultados.get("modelo_1_trajetorias_e_incidencia", {})
    m1_multi = m1.get("logit_multinomial_4_trajetorias", {})
    if m1_multi:
        linhas_spec.append(
            {
                "Modelo / Etapa": "Modelo 1a: Logit Multinomial (4 Trajetórias)",
                "Teste / Métrica": "Ajuste Global e Convergência",
                "Estatística": (
                    f"Pseudo-R2 {fmt_dec(float(m1_multi['pseudo_r2_mcfadden']), 4)} | "
                    f"AIC {fmt_dec(float(m1_multi['aic']), 1)}"
                ),
                "p-valor": "N/A",
                "Interpretação": (
                    f"N = {fmt_int(int(m1_multi['n_observacoes']))}, "
                    f"{int(m1_multi.get('n_clusters_uf', 27))} clusters UF, "
                    f"convergência = {'Sim' if m1_multi.get('convergencia') else 'Não'}"
                ),
            }
        )
        ame_multi_map = _extrair_coeficientes_mapa(m1_multi.get("ame_pontos_percentuais", []))
        for termo in _TERMOS_CHAVE_M1:
            item = ame_multi_map.get(termo)
            if not item:
                continue
            for classe, rotulo_cls in (
                ("Incidente_Novo_Top5", "Incidente Novo Top 5%"),
                ("Persistente_Top5", "Persistente Top 5%"),
            ):
                bl = item.get(classe)
                if not isinstance(bl, dict):
                    continue
                linhas_mod.append(
                    {
                        "Modelo / Subgrupo": "Modelo 1a: Logit Multinomial (AME)",
                        "Variável / Contraste": f"{_rotulo_termo_econometrico(termo)} -> {rotulo_cls}",
                        "Estimativa": f"{fmt_dec(float(bl['ame_pp']), 2)} p.p.",
                        "IC 95%": _formatar_ic(bl.get("ic95_inf_pp"), bl.get("ic95_sup_pp"), 2, sufixo=" p.p."),
                        "p-valor": fmt_pvalor(bl.get("p_valor")),
                        "Observação": f"EP cluster UF = {fmt_dec(float(bl['se_pp']), 2)} p.p.",
                    }
                )

    m1_bin = m1.get("logit_binario_entrada_incidente_top5", {})
    m1_val = m1_bin.get("validacao_fora_da_amostra_70_30", {})
    if m1_val:
        linhas_spec.append(
            {
                "Modelo / Etapa": "Modelo 1b: Logit Entrada Top 5% (Holdout 70/30)",
                "Teste / Métrica": "AUC-ROC e Brier Score (Teste)",
                "Estatística": (
                    f"AUC-ROC {fmt_dec(float(m1_val['auc_roc_teste']), 4)} | "
                    f"Brier Score {fmt_dec(float(m1_val['brier_score_teste']), 4)}"
                ),
                "p-valor": "N/A",
                "Interpretação": (
                    f"Teste N = {fmt_int(int(m1_val['n_teste']))} "
                    f"({fmt_int(int(m1_val['eventos_teste']))} incidentes); "
                    f"Treino AUC {fmt_dec(float(m1_val['auc_roc_treino']), 4)}"
                ),
            }
        )
    m1_comp = m1_bin.get("modelo_completo_sob_risco", {})
    if m1_comp:
        linhas_spec.append(
            {
                "Modelo / Etapa": "Modelo 1b: Logit Entrada Top 5% (Sob Risco)",
                "Teste / Métrica": "Discriminação In-Sample e EPV",
                "Estatística": (
                    f"AUC-ROC {fmt_dec(float(m1_comp['auc_roc_in_sample']), 4)} | "
                    f"Brier {fmt_dec(float(m1_comp['brier_score_in_sample']), 4)} | "
                    f"EPV {fmt_dec(float(m1_comp['eventos_por_variavel_epv']), 1)}"
                ),
                "p-valor": "N/A",
                "Interpretação": (
                    f"N = {fmt_int(int(m1_comp['n_observacoes']))} não-Top5 basais "
                    f"({fmt_int(int(m1_comp['n_eventos']))} eventos)"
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
                f"AME {fmt_dec(float(ame_info['ame_pp']), 2)} p.p."
                if isinstance(ame_info, dict) and "ame_pp" in ame_info
                else "OR ajustada (cluster UF)"
            )
            linhas_mod.append(
                {
                    "Modelo / Subgrupo": "Modelo 1b: Logit Binário Entrada Top 5%",
                    "Variável / Contraste": _rotulo_termo_econometrico(termo),
                    "Estimativa": f"OR {fmt_dec(float(c_or['or_ajustada']), 3)}",
                    "IC 95%": _formatar_ic(c_or.get("ic95_inf"), c_or.get("ic95_sup"), 3),
                    "p-valor": fmt_pvalor(c_or.get("p_valor")),
                    "Observação": obs_txt,
                }
            )

    # --- Bloco 2: Modelo 2 (Two-Part Model Gasto CV + G-computation) ---
    m2 = resultados.get("modelo_2_two_part_gasto_cv", {})
    if m2:
        _adicionar_linha_park_pregibon(linhas_spec, "Modelo 2: Two-Part Gasto CV", m2)
        p2 = m2.get("parte_2_glm_log", {})
        if p2:
            linhas_spec.append(
                {
                    "Modelo / Etapa": "Modelo 2: Two-Part Gasto CV",
                    "Teste / Métrica": "Parte 2 GLM Log",
                    "Estatística": (
                        f"Deviance {fmt_dec(float(p2['deviance']), 0)} | "
                        f"AIC {fmt_dec(float(p2['aic']), 0)}"
                    ),
                    "p-valor": "N/A",
                    "Interpretação": (
                        f"{p2.get('familia', 'Gamma')} sobre N = {fmt_int(int(p2['n_observacoes']))} "
                        "positivos (Krinsky-Robb 200 sims)"
                    ),
                }
            )
        for g in m2.get("efeitos_marginais_g_computation", []):
            if not isinstance(g, dict):
                continue
            termo_raw = str(g.get("termo", ""))
            linhas_mod.append(
                {
                    "Modelo / Subgrupo": "Modelo 2: Two-Part G-computation (R$)",
                    "Variável / Contraste": _ROTULOS_TERMOS_JSON.get(termo_raw, termo_raw),
                    "Estimativa": fmt_brl(float(g["efeito_marginal_combinado_reais"]), 2),
                    "IC 95%": _formatar_ic(g.get("ic95_inf_reais"), g.get("ic95_sup_reais"), 2, prefixo="R$ "),
                    "p-valor": fmt_pvalor(g.get("p_valor")),
                    "Observação": (
                        f"Exposto {fmt_brl(float(g['media_predita_exposto_reais']), 0)} vs. "
                        f"Não exp. {fmt_brl(float(g['media_predita_nao_exposto_reais']), 0)}"
                    ),
                }
            )

    # --- Bloco 3: Modelo 3 (Farmacoeconomia Estratificada I20-I25 e I50 com IPTW e ATO) ---
    m3 = resultados.get("modelo_3_farmacoeconomia_subgrupos", {})
    subgrupos_cfg = [
        (
            "subgrupo_doenca_isquemica_i20_i25",
            "Subgrupo I20-I25 (Doença Isquêmica)",
            [("base_ceaf_clopid", "Clopidogrel (CEAF)"), ("base_ceaf_atorva", "Atorvastatina (CEAF)")],
        ),
        (
            "subgrupo_insuficiencia_cardiaca_i50",
            "Subgrupo I50 (Insuficiência Cardíaca)",
            [("base_ceaf_sacub", "Sacubitril/Valsartana (CEAF)"), ("base_ceaf_dapa", "Dapagliflozina (IC+DM2)")],
        ),
    ]
    for sg_key, sg_label, farmacos in subgrupos_cfg:
        sg = m3.get(sg_key, {})
        if not isinstance(sg, dict) or not sg:
            continue

        tp_sg = sg.get("modelo_multivariado_gasto_two_part", {})
        if tp_sg:
            _adicionar_linha_park_pregibon(linhas_spec, f"Modelo 3: {sg_label}", tp_sg)

        mod_ent = sg.get("modelo_multivariado_entrada_top5_incidente", {})
        mod_obt = sg.get("modelo_multivariado_obito_hosp_cv", {})
        if mod_ent or mod_obt:
            linhas_spec.append(
                {
                    "Modelo / Etapa": f"Modelo 3: {sg_label}",
                    "Teste / Métrica": "Logits Multivariados (Top 5% e Óbito CV)",
                    "Estatística": (
                        f"AUC Top5% {fmt_dec(float(mod_ent.get('auc_roc_in_sample', 0.0)), 4)} | "
                        f"AUC Óbito {fmt_dec(float(mod_obt.get('auc_roc_in_sample', 0.0)), 4)}"
                    ),
                    "p-valor": "N/A",
                    "Interpretação": (
                        f"N total = {fmt_int(int(sg['n_total']))}; "
                        f"Óbitos CV = {fmt_int(int(sg['n_obitos_cv']))} ({fmt_pct(float(sg['taxa_obito_cv_pct']), 2)})"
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
                suporte_nota = " | Suporte comum IC+DM2 (base_dm=1)" if rob.get("nota_suporte_comum") else ""
                linhas_spec.append(
                    {
                        "Modelo / Etapa": f"Modelo 3: {sg_label} - {f_label}",
                        "Teste / Métrica": "Propensity Score e Balanço (IPTW / ATO)",
                        "Estatística": (
                            f"AUC PS {fmt_dec(float(rob['auc_propensity_score']), 4)} | "
                            f"SMD max antes {fmt_dec(float(bal['max_smd_antes']), 3)} -> "
                            f"IPTW {fmt_dec(float(bal['max_smd_depois']), 3)} / "
                            f"ATO {fmt_dec(float(bal['max_smd_depois_ato']), 3)}"
                        ),
                        "p-valor": "N/A",
                        "Interpretação": (
                            f"N = {fmt_int(int(rob['n_analisado']))} "
                            f"({fmt_int(int(rob['n_tratados']))} tratados); "
                            f"ATO {fmt_pct(float(bal['pct_covariaveis_ato_menor_010']), 1)} SMD < 0,10{suporte_nota}"
                        ),
                    }
                )

            # Multivariado: Entrada Top 5%, Obito CV, Gasto Two-Part
            c_ent = or_ent_map.get(fk)
            if c_ent:
                linhas_mod.append(
                    {
                        "Modelo / Subgrupo": sg_label,
                        "Variável / Contraste": f"{f_label} | Entrada Top 5% (Multivariado)",
                        "Estimativa": f"OR {fmt_dec(float(c_ent['or_ajustada']), 3)}",
                        "IC 95%": _formatar_ic(c_ent.get("ic95_inf"), c_ent.get("ic95_sup"), 3),
                        "p-valor": fmt_pvalor(c_ent.get("p_valor")),
                        "Observação": f"N sob risco = {fmt_int(int(mod_ent['n_observacoes']))}",
                    }
                )
            c_obt = or_obt_map.get(fk)
            if c_obt:
                linhas_mod.append(
                    {
                        "Modelo / Subgrupo": sg_label,
                        "Variável / Contraste": f"{f_label} | Óbito Hosp. CV (Multivariado)",
                        "Estimativa": f"OR {fmt_dec(float(c_obt['or_ajustada']), 3)}",
                        "IC 95%": _formatar_ic(c_obt.get("ic95_inf"), c_obt.get("ic95_sup"), 3),
                        "p-valor": fmt_pvalor(c_obt.get("p_valor")),
                        "Observação": f"N = {fmt_int(int(mod_obt['n_observacoes']))}",
                    }
                )
            g_sg = gcomp_sg_map.get(fk)
            if g_sg:
                linhas_mod.append(
                    {
                        "Modelo / Subgrupo": sg_label,
                        "Variável / Contraste": f"{f_label} | Gasto CV Two-Part (Multivariado)",
                        "Estimativa": fmt_brl(float(g_sg["efeito_marginal_combinado_reais"]), 2),
                        "IC 95%": _formatar_ic(g_sg.get("ic95_inf_reais"), g_sg.get("ic95_sup_reais"), 2, prefixo="R$ "),
                        "p-valor": fmt_pvalor(g_sg.get("p_valor")),
                        "Observação": "G-computation Krinsky-Robb",
                    }
                )

            # IPTW e Overlap Weights (ATO)
            if rob:
                nota_obs = "Suporte comum IC+DM2 (n=4.223)" if rob.get("nota_suporte_comum") else f"N={fmt_int(int(rob['n_analisado']))}"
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
                                "Modelo / Subgrupo": sg_label,
                                "Variável / Contraste": f"{f_label} | Entrada Top 5% ({metodo})",
                                "Estimativa": f"OR {fmt_dec(float(chave_ent['or_ajustada']), 3)}",
                                "IC 95%": _formatar_ic(chave_ent.get("ic95_inf"), chave_ent.get("ic95_sup"), 3),
                                "p-valor": fmt_pvalor(chave_ent.get("p_valor")),
                                "Observação": nota_obs,
                            }
                        )
                    if chave_obt:
                        linhas_mod.append(
                            {
                                "Modelo / Subgrupo": sg_label,
                                "Variável / Contraste": f"{f_label} | Óbito Hosp. CV ({metodo})",
                                "Estimativa": f"OR {fmt_dec(float(chave_obt['or_ajustada']), 3)}",
                                "IC 95%": _formatar_ic(chave_obt.get("ic95_inf"), chave_obt.get("ic95_sup"), 3),
                                "p-valor": fmt_pvalor(chave_obt.get("p_valor")),
                                "Observação": nota_obs,
                            }
                        )
                    if chave_tp:
                        linhas_mod.append(
                            {
                                "Modelo / Subgrupo": sg_label,
                                "Variável / Contraste": f"{f_label} | Gasto CV Two-Part ({metodo})",
                                "Estimativa": fmt_brl(float(chave_tp["efeito_marginal_combinado_reais"]), 2),
                                "IC 95%": _formatar_ic(chave_tp.get("ic95_inf_reais"), chave_tp.get("ic95_sup_reais"), 2, prefixo="R$ "),
                                "p-valor": fmt_pvalor(chave_tp.get("p_valor")),
                                "Observação": nota_obs,
                            }
                        )

    # --- Bloco 4: Sensibilidades Obrigatorias S1-S6 ---
    sens = resultados.get("sensibilidades_obrigatorias", {})
    sens_tp_cfg = [
        ("S1_custo_por_mes_vivo", "two_part_model", "S1: Custo por Mês Vivo (2024-2025)", "CEAF Cardioprotetor (Base)"),
        ("S2_subamostra_sobreviventes", "two_part_model", "S2: Subamostra Sobreviventes (n=443.135)", "CEAF Cardioprotetor (Base)"),
        ("S3_subamostra_rastreavel", "two_part_model", "S3: Subamostra Rastreável 24-25 (n=443.302)", "CEAF Cardioprotetor (Base)"),
        ("S4_14_grupos_e_dialise", "two_part_model_14g", "S4a: 14 Grupos Cardiometabólicos", "CEAF Cardioprotetor (Base)"),
        ("S4_14_grupos_e_dialise", "two_part_model_cv_mais_dialise", "S4b: Gasto CV + Diálise (sia_at)", "CEAF Cardioprotetor (Base)"),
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
                    "Modelo / Etapa": s_label,
                    "Teste / Métrica": "Park Modificado e Parte 1 AUC",
                    "Estatística": (
                        f"lambda = {fmt_dec(float(park_s.get('lambda_estimado', 0.0)), 4)} | "
                        f"AUC {fmt_dec(float(p1_s.get('auc_roc_in_sample', 0.0)), 4)}"
                    ),
                    "p-valor": fmt_pvalor(park_s.get("testes_hipotese", {}).get("gamma_lambda_2", {}).get("p_valor")),
                    "Interpretação": (
                        f"{park_s.get('familia_glm_selecionada', 'N/D')} | "
                        f"N = {fmt_int(int(tp_s.get('n_total', 0)))}"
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
                    "Modelo / Subgrupo": f"Sensibilidade {s_label}",
                    "Variável / Contraste": _ROTULOS_TERMOS_JSON.get(termo_raw, termo_raw),
                    "Estimativa": fmt_brl(float(g["efeito_marginal_combinado_reais"]), 2),
                    "IC 95%": _formatar_ic(g.get("ic95_inf_reais"), g.get("ic95_sup_reais"), 2, prefixo="R$ "),
                    "p-valor": fmt_pvalor(g.get("p_valor")),
                    "Observação": f"Two-Part {tp_s.get('desfecho', '')}",
                }
            )

    s2_tr = sens.get("S2_subamostra_sobreviventes", {}).get("transicao_bienal", {})
    if s2_tr:
        linhas_mod.append(
            {
                "Modelo / Subgrupo": "Sensibilidade S2: Subamostra Sobreviventes",
                "Variável / Contraste": "Taxa de Persistência Top 5% sem óbitos",
                "Estimativa": fmt_pct(float(s2_tr["taxa_persistencia_pct"]), 2),
                "IC 95%": "N/A",
                "p-valor": "N/A",
                "Observação": f"Regressão à média: {fmt_pct(float(s2_tr['taxa_regressao_media_pct']), 2)} (n={fmt_int(int(s2_tr['n_total']))})",
            }
        )

    s3_tr = sens.get("S3_subamostra_rastreavel", {}).get("transicao_bienal", {})
    if s3_tr:
        linhas_mod.append(
            {
                "Modelo / Subgrupo": "Sensibilidade S3: Subamostra Rastreável",
                "Variável / Contraste": "Taxa de Persistência Top 5% (ativos 24-25)",
                "Estimativa": fmt_pct(float(s3_tr["taxa_persistencia_pct"]), 2),
                "IC 95%": "N/A",
                "p-valor": "N/A",
                "Observação": f"Regressão à média: {fmt_pct(float(s3_tr['taxa_regressao_media_pct']), 2)} (n={fmt_int(int(s3_tr['n_total']))})",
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
                    "Modelo / Etapa": "S5: Subcoorte IMC (sia_am MNAR)",
                    "Teste / Métrica": "Park Modificado e AUC-ROC",
                    "Estatística": (
                        f"lambda = {fmt_dec(float(park_s5.get('lambda_estimado', 0.0)), 4)} | "
                        f"AUC Top5% {fmt_dec(float(l_ent_s5.get('auc_roc_in_sample', 0.0)), 4)} | "
                        f"AUC Óbito {fmt_dec(float(l_obt_s5.get('auc_roc_in_sample', 0.0)), 4)}"
                    ),
                    "p-valor": fmt_pvalor(park_s5.get("testes_hipotese", {}).get("poisson_lambda_1", {}).get("p_valor")),
                    "Interpretação": f"{park_s5.get('familia_glm_selecionada', 'Poisson')} | n = {fmt_int(int(s5['n_subcoorte_imc']))} (sem imputação)",
                }
            )
            for g in tp_s5.get("efeitos_marginais_g_computation", []):
                if not isinstance(g, dict):
                    continue
                termo_raw = str(g["termo"])
                linhas_mod.append(
                    {
                        "Modelo / Subgrupo": "Sensibilidade S5: Subcoorte IMC (MNAR sia_am)",
                        "Variável / Contraste": _ROTULOS_TERMOS_JSON.get(termo_raw, termo_raw),
                        "Estimativa": fmt_brl(float(g["efeito_marginal_combinado_reais"]), 2),
                        "IC 95%": _formatar_ic(g.get("ic95_inf_reais"), g.get("ic95_sup_reais"), 2, prefixo="R$ "),
                        "p-valor": fmt_pvalor(g.get("p_valor")),
                        "Observação": f"n = {fmt_int(int(s5['n_subcoorte_imc']))} usuários sia_am",
                    }
                )

    df_bia, df_bps = construir_tabelas_bia_bps(resultados)
    for _, r in df_bia.iterrows():
        linhas_mod.append(
            {
                "Modelo / Subgrupo": "Sensibilidade S6: Impacto Orçamentário (BIA)",
                "Variável / Contraste": f"Redução {r['Redução Incidente Top 5%']} nos incidentes Top 5%",
                "Estimativa": r["Economia Líquida vs. Estável (R$)"],
                "IC 95%": f"Bruta: {r['Economia Bruta (R$)']}",
                "p-valor": "N/A",
                "Observação": f"{r['Entrantes Evitados (N)']} evitados ({r['% do Gasto CV 24-25']} do gasto CV)",
            }
        )
    for _, r in df_bps.iterrows():
        linhas_mod.append(
            {
                "Modelo / Subgrupo": "Sensibilidade S6: Valoração BPS Dapagliflozina (1A)",
                "Variável / Contraste": f"{r['Cenário de Preço (Dapagliflozina 1A)']} ({r['Custo Mensal (R$)']}/mês)",
                "Estimativa": r["Imputado Seg. 24-25 (R$)"],
                "IC 95%": f"IC I50: {r['Imputado IC I50 24-25 (R$)']}",
                "p-valor": "N/A",
                "Observação": f"{r['Acréscimo sobre CV Nativo']} sobre CV nativo ({r['Referência Externa']})",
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
) -> list[dict[str, str]]:
    """Constroi 3 destaques clinico-assistenciais objetivos para o topo do painel."""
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
        ceaf_obs = (
            f"apenas {fmt_pct(ceaf_inc_pct, 1)} retiravam medicamentos cardioprotetores "
            "no CEAF (farmácia de alto custo do SUS) na linha de base"
        )
    else:
        ceaf_obs = (
            f"na coorte nacional, apenas {fmt_pct(ceaf_inc_pct, 1)} dos entrantes retiravam "
            "medicamentos cardioprotetores no CEAF (farmácia de alto custo do SUS) na base"
        )

    cartao_1 = {
        "titulo": "1. Saída do Top 5%, Queda Real do Gasto e Novos Entrantes",
        "destaque": (
            f"{fmt_pct(regressao_pct, 2)} deixam o Top 5% | "
            f"Gasto médio cai de {fmt_brl(gasto_trans_base, 0)} para {fmt_brl(gasto_trans_out, 0)}/pac"
        ),
        "corpo": (
            f"Apenas {fmt_pct(persistencia_pct, 2)} persistem no Top 5% entre biênios. "
            f"Quem sai do topo tem queda efetiva no gasto médio de {fmt_brl(gasto_trans_base, 0)} para "
            f"{fmt_brl(gasto_trans_out, 0)}/paciente (mediana {fmt_brl(mediana_trans_out, 0)}, abaixo da média geral de "
            f"{fmt_brl(media_geral_cv, 0)}), mostrando retorno real ao baixo custo. Já os {fmt_int(n_inc)} novos entrantes "
            f"respondem por {fmt_pct(pct_gasto_inc, 2)} do gasto CV em 2024-2025 ({fmt_brl_compacto(soma_gasto_inc)}), e {ceaf_obs}."
        ),
        "rodape": "Olhar apenas para o gasto passado perde a grande maioria dos próximos casos graves.",
    }

    txt_clop = (
        f"Clopidogrel em I20-I25 associou-se a menor chance (OR = Razão de Chances) de entrar no Top 5% "
        f"(OR = {fmt_dec(or_clop_top5, 4)}), menor chance de óbito CV (OR = {fmt_dec(or_clop_obt, 4)}) e "
        f"menor gasto ({fmt_brl_sinal(gasto_clop, 2)})"
    )
    txt_sacub = (
        f"Sacubitril/Valsartana em I50 associou-se a menor chance de entrar no Top 5% "
        f"(OR = {fmt_dec(or_sacub_top5, 4)}) e menor chance de óbito CV (OR = {fmt_dec(or_sacub_obt, 4)})"
    )
    if recorte_sel == "Coracao_IC_I30_I52":
        sub_label = "I50" if somente_ic_i50 else "I30-I52 / I50"
        destaque_2 = f"Sacubitril (I50): OR {fmt_dec(or_sacub_top5, 4)} | Clopidogrel (I20-I25): OR {fmt_dec(or_clop_top5, 4)}"
        corpo_2 = f"No foco {sub_label} (grupos comparáveis na ponderação ATO), {txt_sacub}. Em paralelo, {txt_clop}."
    else:
        destaque_2 = f"Clopidogrel (I20-I25): OR {fmt_dec(or_clop_top5, 4)} | Sacubitril (I50): OR {fmt_dec(or_sacub_top5, 4)}"
        corpo_2 = f"Em subgrupos clinicamente comparáveis (ponderação ATO): {txt_clop}. Além disso, {txt_sacub}."

    cartao_2 = {
        "titulo": "2. Associações Clínico-Econômicas no Mundo Real",
        "destaque": destaque_2,
        "corpo": corpo_2,
        "rodape": "O uso de terapia cardioprotetora no CEAF associou-se a menor risco de desfecho crítico e menor pressão hospitalar.",
    }

    cartao_3 = {
        "titulo": "3. Tradução Prática para o SUS",
        "destaque": "Rastrear risco antes da 1ª internação de alto custo",
        "corpo": (
            f"Em vez de acompanhar apenas quem já gastou muito, equipes podem priorizar os {fmt_int(n_inc)} "
            f"pacientes com maior risco de novo pico ({fmt_pct(taxa_entrada_pct, 1)} dos não-Top5 do recorte) "
            f"por sinais prévios: UPA >= 3x, internação hospitalar prévia (SIH), IC/isquemia/doença renal e ausência no CEAF "
            f"(economia potencial estimada de {fmt_brl(econ_inc, 0)} por caso evitado nos cenários simulados)."
        ),
        "rodape": "Navegação ambulatorial oportuna pode ajudar a prevenir reinternações de alta complexidade.",
    }

    return [cartao_1, cartao_2, cartao_3]


def construir_cartoes_econometricos(resultados: dict[str, Any]) -> list[dict[str, str]]:
    """Traduz os principais resultados econometricos em 3 cartoes executivos."""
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
    familia_park = str(park.get("familia_glm_selecionada", "Gamma (lambda=2)"))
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

    return [
        {
            "titulo": "1. Acesso CEAF e Subgrupos Homogêneos",
            "destaque": f"Overlap Weights (ATO): max SMD = {fmt_dec(max_smd_ato, 4)}",
            "corpo": (
                f"Equilíbrio exato entre perfis clínicos (desequilíbrio SMD basal até {fmt_dec(max_smd_antes, 3)} "
                f"zerado para {fmt_dec(max_smd_ato, 4)}; 100% < 0,10). Clopidogrel em I20-I25 associou-se a menor chance "
                f"(OR = {fmt_dec(or_clop_top5, 4)} para Top 5%, OR = {fmt_dec(or_clop_obt, 4)} para óbito CV) e menor gasto "
                f"({fmt_brl_sinal(gasto_clop, 2)}). Sacubitril/Valsartana em I50 associou-se a OR = {fmt_dec(or_sacub_top5, 4)} "
                f"(Top 5%) e OR = {fmt_dec(or_sacub_obt, 4)} (óbito CV)."
            ),
            "rodape": "Comparação por indicação clínica atenua viés de gravidade.",
        },
        {
            "titulo": "2. Rigor Econométrico Validado Empiricamente",
            "destaque": (
                f"Park lambda = {fmt_dec(lambda_park, 4)} ({familia_park.split(' ')[0]}) | "
                f"AUC-ROC = {fmt_dec(auc_teste, 4)}"
            ),
            "corpo": (
                f"Two-Part GLM validado pelo Teste de Park Modificado (lambda = {fmt_dec(lambda_park, 4)}, "
                f"{familia_park}, erro-padrão por UF) e Pregibon (eta^2 = {fmt_dec(eta2_preg, 4)}, "
                f"p {fmt_pvalor(p_preg)}). Na predição de risco (holdout 70/30), obteve AUC-ROC = {fmt_dec(auc_teste, 4)} "
                f"e Brier = {fmt_dec(brier_teste, 4)}: na calibração por decis, o risco observado cresce {razao_decis} vezes "
                f"do 1º decil ({fmt_pct(obs_d1, 2)}) ao 10º decil ({fmt_pct(obs_d10, 2)}, frente a {fmt_pct(pred_d10, 2)} predito)."
            ),
            "rodape": "Zero vazamento temporal: preditores de 2022-2023 e desfechos de 2024-2025.",
        },
        {
            "titulo": "3. Consistência nas 6 Sensibilidades (S1-S6)",
            "destaque": f"Rastreáveis 24-25: {fmt_pct(pct_rastreavel, 2)} (n = {fmt_int(n_s3)})",
            "corpo": (
                f"Resultados mantidos após censura por óbito (S1 custo/mês vivo; S2 sobreviventes "
                f"n = {fmt_int(n_s2)}, regressão {fmt_pct(reg_s2, 2)}), subamostra rastreável "
                f"(S3: {fmt_pct(pct_rastreavel, 2)}, persistência {fmt_pct(pers_s3, 2)}), 14 grupos + diálise (S4), "
                f"IMC sem imputação (S5 MNAR) e BIA/BPS (S6)."
            ),
            "rodape": "Explore todas as 25 checagens e 127 estimativas nas abas técnicas abaixo.",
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


def _renderizar_bloco_econometrico(resultados: dict[str, Any] | None, modo_escuro: bool = True) -> None:
    """Exibe selo nacional, 3 cartoes executivos, comparacao com a literatura e 4 expanders tecnicos."""
    st.info(
        "**Escopo fixo nacional:** estes modelos estatísticos ajustados e comparações com a literatura "
        "foram estimados sobre a coorte nacional completa (n = 460.627) e não variam com os filtros laterais."
    )
    st.subheader("Evidências Estatísticas Ajustadas e Literatura Científica")
    if not resultados:
        st.info(
            "Aguardando publicação de dados/deploy/resultados_estatisticos.json pelo módulo analítico "
            "(src/analytics/). Assim que o arquivo for copiado para dados/deploy/, esta seção exibirá "
            "automaticamente os testes de especificação (Teste de Park Modificado, Pregibon, AUC-ROC, Brier) "
            "e as estimativas do Logit Multinomial, Modelo em Duas Partes e análises estratificadas em I20-I25 e I50."
        )
        return

    df_spec, df_mod = construir_tabelas_econometricas(resultados)
    if df_spec.empty and df_mod.empty:
        st.info(
            "Arquivo resultados_estatisticos.json carregado, mas sem chaves padrão de especificação ou modelos. "
            "Verifique o esquema esperado em dados/deploy/resultados_estatisticos.json."
        )
        return

    cartoes_econ = construir_cartoes_econometricos(resultados)
    _renderizar_cartoes_destaque(cartoes_econ)

    st.markdown("### Comparação dos Principais Achados com a Literatura Científica")
    st.caption(
        "Síntese estruturada entre benchmarks internacionais e nacionais (concentração no Top 5%, regressão à média, "
        "predição e calibração de entrada incidente, ensaios clínicos pivô, seguimento clínico e restrição fiscal) e os resultados da coorte SUS Nexus."
    )
    col_lit_1, col_lit_2 = st.columns(2)
    with col_lit_1:
        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_benchmark_literatura(), modo_escuro),
            use_container_width=True,
        )
    with col_lit_2:
        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_benchmark_farmaco(), modo_escuro),
            use_container_width=True,
        )
    col_exp_1, col_exp_2 = st.columns(2)
    with col_exp_1:
        st.info(
            "**Como ler (Concentração e Persistência):** sem Atenção Primária registrada, "
            "a alta complexidade cardiovascular do SUS (SIA+SIH) concentra **64,6%** do gasto "
            "no Top 5% (vs. ~55% em Wammes et al., 2018), com menor persistência bienal "
            "(**7,2%** vs. 24% a 48%), pois picos agudos hospitalares tendem a regredir à média."
        )
    with col_exp_2:
        st.info(
            "**Como ler (Farmacoeconomia vs. Ensaios Pivô):** valores **abaixo de 1,0** "
            "(à esquerda da linha tracejada) indicam associação com menor risco; quando o IC 95% "
            "cruza **1,0**, o resultado é **inconclusivo**. **Sacubitril/Valsartana (I50)** e "
            "**Atorvastatina (I20-I25)** convergem com os ensaios PARADIGM-HF e CTT; "
            "**Clopidogrel (I20-I25)** soma efeito do fármaco e vínculo ambulatorial (vs. CURE). "
            "Já a **Dapagliflozina (1,33; IC 0,80 a 2,19; p = 0,27) não indica aumento de risco**: "
            "diferente do efeito agregado do CEAF (**OR = 0,51**), o PCDT de 2022-2023 restringiu "
            "o uso a diabéticos (0 de 49.193 sem DM2), restando amostra pequena em IC+DM2 "
            "(4.223 pacientes; 131 eventos) e posterior expansão para 118,5 mil usuários em "
            "2024-2025 no grupo controle."
        )
    st.dataframe(construir_tabela_comparacao_literatura(), use_container_width=True, hide_index=True)

    df_m1_m2 = df_mod[df_mod["Modelo / Subgrupo"].str.startswith(("Modelo 1", "Modelo 2"))]
    df_m3 = df_mod[df_mod["Modelo / Subgrupo"].str.startswith("Subgrupo ")]
    df_sens = df_mod[df_mod["Modelo / Subgrupo"].str.startswith("Sensibilidade ")]

    with st.expander(f"Detalhamento Técnico: Especificação e Validação ({len(df_spec)})", expanded=False):
        st.caption(
            "Testes formais de especificação empírica: Park Modificado, Pregibon, holdout 70/30 "
            "(AUC-ROC = poder de discriminação; Brier = precisão probabilística) e equilíbrio SMD entre grupos (IPTW/ATO)."
        )
        st.dataframe(df_spec, use_container_width=True, hide_index=True, height=380)

    with st.expander(f"Detalhamento Técnico: Logit e Modelo em Duas Partes ({len(df_m1_m2)})", expanded=False):
        st.caption(
            "Efeitos marginais médios (AME, variação em pontos percentuais), razões de chance (OR, abaixo de 1 indica menor risco observado) "
            "e diferenças ajustadas em reais via Two-Part G-computation."
        )
        st.dataframe(df_m1_m2, use_container_width=True, hide_index=True, height=380)

    with st.expander(f"Detalhamento Técnico: Subgrupos I20-I25 e I50 ({len(df_m3)})", expanded=False):
        st.caption(
            "Farmacoeconomia observacional estratificada por indicação clínica (I20-I25 e I50) comparando "
            "modelo multivariado, IPTW e Overlap Weights (ATO) para equilibrar gravidade basal."
        )
        st.dataframe(df_m3, use_container_width=True, hide_index=True, height=380)

    with st.expander(f"Detalhamento Técnico: Sensibilidades S1-S6 ({len(df_sens)})", expanded=False):
        st.caption(
            "Sensibilidades obrigatórias S1-S6: custo por mês vivo, sobreviventes, rastreáveis 24-25, 14 grupos + diálise, IMC (MNAR), BIA e BPS."
        )
        st.dataframe(df_sens, use_container_width=True, hide_index=True, height=380)


_TERMOS_GLOSSARIO_ESSENCIAIS: list[dict[str, str]] = [
    {
        "Categoria": "Sistemas e Saúde Pública",
        "Termo / Sigla": "SUS",
        "Explicação": (
            "Sistema Único de Saúde: sistema nacional público, universal e gratuito do Brasil, "
            "responsável por consultas, exames, medicamentos e internações."
        ),
    },
    {
        "Categoria": "Sistemas e Saúde Pública",
        "Termo / Sigla": "SIH",
        "Explicação": (
            "Sistema de Informações Hospitalares do SUS: registra as internações hospitalares (AIH), "
            "diárias, uso de UTI, valores pagos e óbitos ocorridos dentro do hospital."
        ),
    },
    {
        "Categoria": "Sistemas e Saúde Pública",
        "Termo / Sigla": "SIA",
        "Explicação": (
            "Sistema de Informações Ambulatoriais do SUS: reúne atendimentos ambulatoriais especializados, "
            "exames de alta complexidade, pronto atendimento e dispensação de medicamentos."
        ),
    },
    {
        "Categoria": "Sistemas e Saúde Pública",
        "Termo / Sigla": "CEAF",
        "Explicação": (
            "Componente Especializado da Assistência Farmacêutica (farmácia de alto custo do SUS, "
            "registrado no subsistema SIA-AM): fornece medicamentos cardioprotetores como Dapagliflozina, "
            "Sacubitril/Valsartana, Atorvastatina e Clopidogrel."
        ),
    },
    {
        "Categoria": "Sistemas e Saúde Pública",
        "Termo / Sigla": "UPA",
        "Explicação": (
            "Unidade de Pronto Atendimento: serviço de urgência e emergência intermediário. "
            "Três ou mais passagens em 2022-2023 sinalizam cuidado reativo por descompensação clínica."
        ),
    },
    {
        "Categoria": "Metodologia e Trajetórias",
        "Termo / Sigla": "PECOT",
        "Explicação": (
            "Estrutura científica que organiza a População (P), Exposição (E), Comparação (C), "
            "Desfecho ou Outcome (O) e janela de Tempo (T) analisados no estudo."
        ),
    },
    {
        "Categoria": "Metodologia e Trajetórias",
        "Termo / Sigla": "Top 5% (Super-Utilizadores)",
        "Explicação": (
            "Os 5% de pacientes com maior gasto cardiovascular no SUS em cada biênio "
            "(acima do percentil 95). Concentram mais de 70% do gasto cardiovascular total."
        ),
    },
    {
        "Categoria": "Metodologia e Trajetórias",
        "Termo / Sigla": "Saída do Top 5% vs. Retorno à Média",
        "Explicação": (
            "Fenômeno observado quando pacientes com gasto muito elevado em um biênio retornam a níveis "
            "menores no período seguinte após um evento agudo, enquanto novos pacientes entram no Top 5%."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "OR (Razão de Chances)",
        "Explicação": (
            "Medida de associação que compara a chance de um evento ocorrer em um grupo frente ao grupo "
            "de referência. Valores acima de 1 indicam maior chance observada; abaixo de 1, menor chance observada."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "IC 95% (Intervalo de Confiança)",
        "Explicação": (
            "Faixa de valores na qual se espera que a estimativa populacional esteja com 95% de confiança. "
            "Quando não cruza 1 (em razões) ou 0 (em diferenças), a associação é estatisticamente significativa."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "AUC-ROC",
        "Explicação": (
            "Métrica de discriminação de modelos preditivos que varia de 0,5 (acaso) a 1,0 (separação perfeita). "
            "Mede a capacidade de distinguir quem entra de quem não entra no Top 5%."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "Calibração por Decis",
        "Explicação": (
            "Avaliação que divide os pacientes em 10 grupos ordenados por risco previsto e compara a taxa "
            "média estimada pelo modelo com a proporção observada nos dados reais."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "Escore de Brier",
        "Explicação": (
            "Erro quadrático médio das probabilidades previstas pelo modelo (de 0 a 1). "
            "Valores menores indicam previsões mais próximas do desfecho observado."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "Modelo em Duas Partes",
        "Explicação": (
            "Estratégia estatística para custos em saúde em dois passos: primeiro estima a chance de haver "
            "algum gasto (Logit) e depois estima o valor em reais entre quem teve gasto positivo (GLM Gamma)."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "Overlap Weights (ATO)",
        "Explicação": (
            "Técnica de ponderação estatística que equilibra características basais entre usuários e não usuários "
            "de medicamentos dentro da mesma doença (I20-I25 ou I50), focando em perfis clínicos sobrepostos."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "Ponto de Equilíbrio",
        "Explicação": (
            "Custo máximo mensal por paciente acompanhado para que a economia potencial estimada com internações "
            "evitadas iguale exatamente o investimento no programa simulado."
        ),
    },
    {
        "Categoria": "Estatística e Economia",
        "Termo / Sigla": "ROI (Retorno sobre Investimento)",
        "Explicação": (
            "Razão entre a economia bruta estimada em atendimentos evitados e o custo total do programa simulado. "
            "Valores acima de 1,0x indicam retorno financeiro potencial positivo no cenário."
        ),
    },
]


def _normalizar_texto_busca(texto: str) -> str:
    """Normaliza espacos, caixa e acentos para pesquisa tolerante no glossario."""
    texto_limpo = " ".join(str(texto).split()).casefold()
    decomposed = unicodedata.normalize("NFKD", texto_limpo)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def construir_tabela_glossario(dicionario: dict[str, Any]) -> pd.DataFrame:
    """Constroi DataFrame unificado com termos essenciais, dimensoes e metricas do cubo."""
    linhas: list[dict[str, str]] = [dict(item) for item in _TERMOS_GLOSSARIO_ESSENCIAIS]
    dic = dicionario or {}
    for chave, definicao in dic.get("dimensoes", {}).items():
        linhas.append(
            {
                "Categoria": "Dimensão do Cubo",
                "Termo / Sigla": str(chave),
                "Explicação": str(definicao),
            }
        )
    for chave, definicao in dic.get("metricas", {}).items():
        linhas.append(
            {
                "Categoria": "Métrica do Cubo",
                "Termo / Sigla": str(chave),
                "Explicação": str(definicao),
            }
        )
    return pd.DataFrame(linhas, columns=["Categoria", "Termo / Sigla", "Explicação"])


def filtrar_glossario(df_glossario: pd.DataFrame, termo_busca: str) -> pd.DataFrame:
    """Filtra o glossario de forma case-insensitive e tolerante a espacos e acentos."""
    if df_glossario is None or df_glossario.empty:
        return pd.DataFrame(columns=["Categoria", "Termo / Sigla", "Explicação"])
    consulta_norm = _normalizar_texto_busca(termo_busca or "")
    if not consulta_norm:
        return df_glossario.copy().reset_index(drop=True)
    tokens = consulta_norm.split()
    texto_combinado = (
        df_glossario["Categoria"].astype(str)
        + " "
        + df_glossario["Termo / Sigla"].astype(str)
        + " "
        + df_glossario["Explicação"].astype(str)
    ).map(_normalizar_texto_busca)
    mascara = texto_combinado.map(lambda s: all(tok in s for tok in tokens))
    return df_glossario.loc[mascara].copy().reset_index(drop=True)


def _renderizar_conclusao_nexus() -> None:
    """Exibe quadro sintese de conclusao e beneficios da metodologia Nexus antes dos blocos finais."""
    st.subheader("Conclusão e Benefícios da Metodologia Nexus")
    with st.container(border=True):
        col_conc1, col_conc2 = st.columns(2)
        with col_conc1:
            st.markdown("**Síntese dos Achados Clínicos e Econômicos**")
            st.markdown(
                "- A maioria dos pacientes no Top 5% de gasto cardiovascular em `2022-2023` deixa esse patamar no biênio seguinte, "
                "enquanto a maior parcela do custo futuro provém de novos entrantes agudos.\n"
                "- O acompanhamento ambulatorial prévio e a adesão a medicamentos cardioprotetores no CEAF (farmácia de alto custo do SUS) "
                "associam-se a menor risco de internações extremas e menor mortalidade intra-hospitalar nos estratos coronariano (`I20-I25`) "
                "e de insuficiência cardíaca (`I50`)."
            )
        with col_conc2:
            st.markdown("**Benefícios da Metodologia Nexus para o Estudo**")
            st.markdown(
                "- **Integração longitudinal com privacidade (LGPD):** sem identificação pessoal, o pareamento determinístico longitudinal "
                "ligou internações hospitalares (SIH) e medicamentos de alto custo e atendimentos ambulatoriais (SIA) do mesmo adulto ao "
                "longo de 4 anos (`2022 a 2025`).\n"
                "- **Visão de trajetória impossível em tabelas isoladas:** esse encadeamento permitiu diferenciar quem permanece com gasto "
                "elevado de quem entra de forma aguda no Top 5%, superando a limitação de tabelas administrativas anuais isoladas do SUS."
            )


def _renderizar_metodologia_geral(dicionario: dict[str, Any], expanded: bool = True) -> None:
    """Exibe metodologia geral, base de dados Nexus, higiene temporal e estrategia estatistica."""
    with st.expander("Metodologia Geral e Base de Dados Nexus", expanded=expanded):
        citacao = (dicionario or {}).get(
            "citacao_obrigatoria",
            "Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Pharmacoepidemiol Drug Saf. 2026;35(6):e70391. doi:10.1002/pds.70391",
        )
        st.markdown("**1) Base de Dados e Benefícios da Metodologia Nexus**")
        st.markdown(
            f"- **Fonte e Citação Obrigatória:** {citacao}.\n"
            "- **Pareamento Longitudinal:** a metodologia Nexus Cardiometabólico integra, por pareamento determinístico "
            "longitudinal e sem identificação pessoal (em conformidade com a LGPD), as internações hospitalares (**SIH**) "
            "e os medicamentos de alto custo e atendimentos ambulatoriais (**SIA**) do mesmo adulto ao longo de 4 anos "
            "(`2022 a 2025`), compondo a coorte de **460.627 adultos** (18 anos ou mais) ativos no biênio `2022-2023` e vivos "
            "em `31/12/2023`.\n"
            "- **Benefício Analítico Decisivo:** ao acompanhar o percurso do mesmo paciente entre ambulatório, farmácia "
            "especializada e hospital ao longo de 4 anos, a metodologia Nexus permitiu diferenciar quem permanece caro de "
            "quem entra de forma aguda no Top 5%, além de relacionar o uso prévio de terapia ambulatorial ao desfecho "
            "hospitalar futuro, algo impossível em tabelas administrativas anuais isoladas."
        )
        st.markdown("**2) Tratamento dos Dados e Higiene Temporal**")
        st.markdown(
            "- **Deduplicação Hospitalar (`sih_sp`):** cada internação é agrupada por episódio único "
            "(`atendimento_id`), evitando contar atos hospitalares multiplicados em média **21,7 vezes** por AIH.\n"
            "- **Separação Temporal Estrita (`dt_atend`):** todas as variáveis clínicas, assistenciais e de "
            "acesso a medicamentos vêm exclusivamente da janela basal (`2022-2023`), separadas dos desfechos "
            "prospectivos (`2024-2025`).\n"
            "- **Controle de Viés de Tempo Imortal:** exclusão de **6.348 óbitos** intra-hospitalares ocorridos "
            "até `31/12/2023` na linha de base.\n"
            "- **Guarda Programática Anti-Leakage e LGPD:** validação automática com **67 checagens `assert`** "
            "garantindo zero vazamento futuro e zero reidentificação individual, operando no painel apenas sobre "
            "o cubo agregado anônimo de **1,69 MB** em `dados/deploy/`."
        )
        st.markdown("**3) Estratégia Estatística (3 Pilares)**")
        st.markdown(
            "- **Pilar 1 (Regressão Logística de Trajetórias e Risco):** Logit Multinomial para comparar as quatro "
            "trajetórias econômicas e Logit Binário com validação fora da amostra (`70/30`), avaliado por "
            "`AUC-ROC`, Escore de Brier e calibração por decis.\n"
            "- **Pilar 2 (Modelo em Duas Partes para Gastos):** combina Logit (probabilidade de ter gasto maior "
            "que zero) e GLM Gamma/log (intensidade de gasto entre quem teve custo positivo), tratando o excesso "
            "de zeros e a forte assimetria de custos em saúde.\n"
            "- **Pilar 3 (Estratificação Clínica e *Overlap Weights*):** avaliação separada dentro dos subgrupos "
            "de Doença Isquêmica (`I20-I25`) e Insuficiência Cardíaca (`I50`), usando ponderação *Overlap Weights* "
            "(ATO) para equilibrar características basais observadas. Todos os achados representam "
            "**associação observacional**, sem caráter experimental."
        )


def _renderizar_limitacoes_estruturais(dicionario: dict[str, Any], expanded: bool = True) -> None:
    """Exibe limitacoes estruturais dos sistemas SIH/SIA e do recorte Nexus."""
    with st.expander("Limitações Estruturais dos Dados (SIH/SIA e Nexus)", expanded=expanded):
        st.markdown(
            "A leitura dos resultados deve considerar as seguintes fronteiras estruturais dos sistemas "
            "administrativos do SUS (`SIH` e `SIA`) e da construção do recorte Nexus:"
        )
        for item in (dicionario or {}).get("limitacoes_declaradas", []):
            st.markdown(f"- {item}")
        st.info(
            "**Nota sobre heterogeneidade estadual (27 UFs):** o tamanho da amostra varia expressivamente entre "
            "as unidades federativas (estados menos populosos possuem menor número de pacientes observados e "
            "maior variabilidade estatística). Além disso, existem diferenças operacionais estaduais de registro "
            "e faturamento entre as autorizações ambulatoriais (`SIA/APAC`) e as internações hospitalares (`SIH`), "
            "o que exige cautela ao comparar taxas brutas entre UFs."
        )


def _renderizar_glossario_pesquisavel(df_glossario: pd.DataFrame, expanded: bool = True) -> None:
    """Exibe glossario pesquisavel unificado na aba de metodologia e glossario."""
    with st.expander("Glossário Pesquisável de Termos, Siglas e Variáveis", expanded=expanded):
        busca_rodape = st.text_input(
            "Pesquisar no glossário",
            key="busca_glossario_rodape",
            placeholder="Digite uma sigla, indicador ou variável...",
        )
        df_filtrado = filtrar_glossario(df_glossario, busca_rodape)
        st.caption(
            f"{len(df_filtrado)} termo(s) encontrado(s) no glossário (de {len(df_glossario)} cadastrados)."
        )
        st.dataframe(df_filtrado, use_container_width=True, hide_index=True, height=360)


def _renderizar_glossario_e_limites(dicionario: dict[str, Any]) -> None:
    """Wrapper compativel que renderiza metodologia geral, limitacoes e glossario em blocos separados."""
    _renderizar_metodologia_geral(dicionario)
    _renderizar_limitacoes_estruturais(dicionario)
    _renderizar_glossario_pesquisavel(construir_tabela_glossario(dicionario))


def _renderizar_contexto_pecot(modo_escuro: bool = True, usar_expander: bool = False) -> None:
    """Exibe contexto fiscal do SUS, hipoteses H1/H2 e estrutura PECOT."""
    def _conteudo() -> None:
        col_ctx1, col_ctx2 = st.columns([1.0, 1.3])
        with col_ctx1:
            with st.container(border=True):
                st.markdown("**Restrição Fiscal do SUS e Origem da Dúvida**")
                st.markdown(
                    "- **Restrição orçamentária:** Sob o Teto de Gastos (EC nº 95/2016) e o "
                    "Novo Arcabouço Fiscal (LC nº 200/2023), a compressão do crescimento real das "
                    "despesas primárias torna prioritário evitar internações cardiovasculares "
                    "preveníveis, liberando orçamento finito para cuidado ambulatorial oportuno "
                    "(custo de oportunidade orçamentário)."
                )
                st.markdown(
                    "- **Dúvida inicial:** Focar o orçamento apenas em quem já está no Top 5% de "
                    "gasto hoje (foto estática) resolve o custo futuro, ou o gasto do próximo biênio "
                    "vem de novos casos agudos que hoje estão sem proteção ambulatorial?"
                )
                st.markdown("**Hipóteses Iniciais (H1 e H2)**")
                st.markdown(
                    "- **H1 (Regressão à média):** A maioria do Top 5% atual é transitória; a maior "
                    "fração do gasto futuro nasce de novos entrantes incidentes vindos dos 95% de "
                    "menor custo."
                )
                st.markdown(
                    "- **H2 (Sinal de acesso ao CEAF):** A adesão a medicamentos cardiovasculares do "
                    "CEAF (farmácia de alto custo do SUS) associa-se a menor risco de internações extremas "
                    "(SIH) e de óbito intra-hospitalar nos estratos coronariano (`I20-I25`) e insuficiência cardíaca (`I50`)."
                )
        with col_ctx2:
            with st.container(border=True):
                st.markdown("**Pergunta de Pesquisa (PECOT)**")
                st.markdown(
                    construir_html_pergunta_pecot(modo_escuro=modo_escuro, incluir_prefixo=False),
                    unsafe_allow_html=True,
                )
                st.markdown(
                    construir_html_legenda_pecot(modo_escuro=modo_escuro),
                    unsafe_allow_html=True,
                )
                st.markdown(
                    construir_html_bullets_pecot(modo_escuro=modo_escuro),
                    unsafe_allow_html=True,
                )

    if usar_expander:
        with st.expander(
            "Contexto Fiscal, Hipóteses Iniciais (H1 e H2) e Pergunta de Pesquisa (PECOT)",
            expanded=True,
        ):
            _conteudo()
    else:
        st.subheader("Contexto Fiscal, Hipóteses Iniciais (H1 e H2) e Pergunta de Pesquisa (PECOT)")
        _conteudo()


def main() -> None:
    """Renderiza o fluxo narrativo unico do Dashboard Study-a-thon 2026."""
    st.set_page_config(
        page_title="Study-a-thon 2026 | O Ponto Cego do Orçamento Cardíaco no SUS",
        layout="wide",
    )

    if not CUBO_PATH.exists():
        st.error(
            f"Cubo analítico não encontrado em {CUBO_PATH}. "
            "Execute python src/dashboard/gerar_cubo.py antes de iniciar o dashboard."
        )
        st.stop()

    opcoes, dicionario, resultados = _carregar_metadados()
    df_glossario = construir_tabela_glossario(dicionario)

    # --- Sidebar de Filtros ---
    with st.sidebar:
        modo_escuro = st.toggle(
            "Tema escuro",
            value=True,
            help="Alterna instantaneamente a aparência do painel entre modo escuro e modo claro.",
        )
        if not modo_escuro:
            _aplicar_css_tema_claro()

        st.header("Filtros Demográficos e Regionais")
        if st.button(
            "Limpar filtros (Brasil)",
            use_container_width=True,
            help="Remove todas as seleções demográficas e regionais para visualizar novamente o total nacional.",
        ):
            for key in ("filtro_regiao", "filtro_uf", "filtro_faixa", "filtro_sexo", "filtro_raca"):
                st.session_state[key] = []
            st.rerun()

        regioes_sel = st.multiselect(
            "Macrorregião de Residência",
            options=opcoes["regiao_res"],
            default=[],
            key="filtro_regiao",
            help="Filtra os pacientes pela macrorregião do município de residência. Deixe vazio para incluir todo o Brasil.",
        )
        if regioes_sel:
            ufs_disp = sorted(
                {uf for reg in regioes_sel for uf in opcoes["uf_por_regiao"].get(reg, [])}
            )
        else:
            ufs_disp = opcoes["uf_res"]

        ufs_sel = st.multiselect(
            "UF de Residência",
            options=ufs_disp,
            default=[],
            key="filtro_uf",
            help="Filtra por estado (UF) de residência do paciente. Quando uma macrorregião é marcada acima, lista apenas seus estados.",
        )
        faixas_sel = st.multiselect(
            "Faixa Etária",
            options=opcoes["faixa_etaria"],
            default=[],
            key="filtro_faixa",
            help="Filtra pela faixa de idade do paciente (adultos com 18 anos ou mais) no primeiro registro cardiometabólico observado.",
        )
        sexos_sel = st.multiselect(
            "Sexo",
            options=opcoes["sexo"],
            default=[],
            key="filtro_sexo",
            help="Filtra pelo sexo registrado no sistema de saúde (Masculino ou Feminino).",
        )
        racas_sel = st.multiselect(
            "Raça/Cor",
            options=opcoes["raca_cor"],
            default=[],
            format_func=lambda k: ROTULOS_RACA_COR.get(k, k),
            key="filtro_raca",
            help="Filtra por raça/cor registrada nos atendimentos do SUS, permitindo avaliar desigualdades regionais e clínicas.",
        )
        st.caption(
            "Leitura exclusiva de dados/deploy/ via DuckDB e Parquet (< 1s). "
            "Filtros vazios representam todo o Brasil."
        )
        st.divider()
        with st.popover(
            "Glossário pesquisável",
            use_container_width=True,
            help="Abra este pop-up para pesquisar siglas, termos estatísticos e variáveis sem sair da visualização atual.",
        ):
            busca_popup = st.text_input(
                "Pesquisar termo ou sigla",
                key="busca_glossario_popup",
                placeholder="Ex.: CEAF, OR, SIH, calibração...",
            )
            df_pop = filtrar_glossario(df_glossario, busca_popup)
            st.caption(f"{len(df_pop)} termo(s) encontrado(s)")
            st.dataframe(df_pop, use_container_width=True, hide_index=True, height=280)

    # --- Cabecalho Clinico Compacto + Seletor Principal no Topo ---
    st.title("O Ponto Cego do Orçamento Cardíaco no SUS: Estamos Acompanhando os Pacientes Certos?")

    col_sel1, col_sel2 = st.columns([3, 1.5])
    with col_sel1:
        recorte_sel = st.radio(
            "Recorte Clínico Principal",
            options=list(RECORTES_CLINICOS.keys()),
            format_func=lambda k: RECORTES_CLINICOS[k],
            horizontal=True,
            help=(
                "Alterna todo o painel entre: (1) Geral Cardiovascular (CIDs I00-I99), "
                "(2) Doença Isquêmica do Coração (I20-I25, como angina e infarto) e "
                "(3) Outras Doenças do Coração e Insuficiência Cardíaca (I30-I52 / I50)."
            ),
        )
    with col_sel2:
        somente_ic_i50 = False
        if recorte_sel == "Coracao_IC_I30_I52":
            somente_ic_i50 = st.checkbox(
                "Focar somente Insuficiência Cardíaca (CID-10 I50)",
                value=False,
                help="Restringe o recorte I30-I52 exclusivamente aos pacientes com diagnóstico de Insuficiência Cardíaca (CID-10 I50).",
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
        "Insuficiência Cardíaca (I50)"
        if (recorte_sel == "Coracao_IC_I30_I52" and somente_ic_i50)
        else RECORTES_CLINICOS[recorte_sel]
    )
    regiao_anual = regioes_sel[0] if len(regioes_sel) == 1 and not ufs_sel else "Brasil"
    filtro_demo_ou_uf_ativo = bool(ufs_sel or faixas_sel or sexos_sel or racas_sel or len(regioes_sel) > 1)

    st.session_state.setdefault("pagina_ativa", "visao_geral")
    chaves_validas = {p["chave"] for p in PAGINAS_DASHBOARD}
    if st.session_state.get("pagina_ativa") not in chaves_validas:
        st.session_state["pagina_ativa"] = "visao_geral"

    _aplicar_css_navegacao(modo_escuro)

    nav_cols = st.columns(len(PAGINAS_DASHBOARD))
    for col, p in zip(nav_cols, PAGINAS_DASHBOARD):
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
    pagina_atual = PAGINAS_DASHBOARD[idx_pagina]
    st.markdown(f"#### Página {idx_pagina + 1} de {len(PAGINAS_DASHBOARD)}: {pagina_atual['titulo']}")
    st.caption(pagina_atual["descricao"])
    st.divider()

    if n_pac == 0:
        if chave_ativa in ("visao_geral", "trajetorias", "geografia", "simulador"):
            st.warning("Nenhum paciente encontrado para a combinação de filtros atual.")
        elif chave_ativa == "evidencias":
            _renderizar_bloco_econometrico(resultados, modo_escuro=modo_escuro)
        elif chave_ativa == "metodologia":
            st.caption("**Escopo documental fixo:** referência metodológica e dicionário do estudo.")
            _renderizar_contexto_pecot(modo_escuro=modo_escuro, usar_expander=False)
            _renderizar_conclusao_nexus()
            _renderizar_metodologia_geral(dicionario, expanded=True)
            _renderizar_limitacoes_estruturais(dicionario, expanded=True)
            _renderizar_glossario_pesquisavel(df_glossario, expanded=True)
        _renderizar_navegacao_inferior(idx_pagina)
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

        st.caption(
            "**Escopo dinâmico:** os indicadores e gráficos desta página atualizam conforme o Recorte Clínico e os Filtros Laterais."
        )

        # --- 3 Caixas Destacadas lado a lado ---
        box1, box2, box3 = st.columns(3)
        with box1:
            with st.container(border=True):
                st.markdown("**O que queremos investigar?**")
                st.markdown(
                    construir_html_pergunta_pecot(modo_escuro=modo_escuro, incluir_prefixo=False),
                    unsafe_allow_html=True,
                )
                st.markdown(
                    construir_html_legenda_pecot(modo_escuro=modo_escuro),
                    unsafe_allow_html=True,
                )
                st.caption(
                    "Sob restrição orçamentária do SUS (EC nº 95 e LC nº 200), evitar internações cardiovasculares "
                    "preveníveis libera orçamento finito para o cuidado ambulatorial oportuno."
                )
        with box2:
            with st.container(border=True):
                st.markdown("**O que encontramos?**")
                st.markdown(f":blue[**{resumos_assistenciais[0]['destaque']}**]")
                st.markdown(
                    f"No recorte ativo, **{fmt_pct(regressao_pct, 2)} deixam o Top 5%**, com queda efetiva do "
                    f"gasto médio de **{fmt_brl(g_trans_base, 0)} para {fmt_brl(g_trans_out, 0)}/paciente** "
                    f"(apenas {fmt_pct(persistencia_pct, 2)} persistem). Quase 60% do gasto futuro na coorte nacional "
                    f"({fmt_pct(pct_gasto_inc_vivo, 2)} no recorte atual; {fmt_int(n_inc_vivo)} novos entrantes) "
                    f"vem de quem não estava no Top 5%, grupo com menor acesso prévio ao CEAF (OR = {fmt_dec(or_ceaf_m1, 2)})."
                )
                st.caption(resumos_assistenciais[1]["destaque"])
        with box3:
            with st.container(border=True):
                st.markdown("**O que isso significa na prática?**")
                st.markdown(f":blue[**{resumos_assistenciais[2]['destaque']}**]")
                st.markdown(
                    f"Acompanhar apenas egressos caros atinge menos de 5% do gasto futuro. Buscar ativamente os "
                    f"**{fmt_int(n_inc_vivo)} pacientes em risco** antes da UTI (sinais: UPA >= 3x, internação prévia "
                    f"e ausência no CEAF) e agilizar o acesso ao CEAF potencialmente evita internações graves e óbitos "
                    f"(economia potencial estimada de {fmt_brl(econ_inc_s6, 0)} por caso evitado)."
                )
                st.caption(resumos_assistenciais[2]["rodape"])

        # --- 4 KPI Cards com Denominador Explicito ---
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            pct_ativos = 100.0 * resumo["n_ativos_2425"] / n_pac if n_pac > 0 else 0.0
            st.metric(
                label="Pacientes no Recorte (2022-2025)",
                value=fmt_int(n_pac),
                delta=f"{fmt_pct(pct_ativos)} ativos em 2024-2025 ({fmt_int(resumo['n_ativos_2425'])} / {fmt_int(n_pac)})",
                delta_color="off",
                help=(
                    "Total de adultos vivos até 31/12/2023 que atendem aos filtros ativos. "
                    "A linha inferior mostra a taxa de rastreabilidade: quantos voltaram a ter "
                    "atendimento ambulatorial (SIA) ou internação (SIH) em 2024-2025."
                ),
            )
        with k2:
            st.metric(
                label="Saída do Top 5% vs. Novos Entrantes",
                value=f"{fmt_pct(float(resumo['taxa_regressao_pct']))} saíram",
                delta=(
                    f"Persistência: {fmt_pct(float(resumo['taxa_persistencia_pct']))} "
                    f"({fmt_int(resumo['n_persistentes_top5'])}/{fmt_int(resumo['n_top5_base'])}) | "
                    f"Novos entrantes: {fmt_int(resumo['n_incidentes_top5'])}"
                ),
                delta_color="off",
                help=(
                    "Mostra a dinâmica do Top 5% (os 5% de maior gasto CV). Entre quem estava no Top 5% em 2022-2023, "
                    "a maioria deixou o topo em 2024-2025 (regressão à média) com queda real do gasto médio "
                    "(no Brasil: de R$ 19.806 para R$ 949/pac, mediana R$ 10, abaixo da média geral de R$ 2.001). "
                    "Também informa quantos novos entrantes passaram a integrar o Top 5% no segundo biênio."
                ),
            )
        with k3:
            rotulo_quantil = "Quantil exato" if resumo["fonte_quantil"] == "exato" else "Quantil ponderado"
            valor_gasto_kpi = fmt_brl_compacto(float(resumo["soma_gasto_out"]))
            if recorte_sel == "Geral_CV":
                detalhe_gasto = (
                    f"Mediana {fmt_brl(float(resumo['mediana_gasto_out']), 0)} "
                    f"(IIQ {fmt_brl(float(resumo['iiq_gasto_out']), 0)}, {rotulo_quantil}) | "
                    f"{fmt_pct(float(resumo['pct_sih_out']))} SIH"
                )
            else:
                detalhe_gasto = (
                    f"CV total subgrupo: {fmt_brl_compacto(float(resumo['soma_gasto_out_cv']))} | "
                    f"Mediana recorte {fmt_brl(float(resumo['mediana_gasto_out']), 0)} ({rotulo_quantil})"
                )
            st.metric(
                label=f"Gasto CV 2024-2025 ({titulo_recorte.split('(')[0].strip()})",
                value=valor_gasto_kpi,
                delta=detalhe_gasto,
                delta_color="off",
                help=(
                    "Gasto total do SUS em 2024-2025 somando internações hospitalares (SIH) e atendimentos "
                    "ambulatoriais de alta complexidade (SIA). A mediana mostra o gasto do paciente típico "
                    "(50% gastam menos que esse valor) e o IIQ mostra a dispersão dos 50% centrais."
                ),
            )
        with k4:
            st.metric(
                label="Mortalidade CV Intra-Hosp. (2024-2025)",
                value=fmt_pct(float(resumo["taxa_mortalidade_cv_pct"]), 2),
                delta=(
                    f"{fmt_int(resumo['n_obitos_cv_2425'])} óbitos / {fmt_int(n_pac)} pac | "
                    f"{fmt_dec(float(resumo['int_por_100_pac']), 1)} AIHs por 100 pac"
                ),
                delta_color="off",
                help=(
                    "Proporção de pacientes do recorte com óbito registrado durante internação cardiovascular "
                    "no SIH/SUS em 2024-2025 (não inclui óbitos ocorridos fora do hospital). "
                    "AIHs por 100 pac indica o volume de internações hospitalares a cada 100 pacientes."
                ),
            )

        st.caption(
            f"Recorte ativo: {titulo_recorte} | Top 5% basal: {fmt_int(resumo['n_top5_base'])} pacientes | "
            f"Novos entrantes incidentes no Top 5% em 2024-2025: {fmt_int(resumo['n_incidentes_top5'])} "
            f"({fmt_pct(float(resumo['taxa_entrada_incidente_pct']))} dos não-Top5 basais) | "
            f"Diárias de UTI CV: {fmt_int(resumo['n_diarias_uti_cv_2425'])}"
        )

        # --- 2 Graficos de Sintese lado a lado ---
        st.subheader("Concentração Pareto e Composição do Gasto (Hospitalar vs. Ambulatorial)")
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_pareto(df_pareto, titulo_recorte, regiao_anual), modo_escuro),
                use_container_width=True,
            )
        with c2:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_composicao_sih_sia(df_traj), modo_escuro),
                use_container_width=True,
            )
        st.info(
            "**O que esses dois gráficos mostram na prática:** uma minoria de 5% dos pacientes concentra mais de 60% "
            "de todo o gasto cardiovascular no SUS, e a maior parte dessa conta futura nasce de internações hospitalares "
            "(barras azuis do SIH) entre novos entrantes agudos, não do acompanhamento ambulatorial contínuo (SIA)."
        )

    # =========================================================================
    # PAGINA 2: TRAJETORIA DOS PACIENTES
    # =========================================================================
    elif chave_ativa == "trajetorias":
        df_anual = consultar_curva_anual_persistencia(recorte_sel, regiao=regiao_anual, somente_ic_i50=somente_ic_i50)

        st.caption("**Escopo dinâmico:** responde ao Recorte Clínico e aos Filtros Laterais.")
        st.subheader("Dinâmica das 4 Trajetórias: Gasto Médio e Mortalidade Intra-Hospitalar")
        t1, t2 = st.columns(2)
        with t1:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_trajetorias_gasto(df_traj), modo_escuro),
                use_container_width=True,
            )
        with t2:
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_trajetorias_mortalidade(df_traj), modo_escuro),
                use_container_width=True,
            )

        st.info(
            f"**Saída do Top 5% vs. novos entrantes:** no recorte ativo, {fmt_pct(float(resumo['taxa_regressao_pct']), 1)} "
            f"dos pacientes do Top 5% basal saíram do grupo de maior custo (persistência de {fmt_pct(float(resumo['taxa_persistencia_pct']), 1)}). "
            f"Essa saída reflete redução efetiva de dispêndio: o gasto médio desse grupo caiu de {fmt_brl(g_trans_base, 0)} para "
            f"{fmt_brl(g_trans_out, 0)}/paciente (mediana de {fmt_brl(med_trans_out, 0)}, abaixo da média geral de {fmt_brl(g_media_geral, 0)}). "
            f"Ao mesmo tempo, os novos entrantes concentram {fmt_pct(pct_gasto_inc_vivo, 1)} do gasto futuro e alta mortalidade hospitalar."
        )

        if not df_traj.empty:
            df_traj_tab = pd.DataFrame(
                {
                    "Trajetória": df_traj["trajetoria_cv"].map(lambda k: ROTULOS_TABELA_TRAJ.get(k, str(k))),
                    "Pacientes (N)": df_traj["n_pacientes"].map(fmt_int),
                    "% Coorte": df_traj["pct_pacientes"].map(lambda v: fmt_pct(v, 2)),
                    "Gasto Médio Base CV": df_traj["gasto_medio_base_cv"].map(lambda v: fmt_brl(v, 0)),
                    "Gasto Médio 24-25 CV": df_traj["gasto_medio_out_cv"].map(lambda v: fmt_brl(v, 0)),
                    "Mediana CV 24-25": df_traj["mediana_gasto_cv_out"].map(lambda v: fmt_brl(v, 0)),
                    "% do Gasto 24-25": df_traj["pct_gasto_cv_out"].map(lambda v: fmt_pct(v, 1)),
                    "Óbitos CV (n)": df_traj["n_obitos_cv_2425"].map(fmt_int),
                    "Mortalidade CV": df_traj["taxa_mortalidade_cv_pct"].map(lambda v: fmt_pct(v, 2)),
                    "AIHs / Pac": df_traj["int_por_paciente"].map(lambda v: fmt_dec(v, 2)),
                }
            )
            st.dataframe(df_traj_tab, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Evolução Anual (2022-2025) e Comparação por Perfil / Acesso ao CEAF")
        s1, s2 = st.columns(2)
        with s1:
            if filtro_demo_ou_uf_ativo:
                st.caption(
                    f"Nota de escopo da série anual: com filtros demográficos ou por UF ativos, a curva anual "
                    f"abaixo reflete o agregado Geral / Macrorregião ({regiao_anual})."
                )
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_serie_anual(df_anual, titulo_recorte, regiao_anual), modo_escuro),
                use_container_width=True,
            )
        with s2:
            eixo_sel = st.selectbox(
                "Eixo de comparação (risco incidente e mortalidade)",
                options=list(EIXOS_EQUIDADE_REGIONAL.keys()),
                format_func=lambda k: EIXOS_EQUIDADE_REGIONAL[k],
                index=2,
                help="Escolha qual dimensão demográfica ou assistencial comparar quanto à entrada no Top 5% e à mortalidade intra-hospitalar CV.",
            )
            df_dim = consultar_comparacao_dimensao(filtros, dimensao=eixo_sel)
            st.plotly_chart(
                aplicar_tema_plotly(construir_grafico_equidade_ceaf(df_dim, eixo_sel), modo_escuro),
                use_container_width=True,
            )
        st.info(
            "**Leitura prática:** a concentração de gastos no Top 5% permanece elevada em todos os anos (acima de 60%), "
            "mas a persistência de um ano para o outro é baixa; além disso, pacientes sem acesso prévio ao CEAF ou com "
            "uso frequente de UPA (>= 3 atendimentos) apresentam maior entrada incidente no Top 5% e maior mortalidade hospitalar."
        )

    # =========================================================================
    # PAGINA 3: ANALISE GEOGRAFICA (UFS)
    # =========================================================================
    elif chave_ativa == "geografia":
        st.caption("**Escopo dinâmico:** acompanha o Recorte Clínico e os Filtros Laterais.")
        df_uf_prop = consultar_proporcionalidade_uf(filtros)
        st.subheader("Proporcionalidade por UF: Gasto Médio por Paciente vs. Cobertura Preventiva (CEAF)")
        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_proporcionalidade_uf(df_uf_prop), modo_escuro),
            use_container_width=True,
        )
        st.info(
            "**Gasto bruto versus proporcionalidade:** São Paulo lidera o gasto bruto cardiovascular "
            "(R$ 310,1 milhões, 40,2% da amostra), mas fica em 19º lugar no gasto médio por paciente "
            "(R$ 1.675/paciente), aliado à maior cobertura basal de medicamentos no CEAF (farmácia de alto custo do SUS, 29,6%). "
            "Em contrapartida, estados com baixa cobertura preventiva concentram maior gasto proporcional "
            "e dependência de internações (SIH): SC (R$ 3.183/paciente; 5,7% CEAF) e RN (R$ 3.259/paciente; 8,1% CEAF) "
            "superam amplamente o CE (R$ 1.078/paciente; 25,4% CEAF) em amostra semelhante de ~14,5 mil pacientes. "
            "Entre as 27 UFs, maior cobertura de CEAF correlaciona-se com menor mortalidade CV "
            "(Spearman rho = -0,3938, p = 0,0421). "
            "**Nota de escopo nacional (coorte completa de 460.627 adultos):** a associação protetora individual "
            "permanece consistente após ajuste com efeitos fixos das 27 UFs (OR = 0,5546; p < 0,0001), "
            "reconhecendo-se diferenças estaduais de registro entre SIA (ambulatorial) e SIH (hospitalar)."
        )

    # =========================================================================
    # PAGINA 4: SIMULADOR FINANCEIRO
    # =========================================================================
    elif chave_ativa == "simulador":
        st.caption(
            "**Escopo dinâmico:** usa os dados reais do Recorte Clínico e dos Filtros Laterais selecionados."
        )
        st.subheader("Simulador Interativo de Impacto Orçamentário no SUS (Cenários)")
        st.caption(
            "Como usar os 4 controles: (1) selecione o grupo-alvo da estratégia, (2) ajuste a redução hipotética "
            "de novos entrantes no Top 5%, (3) defina o custo mensal da busca ativa/navegação por paciente e "
            "(4) escolha a duração do programa em meses. Para testar o cenário de maior retorno clínico-financeiro, "
            "selecione Doença Isquêmica (I20-I25) no topo e mantenha Alto risco: UPA frequente (>= 3) sem CEAF."
        )
        sim_col1, sim_col2, sim_col3, sim_col4 = st.columns([1.8, 1, 1, 1])
        with sim_col1:
            estrategia_sel = st.selectbox(
                "Estratégia de focalização do programa",
                options=list(ESTRATEGIAS_SIMULADOR.keys()),
                format_func=lambda k: ESTRATEGIAS_SIMULADOR[k],
                index=0,
                help="Define qual subgrupo de pacientes sem histórico de Top 5% na base receberia acompanhamento ambulatorial ativo neste cenário simulado.",
            )
        with sim_col2:
            reducao_pct = st.slider(
                "Redução na entrada Top 5% (%)",
                min_value=5,
                max_value=50,
                value=20,
                step=5,
                help="Percentual hipotético de novos casos extremos (entrantes no Top 5%) que seriam evitados com a estratégia preventiva.",
            )
        with sim_col3:
            custo_mensal = st.slider(
                "Custo navegação (R$/pac/mês)",
                min_value=15,
                max_value=250,
                value=50,
                step=5,
                help="Custo mensal estimado por paciente acompanhado (busca ativa, consultas e vinculação ao tratamento no CEAF).",
            )
        with sim_col4:
            meses_prog = st.slider(
                "Duração do acompanhamento (meses)",
                min_value=6,
                max_value=24,
                value=12,
                step=6,
                help="Duração do programa preventivo simulado (em meses), usada para calcular o custo total do acompanhamento.",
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
                "Público-Alvo Acompanhado",
                fmt_int(sim["n_elegiveis_alvo"]),
                delta=f"{fmt_int(sim['n_incidentes_esperados'])} entrantes esperados sem intervenção",
                delta_color="off",
                help="Total de pacientes elegíveis pelo critério escolhido no recorte atual e quantos novos casos Top 5% ocorreriam na ausência de intervenção.",
            )
        with sc2:
            st.metric(
                "Entrantes Top 5% Evitados",
                fmt_int(sim["casos_top5_evitados"]),
                delta=f"{fmt_int(sim['internacoes_evitaveis'])} internações hospitalares evitáveis",
                delta_color="off",
                help="Número estimado de pacientes que deixariam de entrar no Top 5% neste cenário simulado e o volume correspondente de internações (SIH) evitáveis.",
            )
        with sc3:
            st.metric(
                "Economia Bruta vs. Custo",
                fmt_brl_compacto(sim["economia_bruta"]),
                delta=f"Custo programa: {fmt_brl_compacto(sim['custo_programa'])} (ROI {fmt_dec(sim['roi_razao'], 2)}x)",
                delta_color="off",
                help="Economia potencial estimada em gastos evitados antes de descontar o custo do acompanhamento, frente ao investimento total simulado e ao retorno (ROI).",
            )
        with sc4:
            st.metric(
                "Economia Líquida Estimada",
                fmt_brl_compacto(sim["economia_liquida"]),
                delta=f"Ponto de equilíbrio: {fmt_brl(sim['custo_mensal_equilibrio'], 2)}/pac/mês",
                delta_color="normal" if sim["economia_liquida"] >= 0 else "inverse",
                help=(
                    "Diferença entre a economia potencial estimada e o custo total do programa neste cenário simulado. "
                    "O ponto de equilíbrio é o valor máximo por paciente/mês para o programa se pagar."
                ),
            )

        st.info(
            f"**Como ler a Economia Líquida Estimada (cenário simulado):** cada entrada no Top 5% evitada "
            f"gera economia potencial estimada de {fmt_brl(float(base_sim['custo_incremental_incidente']), 2)} no biênio, "
            f"mas o custo do acompanhamento incide sobre todos os {fmt_int(sim['n_elegiveis_alvo'])} pacientes monitorados. "
            f"Sempre que o custo mensal simulado ({fmt_brl(float(custo_mensal), 2)}/pac/mês) supera o ponto de equilíbrio "
            f"({fmt_brl(sim['custo_mensal_equilibrio'], 2)}/pac/mês), o saldo líquido estimado fica negativo, mostrando por que "
            f"priorizar grupos de maior risco é essencial para viabilidade orçamentária."
        )

        st.plotly_chart(
            aplicar_tema_plotly(construir_grafico_simulador(sim), modo_escuro),
            use_container_width=True,
        )

        if resultados:
            df_bia, df_bps = construir_tabelas_bia_bps(resultados)
            if not df_bia.empty or not df_bps.empty:
                with st.expander(
                    "Referência Oficial S6: Cenários Nacionais (BIA e Sensibilidade BPS)",
                    expanded=False,
                ):
                    st.caption(
                        "**Escopo fixo nacional** (coorte completa de 460.627 adultos; não se altera pelos filtros laterais)."
                    )
                    s6_base = (
                        resultados.get("sensibilidades_obrigatorias", {})
                        .get("S6_impacto_orcamentario_e_bps", {})
                        .get("linha_de_base_incidentes", {})
                    )
                    if s6_base:
                        st.caption(
                            f"Linha de base nacional (21.380 entrantes incidentes): gasto médio de "
                            f"{fmt_brl(float(s6_base['gasto_medio_incidente_reais']), 2)} vs. "
                            f"{fmt_brl(float(s6_base['gasto_medio_estavel_reais']), 2)} no estável "
                            f"(economia potencial estimada de {fmt_brl(float(s6_base['economia_potencial_por_incidente_evitado_reais']), 2)} por caso evitado nos cenários simulados)."
                        )
                    col_b1, col_b2 = st.columns(2)
                    with col_b1:
                        st.markdown("**Cenários Oficiais Simulados (BIA: Redução de Entrada Incidente)**")
                        if not df_bia.empty:
                            st.dataframe(df_bia, use_container_width=True, hide_index=True)
                    with col_b2:
                        st.markdown("**Sensibilidade Externa BPS / CONITEC (Dapagliflozina vl_apres = 0)**")
                        if not df_bps.empty:
                            st.dataframe(df_bps, use_container_width=True, hide_index=True)

    # =========================================================================
    # PAGINA 5: EVIDENCIAS E LITERATURA
    # =========================================================================
    elif chave_ativa == "evidencias":
        _renderizar_bloco_econometrico(resultados, modo_escuro=modo_escuro)

    # =========================================================================
    # PAGINA 6: METODOLOGIA E GLOSSARIO
    # =========================================================================
    elif chave_ativa == "metodologia":
        st.caption("**Referência metodológica e dicionário do estudo (escopo documental fixo).**")
        _renderizar_contexto_pecot(modo_escuro=modo_escuro, usar_expander=False)
        _renderizar_conclusao_nexus()
        _renderizar_metodologia_geral(dicionario, expanded=True)
        _renderizar_limitacoes_estruturais(dicionario, expanded=True)
        _renderizar_glossario_pesquisavel(df_glossario, expanded=True)

    _renderizar_navegacao_inferior(idx_pagina)


if __name__ == "__main__":
    main()
