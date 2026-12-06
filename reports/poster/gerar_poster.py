"""Gerador oficial do poster cientifico A0 retrato (Study-a-thon 2026 | Time 03 Coracao Gauderio).

Dimensoes fisicas: 841 mm x 1189 mm (33.11 in x 46.81 in).
Exporta PDF vetorial/hibrido e PNG em 220 DPI, com auditoria programatica de caracteres
(<= 3.000 corpo; <= 3.350 corpo + titulos) e verificacao de ausencia de sobreposicao.
"""

from __future__ import annotations

import re
import textwrap
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "reports" / "figures"
OUT_DIR = Path(__file__).resolve().parent

PDF_PATH = OUT_DIR / "poster_studyathon_2026_time03.pdf"
PNG_PATH = OUT_DIR / "poster_studyathon_2026_time03.png"

# Paleta oficial alinhada ao template Study-a-thon 2026
NAVY = "#010F40"
NAVY_MID = "#1B2E68"
ROYAL = "#1E5BD8"
SKY = "#A6E1FF"
SKY_LIGHT = "#EBF6FF"
SLATE = "#3A4A78"
CORAL = "#FF4D33"
BG_PAGE = "#F4F7FC"
WHITE = "#FFFFFF"
BORDER_CARD = "#CBD8EC"
TEXT_DARK = "#111827"
TEXT_MUTED = "#374151"

# Conteudo textual auditado (Mensagem principal + Secoes 1 a 7)
SECTIONS = {
    "msg": (
        "Mensagem principal",
        "Na coorte Nexus (n = 460.627), 92,83% dos super-utilizadores cardiovasculares regridem "
        "à média em dois anos, e novos entrantes geram 59,70% do gasto futuro (R$ 550,40M). "
        "Acesso prévio ao CEAF reduz à metade a entrada no Top 5% (OR = 0,5144)."
    ),
    "s1": (
        "1. Contexto",
        "Sob restrição fiscal da EC nº 95/2016 (Teto de Gastos) e da LC nº 200/2023 (Novo Arcabouço), "
        "o SUS busca eficiência cardiovascular. A gestão costuma mirar apenas a foto do Top 5% atual vs. "
        "novos casos incidentes. Testamos H1 (transitoriedade/regressão à média) e H2 (efeito "
        "protetor/sinal de acesso ao CEAF em I20-I25 e I50)."
    ),
    "s2": (
        "2. Pergunta de pesquisa",
        "Estrutura PECOT: "
        "P: 460.627 adultos ativos (2022-23) e vivos em 31/12/23 nos 14 grupos CID-10 (N18 comorbidade). "
        "E: CEAF basal (sia_am), UPA >= 3x e cardiologista em I20-I25 e I50. "
        "C: 4 trajetórias e expostos vs. não expostos. "
        "O: Top 5%, gasto CV (SIH+SIA) e óbito intra-hospitalar. T: 2022-23 vs. 2024-25."
    ),
    "s3": (
        "3. Dados, métodos e limitações",
        "Coorte longitudinal Nexus (Oliveira et al., 2026; n = 460.627 adultos, 2022-2025), "
        "sih_sp deduplicado por atendimento_id, corte por dt_atend e zero leakage. "
        "Modelos (cluster 27 UFs): Logit preditivo (70/30: AUC-ROC = 0,7059, Brier = 0,0453); "
        "Two-Part (Park lambda = 1,84, Gama Log); Overlap Weights (max SMD = 0,0000). "
        "Limites: óbito intra-hospitalar sem SIM, sem APS, cidsec vazio/0000, vl_apres = 0 (1A) e ~40,4% em SP."
    ),
    "s4": (
        "4. Resultados",
        "Gasto CV 2024-25: R$ 921,90M (82,18% SIH; 64,58% no Top 5%). Regressão à média de 92,83% "
        "(7,17% persistem), com R$ 550,40M (59,70%) em 21.380 incidentes. CEAF reduziu Top 5% "
        "(OR = 0,5144; efeitos fixos 27 UFs OR = 0,5546) e cardiologista cortou 21,9% do gasto. "
        "Em I20-I25 (ATO), Clopidogrel reduziu Top 5% (OR = 0,2259), óbito (0,3985) e gasto (-R$ 1.974,16); "
        "em I50, Sacubitril/Valsartana reduziu Top 5% (OR = 0,7968) e SIH (-26,1%). Entre 27 UFs, "
        "maior CEAF correlacionou-se a menor óbito CV (rho = -0,39). BIA (5% a 20%): poupa R$ 26,73M a R$ 106,93M."
    ),
    "s5": (
        "5. Retrato da afecção",
        "Em I20-I25 (n = 93.580) e I50 (n = 53.416), incidentes chegam tarde: 79,83% vão à UTI (9,72% óbito) "
        "com metade do CEAF basal (9,30% vs. 18,84%). Por UF, SP lidera o bruto (R$ 310M), mas é 19º por "
        "paciente (R$ 1.675; 29,6% CEAF); SC (R$ 3.183/pac) e PE (R$ 3.091/pac) têm < 6% CEAF, opostos ao "
        "CE (25,4% CEAF; R$ 1.078/pac). Painel DuckDB (< 1s) simula UPA >= 3x (equilíbrio R$ 54,03/mês)."
    ),
    "s6": (
        "6. Discussão e limitações",
        "Frente a Wammes et al. (2018: 55% no Top 5%, persistência 24% a 48% com APS) e Finkelstein et al. "
        "(2020: queda de ~38 pp), nossa coorte hospitalocêntrica concentra 64,58% com só 7,17% de persistência, "
        "ecoando Oliveira et al. (2024, Arq Bras Cardiol). Sensibilidades S1-S4 confirmam 91,99% a 93,95%. "
        "Limites: associação observacional (sem causalidade), sem APS/SIM, Grupo 1A (BPS), 40,2% em SP e variação amostral entre UFs."
    ),
    "s7": (
        "7. Conclusão",
        "Deslocar a auditoria reativa do Top 5% estático para busca ativa ambulatorial com risco "
        "preditivo (UPA >= 3x sem CEAF) e garantia de acesso ágil ao CEAF, respeitando a autonomia "
        "médica, salva vidas e amplia a eficiência do SUS."
    ),
}

