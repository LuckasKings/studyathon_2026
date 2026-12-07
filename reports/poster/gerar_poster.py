"""Gerador oficial do poster cientifico A0 retrato (Study-a-thon 2026 | Time 03 Coracao Gauderio).

Dimensoes fisicas: 841 mm x 1189 mm (33.11 in x 46.81 in).
Exporta PDF vetorial e PNG em 220 DPI, com auditoria programatica de caracteres
(<= 3.280 corpo; <= 3.460 corpo + titulos, abaixo de 3.500), checagem de termos e verificacao de
ausencia de sobreposicao ou vazamento de bordas.
"""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
import qrcode

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent

PDF_PATH = OUT_DIR / "poster_studyathon_2026_time03.pdf"
PNG_PATH = OUT_DIR / "poster_studyathon_2026_time03.png"
DASHBOARD_URL = "https://studyathon-2026-coracao-gauderio.streamlit.app/"

# Paleta oficial alinhada ao template Study-a-thon 2026
NAVY = "#010F40"
NAVY_MID = "#1B2E68"
ROYAL = "#1E5BD8"
TEAL = "#0F766E"
SKY = "#A6E1FF"
SKY_LIGHT = "#EBF6FF"
SLATE = "#3A4A78"
CORAL = "#FF4D33"
BG_PAGE = "#F4F7FC"
WHITE = "#FFFFFF"
BORDER_CARD = "#CBD8EC"
TEXT_DARK = "#111827"
TEXT_MUTED = "#374151"
GRAY_BAR = "#B8C7E0"

PECOT_COLORS = {
    "P": "#1D4ED8",  # azul
    "E": "#047857",  # verde
    "C": "#B45309",  # ambar
    "O": "#B91C1C",  # vermelho
    "T": "#6D28D9",  # roxo
}

MSG_RUNS = [
    ("Entre 460.627 adultos no SUS, 92,83% deixam o Top 5% no biênio seguinte (queda média de R$ 19,8 mil para R$ 949; mediana R$ 10), e novos casos geram 59,70% do gasto futuro. O ", TEXT_DARK, "normal"),
    ("Componente Especializado da Assistência Farmacêutica (CEAF)", NAVY, "bold"),
    (" associou-se a menor risco (OR = 0,51; IC 95%: 0,47 a 0,57), guiando a redução de custos.", TEXT_DARK, "normal"),
]

S2_QUESTION_RUNS = [
    ("Em ", TEXT_DARK, "normal"),
    ("(P)", PECOT_COLORS["P"], "bold"),
    (" adultos do SUS com doenças cardiometabólicas, como ", TEXT_DARK, "normal"),
    ("(E)", PECOT_COLORS["E"], "bold"),
    (" o acesso prévio ao CEAF e ao cuidado ambulatorial, ", TEXT_DARK, "normal"),
    ("(C)", PECOT_COLORS["C"], "bold"),
    (" comparado a quem não teve esse cuidado, associam-se ", TEXT_DARK, "normal"),
    ("(O)", PECOT_COLORS["O"], "bold"),
    (" à entrada nos 5% maiores gastos, ao custo total e ao óbito hospitalar ", TEXT_DARK, "normal"),
    ("(T)", PECOT_COLORS["T"], "bold"),
    (" nos dois anos seguintes?", TEXT_DARK, "normal"),
]

S2_BULLETS = [
    ("P", "460.627 adultos ativos (2022-23), vivos ao fim de 2023."),
    ("E", "CEAF prévio, três ou mais idas à UPA e cardiologista."),
    ("C", "Com versus sem cuidado prévio e quatro trajetórias."),
    ("O", "Entrada nos 5% maiores gastos, custo total e óbito."),
    ("T", "Linha de base (2022-23) vs. seguimento (2024-25)."),
]
S2_FOOTER = "Detalhamento completo no Dashboard."

S3_BULLETS = [
    (
        ROYAL,
        "Base Nexus:",
        "460.627 adultos no SUS (Oliveira et al., 2026), internações deduplicadas e zero vazamento.",
    ),
    (
        TEAL,
        "Modelos validados:",
        "Predição 70/30 (AUC = 0,71 [0,7059], Brier = 0,045; risco sobe 13x por decis, 0,91% a 11,91%), modelo em duas partes e propensão.",
    ),
    (
        CORAL,
        "Limites:",
        "Apenas óbito hospitalar (sem mortalidade geral), sem Atenção Básica, diagnóstico secundário ausente e 40,2% em SP.",
    ),
]


def _runs_to_plain_text(runs: list[tuple[str, ...]]) -> str:
    return "".join(r[0] for r in runs)