REFERENCES_COL1 = [
    "1. Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Nexus: deterministic linkage framework in Brazil's SUS. Pharmacoepidemiol Drug Saf. 2026;35(6):e70391. doi:10.1002/pds.70391.",
    "2. Castro MC, Massuda A, Almeida G, et al. Brazil's unified health system: the first 30 years and prospects for the future. Lancet. 2019;394(10195):345-356. doi:10.1016/S0140-6736(19)31243-7.",
    "3. Funcia FR. Subfinanciamento e orçamento federal do SUS: referências preliminares para a alocação adicional de recursos. Ciênc Saúde Colet. 2019;24(12):4405-4415. doi:10.1590/1413-812320182412.25892019.",
    "4. Massuda A, Hone T, Leles FAG, de Castro MC, Atun R. The Brazilian health system at crossroads: progress, crisis and resilience. BMJ Glob Health. 2018;3(4):e000829. doi:10.1136/bmjgh-2018-000829.",
    "5. Benchimol EI, Smeeth L, Guttmann A, et al. The RECORD Statement for observational routinely-collected health data. PLoS Med. 2015;12(10):e1001885. doi:10.1371/journal.pmed.1001885.",
    "6. Finkelstein A, Zhou A, Taubman S, Doyle J. Health Care Hotspotting: A Randomized, Controlled Trial. N Engl J Med. 2020;382(2):152-162. doi:10.1056/NEJMsa1906848.",
]

REFERENCES_COL2 = [
    "7. Wammes JJG, van der Wees PJ, Tanke MAC, Westert GP, Jeurissen PPT. Systematic review of high-cost patients' characteristics and utilisation. BMJ Open. 2018;8(9):e023113. doi:10.1136/bmjopen-2018-023113.",
    "8. Manning WG, Mullahy J. Estimating log models: to transform or not to transform? J Health Econ. 2001;20(4):461-494. doi:10.1016/s0167-6296(01)00086-8.",
    "9. Deb P, Norton EC. Modeling Health Care Expenditures and Use. Annu Rev Public Health. 2018;39:489-505. doi:10.1146/annurev-publhealth-040617-013517.",
    "10. Li F, Morgan KL, Zaslavsky AM. Balancing Covariates via Propensity Score Weighting. J Am Stat Assoc. 2018;113(521):390-400. doi:10.1080/01621459.2016.1260466.",
    "11. Naves MCX, Amato AA, Zimmermann IR, Peixoto HM. Dapagliflozin for Heart Failure with Reduced Ejection Fraction in Brazil. Lancet Reg Health Am. 2024;42:100968. doi:10.1016/j.lana.2024.100968.",
    "12. Oliveira GMM, Brant LCC, Polanczyk CA, et al. Estatística Cardiovascular Brasil 2023. Arq Bras Cardiol. 2024;121(2):e20240079. doi:10.36660/abc.20240079.",
]


def auditar_texto() -> tuple[int, int, int]:
    """Valida contagem estrita de caracteres, ausencia de travessoes e de emojis."""
    body_chars = sum(len(body) for _, body in SECTIONS.values())
    title_chars = sum(len(title) for title, _ in SECTIONS.values())
    total_chars = body_chars + title_chars

    all_strings = [t + " " + b for t, b in SECTIONS.values()] + REFERENCES_COL1 + REFERENCES_COL2
    joined = "\n".join(all_strings)

    assert "\u2014" not in joined, "Travessao longo (U+2014) detectado!"
    assert "\u2013" not in joined, "Travessao medio (U+2013) detectado!"
    emoji_re = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
    assert not emoji_re.search(joined), "Emoji detectado no texto!"

    assert body_chars <= 3000, f"Texto do corpo excedeu 3.000 chars: {body_chars}"
    assert total_chars <= 3350, f"Texto total (corpo + titulos) excedeu 3.350 chars: {total_chars}"

    print("=== AUDITORIA DE CARACTERES DO POSTER ===")
    for k, (title, body) in SECTIONS.items():
        print(f"  [{k}] {title}: {len(title)} titulo + {len(body)} corpo = {len(title) + len(body)}")
    print(f"Soma corpo (Mensagem principal + Secoes 1 a 7): {body_chars} / 3.000 chars (OK)")
    print(f"Soma titulos: {title_chars} chars")
    print(f"Soma corpo + titulos: {total_chars} / 3.350 chars (teto oficial 3.500) (OK)")
    return body_chars, title_chars, total_chars


def wrap_by_width(ax, text: str, max_width_in: float, fontsize: float, fontweight: str = "normal") -> str:
    """Quebra texto em linhas medindo largura real em polegadas pelo renderer do Matplotlib."""
    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    dpi = fig.dpi

    words = text.split()
    lines: list[str] = []
    current: list[str] = []

    probe = ax.text(
        0, 0, "", fontsize=fontsize, fontweight=fontweight,
        fontfamily="Arial", parse_math=False, alpha=0.0
    )

    for word in words:
        candidate = " ".join(current + [word])
        probe.set_text(candidate)
        bbox = probe.get_window_extent(renderer=renderer)
        width_in = bbox.width / dpi
        if width_in <= max_width_in or not current:
            current.append(word)
        else:
            lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))

    probe.remove()
    return "\n".join(lines)