# Conteudo textual auditado (Mensagem principal + Secoes 1 a 7)
SECTIONS = {
    "msg": (
        "Mensagem principal",
        _runs_to_plain_text(MSG_RUNS),
    ),
    "s1": (
        "1. Contexto",
        "Sob restrição fiscal no SUS, auditar só quem já gastou ignora novos casos evitáveis. "
        "Estes dados longitudinais orientam a prevenção e redução de custos na doença isquêmica "
        "e insuficiência cardíaca, com foco na farmácia de alto custo (CEAF).",
    ),
    "s2": (
        "2. Pergunta de pesquisa",
        _runs_to_plain_text(S2_QUESTION_RUNS)
        + "\n"
        + "\n".join(f"• {k}: {v}" for k, v in S2_BULLETS)
        + "\n"
        + S2_FOOTER,
    ),
    "s3": (
        "3. Dados, métodos e limitações",
        "\n".join(f"• {title} {desc}" for _, title, desc in S3_BULLETS),
    ),
    "s4": (
        "4. Resultados",
        "Em 2024-25, o gasto cardiovascular somou R$ 921,9 milhões (82,18% hospitalar; média R$ 2.001). "
        "Dos 23.032 no Top 5% inicial, 92,83% saíram (média caiu de R$ 19,8 mil para R$ 949; mediana R$ 10); "
        "21.380 novos casos somaram R$ 550,4 milhões (59,70%). CEAF prévio teve OR = 0,51 (todos os estados: "
        "OR = 0,55). Esses dados projetam redução de R$ 26,7 milhões a R$ 106,9 milhões em dois anos "
        "(R$ 53,5 milhões com 10% menos casos).",
    ),
    "s5": (
        "5. Retrato da afecção",
        "Na doença isquêmica (93.580 pacientes), Clopidogrel associou-se a menor risco no Top 5% (OR = 0,23), "
        "óbito (OR = 0,40) e gasto (-R$ 1.974); Atorvastatina obteve OR = 0,88. Na insuficiência cardíaca "
        "(53.416 pacientes), Sacubitril/Valsartana teve OR = 0,80 e -26,1% no gasto hospitalar. SP lidera o "
        "volume bruto (R$ 310 milhões), mas é 19º por paciente (R$ 1.675; 29,6% CEAF), frente a SC "
        "(R$ 3.183; 5,7%) e CE (R$ 1.078; 25,4%).",
    ),
    "s6": (
        "6. Discussão e limitações",
        "Ante Wammes et al. (2018: 24% a 48% de persistência com atenção primária) e Finkelstein et al. (2020), "
        "a alta complexidade eleva saídas do Top 5% a 92,83% (91,99% a 93,95% nas sensibilidades), voltando "
        "ao baixo custo (R$ 949). Achados convergem com ensaios clínicos. Limites: estudo observacional, sem "
        "atenção básica/SIM, compra centralizada sem preço e 40,2% em SP.",
    ),
    "s7": (
        "7. Conclusão",
        "A metodologia Nexus acompanha o mesmo paciente anonimamente entre hospital e farmácia sob LGPD, "
        "revelando novos casos graves ocultos em bases isoladas. Esses dados apoiam a redução de custos ao "
        "orientar busca ativa preditiva e acesso ágil ao CEAF, respeitando a autonomia médica, para evitar "
        "internações e óbitos.",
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

FORBIDDEN_PATTERNS = [
    r"\breduziu\b",
    r"\bcortou\b",
    r"\bsalva vidas\b",
    r"\bmentoria\b",
    r"dr\.?\s*rodrigo",
    r"\bpicot\b",
    r"\bcontrato\b",
    r"agents\.md",
    r"base pública",
    r"base publica",
    r"\bsih_sp\b",
    r"\batendimento_id\b",
    r"\bdt_atend\b",
    r"\bcidsec\b",
    r"\bvl_apres\b",
    r"\bsia_am\b",
    r"park lambda",
    r"gama log",
]


def auditar_texto() -> tuple[int, int, int]:
    """Valida contagem estrita de caracteres, ausencia de travessoes, emojis e termos proibidos."""
    body_chars = sum(len(body) for _, body in SECTIONS.values())
    title_chars = sum(len(title) for title, _ in SECTIONS.values())
    total_chars = body_chars + title_chars

    all_strings = [t + " " + b for t, b in SECTIONS.values()] + REFERENCES_COL1 + REFERENCES_COL2
    joined = "\n".join(all_strings)

    assert "\u2014" not in joined, "Travessao longo (U+2014) detectado!"
    assert "\u2013" not in joined, "Travessao medio (U+2013) detectado!"
    emoji_re = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
    assert not emoji_re.search(joined), "Emoji detectado no texto!"

    for pat in FORBIDDEN_PATTERNS:
        assert not re.search(pat, joined, flags=re.IGNORECASE), f"Termo proibido detectado: {pat}"

    assert body_chars <= 3280, f"Texto do corpo excedeu 3.280 chars: {body_chars}"
    assert total_chars <= 3460, f"Texto total (corpo + titulos) excedeu 3.460 chars: {total_chars}"

    print("=== AUDITORIA DE CARACTERES DO POSTER ===")
    for k, (title, body) in SECTIONS.items():
        print(f"  [{k}] {title}: {len(title)} titulo + {len(body)} corpo = {len(title) + len(body)}")
    print(f"Soma corpo (Mensagem principal + Secoes 1 a 7): {body_chars} / 3.280 chars (OK)")
    print(f"Soma titulos: {title_chars} chars")
    print(f"Soma corpo + titulos: {total_chars} / 3.460 chars (teto oficial 3.500) (OK)")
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
        fontfamily="Arial", parse_math=False, alpha=0.0,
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


def assert_text_inside_box(
    ax,
    txt_obj,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    label: str,
    pad: float = 0.08,
) -> tuple[float, float]:
    """Garante que um objeto de texto do canvas principal esteja contido na caixa [x0, x1] x [y0, y1]."""
    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    bbox = txt_obj.get_window_extent(renderer=renderer)
    inv = ax.transData.inverted()
    p0 = inv.transform((bbox.x0, bbox.y0))
    p1 = inv.transform((bbox.x1, bbox.y1))
    left = min(p0[0], p1[0])
    right = max(p0[0], p1[0])
    top = min(p0[1], p1[1])
    bottom = max(p0[1], p1[1])

    assert left >= x0 + pad, f"Overflow esquerdo em '{label}': {left:.2f} < {x0 + pad:.2f}"
    assert right <= x1 - pad, f"Overflow direito em '{label}': {right:.2f} > {x1 - pad:.2f}"
    assert top >= y0 + pad, f"Overflow superior em '{label}': {top:.2f} < {y0 + pad:.2f}"
    assert bottom <= y1 - pad, f"Overflow inferior em '{label}': {bottom:.2f} > {y1 - pad:.2f}"
    return right, bottom


def assert_axes_texts_inside(fig, sub_ax, box_x0: float, box_y0: float, box_x1: float, box_y1: float, label: str) -> None:
    """Verifica se todos os textos visiveis de um sub-eixo cabem dentro da caixa do poster."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    W, H = fig.get_size_inches()
    dpi = fig.dpi

    for t in list(sub_ax.texts) + list(sub_ax.get_xticklabels()) + list(sub_ax.get_yticklabels()) + [sub_ax.title, sub_ax.xaxis.label, sub_ax.yaxis.label]:
        if not t or not t.get_visible() or not t.get_text().strip():
            continue
        bb = t.get_window_extent(renderer=renderer)
        x_l = bb.x0 / dpi
        x_r = bb.x1 / dpi
        y_top = H - (bb.y1 / dpi)
        y_bot = H - (bb.y0 / dpi)
        assert x_l >= box_x0 + 0.04, f"[{label}] Texto '{t.get_text()}' invadiu esquerda: {x_l:.2f} < {box_x0:.2f}"
        assert x_r <= box_x1 - 0.04, f"[{label}] Texto '{t.get_text()}' invadiu direita: {x_r:.2f} > {box_x1:.2f}"
        assert y_top >= box_y0 + 0.04, f"[{label}] Texto '{t.get_text()}' invadiu topo: {y_top:.2f} < {box_y0:.2f}"
        assert y_bot <= box_y1 - 0.04, f"[{label}] Texto '{t.get_text()}' invadiu base: {y_bot:.2f} > {box_y1:.2f}"


def add_poster_axes(fig, px0: float, py0: float, px1: float, py1: float, W: float, H: float, zorder: int = 6):
    """Cria sub-eixo Matplotlib convertendo coordenadas top-down do poster para fracao de figura."""
    left = px0 / W
    width = (px1 - px0) / W
    bottom = (H - py1) / H
    height = (py1 - py0) / H
    sub_ax = fig.add_axes([left, bottom, width, height], zorder=zorder)
    return sub_ax


def _measure_text_metrics(ax, fontsize: float, linespacing: float) -> tuple[float, float, float]:
    """Mede largura base de espaco, ascendente e passo entre linhas via renderer do Matplotlib."""
    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    dpi = fig.dpi
    inv = ax.transData.inverted()

    p_ab = ax.text(0, 0, "ab", fontsize=fontsize, fontfamily="Arial", parse_math=False, alpha=0.0)
    p_a_b = ax.text(0, 0, "a b", fontsize=fontsize, fontfamily="Arial", parse_math=False, alpha=0.0)
    p_1 = ax.text(0, 0, "ÁÇgpq", fontsize=fontsize, fontfamily="Arial", va="top", parse_math=False, alpha=0.0)
    p_2 = ax.text(
        0, 0, "ÁÇgpq\nÁÇgpq", fontsize=fontsize, fontfamily="Arial",
        va="top", linespacing=linespacing, parse_math=False, alpha=0.0,
    )
    p_base = ax.text(0, 0, "ÁÇ", fontsize=fontsize, fontfamily="Arial", va="baseline", parse_math=False, alpha=0.0)

    base_space = (p_a_b.get_window_extent(renderer).width - p_ab.get_window_extent(renderer).width) / dpi
    h1 = p_1.get_window_extent(renderer).height / dpi
    h2 = p_2.get_window_extent(renderer).height / dpi
    line_step = h2 - h1

    bb_base = p_base.get_window_extent(renderer)
    top_y_in_base = min(inv.transform((0, bb_base.y0))[1], inv.transform((0, bb_base.y1))[1])
    ascent = max(0.0, -top_y_in_base)

    for p in (p_ab, p_a_b, p_1, p_2, p_base):
        p.remove()
    return base_space, ascent, line_step


def draw_justified_runs(
    ax,
    x: float,
    y: float,
    max_w: float,
    runs: list[tuple[str, ...]],
    fontsize: float,
    linespacing: float = 1.30,
    default_color: str = TEXT_DARK,
    para_spacing: float = 1.08,
    zorder: int = 5,
) -> tuple[list, float, float]:
    """Renderiza runs (texto, color, fontweight) com justificacao real medida pelo renderer."""
    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    dpi = fig.dpi
    inv = ax.transData.inverted()

    base_space, ascent, line_step = _measure_text_metrics(ax, fontsize, linespacing)

    # 1. Tokeniza runs em paragrafos -> palavras compostas por segmentos estilizados
    paragraphs: list[list[list[tuple[str, str, str]]]] = [[]]
    current_word: list[tuple[str, str, str]] = []

    def _flush_word() -> None:
        nonlocal current_word
        if current_word:
            paragraphs[-1].append(current_word)
            current_word = []

    for item in runs:
        txt = item[0]
        col = item[1] if len(item) > 1 and item[1] is not None else default_color
        fw = item[2] if len(item) > 2 and item[2] is not None else "normal"
        for part in re.split(r"(\n|[ \t]+)", txt):
            if not part:
                continue
            if part == "\n":
                _flush_word()
                paragraphs.append([])
            elif part.isspace():
                _flush_word()
            else:
                current_word.append((part, col, fw))
    _flush_word()

    # 2. Mede cada segmento e palavra composta pelo renderer
    probe = ax.text(0, 0, "", fontsize=fontsize, fontfamily="Arial", parse_math=False, alpha=0.0)
    measured_paras: list[list[tuple[list[tuple[str, str, str, float]], float]]] = []
    for para in paragraphs:
        m_para = []
        for word_segs in para:
            m_segs = []
            w_total = 0.0
            for seg_txt, seg_col, seg_fw in word_segs:
                probe.set_fontweight(seg_fw)
                probe.set_text(seg_txt)
                seg_w = probe.get_window_extent(renderer).width / dpi
                m_segs.append((seg_txt, seg_col, seg_fw, seg_w))
                w_total += seg_w
            m_para.append((m_segs, w_total))
        measured_paras.append(m_para)
    probe.remove()

    # 3. Quebra linhas respeitando max_w
    line_records: list[tuple[list[tuple[list[tuple[str, str, str, float]], float]], bool, float]] = []
    cur_y_offset = 0.0
    for pi, m_para in enumerate(measured_paras):
        if not m_para:
            cur_y_offset += line_step * para_spacing
            continue
        para_lines: list[list[tuple[list[tuple[str, str, str, float]], float]]] = []
        cur_line: list[tuple[list[tuple[str, str, str, float]], float]] = []
        cur_w = 0.0
        for word_entry in m_para:
            w_total = word_entry[1]
            if not cur_line:
                cur_line.append(word_entry)
                cur_w = w_total
            elif cur_w + base_space + w_total <= max_w:
                cur_line.append(word_entry)
                cur_w += base_space + w_total
            else:
                para_lines.append(cur_line)
                cur_line = [word_entry]
                cur_w = w_total
        if cur_line:
            para_lines.append(cur_line)

        for li, l_words in enumerate(para_lines):
            is_last = li == (len(para_lines) - 1)
            line_records.append((l_words, is_last, cur_y_offset))
            cur_y_offset += line_step * (para_spacing if (is_last and pi < len(measured_paras) - 1) else 1.0)

    # 4. Renderiza palavra a palavra em baseline comum com justificacao uniforme
    drawn_texts = []
    first_baseline = y + ascent
    max_bottom = y
    for l_words, is_last, y_off in line_records:
        baseline_y = y + ascent + y_off
        n_words = len(l_words)
        if is_last or n_words <= 1:
            gap = base_space
        else:
            sum_w = sum(w[1] for w in l_words)
            gap = (max_w - sum_w) / (n_words - 1)
            if gap > base_space * 3.2 or gap < base_space * 0.55:
                gap = base_space

        cur_x = x
        for wi, (segs, _) in enumerate(l_words):
            for seg_txt, seg_col, seg_fw, seg_w in segs:
                t_obj = ax.text(
                    cur_x, baseline_y, seg_txt,
                    color=seg_col, fontsize=fontsize, fontweight=seg_fw,
                    fontfamily="Arial", ha="left", va="baseline",
                    parse_math=False, zorder=zorder,
                )
                drawn_texts.append(t_obj)
                cur_x += seg_w
            if wi < n_words - 1:
                cur_x += gap

    for t_obj in drawn_texts:
        bb = t_obj.get_window_extent(renderer=renderer)
        p0 = inv.transform((bb.x0, bb.y0))
        p1 = inv.transform((bb.x1, bb.y1))
        max_bottom = max(max_bottom, p0[1], p1[1])

    return drawn_texts, max_bottom, first_baseline


def draw_card_frame(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    num_label: str,
    title_text: str,
    title_fontsize: float = 27.0,
    card_bg: str = WHITE,
    border_color: str = BORDER_CARD,
    badge_bg: str = NAVY,
    accent_bar: bool = True,
) -> None:
    """Desenha moldura, barra lateral, selo numerado, titulo e divisoria de um cartao."""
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

    cx = x + 0.72
    cy = y + 0.68
    circ = Circle((cx, cy), radius=0.38, facecolor=badge_bg, edgecolor="none", zorder=4)
    ax.add_patch(circ)
    ax.text(
        cx, cy + 0.02, num_label,
        color=WHITE, fontsize=24.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )

    ax.text(
        x + 1.28, cy + 0.02, title_text,
        color=NAVY, fontsize=title_fontsize, fontweight="bold", fontfamily="Arial",
        ha="left", va="center", parse_math=False, zorder=5,
    )

    ax.plot([x + 0.35, x + w - 0.35], [y + 1.24, y + 1.24], color="#DCE6F5", linewidth=1.6, zorder=3)


def draw_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    num_label: str,
    title_text: str,
    body_text: str | None = None,
    body_runs: list[tuple[str, ...]] | None = None,
    body_fontsize: float = 24.0,
    title_fontsize: float = 27.0,
    linespacing: float = 1.30,
    card_bg: str = WHITE,
    border_color: str = BORDER_CARD,
    badge_bg: str = NAVY,
    accent_bar: bool = True,
    max_body_bottom: float | None = None,
) -> tuple[float, float]:
    """Desenha cartao de secao numerada com texto justificado e verifica contencao na caixa."""
    draw_card_frame(
        ax, x, y, w, h, num_label, title_text,
        title_fontsize=title_fontsize, card_bg=card_bg,
        border_color=border_color, badge_bg=badge_bg, accent_bar=accent_bar,
    )

    pad_x = 0.42
    max_text_w = w - 2 * pad_x
    runs = body_runs if body_runs is not None else [(body_text or "", TEXT_DARK, "normal")]
    drawn_texts, text_bottom, _ = draw_justified_runs(
        ax, x + pad_x, y + 1.48, max_text_w, runs,
        fontsize=body_fontsize, linespacing=linespacing, default_color=TEXT_DARK,
    )

    limit_y = max_body_bottom if max_body_bottom is not None else (y + h - 0.15)
    for t_obj in drawn_texts:
        assert_text_inside_box(
            ax, t_obj, x, y + 1.30, x + w, limit_y + 0.08, title_text, pad=0.08
        )
    return text_bottom, y + h


def draw_kpi_strip(ax, y_top: float, y_bot: float) -> None:
    """Desenha os 4 cartoes KPI gigantes no topo da Secao 4."""
    kpis = [
        (
            "92,8%",
            "Deixam o Top 5%",
            "Gasto médio cai de R$ 19,8 mil para R$ 949 (mediana R$ 10)",
            ROYAL,
            38.0,
        ),
        (
            "59,7%",
            "Do gasto vem de novos casos",
            "R$ 550,4M em 21.380 novos entrantes (79,8% com UTI)",
            CORAL,
            38.0,
        ),
        (
            "OR 0,51",
            "49% menor chance no Top 5% (CEAF)",
            "Logit multivariado (IC 95%: 0,47 a 0,57); menor risco associado com terapia prévia",
            TEAL,
            38.0,
        ),
        (
            "R$ 26,7M a 106,9M",
            "Economia potencial simulada (2 anos)",
            "Cenários de 5% a 20% menos novos Top 5% (central: R$ 53,5M em 10%)",
            NAVY,
            30.5,
        ),
    ]

    x_start = 1.42
    total_w = 30.27
    gap = 0.45
    kpi_w = (total_w - 3 * gap) / 4.0
    kpi_h = y_bot - y_top

    for idx, (big_num, kpi_title, kpi_sub, accent, num_fs) in enumerate(kpis):
        kx = x_start + idx * (kpi_w + gap)
        ax.add_patch(FancyBboxPatch(
            (kx, y_top), kpi_w, kpi_h,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor="#F8FAFE", edgecolor=BORDER_CARD, linewidth=1.8, zorder=3,
        ))
        ax.add_patch(Rectangle(
            (kx + 0.04, y_top + 0.02), kpi_w - 0.08, 0.16,
            facecolor=accent, edgecolor="none", zorder=4,
        ))

        y_num = y_top + (0.44 if num_fs < 35.0 else 0.36)
        t_num = ax.text(
            kx + 0.34, y_num, big_num,
            color=accent, fontsize=num_fs, fontweight="bold", fontfamily="Arial",
            ha="left", va="top", parse_math=False, zorder=5,
        )
        assert_text_inside_box(ax, t_num, kx, y_top, kx + kpi_w, y_bot, f"KPI num {idx+1}", pad=0.05)

        t_tit = ax.text(
            kx + 0.34, y_top + 1.24, kpi_title,
            color=NAVY, fontsize=17.5, fontweight="bold", fontfamily="Arial",
            ha="left", va="top", parse_math=False, zorder=5,
        )
        assert_text_inside_box(ax, t_tit, kx, y_top, kx + kpi_w, y_bot, f"KPI title {idx+1}", pad=0.05)

        sub_wrap = wrap_by_width(ax, kpi_sub, kpi_w - 0.68, fontsize=15.0)
        t_sub = ax.text(
            kx + 0.34, y_top + 1.74, sub_wrap,
            color=TEXT_MUTED, fontsize=15.0, fontfamily="Arial",
            ha="left", va="top", linespacing=1.24, parse_math=False, zorder=5,
        )
        assert_text_inside_box(ax, t_sub, kx, y_top, kx + kpi_w, y_bot, f"KPI sub {idx+1}", pad=0.05)


def draw_figure_1(fig, ax, W: float, H: float, dy: float = 0.0) -> None:
    """Figura 1: Quatro Trajetorias de Gasto Cardiovascular (2022-2023 vs. 2024-2025)."""
    bx0, by0, bx1, by1 = 1.42, 21.05 + dy, 16.40, 34.95 + dy
    bw, bh = bx1 - bx0, by1 - by0

    ax.add_patch(FancyBboxPatch(
        (bx0, by0), bw, bh,
        boxstyle="round,pad=0.0,rounding_size=0.18",
        facecolor="#FAFBFD", edgecolor=BORDER_CARD, linewidth=1.8, zorder=3,
    ))

    t_title = ax.text(
        bx0 + 0.30, by0 + 0.22,
        "Figura 1. Quatro Trajetórias de Gasto Cardiovascular (2022-2023 vs. 2024-2025)",
        color=NAVY, fontsize=19.0, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_title, bx0, by0, bx1, by1, "Fig 1 title", pad=0.05)

    t_sub = ax.text(
        bx0 + 0.30, by0 + 0.68,
        "92,8% saem do topo: gasto médio cai de R$ 19,8 mil para R$ 949 (média geral: R$ 2.001)",
        color=SLATE, fontsize=15.5, fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_sub, bx0, by0, bx1, by1, "Fig 1 subtitle", pad=0.05)

    # Dados exatos de resultados_estatisticos.json
    groups = [
        ("Persistente Top 5%", "n = 1.652 (0,4%)", 20.986, 27.227, 4.88, 15.92, NAVY, "R$ 27,2 mil"),
        ("Incidente Novo Top 5%", "n = 21.380 (4,6%)", 0.736, 25.744, 59.70, 9.72, CORAL, "R$ 25,7 mil"),
        ("Transitório Saiu", "n = 21.380 (4,6%)", 19.806, 0.949, 2.20, 1.84, TEAL, "R$ 949"),
        ("Estável Baixo Custo", "n = 416.215 (90,4%)", 0.589, 0.736, 33.22, 0.99, ROYAL, "R$ 736"),
    ]
    y_pos = [3, 2, 1, 0]
    plot_top, plot_bot = 22.80 + dy, 33.20 + dy

    # Subpainel 1A: Gasto medio basal vs 24-25 (R$ mil/pac)
    ax1a = add_poster_axes(fig, 5.20, plot_top, 9.80, plot_bot, W, H)
    ax1a.set_facecolor("#FAFBFD")
    bar_h = 0.34
    for idx, (_, _, g_base, g_out, _, _, col, lbl_out) in enumerate(groups):
        yp = y_pos[idx]
        ax1a.barh(yp + 0.19, g_base, height=bar_h, color=GRAY_BAR, edgecolor="none",
                  label="2022-23 (Basal)" if idx == 0 else "")
        ax1a.barh(yp - 0.19, g_out, height=bar_h, color=col, edgecolor="none",
                  label="2024-25 (Seguimento)" if idx == 0 else "")
        lbl_base = f"R$ {g_base:.1f} mil".replace(".", ",") if g_base >= 1 else f"R$ {int(round(g_base * 1000))}"
        ax1a.text(
            g_base + 0.8, yp + 0.19, f"22-23: {lbl_base}",
            va="center", ha="left", fontsize=13.5, color=TEXT_MUTED, fontfamily="Arial", parse_math=False,
        )
        ax1a.text(
            g_out + 0.8, yp - 0.19, f"24-25: {lbl_out}",
            va="center", ha="left", fontsize=14.5, fontweight="bold", color=col, fontfamily="Arial", parse_math=False,
        )
    ax1a.axvline(2.001, color=SLATE, linestyle="--", linewidth=1.8, zorder=4)
    ax1a.text(
        2.7, 3.74, "Média geral: R$ 2.001",
        color=SLATE, fontsize=13.0, fontweight="bold", va="center", ha="left",
        bbox=dict(facecolor="#FAFBFD", edgecolor="none", pad=1.5), parse_math=False, zorder=5,
    )
    ax1a.set_xlim(0, 45.0)
    ax1a.set_ylim(-0.60, 3.92)
    ax1a.set_yticks(y_pos)
    ax1a.set_yticklabels([])
    ax1a.set_xticks([0, 10, 20, 30])
    ax1a.set_xticklabels(["0", "10", "20", "30"], fontsize=14.5, color=TEXT_MUTED)
    ax1a.set_title("Gasto médio/pac (R$ mil)", fontsize=16.0, fontweight="bold", color=NAVY, pad=10)
    ax1a.grid(axis="x", linestyle=":", alpha=0.45, color="#B6C6DF")
    for sp in ("top", "right"):
        ax1a.spines[sp].set_visible(False)
    ax1a.spines["left"].set_color(BORDER_CARD)
    ax1a.spines["bottom"].set_color(BORDER_CARD)
    ax1a.legend(loc="lower right", frameon=True, facecolor=WHITE, edgecolor=BORDER_CARD, fontsize=12.5)

    # Alinhamento exato dos rotulos das 4 trajetorias ao centro real de y_pos no eixo ax1a
    fig.canvas.draw()
    inv_main = ax.transData.inverted()
    for idx, (g_name, g_n, *_rest) in enumerate(groups):
        disp_pt = ax1a.transData.transform((0, y_pos[idx]))
        yc = inv_main.transform(disp_pt)[1]
        t_gn = ax.text(
            bx0 + 0.28, yc - 0.18, g_name,
            color=NAVY, fontsize=17.0, fontweight="bold", fontfamily="Arial",
            ha="left", va="center", parse_math=False, zorder=6,
        )
        t_gs = ax.text(
            bx0 + 0.28, yc + 0.24, g_n,
            color=TEXT_MUTED, fontsize=14.5, fontfamily="Arial",
            ha="left", va="center", parse_math=False, zorder=6,
        )
        assert_text_inside_box(ax, t_gn, bx0, by0, 5.15, by1, f"Fig 1 group {idx}", pad=0.04)
        assert_text_inside_box(ax, t_gs, bx0, by0, 5.15, by1, f"Fig 1 group n {idx}", pad=0.04)

    assert_axes_texts_inside(fig, ax1a, 5.00, 22.00 + dy, 10.10, 34.00 + dy, "Fig 1A")

    # Subpainel 1B: Participacao no gasto total 24-25 (%)
    ax1b = add_poster_axes(fig, 10.25, plot_top, 13.10, plot_bot, W, H)
    ax1b.set_facecolor("#FAFBFD")
    for idx, (_, _, _, _, share, _, col, _) in enumerate(groups):
        yp = y_pos[idx]
        ax1b.barh(yp, share, height=0.52, color=col, edgecolor="none")
        ax1b.text(
            share + 2.0, yp, f"{share:.1f}%".replace(".", ","),
            va="center", ha="left", fontsize=16.0, fontweight="bold", color=col, fontfamily="Arial", parse_math=False,
        )
    ax1b.set_xlim(0, 86.0)
    ax1b.set_ylim(-0.60, 3.92)
    ax1b.set_yticks(y_pos)
    ax1b.set_yticklabels([])
    ax1b.set_xticks([0, 25, 50, 75])
    ax1b.set_xticklabels(["0%", "25%", "50%", "75%"], fontsize=14.5, color=TEXT_MUTED)
    ax1b.set_title("% do gasto total 24-25", fontsize=16.0, fontweight="bold", color=NAVY, pad=10)
    ax1b.grid(axis="x", linestyle=":", alpha=0.45, color="#B6C6DF")
    for sp in ("top", "right"):
        ax1b.spines[sp].set_visible(False)
    ax1b.spines["left"].set_color(BORDER_CARD)
    ax1b.spines["bottom"].set_color(BORDER_CARD)
    assert_axes_texts_inside(fig, ax1b, 10.05, 22.00 + dy, 13.30, 34.00 + dy, "Fig 1B")

    # Subpainel 1C: Mortalidade intra-hospitalar CV 24-25 (%)
    ax1c = add_poster_axes(fig, 13.50, plot_top, 16.15, plot_bot, W, H)
    ax1c.set_facecolor("#FAFBFD")
    for idx, (_, _, _, _, _, obito, col, _) in enumerate(groups):
        yp = y_pos[idx]
        ax1c.barh(yp, obito, height=0.52, color=col, edgecolor="none", alpha=0.88)
        ax1c.text(
            obito + 0.65, yp, f"{obito:.1f}%".replace(".", ","),
            va="center", ha="left", fontsize=16.0, fontweight="bold", color=col, fontfamily="Arial", parse_math=False,
        )
    ax1c.set_xlim(0, 24.5)
    ax1c.set_ylim(-0.60, 3.92)
    ax1c.set_yticks(y_pos)
    ax1c.set_yticklabels([])
    ax1c.set_xticks([0, 8, 16])
    ax1c.set_xticklabels(["0%", "8%", "16%"], fontsize=14.5, color=TEXT_MUTED)
    ax1c.set_title("Óbito hosp. CV (%)", fontsize=16.0, fontweight="bold", color=NAVY, pad=10)
    ax1c.grid(axis="x", linestyle=":", alpha=0.45, color="#B6C6DF")
    for sp in ("top", "right"):
        ax1c.spines[sp].set_visible(False)
    ax1c.spines["left"].set_color(BORDER_CARD)
    ax1c.spines["bottom"].set_color(BORDER_CARD)
    assert_axes_texts_inside(fig, ax1c, 13.30, 22.00 + dy, 16.35, 34.00 + dy, "Fig 1C")

    # Faixa de sintese dentro da Figura 1
    ax.add_patch(FancyBboxPatch(
        (bx0 + 0.25, 34.00 + dy), bw - 0.50, 0.72,
        boxstyle="round,pad=0.0,rounding_size=0.12",
        facecolor=SKY_LIGHT, edgecolor=ROYAL, linewidth=1.4, zorder=4,
    ))
    t_note = ax.text(
        bx0 + bw / 2.0, 34.36 + dy,
        "92,8% saem do topo -> retorno ao padrão de baixo custo (R$ 949; mediana R$ 10)  |  79,8% dos novos entrantes usam UTI",
        color=NAVY, fontsize=15.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_note, bx0, 33.95 + dy, bx1, by1, "Fig 1 callout", pad=0.04)


def draw_figure_2(fig, ax, W: float, H: float, dy: float = 0.0) -> None:
    """Figura 2: Forest plot vetorial de associacoes ajustadas do CEAF e farmacos (OR e IC 95%)."""
    bx0, by0, bx1, by1 = 16.85, 21.05 + dy, 31.69, 27.85 + dy
    bw, bh = bx1 - bx0, by1 - by0

    ax.add_patch(FancyBboxPatch(
        (bx0, by0), bw, bh,
        boxstyle="round,pad=0.0,rounding_size=0.18",
        facecolor="#FAFBFD", edgecolor=BORDER_CARD, linewidth=1.8, zorder=3,
    ))

    t_title = ax.text(
        bx0 + 0.30, by0 + 0.22,
        "Figura 2. Associações Ajustadas do CEAF e Fármacos (OR e IC 95%)",
        color=NAVY, fontsize=19.0, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_title, bx0, by0, bx1, by1, "Fig 2 title", pad=0.05)

    t_sub = ax.text(
        bx0 + 0.30, by0 + 0.68,
        "Entrada no Top 5% (escala log); IC 95% abaixo de 1,0 indica menor risco associado",
        color=SLATE, fontsize=15.5, fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_sub, bx0, by0, bx1, by1, "Fig 2 subtitle", pad=0.05)

    rows = [
        ("CEAF Geral (I00-I99)", 0.5144, 0.4668, 0.5669, "0,51 (0,47 a 0,57)", NAVY),
        ("CEAF com Efeitos 27 UFs", 0.5546, 0.5172, 0.5947, "0,55 (0,52 a 0,59)", NAVY_MID),
        ("Clopidogrel (I20-I25, ATO)", 0.2259, 0.1962, 0.2601, "0,23 (0,20 a 0,26)", TEAL),
        ("Atorvastatina (I20-I25, ATO)", 0.8792, 0.7881, 0.9809, "0,88 (0,79 a 0,98)", ROYAL),
        ("Sacubitril/Valsartana (I50, ATO)", 0.7968, 0.7144, 0.8888, "0,80 (0,71 a 0,89)", CORAL),
    ]

    plot_top, plot_bot = 22.15 + dy, 26.25 + dy
    y_vals = [4, 3, 2, 1, 0]

    ax2 = add_poster_axes(fig, 21.45, plot_top, 28.35, plot_bot, W, H)
    ax2.set_facecolor("#FAFBFD")
    ax2.set_xscale("log")
    ax2.axvline(1.0, color=CORAL, linestyle="--", linewidth=2.0, zorder=2)

    for idx, (_, or_v, lo, hi, _, col) in enumerate(rows):
        yv = y_vals[idx]
        ax2.errorbar(
            or_v, yv,
            xerr=[[or_v - lo], [hi - or_v]],
            fmt="o", color=col, ecolor=col,
            elinewidth=3.2, capsize=6.0, capthick=2.4, markersize=11.0, zorder=4,
        )

    ax2.set_xlim(0.16, 1.18)
    ax2.set_ylim(-0.6, 4.6)
    ax2.set_yticks(y_vals)
    ax2.set_yticklabels([])
    ticks = [0.2, 0.3, 0.5, 0.7, 1.0]
    ax2.set_xticks(ticks)
    ax2.set_xticklabels(["0,2", "0,3", "0,5", "0,7", "1,0"], fontsize=14.5, color=TEXT_MUTED)
    ax2.minorticks_off()
    ax2.grid(axis="x", linestyle=":", alpha=0.45, color="#B6C6DF")
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    ax2.spines["left"].set_color(BORDER_CARD)
    ax2.spines["bottom"].set_color(BORDER_CARD)

    fig.canvas.draw()
    inv_main = ax.transData.inverted()
    for idx, (lbl, _, _, _, txt_or, col) in enumerate(rows):
        yc = inv_main.transform(ax2.transData.transform((0.5, y_vals[idx])))[1]
        t_l = ax.text(
            21.25, yc, lbl,
            color=NAVY, fontsize=15.5, fontweight="bold", fontfamily="Arial",
            ha="right", va="center", parse_math=False, zorder=5,
        )
        t_r = ax.text(
            28.55, yc, txt_or,
            color=col, fontsize=15.5, fontweight="bold", fontfamily="Arial",
            ha="left", va="center", parse_math=False, zorder=5,
        )
        assert_text_inside_box(ax, t_l, bx0, by0, 21.35, by1, f"Fig 2 label {idx}", pad=0.04)
        assert_text_inside_box(ax, t_r, 28.45, by0, bx1, by1, f"Fig 2 value {idx}", pad=0.04)

    assert_axes_texts_inside(fig, ax2, 21.25, 22.00 + dy, 28.50, 26.75 + dy, "Fig 2")

    # Box de interpretacao da Figura 2 (combinando estilo do callout da Figura 1)
    call_x0, call_y0, call_x1, call_y1 = bx0 + 0.25, 26.78 + dy, bx1 - 0.25, 27.72 + dy
    ax.add_patch(FancyBboxPatch(
        (call_x0, call_y0), call_x1 - call_x0, call_y1 - call_y0,
        boxstyle="round,pad=0.0,rounding_size=0.12",
        facecolor=SKY_LIGHT, edgecolor=ROYAL, linewidth=1.4, zorder=4,
    ))
    t_interp_1 = ax.text(
        (call_x0 + call_x1) / 2.0, 27.04 + dy,
        "Interpretação (Logit ajustado e Overlap Weights ATO): OR < 1,0 indica menor chance no Top 5% (OR 0,51 = 49% menor chance).",
        color=NAVY, fontsize=13.6, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    t_interp_2 = ax.text(
        (call_x0 + call_x1) / 2.0, 27.46 + dy,
        "Óbito CV (ATO): Clopidogrel OR = 0,40 (IC 95%: 0,33 a 0,49) e Sacubitril/Valsartana OR = 0,83 (0,72 a 0,95); associação observacional.",
        color=TEXT_DARK, fontsize=13.2, fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_interp_1, call_x0, call_y0, call_x1, call_y1, "Fig 2 callout L1", pad=0.04)
    assert_text_inside_box(ax, t_interp_2, call_x0, call_y0, call_x1, call_y1, "Fig 2 callout L2", pad=0.04)


def draw_figure_3(fig, ax, W: float, H: float, dy: float = 0.0) -> None:
    """Figura 3: Economia Potencial Estimada em Cenarios Simulados no SUS."""
    bx0, by0, bx1, by1 = 16.85, 28.20 + dy, 31.69, 34.95 + dy
    bw, bh = bx1 - bx0, by1 - by0

    ax.add_patch(FancyBboxPatch(
        (bx0, by0), bw, bh,
        boxstyle="round,pad=0.0,rounding_size=0.18",
        facecolor="#FAFBFD", edgecolor=BORDER_CARD, linewidth=1.8, zorder=3,
    ))

    t_title = ax.text(
        bx0 + 0.30, by0 + 0.22,
        "Figura 3. Economia Potencial Estimada em Cenários Simulados no SUS",
        color=NAVY, fontsize=19.0, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_title, bx0, by0, bx1, by1, "Fig 3 title", pad=0.05)

    t_sub = ax.text(
        bx0 + 0.30, by0 + 0.68,
        "Detalhes interativos por UF e simulador de risco no Dashboard",
        color=SLATE, fontsize=15.5, fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_sub, bx0, by0, bx1, by1, "Fig 3 subtitle", pad=0.05)

    ax3 = add_poster_axes(fig, 18.25, 29.50 + dy, 31.20, 33.72 + dy, W, H)
    ax3.set_facecolor("#FAFBFD")

    x_labels = [
        "Redução de 5%\n(1.069 casos)",
        "Redução de 10%\n(2.138 casos)",
        "Redução de 20%\n(4.276 casos)",
    ]
    vals = [26.73, 53.47, 106.93]
    shares = ["2,9% do gasto", "5,8% do gasto", "11,6% do gasto"]
    colors = [SKY, ROYAL, NAVY]

    bars = ax3.bar([0, 1, 2], vals, width=0.50, color=colors, edgecolor=NAVY, linewidth=1.4, zorder=3)
    for bar, v, sh in zip(bars, vals, shares):
        val_txt = f"R$ {v:.1f}M".replace(".", ",")
        ax3.text(
            bar.get_x() + bar.get_width() / 2.0,
            v + 3.2,
            f"{val_txt}\n({sh})",
            ha="center", va="bottom",
            fontsize=15.5, fontweight="bold", color=NAVY, fontfamily="Arial", parse_math=False,
        )

    ax3.set_xticks([0, 1, 2])
    ax3.set_xticklabels(x_labels, fontsize=15.5, fontweight="bold", color=NAVY)
    ax3.set_ylim(0, 134)
    ax3.set_yticks([0, 30, 60, 90, 120])
    ax3.set_yticklabels(["0", "30", "60", "90", "120"], fontsize=14.5, color=TEXT_MUTED)
    ax3.set_ylabel("Economia simulada (R$ milhões)", fontsize=15.0, fontweight="bold", color=NAVY, labelpad=8)
    ax3.grid(axis="y", linestyle=":", alpha=0.45, color="#B6C6DF", zorder=1)
    for sp in ("top", "right"):
        ax3.spines[sp].set_visible(False)
    ax3.spines["left"].set_color(BORDER_CARD)
    ax3.spines["bottom"].set_color(BORDER_CARD)
    assert_axes_texts_inside(fig, ax3, 17.00, 29.65 + dy, 31.50, 34.45 + dy, "Fig 3")

    t_foot = ax.text(
        bx0 + 0.30, 34.72 + dy,
        "Base: diferença líquida de R$ 25.008 por entrante evitado em 2024-2025 (cenário simulado; não causal).",
        color=SLATE, fontsize=14.0, fontfamily="Arial",
        ha="left", va="bottom", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_foot, bx0, by0, bx1, by1, "Fig 3 footer", pad=0.05)


def build_poster() -> None:
    """Constroi o poster A0 retrato e salva em PDF e PNG."""
    auditar_texto()

    plt.rcParams["font.family"] = "Arial"
    plt.rcParams["text.parse_math"] = False

    W, H = 33.11, 46.81  # A0 retrato em polegadas (841 mm x 1189 mm)
    fig = plt.figure(figsize=(W, H), dpi=220, facecolor=BG_PAGE)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=BG_PAGE)
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")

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

    ax.text(
        1.10, 0.58,
        "STUDY-A-THON 2026  |  TIME 03 CORAÇÃO GAUDÉRIO  |  ENTREGA A (EVIDÊNCIA RWE)",
        color=SKY, fontsize=23.5, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=3,
    )

    titulo = (
        "O Ponto Cego do Orçamento Cardíaco no SUS: "
        "Estamos Acompanhando os Pacientes Certos?"
    )
    titulo_wrap = wrap_by_width(ax, titulo, W - 2.20, fontsize=41.0, fontweight="bold")
    ax.text(
        1.10, 1.25, titulo_wrap,
        color=WHITE, fontsize=41.0, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", linespacing=1.22, parse_math=False, zorder=3,
    )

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
    # 2. MENSAGEM PRINCIPAL (y = 5.80 a 8.15)
    # =========================================================================
    mx, my, mw, mh = 1.00, 5.80, 31.11, 2.35
    ax.add_patch(FancyBboxPatch(
        (mx, my), mw, mh,
        boxstyle="round,pad=0.0,rounding_size=0.28",
        facecolor=SKY_LIGHT, edgecolor=ROYAL, linewidth=2.6, zorder=2,
    ))
    ax.add_patch(Rectangle((mx, my), 0.24, mh, facecolor=ROYAL, edgecolor="none", zorder=3))
    ax.add_patch(Circle((mx + 1.05, my + mh / 2), radius=0.62, facecolor=NAVY, edgecolor="none", zorder=4))
    ax.text(
        mx + 1.05, my + mh / 2 + 0.03, "!",
        color=SKY, fontsize=42.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    msg_title, _ = SECTIONS["msg"]
    ax.text(
        mx + 2.05, my + 0.34, msg_title,
        color=NAVY, fontsize=27.0, fontweight="bold", fontfamily="Arial",
        ha="left", va="top", parse_math=False, zorder=5,
    )
    msg_texts, msg_bot, _ = draw_justified_runs(
        ax, mx + 2.05, my + 0.94, mw - 2.55,
        MSG_RUNS,
        fontsize=21.2, linespacing=1.24, default_color=TEXT_DARK,
    )
    for t_obj in msg_texts:
        assert_text_inside_box(ax, t_obj, mx, my, mx + mw, my + mh, "Mensagem principal", pad=0.10)
    print(f"Mensagem principal bottom: {msg_bot:.2f} (limit {my + mh:.2f})")

    # =========================================================================
    # 3. FILEIRA 1: SECOES 1, 2 E 3 (y = 8.50 a 14.45, h = 5.95)
    # =========================================================================
    r1_y, r1_h = 8.50, 5.95
    col_w = 10.00
    gap_x = 0.555
    x1 = 1.00
    x2 = x1 + col_w + gap_x
    x3 = x2 + col_w + gap_x

    b1, _ = draw_card(
        ax, x1, r1_y, col_w, r1_h, "1", "Contexto",
        SECTIONS["s1"][1], body_fontsize=22.5, linespacing=1.30,
    )

    # Quadro 2: Pergunta colorida PECOT + 5 bullets sucintos justificados
    draw_card_frame(ax, x2, r1_y, col_w, r1_h, "2", "Pergunta de pesquisa")
    q2_pad_x = 0.42
    q2_w = col_w - 2 * q2_pad_x
    q2_drawn, q2_bot, _ = draw_justified_runs(
        ax, x2 + q2_pad_x, r1_y + 1.44, q2_w, S2_QUESTION_RUNS,
        fontsize=19.2, linespacing=1.22, default_color=TEXT_DARK,
    )
    cur_y = q2_bot + 0.14
    bullet_indent = 0.28
    for key, desc in S2_BULLETS:
        b_col = PECOT_COLORS[key]
        b_runs = [(f"{key}: ", b_col, "bold"), (desc, TEXT_DARK, "normal")]
        b_drawn, b_end, b_base = draw_justified_runs(
            ax, x2 + q2_pad_x + bullet_indent, cur_y, q2_w - bullet_indent, b_runs,
            fontsize=18.2, linespacing=1.20, default_color=TEXT_DARK,
        )
        dot_t = ax.text(
            x2 + q2_pad_x, b_base, "•",
            color=b_col, fontsize=20.0, fontweight="bold", fontfamily="Arial",
            ha="left", va="baseline", parse_math=False, zorder=5,
        )
        q2_drawn.extend(b_drawn)
        q2_drawn.append(dot_t)
        cur_y = b_end + 0.07
    f_drawn, b2, _ = draw_justified_runs(
        ax, x2 + q2_pad_x, cur_y + 0.02, q2_w, [(S2_FOOTER, SLATE, "bold")],
        fontsize=17.4, linespacing=1.20, default_color=SLATE,
    )
    q2_drawn.extend(f_drawn)
    for t_obj in q2_drawn:
        assert_text_inside_box(ax, t_obj, x2, r1_y + 1.30, x2 + col_w, r1_y + r1_h - 0.10, "2. Pergunta de pesquisa", pad=0.08)

    # Quadro 3: 3 bullets justificados
    draw_card_frame(ax, x3, r1_y, col_w, r1_h, "3", "Dados, métodos e limitações")
    q3_pad_x = 0.42
    q3_w = col_w - 2 * q3_pad_x
    q3_drawn = []
    cur_y3 = r1_y + 1.44
    b3 = cur_y3
    for b_col, b_title, b_desc in S3_BULLETS:
        b_runs = [(f"{b_title} ", NAVY, "bold"), (b_desc, TEXT_DARK, "normal")]
        b_drawn, b_end, b_base = draw_justified_runs(
            ax, x3 + q3_pad_x + bullet_indent, cur_y3, q3_w - bullet_indent, b_runs,
            fontsize=20.2, linespacing=1.25, default_color=TEXT_DARK,
        )
        dot_t = ax.text(
            x3 + q3_pad_x, b_base, "•",
            color=b_col, fontsize=22.0, fontweight="bold", fontfamily="Arial",
            ha="left", va="baseline", parse_math=False, zorder=5,
        )
        q3_drawn.extend(b_drawn)
        q3_drawn.append(dot_t)
        b3 = b_end
        cur_y3 = b_end + 0.18
    for t_obj in q3_drawn:
        assert_text_inside_box(ax, t_obj, x3, r1_y + 1.30, x3 + col_w, r1_y + r1_h - 0.10, "3. Dados, métodos e limitações", pad=0.08)

    print(f"Row 1 bottoms: s1={b1:.2f}, s2={b2:.2f}, s3={b3:.2f} (limit {r1_y + r1_h:.2f})")

    # =========================================================================
    # 4. FILEIRA 2: SECAO 4 - RESULTADOS + 4 KPIs + 3 FIGURAS (y = 14.80 a 35.65)
    # =========================================================================
    r2_y, r2_h = 14.80, 20.85
    b4, _ = draw_card(
        ax, 1.00, r2_y, 31.11, r2_h, "4", "Resultados",
        SECTIONS["s4"][1], body_fontsize=21.8, linespacing=1.24, max_body_bottom=17.90,
    )
    print(f"Row 2 text bottom: s4={b4:.2f} (limit 17.90)")

    draw_kpi_strip(ax, y_top=18.05, y_bot=20.90)
    fig_dy = 0.20
    draw_figure_1(fig, ax, W, H, dy=fig_dy)
    draw_figure_2(fig, ax, W, H, dy=fig_dy)
    draw_figure_3(fig, ax, W, H, dy=fig_dy)

    # =========================================================================
    # 5. FILEIRA 3: SECOES 5, 6 E 7 (y = 36.00 a 40.95, h = 4.95)
    # =========================================================================
    r3_y, r3_h = 36.00, 4.95
    b5, _ = draw_card(ax, x1, r3_y, col_w, r3_h, "5", "Retrato da afecção", SECTIONS["s5"][1], body_fontsize=20.2, linespacing=1.24)
    b6, _ = draw_card(ax, x2, r3_y, col_w, r3_h, "6", "Discussão e limitações", SECTIONS["s6"][1], body_fontsize=20.8, linespacing=1.25)
    b7, _ = draw_card(ax, x3, r3_y, col_w, r3_h, "7", "Conclusão", SECTIONS["s7"][1], body_fontsize=21.2, linespacing=1.26)
    print(f"Row 3 bottoms: s5={b5:.2f}, s6={b6:.2f}, s7={b7:.2f} (limit {r3_y + r3_h:.2f})")

    # =========================================================================
    # 6. FILEIRA 4: SECAO 8 - REFERENCIAS + QR CODE DASHBOARD (y = 41.30 a 45.75, h = 4.45)
    # =========================================================================
    r4_y, r4_h = 41.30, 4.45

    # Cartao Esquerdo: 8. Referencias
    ref_x, ref_w = 1.00, 25.45
    ax.add_patch(FancyBboxPatch(
        (ref_x, r4_y), ref_w, r4_h,
        boxstyle="round,pad=0.0,rounding_size=0.25",
        facecolor=WHITE, edgecolor=BORDER_CARD, linewidth=2.0, zorder=2,
    ))
    ax.add_patch(Circle((ref_x + 0.72, r4_y + 0.52), radius=0.33, facecolor=NAVY, edgecolor="none", zorder=4))
    ax.text(
        ref_x + 0.72, r4_y + 0.54, "8",
        color=WHITE, fontsize=21.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    ax.text(
        ref_x + 1.22, r4_y + 0.54, "Referências",
        color=NAVY, fontsize=24.5, fontweight="bold", fontfamily="Arial",
        ha="left", va="center", parse_math=False, zorder=5,
    )
    ax.plot([ref_x + 0.35, ref_x + ref_w - 0.35], [r4_y + 0.96, r4_y + 0.96], color="#DCE6F5", linewidth=1.4, zorder=3)

    ref_fontsize = 13.0
    ref_left_text = "\n".join(wrap_by_width(ax, r, 12.10, fontsize=ref_fontsize) for r in REFERENCES_COL1)
    ref_right_text = "\n".join(wrap_by_width(ax, r, 12.10, fontsize=ref_fontsize) for r in REFERENCES_COL2)

    t_rl = ax.text(
        1.42, r4_y + 1.12, ref_left_text,
        color=TEXT_MUTED, fontsize=ref_fontsize, fontfamily="Arial",
        ha="left", va="top", linespacing=1.18, parse_math=False, zorder=5,
    )
    t_rr = ax.text(
        13.95, r4_y + 1.12, ref_right_text,
        color=TEXT_MUTED, fontsize=ref_fontsize, fontfamily="Arial",
        ha="left", va="top", linespacing=1.18, parse_math=False, zorder=5,
    )
    for t_obj, label in ((t_rl, "Refs Esq"), (t_rr, "Refs Dir")):
        rb = t_obj.get_window_extent(renderer=renderer)
        r_bottom = max(inv.transform((rb.x0, rb.y0))[1], inv.transform((rb.x1, rb.y1))[1])
        print(f"{label} bottom: {r_bottom:.2f} (limit {r4_y + r4_h - 0.12:.2f})")
        assert r_bottom <= r4_y + r4_h - 0.12, f"Overflow em {label}: {r_bottom:.2f} > {r4_y + r4_h - 0.12:.2f}"

    # Cartao Direito: Dashboard Interativo (QR Code vetorial)
    qr_cx, qr_cw = 26.85, 5.26
    qr_card = FancyBboxPatch(
        (qr_cx, r4_y), qr_cw, r4_h,
        boxstyle="round,pad=0.0,rounding_size=0.25",
        facecolor=SKY_LIGHT, edgecolor=ROYAL, linewidth=2.4, zorder=2,
    )
    ax.add_patch(qr_card)

    hdr_h = 0.72
    qr_hdr = Rectangle((qr_cx, r4_y), qr_cw, hdr_h, facecolor=NAVY, edgecolor="none", zorder=3)
    ax.add_patch(qr_hdr)
    qr_hdr.set_clip_path(qr_card)
    ax.add_patch(FancyBboxPatch(
        (qr_cx, r4_y), qr_cw, r4_h,
        boxstyle="round,pad=0.0,rounding_size=0.25",
        facecolor="none", edgecolor=ROYAL, linewidth=2.4, zorder=4,
    ))

    t_qr_title = ax.text(
        qr_cx + qr_cw / 2.0, r4_y + hdr_h / 2.0 + 0.01,
        "Dashboard Interativo",
        color=WHITE, fontsize=20.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="center", parse_math=False, zorder=5,
    )
    assert_text_inside_box(ax, t_qr_title, qr_cx, r4_y, qr_cx + qr_cw, r4_y + hdr_h, "QR Title", pad=0.04)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=1,
        border=2,
    )
    qr.add_data(DASHBOARD_URL)
    qr.make(fit=True)
    matrix = qr.get_matrix()

    qr_size = 2.45
    qr_x0 = qr_cx + (qr_cw - qr_size) / 2.0
    qr_y0 = r4_y + hdr_h + 0.14
    ax.add_patch(Rectangle(
        (qr_x0, qr_y0), qr_size, qr_size,
        facecolor=WHITE, edgecolor=BORDER_CARD, linewidth=1.4, zorder=4,
    ))
    cell = qr_size / len(matrix)
    for r_idx, row_vals in enumerate(matrix):
        for c_idx, val in enumerate(row_vals):
            if val:
                ax.add_patch(Rectangle(
                    (qr_x0 + c_idx * cell, qr_y0 + r_idx * cell),
                    cell, cell,
                    facecolor=NAVY, edgecolor="none", linewidth=0.0, zorder=5,
                ))

    cta_y = qr_y0 + qr_size + 0.12
    cta_wrap = wrap_by_width(
        ax,
        "Aponte a câmera para explorar filtros, UFs e simulador",
        qr_cw - 0.44,
        fontsize=14.0,
        fontweight="bold",
    )
    assert cta_wrap.count("\n") <= 1, f"Texto CTA excedeu 2 linhas: {cta_wrap!r}"
    t_qr_cta = ax.text(
        qr_cx + qr_cw / 2.0, cta_y, cta_wrap,
        color=TEXT_DARK, fontsize=14.0, fontweight="bold", fontfamily="Arial",
        ha="center", va="top", linespacing=1.18, parse_math=False, zorder=5,
    )
    _, cta_bottom = assert_text_inside_box(
        ax, t_qr_cta, qr_cx, qr_y0 + qr_size, qr_cx + qr_cw, r4_y + r4_h - 0.10, "QR CTA", pad=0.04
    )

    url_y = cta_bottom + 0.08
    t_qr_url = ax.text(
        qr_cx + qr_cw / 2.0, url_y,
        "studyathon-2026-coracao-gauderio.streamlit.app",
        color=ROYAL, fontsize=11.5, fontweight="bold", fontfamily="Arial",
        ha="center", va="top", parse_math=False, zorder=5,
    )
    _, url_bottom = assert_text_inside_box(
        ax, t_qr_url, qr_cx, cta_bottom, qr_cx + qr_cw, r4_y + r4_h - 0.02, "QR URL", pad=0.04
    )
    print(f"QR Card bottom: {url_bottom:.2f} (limit {r4_y + r4_h - 0.10:.2f})")
    assert url_bottom <= r4_y + r4_h - 0.10, f"Overflow em QR URL: {url_bottom:.2f} > {r4_y + r4_h - 0.10:.2f}"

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