def draw_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    num_label: str,
    title_text: str,
    body_text: str,
    body_fontsize: float = 24.0,
    title_fontsize: float = 27.0,
    card_bg: str = WHITE,
    border_color: str = BORDER_CARD,
    badge_bg: str = NAVY,
    accent_bar: bool = True,
) -> tuple[float, float]:
    """Desenha cartao de secao numerada e verifica que o texto cabe integralmente dentro do cartao."""
    rect = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.28",
        facecolor=card_bg,
        edgecolor=border_color,
        linewidth=2.2,
        zorder=2,
    )
    ax.add_patch(rect)

    if accent_bar:
        bar = Rectangle((x + 0.02, y + 0.25), 0.14, 0.85, facecolor=ROYAL, edgecolor="none", zorder=3)
        ax.add_patch(bar)

    # Circulo numerado
    cx = x + 0.72
    cy = y + 0.68
    circ = Circle((cx, cy), radius=0.38, facecolor=badge_bg, edgecolor="none", zorder=4)
    ax.add_patch(circ)
    ax.text(
        cx, cy + 0.02, num_label,
        color=WHITE, fontsize=24.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )

    # Titulo da secao (sem numero repetido no titulo visual, pois o circulo ja traz o numero,
    # mas mantemos o texto oficial exato logo ao lado ou no cabecalho)
    clean_title = title_text
    ax.text(
        x + 1.28, cy + 0.02, clean_title,
        color=NAVY, fontsize=title_fontsize, fontweight="bold", fontfamily="Arial",
        ha="left", va="center", parse_math=False, zorder=5,
    )

    # Linha divisoria sutil
    ax.plot([x + 0.35, x + w - 0.35], [y + 1.24, y + 1.24], color="#DCE6F5", linewidth=1.6, zorder=3)

    # Texto do corpo
    pad_x = 0.42
    max_text_w = w - 2 * pad_x
    wrapped = wrap_by_width(ax, body_text, max_text_w, fontsize=body_fontsize)
    txt_obj = ax.text(
        x + pad_x, y + 1.48, wrapped,
        color=TEXT_DARK, fontsize=body_fontsize, fontfamily="Arial",
        ha="left", va="top", linespacing=1.34, parse_math=False, zorder=5,
    )

    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    bbox = txt_obj.get_window_extent(renderer=renderer)
    # Converter coordenadas de display para eixo de dados
    inv = ax.transData.inverted()
    p0 = inv.transform((bbox.x0, bbox.y0))
    p1 = inv.transform((bbox.x1, bbox.y1))
    # Como ylim esta invertido (46.81 -> 0), y_bottom em dados e o maior valor de y
    text_bottom = max(p0[1], p1[1])
    text_right = max(p0[0], p1[0])

    assert text_bottom <= y + h - 0.18, (
        f"Overflow vertical em '{title_text}': text_bottom={text_bottom:.2f} > card_bottom={y + h:.2f}"
    )
    assert text_right <= x + w - 0.15, (
        f"Overflow horizontal em '{title_text}': text_right={text_right:.2f} > card_right={x + w:.2f}"
    )
    return text_bottom, y + h


def build_poster() -> None:
    """Constroi o poster A0 retrato e salva em PDF e PNG."""
    auditar_texto()

    plt.rcParams["font.family"] = "Arial"
    plt.rcParams["text.parse_math"] = False

    W, H = 33.11, 46.81  # A0 retrato em polegadas (841 mm x 1189 mm)
    fig = plt.figure(figsize=(W, H), dpi=220, facecolor=BG_PAGE)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=BG_PAGE)
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)  # Top-down (y=0 topo, y=H base)
    ax.axis("off")

    # Desenho inicial do canvas para habilitar renderer na medicao de largura de texto
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()

    # =========================================================================
    # 1. CABECALHO INSTITUCIONAL (y = 0.0 a 5.45)
    # =========================================================================
    header_h = 5.45
    ax.add_patch(Rectangle((0, 0), W, header_h, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.add_patch(Rectangle((0, header_h - 0.14), W, 0.14, facecolor=ROYAL, edgecolor="none", zorder=2))
    ax.add_patch(Rectangle((0, header_h - 0.22), W, 0.08, facecolor=SKY, edgecolor="none", zorder=2))

    # Kicker
    ax.text(
        1.10, 0.58,
        "STUDY-A-THON 2026  |  TIME 03 CORAÇÃO GAUDÉRIO  |  ENTREGA A (EVIDÊNCIA RWE)",
        color=SKY, fontsize=23.5, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=3,
    )

    # Titulo principal
    titulo = (
        "Dinâmica Longitudinal de Super-Utilizadores Cardiovasculares e "
        "Lacuna Farmacoterapêutica no SUS: Coorte Nexus (2022-2025)"
    )
    titulo_wrap = wrap_by_width(ax, titulo, W - 2.20, fontsize=41.0, fontweight="bold")
    ax.text(
        1.10, 1.25, titulo_wrap,
        color=WHITE, fontsize=41.0, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", linespacing=1.22, parse_math=False, zorder=3,
    )

    # Subtitulo e autores
    ax.text(
        1.10, 3.22,
        "Estudo Observacional Preditivo e Inferencial (DATASUS / Precision Data, n = 460.627 adultos) | Diretrizes RECORD/STROBE e ISPOR",
        color="#D7F0FF", fontsize=22.0, fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=3,
    )
    ax.text(
        1.10, 3.92,
        "Autores: Lucas Leonardo Ciaramella Reis (Economista: Dados, Econometria e HEOR); "
        "Ulisses Ricalde Dornelles da Silva (Educador Físico: Saúde Coletiva);\n"
        "Tales Ricalde Dornelles da Silva (Profissional Liberal: Estratégia e Produto)  |  "
        "Fonte: Nexus Cardiometabólico (Oliveira et al., 2026)",
        color=WHITE, fontsize=20.5, fontfamily="Arial",
        ha="left", va="top", linespacing=1.35, parse_math=False, zorder=3,
    )

    # =========================================================================
    # 2. MENSAGEM PRINCIPAL (y = 5.80 a 8.45)
    # =========================================================================
    mx, my, mw, mh = 1.00, 5.80, 31.11, 2.65
    ax.add_patch(FancyBboxPatch(
        (mx, my), mw, mh,
        boxstyle="round,pad=0.0,rounding_size=0.28",
        facecolor=SKY_LIGHT, edgecolor=ROYAL, linewidth=2.6, zorder=2,
    ))
    ax.add_patch(Rectangle((mx, my), 0.24, mh, facecolor=ROYAL, edgecolor="none", zorder=3))
    # Badge "!"
    ax.add_patch(Circle((mx + 1.05, my + mh / 2), radius=0.62, facecolor=NAVY, edgecolor="none", zorder=4))
    ax.text(
        mx + 1.05, my + mh / 2 + 0.03, "!",
        color=SKY, fontsize=42.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    msg_title, msg_body = SECTIONS["msg"]
    ax.text(
        mx + 2.05, my + 0.34, msg_title,
        color=NAVY, fontsize=27.0, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    msg_wrap = wrap_by_width(ax, msg_body, mw - 2.55, fontsize=24.5)
    msg_txt = ax.text(
        mx + 2.05, my + 0.96, msg_wrap,
        color=TEXT_DARK, fontsize=24.5, fontfamily="Arial",
        ha="left", va="top", linespacing=1.32, parse_math=False, zorder=5,
    )
    msg_bbox = msg_txt.get_window_extent(renderer=renderer)
    msg_bottom = max(inv.transform((msg_bbox.x0, msg_bbox.y0))[1], inv.transform((msg_bbox.x1, msg_bbox.y1))[1])
    assert msg_bottom <= my + mh - 0.15, f"Overflow em Mensagem principal: {msg_bottom:.2f} > {my + mh:.2f}"

    # =========================================================================
    # 3. FILEIRA 1: SECOES 1, 2 E 3 (y = 8.80 a 14.25, h = 5.45)
    # =========================================================================
    r1_y, r1_h = 8.80, 5.45
    col_w = 10.00
    gap_x = 0.555
    x1 = 1.00
    x2 = x1 + col_w + gap_x
    x3 = x2 + col_w + gap_x

    b1, _ = draw_card(ax, x1, r1_y, col_w, r1_h, "1", "Contexto", SECTIONS["s1"][1], body_fontsize=24.0)
    b2, _ = draw_card(ax, x2, r1_y, col_w, r1_h, "2", "Pergunta de pesquisa", SECTIONS["s2"][1], body_fontsize=24.0)
    b3, _ = draw_card(ax, x3, r1_y, col_w, r1_h, "3", "Dados, métodos e limitações", SECTIONS["s3"][1], body_fontsize=24.0)
    print(f"Row 1 bottoms: s1={b1:.2f}, s2={b2:.2f}, s3={b3:.2f} (limit {r1_y + r1_h:.2f})")

    # =========================================================================
    # 4. FILEIRA 2: SECAO 4 - RESULTADOS + 4 FIGURAS (y = 14.60 a 35.40)
    # =========================================================================
    r2_y, r2_h = 14.60, 20.80
    b4, _ = draw_card(
        ax, 1.00, r2_y, 31.11, r2_h, "4", "Resultados",
        SECTIONS["s4"][1], body_fontsize=24.0,
    )
    print(f"Row 2 text bottom: s4={b4:.2f}")

    # Grid 2x2 de figuras aprovadas dentro da Secao 4 (y = 18.00 a 34.95)
    figs_meta = [
        (
            FIG_DIR / "fig1_pareto_transicao.png",
            1.42, 18.10, 14.82,
            "Figura 1. Curva de Pareto (I00-I99), gasto e óbito nas 4 trajetórias bienais e persistência anual (2022-2025)."
        ),
        (
            FIG_DIR / "fig2_forest_plot_preditores.png",
            16.87, 18.10, 14.82,
            "Figura 2. Preditores basais de entrada incidente no Top 5% (Logit 70/30) e efeito marginal em reais (Two-Part)."
        ),
        (
            FIG_DIR / "fig3_farmacoeconomia_subgrupos.png",
            1.42, 26.85, 14.82,
            "Figura 3. Overlap Weights ATO em I20-I25 e I50 (Painel A) e decomposição SIH vs. SIA por fármaco (Painel B)."
        ),
        (
            FIG_DIR / "fig4_impacto_orcamentario_sus.png",
            16.87, 26.85, 14.82,
            "Figura 4. Impacto Orçamentário no SUS (S6-BIA e sensibilidade BPS) e robustez da regressão à média (S1-S5)."
        ),
    ]

    # Altura maxima da fileira superior de figuras (fig2 e mais alta que fig1)
    slot_h_top = 6.55
    slot_h_bot = 6.55

    for idx, (fig_path, fx, fy, fw, cap) in enumerate(figs_meta):
        img = mpimg.imread(str(fig_path))
        ih_px, iw_px = img.shape[0], img.shape[1]
        fh = fw * (ih_px / iw_px)
        slot_h = slot_h_top if idx < 2 else slot_h_bot
        # Centraliza verticalmente no slot se a figura for mais baixa (ex.: fig1)
        fy_adj = fy + max(0.0, (slot_h - fh) / 2.0)

        # Caixa sutil ao redor da figura
        ax.add_patch(FancyBboxPatch(
            (fx - 0.08, fy - 0.08), fw + 0.16, slot_h + 0.92,
            boxstyle="round,pad=0.0,rounding_size=0.14",
            facecolor="#FAFBFD", edgecolor="#DCE6F5", linewidth=1.4, zorder=3,
        ))
        ax.imshow(
            img,
            extent=[fx, fx + fw, fy_adj + fh, fy_adj],
            aspect="auto",
            zorder=4,
        )
        cap_wrap = wrap_by_width(ax, cap, fw - 0.20, fontsize=16.0, fontweight="bold")
        ax.text(
            fx + fw / 2.0, fy + slot_h + 0.18, cap_wrap,
            color=NAVY_MID, fontsize=16.0, fontweight="bold", fontfamily="Arial",
            ha="center", va="top", linespacing=1.24, parse_math=False, zorder=5,
        )

    # =========================================================================
    # 5. FILEIRA 3: SECOES 5, 6 E 7 (y = 35.75 a 40.95, h = 5.20)
    # =========================================================================
    r3_y, r3_h = 35.75, 5.20
    b5, _ = draw_card(ax, x1, r3_y, col_w, r3_h, "5", "Retrato da afecção", SECTIONS["s5"][1], body_fontsize=24.0)
    b6, _ = draw_card(ax, x2, r3_y, col_w, r3_h, "6", "Discussão e limitações", SECTIONS["s6"][1], body_fontsize=24.0)
    b7, _ = draw_card(ax, x3, r3_y, col_w, r3_h, "7", "Conclusão", SECTIONS["s7"][1], body_fontsize=24.0)
    print(f"Row 3 bottoms: s5={b5:.2f}, s6={b6:.2f}, s7={b7:.2f} (limit {r3_y + r3_h:.2f})")

    # =========================================================================
    # 6. FILEIRA 4: SECAO 8 - REFERENCIAS (y = 41.30 a 45.75, h = 4.45)
    # =========================================================================
    r4_y, r4_h = 41.30, 4.45
    ax.add_patch(FancyBboxPatch(
        (1.00, r4_y), 31.11, r4_h,
        boxstyle="round,pad=0.0,rounding_size=0.25",
        facecolor=WHITE, edgecolor=BORDER_CARD, linewidth=2.0, zorder=2,
    ))
    ax.add_patch(Circle((1.72, r4_y + 0.52), radius=0.33, facecolor=NAVY, edgecolor="none", zorder=4))
    ax.text(
        1.72, r4_y + 0.54, "8",
        color=WHITE, fontsize=21.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    ax.text(
        2.22, r4_y + 0.54, "Referências",
        color=NAVY, fontsize=24.5, fontweight="bold", fontfamily="Arial",
        ha="left", va="center", parse_math=False, zorder=5,
    )
    ax.plot([1.35, 31.76], [r4_y + 0.96, r4_y + 0.96], color="#DCE6F5", linewidth=1.4, zorder=3)

    ref_left_text = "\n".join(wrap_by_width(ax, r, 14.70, fontsize=14.0) for r in REFERENCES_COL1)
    ref_right_text = "\n".join(wrap_by_width(ax, r, 14.70, fontsize=14.0) for r in REFERENCES_COL2)

    t_rl = ax.text(
        1.42, r4_y + 1.14, ref_left_text,
        color=TEXT_MUTED, fontsize=14.0, fontfamily="Arial",
        ha="left", va="top", linespacing=1.22, parse_math=False, zorder=5,
    )
    t_rr = ax.text(
        16.87, r4_y + 1.14, ref_right_text,
        color=TEXT_MUTED, fontsize=14.0, fontfamily="Arial",
        ha="left", va="top", linespacing=1.22, parse_math=False, zorder=5,
    )
    for t_obj, label in ((t_rl, "Refs Esq"), (t_rr, "Refs Dir")):
        rb = t_obj.get_window_extent(renderer=renderer)
        r_bottom = max(inv.transform((rb.x0, rb.y0))[1], inv.transform((rb.x1, rb.y1))[1])
        print(f"{label} bottom: {r_bottom:.2f} (limit {r4_y + r4_h:.2f})")
        assert r_bottom <= r4_y + r4_h - 0.10, f"Overflow em {label}: {r_bottom:.2f} > {r4_y + r4_h:.2f}"

    # =========================================================================
    # 7. RODAPE INSTITUCIONAL (y = 46.10 a 46.60)
    # =========================================================================
    ax.text(
        W / 2.0, 46.25,
        "Study-a-thon 2026 | Time 03 Coração Gaudério | Coorte Nexus Cardiometabólico (DATASUS / Precision Data; Oliveira et al., 2026) | Conformidade LGPD (Lei nº 13.709/2018) e Item 8.3 do Edital.",
        color=SLATE, fontsize=16.5, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )

    fig.savefig(str(PDF_PATH), format="pdf", dpi=220)
    fig.savefig(str(PNG_PATH), format="png", dpi=220)
    plt.close(fig)
    print(f"Salvo PDF: {PDF_PATH} ({PDF_PATH.stat().st_size / 1e6:.2f} MB)")
    print(f"Salvo PNG: {PNG_PATH} ({PNG_PATH.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    build_poster()
