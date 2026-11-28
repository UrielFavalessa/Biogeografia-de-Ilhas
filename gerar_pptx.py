#!/usr/bin/env python3
"""Gera deck.pptx — versão PowerPoint nativa e editável do deck reveal.js.

Recria as 10 telas com shapes e texto editável; gráficos (SVG -> PNG @2x, ver
rasterizar_graficos.py) e fotos entram como imagem. Geometria em "px de slide"
(1280x720), a mesma do CSS: 1 px = 9525 EMU = 0.75 pt.

Uso:  python3 gerar_pptx.py   (venv com python-pptx)
"""
import math
import os
import re

from PIL import Image, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
PPTX_IMG = os.path.join(ASSETS, "pptx")
OUT = os.path.join(HERE, "deck.pptx")

# ---------------------------------------------------------------- paleta
AZUL = "0A2540"
TURQ = "00A896"
CORAL = "E0A96D"
MATA = "2A5C43"
PAPEL = "F8F9FA"
LINHA = "DFE4EA"
SUAVE = "5A6B7B"
BRANCO = "FFFFFF"
NOME = "E8EEF4"      # nomes da capa
TURMA = "9FB3C6"     # turma/professor da capa
REFCLR = "B9C6D4"    # referências
REFITL = "DFE7EF"    # itálico nas referências
LEGENDA = "CFE6E2"   # legenda sobre foto (capa)

F_TITLE = "Montserrat"
F_BODY = "Inter"

SW, SH = 1280.0, 720.0          # px de slide
MX = 44.0                       # margem interna (padding: 34 44)
CW = SW - 2 * MX                # 1192


def E(px):
    return Emu(int(round(px * 9525)))


def P(px):
    """px (96 dpi) -> pontos."""
    return Pt(round(px * 0.75, 1))


# ---------------------------------------------------------------- texto
TOK = re.compile(r"<[^>]+>|[^<]+")


def mk(text, size=12, color=AZUL, font=F_BODY, bold=False, italic=False):
    """Converte a marcação HTML mínima do deck em runs do python-pptx."""
    runs = []
    stack = [{"b": bold, "i": italic, "c": color, "f": font, "sup": False}]
    for tok in TOK.findall(text):
        if tok.startswith("<"):
            t = tok.lower()
            if t in ("<b>", "<strong>"):
                stack.append(dict(stack[-1], b=True))
            elif t in ("</b>", "</strong>", "</i>", "</em>", "</sup>", "</span>"):
                if len(stack) > 1:
                    stack.pop()
            elif t in ("<i>", "<em>"):
                stack.append(dict(stack[-1], i=True))
            elif t == "<sup>":
                stack.append(dict(stack[-1], sup=True))
            elif t.startswith("<span"):
                # <span class="termo"> = termo técnico: itálico verde-mata
                stack.append(dict(stack[-1], i=True, b=True, c=MATA))
        elif tok:
            s = stack[-1]
            runs.append({"t": tok, "size": size, "b": s["b"], "i": s["i"],
                         "c": s["c"], "f": s["f"], "sup": s["sup"]})
    return runs


def est_lines(text, width_px, size_px):
    """Estimativa grosseira de quebras de linha (para empilhar e checar limites)."""
    plain = re.sub(r"<[^>]+>", "", text)
    cpl = max(8.0, width_px / (size_px * 0.50))
    return max(1, math.ceil(len(plain) / cpl))


def est_h(text, width_px, size_px, line=1.4):
    return est_lines(text, width_px, size_px) * size_px * line


def para(runs_or_text, size=12, color=AZUL, font=F_BODY, bold=False,
         italic=False, align=PP_ALIGN.LEFT, line=None, after=None,
         before=None, spc=None):
    if isinstance(runs_or_text, str):
        runs = mk(runs_or_text, size, color, font, bold, italic)
    else:
        runs = runs_or_text
    return {"runs": runs, "align": align, "line": line, "after": after,
            "before": before, "spc": spc}


def add_text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, wrap=True):
    tb = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, pd in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = pd["align"]
        if pd["line"]:
            p.line_spacing = pd["line"]
        if pd["after"] is not None:
            p.space_after = P(pd["after"])
        if pd["before"] is not None:
            p.space_before = P(pd["before"])
        for r in pd["runs"]:
            run = p.add_run()
            run.text = r["t"]
            f = run.font
            f.size = P(r["size"])
            f.bold = r["b"]
            f.italic = r["i"]
            f.name = r["f"]
            f.color.rgb = RGBColor.from_string(r["c"])
            if r["sup"]:
                run.font._rPr.set("baseline", "30000")
            spc = pd["spc"]
            if spc:
                run.font._rPr.set("spc", str(int(round(spc * r["size"] * 75))))
    return tb


# ---------------------------------------------------------------- shapes
def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, radius=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(kind, E(x), E(y), E(w), E(h))
    if radius:
        shp.adjustments[0] = min(0.5, radius / max(1.0, min(w, h)))
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = RGBColor.from_string(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = RGBColor.from_string(line)
        shp.line.width = P(lw)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def set_alpha(shape, pct):
    """Transparência do preenchimento sólido (pct = opacidade 0-100)."""
    spPr = shape._element.spPr
    srgb = spPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
    from pptx.oxml.ns import nsmap
    from lxml import etree
    a = etree.SubElement(srgb, qn("a:alpha"))
    a.set("val", str(int(pct * 1000)))


def round_pic(pic, radius_px, w_px, h_px):
    """Aplica cantos arredondados à imagem (prstGeom roundRect)."""
    spPr = pic._element.spPr
    geom = spPr.find(qn("a:prstGeom"))
    if geom is None:
        return
    geom.set("prst", "roundRect")
    av = geom.find(qn("a:avLst"))
    for gd in list(av):
        av.remove(gd)
    val = int(min(0.5, radius_px / max(1.0, min(w_px, h_px))) * 100000)
    from lxml import etree
    gd = etree.SubElement(av, qn("a:gd"))
    gd.set("name", "adj")
    gd.set("fmla", "val %d" % val)


_crop_cache = {}


def crop_photo(src, w_px, h_px):
    """Recorta a foto para a proporção exata do enquadramento (cover)."""
    key = (src, round(w_px), round(h_px))
    if key in _crop_cache:
        return _crop_cache[key]
    out = os.path.join(PPTX_IMG, "crop_%s_%dx%d.jpg" % (
        os.path.splitext(os.path.basename(src))[0], round(w_px), round(h_px)))
    if not os.path.exists(out):
        im = Image.open(src).convert("RGB")
        tw, th = int(w_px * 2), int(h_px * 2)
        im = ImageOps.fit(im, (tw, th), Image.LANCZOS, centering=(0.5, 0.45))
        im.save(out, quality=88)
    _crop_cache[key] = out
    return out


def photo(slide, src, x, y, w, h, radius=14):
    path = crop_photo(src, w, h)
    pic = slide.shapes.add_picture(path, E(x), E(y), E(w), E(h))
    if radius:
        round_pic(pic, radius, w, h)
    return pic


def chart(slide, name, x, y, w):
    """Insere o PNG do gráfico mantendo a proporção (altura calculada)."""
    path = os.path.join(PPTX_IMG, name)
    with Image.open(path) as im:
        iw, ih = im.size
    h = w * ih / iw
    slide.shapes.add_picture(path, E(x), E(y), E(w), E(h))
    return h


def badge(slide, x, y, text, fill=TURQ, size=11.9):
    w = len(text) * size * 0.62 + 22
    h = 24
    rect(slide, x, y, w, h, fill=fill, radius=6)
    add_text(slide, x + 11, y + 5, w - 22, h - 8,
             [para(text, size=size, color=BRANCO, font=F_TITLE, bold=True,
                   spc=0.14)])
    return w


# ---------------------------------------------------------------- chrome
def new_slide(prs, dark=False):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, SW, SH, fill=AZUL if dark else PAPEL)
    return s


def kicker(slide, text, dark=False):
    rect(slide, MX, 34, 4, 15, fill=TURQ)
    add_text(slide, MX + 14, 31, CW - 20, 20,
             [para(text.upper(), size=12.24, color=TURQ, bold=True, spc=0.16)])


def title(slide, text, lines=1):
    add_text(slide, MX, 57, CW, 40 if lines == 1 else 78,
             [para(text, size=32, color=AZUL, font=F_TITLE, bold=True,
                   line=1.14, spc=-0.01)])


def footer(slide, text, credit=None):
    runs = mk(text, 12.24, SUAVE)
    if credit:
        runs += mk("   " + credit, 12.24, "8496A6")
    add_text(slide, MX, 672, CW, 20, [para(runs, line=1.45, spc=0.03)])


def pagenum(slide, n, dark=False):
    add_text(slide, SW - MX - 120, 694, 120, 16,
             [para("%d / 10" % n, size=12, color=("9FB3C6" if dark else SUAVE),
                   bold=True, align=PP_ALIGN.RIGHT, spc=0.08)])


def marker(slide, x, y, color=TURQ):
    rect(slide, x, y + 8, 11, 11, fill=color, radius=3)


def bullet(slide, x, y, w, text, color=TURQ, size=17.34, line=1.4, after=15):
    """Tópico: quadrado colorido + texto. Retorna o y do próximo elemento."""
    marker(slide, x, y, color)
    tw = w - 26
    h = est_h(text, tw, size, line) + 4
    add_text(slide, x + 26, y, tw, h,
             [para(text, size=size, color=AZUL, line=line, after=after)])
    return y + h + after


def bullets(slide, x, y, w, items, size=17.34, line=1.4, after=15):
    colors = {"e": CORAL, "m": MATA, "": TURQ}
    for cls, text in items:
        y = bullet(slide, x, y, w, text, colors.get(cls, TURQ), size, line, after)
    return y


def card(slide, x, y, w, h, border=LINHA):
    return rect(slide, x, y, w, h, fill=BRANCO, line=border, lw=1, radius=14)


def card_h3(slide, x, y, w, text, color=TURQ, size=13.94):
    add_text(slide, x, y, w, 20,
             [para(text.upper(), size=size, color=color, bold=True, spc=0.12)])


def evidencia(slide, x, y, w, img, h3, text, h3_color=MATA, h=104):
    card(slide, x, y, w, h, border=LINHA)
    photo(slide, os.path.join(ASSETS, img), x + 13, y + 13, 104, 78, radius=8)
    tx = x + 13 + 104 + 13
    tw = w - (tx - x) - 14
    ty = y + 13
    if h3:
        add_text(slide, tx, ty, tw, 16,
                 [para(h3.upper(), size=12.58, color=h3_color, bold=True, spc=0.1)])
        ty += 20
    add_text(slide, tx, ty, tw, h - (ty - y) - 10,
             [para(text, size=14.11, color=SUAVE, line=1.4)])


# ================================================================ slides
def slide_01(prs):
    s = new_slide(prs, dark=True)
    # coluna esquerda
    add_text(s, MX, 150, 665, 20,
             [para("SEMINÁRIO · ECOLOGIA 2", size=12.92, color=TURQ, bold=True,
                   spc=0.2)])
    add_text(s, MX, 176, 665, 158,
             [para("Ecologia de Comunidades,", size=45.9, color=PAPEL,
                   font=F_TITLE, bold=True, line=1.1),
              para("Biogeografia de Ilhas", size=45.9, color=PAPEL,
                   font=F_TITLE, bold=True, line=1.1),
              para("e Conservação", size=45.9, color=PAPEL, font=F_TITLE,
                   bold=True, line=1.1)])
    rect(s, MX, 348, 84, 5, fill=CORAL, radius=3)
    nomes = ["Kaylân dos Santos Oliveira", "Uriel Favalessa dos Santos",
             "Weriques Silva Pereira", "Wihara Garcia Pereira",
             "Willian dos Santos Machado"]
    y = 372
    for nm in nomes:
        rect(s, MX, y + 6, 7, 7, fill=TURQ, radius=3.5)
        add_text(s, MX + 16, y, 640, 22,
                 [para(nm, size=17.34, color=NOME)])
        y += 25
    add_text(s, MX, y + 16, 665, 54,
             [para([{"t": "Licenciatura em Ciências Biológicas", "size": 15.64,
                     "b": True, "i": False, "c": PAPEL, "f": F_BODY,
                     "sup": False},
                    {"t": " · Ecologia 2 · UFES", "size": 15.64, "b": False,
                     "i": False, "c": TURMA, "f": F_BODY, "sup": False}],
                   line=1.55),
              para([{"t": "Professor: ", "size": 15.64, "b": False, "i": False,
                     "c": TURMA, "f": F_BODY, "sup": False},
                    {"t": "Diego Hoffmann", "size": 15.64, "b": True,
                     "i": False, "c": PAPEL, "f": F_BODY, "sup": False}],
                   line=1.55)])
    # foto + legenda sobreposta
    fx, fy, fw, fh = 743, 150, 493, 420
    photo(s, os.path.join(ASSETS, "ilha_andros.jpg"), fx, fy, fw, fh, radius=16)
    grad = rect(s, fx, fy + fh - 74, fw, 74, fill=AZUL)
    set_alpha(grad, 82)
    add_text(s, fx + 14, fy + fh - 62, fw - 28, 52,
             [para("Ilha de Andros, Bahamas, vista pela tripulação da ISS — "
                   "o isolamento oceânico em escala real. Foto: NASA / ISS · "
                   "domínio público", size=11.56, color=LEGENDA, line=1.45)])
    pagenum(s, 1, dark=True)


def slide_02(prs):
    s = new_slide(prs)
    kicker(s, "Problematização e ecologia de comunidades")
    title(s, "O que faz uma ilha ser uma ilha?")
    # pergunta-guia
    rect(s, MX, 106, CW, 68, fill=BRANCO, radius=10)
    rect(s, MX, 106, 6, 68, fill=CORAL)
    add_text(s, MX + 22, 106, CW - 44, 68,
             [para("“Por que a riqueza de espécies varia de forma tão drástica "
                   "entre diferentes locais do planeta?”", size=19.72,
                   color=AZUL, font=F_TITLE, bold=True, line=1.34)],
             anchor=MSO_ANCHOR.MIDDLE)
    # cartões com foto
    cards = [
        (MX, "atol_pacifico.jpg", "ILHA OCEÂNICA", TURQ,
         "<b>Barreira aquática rígida.</b> O oceano isola de forma intensa a "
         "maioria dos organismos terrestres: a chegada depende quase só de "
         "dispersão ativa."),
        (MX + 581 + 30, "fragmento_matriz.jpg", "ILHA DE HABITAT", MATA,
         "<b>Matriz permeável.</b> Lago, montanha, caverna ou fragmento "
         "florestal em meio a pastagem e cidade também funcionam como ilhas — "
         "com barreiras de graus variados."),
    ]
    for cx, img, rot, cor, text in cards:
        cw = 581
        body_h = est_h(text, cw - 36, 16.15, 1.48) + 4
        ch = 252 + 14 + body_h + 17
        assert 190 + ch <= 660, "s02: cartao estoura (%.0f)" % (190 + ch)
        card(s, cx, 190, cw, ch)
        photo(s, os.path.join(ASSETS, img), cx, 190, cw, 252, radius=14)
        badge(s, cx + 12, 202, rot, fill=cor)
        add_text(s, cx + 18, 190 + 252 + 14, cw - 36, body_h,
                 [para(text, size=16.15, color=AZUL, line=1.48)])
    footer(s, "Ilha = descontinuidade do habitat adequado · processos "
              "demográficos e estocásticos", "Fotos: NASA · domínio público")
    pagenum(s, 2)


def slide_03(prs):
    s = new_slide(prs)
    kicker(s, "Da intuição ao modelo teórico")
    title(s, "Da festa à equação: a intuição por trás do modelo")
    add_text(s, MX, 106, 700, 52,
             [para("Antes das curvas, uma analogia cotidiana — e a lógica de "
                   "forças opostas que MacArthur e Wilson formalizaram em 1963 "
                   "e 1967.", size=17.34, color=SUAVE, line=1.4)])
    pares = [
        ("Distância da casa", "Isolamento da ilha", "I",
         "Casa longe = poucas chegadas de convidados novos por hora."),
        ("Tamanho da casa", "Área da ilha", "E",
         "Espaço apertado = desconforto maior e saídas mais rápidas."),
        ("Lotação constante", "Riqueza de equilíbrio", "S*",
         "O total estabiliza quando a taxa de entrada iguala a de saída."),
        ("Troca de convidados", "Renovação de espécies", "T*",
         "O número fica, mas as pessoas dentro da casa mudam sempre."),
    ]
    positions = [(MX, 170), (MX + 581 + 16, 170), (MX, 346),
                 (MX + 581 + 16, 346)]
    for (origem, destino, simb, sub), (px, py) in zip(pares, positions):
        pw, ph = 581, 160
        card(s, px, py, pw, ph)
        add_text(s, px + 17, py + 16, pw - 34, 16,
                 [para(origem.upper(), size=11.9, color=SUAVE, bold=True,
                       spc=0.12)])
        add_text(s, px + 17, py + 40, pw - 34, 26,
                 [para([{"t": destino + "  →  ", "size": 18.04, "b": True,
                         "i": False, "c": AZUL, "f": F_TITLE, "sup": False},
                        {"t": simb, "size": 18.04, "b": True, "i": False,
                         "c": TURQ, "f": F_TITLE, "sup": False}])])
        rect(s, px + 17, py + 76, pw - 34, 1, fill=LINHA)
        add_text(s, px + 17, py + 88, pw - 34, 54,
                 [para(sub, size=14.45, color=SUAVE, line=1.42)])
    footer(s, "Chegada de convidados = <b>imigração (I)</b> · Saída = "
              "<b>extinção local (E)</b> — a festa estabiliza quando as duas "
              "taxas se igualam, mesmo com pessoas sempre circulando.")
    pagenum(s, 3)


def slide_04(prs):
    s = new_slide(prs)
    kicker(s, "Modelo de equilíbrio dinâmico")
    title(s, "Modelo de equilíbrio dinâmico — MacArthur & Wilson (1967)")
    # coluna esquerda: gráfico
    h = chart(s, "mw_equilibrio.png", MX, 106, 668)
    add_text(s, MX, 106 + h + 8, 668, 20,
             [para("Curvas esquemáticas do modelo clássico · MacArthur & "
                   "Wilson, 1967", size=12.24, color=SUAVE, spc=0.02)])
    # coluna direita: tópicos + card S = c·A^z
    rx, rw = MX + 668 + 30, CW - 668 - 30   # 742 / 494
    y_end = bullets(s, rx, 106, rw, [
        ("", "<strong>Imigração (I):</strong> cai com o isolamento. Ilhas "
             "próximas do <span class=\"termo\">pool</span> regional recebem "
             "mais propágulos — e cada chegada tem menos chance de ser de "
             "espécie ainda ausente."),
        ("e", "<strong>Extinção (E):</strong> cresce com a pressão sobre a "
              "área. Ilhas pequenas sustentam populações menores e flutuam "
              "mais — e se extinguem mais."),
        ("m", "<strong>Turnover (T*):</strong> no equilíbrio a riqueza fica "
              "constante, mas a identidade das espécies muda "
              "continuamente."),
    ], size=17.34, line=1.4, after=13)
    # o cartão é ancorado pelo fim dos tópicos e pelo rodapé do slide,
    # para nunca colidir com a lista nem com a paginação
    BOT = 686
    cy = y_end - 13 + 6                       # fim do último tópico + margem
    ch = BOT - cy
    assert ch >= 240, "s04: cartão S–A apertado (%.0f px)" % ch
    card(s, rx, cy, rw, ch)
    card_h3(s, rx + 18, cy + 16, rw - 36, "Relação espécie–área")
    sw = min(458, (ch - 110) * 880 / 500)    # altura disponível -> largura
    sh_ = chart(s, "sar_especie_area.png", rx + (rw - sw) / 2, cy + 42, sw)
    add_text(s, rx + 18, cy + 42 + sh_ + 8, rw - 36, 44,
             [para("Riqueza escala com a área: <b>S = c·A<sup>z</sup></b> · "
                   "esquema ilustrativo em log–log.", size=13.6,
                   color=SUAVE, line=1.4)])
    assert cy + 42 + sh_ + 8 + 44 + 16 <= BOT + 1, "s04: conteudo do cartao estoura"
    pagenum(s, 4)


def slide_05(prs):
    s = new_slide(prs)
    kicker(s, "Evidências empíricas de campo")
    title(s, "Defaunação por fumigação nas ilhas de manguezal")
    # foto (retrato -> recorte cover)
    fx, fy, fw, fh = MX, 106, 581, 484
    photo(s, os.path.join(ASSETS, "mangrove_aerial.jpg"), fx, fy, fw, fh)
    badge(s, fx + 12, fy + 12, "BAÍA DA FLÓRIDA")
    grad = rect(s, fx, fy + fh - 78, fw, 78, fill=AZUL)
    set_alpha(grad, 82)
    add_text(s, fx + 14, fy + fh - 66, fw - 28, 56,
             [para("Ilhotes de <i>Rhizophora mangle</i> — o cenário do "
                   "experimento histórico. Foto: Flip Schulke / NARA · "
                   "domínio público", size=11.56, color=PAPEL, line=1.45)])
    # coluna direita
    rx, rw = MX + 581 + 30, 581
    y = bullets(s, rx, 106, rw, [
        ("", "<strong>Desenho experimental:</strong> remoção completa da fauna "
             "de artrópodes terrestres por <span class=\"termo\">fumigação "
             "controlada</span> em 6 ilhas — a recolonização é observada "
             "<b>a partir do zero</b>."),
        ("e", "<strong>Rigor:</strong> sem inferências indiretas: mesma ilha, "
              "antes e depois, com monitoramento direto da chegada de "
              "espécies."),
        ("m", "<strong>Base do teste:</strong> Simberloff & Wilson (1969, 1970) "
              "submeteram as previsões de <i>I</i> e <i>E</i> à natureza."),
    ], size=17.34, line=1.4, after=13)
    cy = max(y, 366)
    h = chart(s, "tenda_fumigacao.png", rx, cy, rw)
    assert cy + h <= 660, "s05: esquema da tenda estoura (%.0f)" % (cy + h)
    pagenum(s, 5)


def slide_06(prs):
    s = new_slide(prs)
    kicker(s, "Recolonização e turnover")
    title(s, "Riqueza de volta, espécies trocadas")
    h = chart(s, "recolonizacao.png", MX, 106, 668)
    add_text(s, MX, 106 + h + 8, 668, 34,
             [para("Monitoramento de 250 a 730 dias · ilhas ST2, E1, E2, E3, "
                   "E7 e E9 · Simberloff & Wilson, 1969, 1970", size=12.24,
                   color=SUAVE, line=1.4, spc=0.02)])
    rx, rw = MX + 668 + 30, CW - 668 - 30
    bullets(s, rx, 190, rw, [
        ("", "<strong>≈ 250 dias:</strong> cinco das seis ilhas retornam a um "
             "número de espécies muito próximo do "
             "<span class=\"termo\">pré-fumigação</span>."),
        ("e", "<strong>Ilha mais distante:</strong> recolonia mais devagar — "
              "confirmação direta de que o isolamento reduz a taxa de "
              "imigração <i>I</i>."),
        ("m", "<strong>Nem tudo é número:</strong> a riqueza se estabiliza, "
              "mas as espécies continuam se trocando "
              "(<span class=\"termo\">turnover</span>, 1970) e a abundância "
              "total leva mais tempo para retornar."),
    ], size=17.34, line=1.4, after=15)
    pagenum(s, 6)


def slide_07(prs):
    s = new_slide(prs)
    kicker(s, "Matriz permeável e avanços contemporâneos")
    title(s, "Ilhas de habitat, matriz e conectividade histórica")
    # coluna esquerda
    h = chart(s, "matriz_permeavel.png", MX, 106, 581)
    evidencia(s, MX, 106 + h + 14, 581, "gastropode.jpg",
              "Gastrópodes do Atlântico Sudoeste",
              "Fernando de Noronha se ajusta ao equilíbrio clássico; Trindade "
              "e Atol das Rocas desviam por idade geológica e cadeias de "
              "montes submarinos <i>(Barroso et al., 2016)</i>.", h=112)
    # coluna direita
    rx, rw = MX + 581 + 30, 581
    h2_ = chart(s, "fusao_fissao.png", rx, 106, rw)
    add_text(s, rx, 106 + h2_ + 8, rw, 20,
             [para("Ilhas de fusão-fissão sob ciclos glaciais · Ávila et al., "
                   "2025", size=12.24, color=SUAVE, spc=0.02)])
    bullets(s, rx, 106 + h2_ + 40, rw, [
        ("m", "<strong>Distância atual ≠ conectividade histórica:</strong> no "
              "Pleistoceno, plataformas rasas uniam ilhas vizinhas; no "
              "Holoceno, a subida do mar as isolou."),
    ], size=17.34, line=1.4, after=12)
    pagenum(s, 7)


def slide_08(prs):
    s = new_slide(prs)
    kicker(s, "Biogeografia funcional e Antropoceno")
    title(s, "Do número de espécies aos traços — e à imigração artificial",
          lines=2)
    top, ch = 146, 500
    # cartão esquerdo — biogeografia funcional
    lx, cw = MX, 581
    card(s, lx, top, cw, ch)
    card_h3(s, lx + 18, top + 16, cw - 36, "Biogeografia funcional", MATA)
    add_text(s, lx + 18, top + 44, cw - 36, 60,
             [para("O foco deixa de ser só a riqueza taxonômica e passa a ser "
                   "<b>como</b> as espécies dispersam, vivem e resistem "
                   "<i>(Schrader, 2021, 2026)</i>.", size=16.15, color=AZUL,
                   line=1.45)])
    chips = ["capacidade de dispersão", "massa corporal", "tipo de semente",
             "tolerância fisiológica"]
    cx, cy = lx + 18, top + 118
    for i, chp in enumerate(chips):
        w = len(chp) * 7.4 + 24
        if cx + w > lx + cw - 18:
            cx = lx + 18
            cy += 37
        rect(s, cx, cy, w, 30, fill="EAF1EE", line="BFD3C6", lw=1, radius=15)
        add_text(s, cx + 12, cy + 7, w - 24, 18,
                 [para(chp, size=13.26, color=MATA, bold=True)])
        cx += w + 7
    add_text(s, lx + 18, cy + 52, cw - 36, 44,
             [para("Vulnerabilidade não é uniforme: cada traço responde de um "
                   "jeito à área e ao isolamento.", size=15.3, color=SUAVE,
                   line=1.45)])
    # cartão direito — Antropoceno
    rx = MX + 581 + 30
    card(s, rx, top, cw, ch)
    card_h3(s, rx + 18, top + 16, cw - 36, "Antropoceno: imigração fora de "
            "controle", CORAL)
    cw_chart = 490
    ah = chart(s, "antropoceno.png", rx + 18 + (cw - 36 - cw_chart) / 2,
               top + 44, cw_chart)
    ptxt = ("Tráfico e comércio alteram artificialmente <b>I</b>: riqueza "
            "local pode subir enquanto a biota nativa degrada — "
            "<i>homogeneização biótica</i> <i>(Gleditsch et al., 2022)</i>.")
    ph = est_h(ptxt, cw - 36, 15.64, 1.45) + 4
    py = top + 44 + ah + 10
    add_text(s, rx + 18, py, cw - 36, ph,
             [para(ptxt, size=15.64, color=AZUL, line=1.45)])
    etxt = ("<b>Sapo-touro (<i>Rhinella marina</i>):</b> exemplo clássico de "
            "espécie exótica introduzida em ilhas — infla a riqueza contada e "
            "reorganiza as teias.")
    ey = py + ph + 10
    evidencia(s, rx + 10, ey, cw - 20, "sapo_touro.jpg", None, etxt, h=104)
    assert ey + 104 <= top + ch - 6, "s08: evidencia estoura o cartao (%.0f)" % (
        ey + 104)
    pagenum(s, 8)


def slide_09(prs):
    s = new_slide(prs)
    kicker(s, "Síntese estratégica para conservação")
    title(s, "Seis pilares da conservação insular contemporânea")
    pilares = [
        ("Área e heterogeneidade",
         "Preservar a variabilidade de microhabitats para maximizar a "
         "capacidade de suporte.", None),
        ("Conectividade funcional",
         "Manejar a qualidade da matriz para reduzir a resistência ao "
         "deslocamento das espécies nativas.", None),
        ("Traços funcionais",
         "479 populações de morcegos caribenhos: sobrevivência ao "
         "desmatamento interage com massa corporal e elevação — respostas à "
         "área não são lineares <i>(Rayfield et al., 2026)</i>.",
         "morcego.jpg"),
        ("Histórico de perturbação",
         "Idade da fragmentação e legados de uso do solo moldam o que restou "
         "— e o que restará.", None),
        ("Débito de extinção",
         "Fragmentos com espécies “funcionalmente mortas”: populações já "
         "abaixo do limiar de viabilidade por perda de área passada.", None),
        ("Monitoramento distinto",
         "Separar rigorosamente nativas, endêmicas e exóticas introduzidas "
         "nas contagens de riqueza.", None),
    ]
    colw, gap = 388.0, 13.0
    rows = [(120, 290), (423, 200)]
    nums_color = [AZUL, TURQ, MATA]
    for i, (h4, p, img) in enumerate(pilares):
        row = i // 3
        col = i % 3
        x = MX + col * (colw + gap)
        y, rh = rows[row]
        card(s, x, y, colw, rh)
        # badge numérica
        nx, ny, d = x + 14, y + 14, 24
        rect(s, nx, ny, d, d, fill=nums_color[i % 3], radius=12)
        add_text(s, nx, ny + 4, d, 18,
                 [para(str(i + 1), size=13.26, color=BRANCO, font=F_TITLE,
                       bold=True, align=PP_ALIGN.CENTER)])
        add_text(s, x + 14, ny + 34, colw - 28, 24,
                 [para(h4, size=15.3, color=AZUL, font=F_TITLE, bold=True,
                       line=1.2)])
        ty = ny + 34 + 26
        add_text(s, x + 14, ty, colw - 28, 96,
                 [para(p, size=13.6, color=SUAVE, line=1.36)])
        if img:
            photo(s, os.path.join(ASSETS, img), x + 14, y + rh - 110,
                  colw - 28, 96, radius=7)
    footer(s, "Efeito de resgate (Brown & Kodric-Brown, 1977): a imigração "
              "repõe indivíduos — mas corredores também podem levar patógenos, "
              "invasoras e fogo.")
    pagenum(s, 9)


def slide_10(prs):
    s = new_slide(prs, dark=True)
    kicker(s, "Encerramento")
    # síntese (esquerda)
    add_text(s, MX, 200, 576, 152,
             [para([{"t": "A Teoria do Equilíbrio de MacArthur e Wilson segue "
                          "como uma das estruturas conceituais ", "size": 27.2,
                     "b": True, "i": False, "c": PAPEL, "f": F_TITLE,
                     "sup": False},
                    {"t": "mais poderosas da ecologia", "size": 27.2,
                     "b": True, "i": True, "c": CORAL, "f": F_TITLE,
                     "sup": False},
                    {"t": ".", "size": 27.2, "b": True, "i": False,
                     "c": PAPEL, "f": F_TITLE, "sup": False}], line=1.3)])
    add_text(s, MX, 372, 576, 120,
             [para("Enriquecida pelos testes empíricos de Simberloff, pela "
                   "resistência da matriz, pelas oscilações glaciais e pelas "
                   "abordagens funcionais e evolutivas modernas, ela fornece a "
                   "base para planejar <b>paisagens sustentáveis no "
                   "Antropoceno</b>.", size=16.66, color="C7D4E1", line=1.55)])
    add_text(s, MX, 506, 576, 24,
             [para("Obrigado pela atenção — à disposição para perguntas.",
                   size=13.94, color="C7D4E1", bold=True, spc=0.06)])
    # referências (direita, 2 colunas)
    refs = [
        "MacArthur, R. H., & Wilson, E. O. (1963). <i>Evolution</i>, 17(4), 373–387.",
        "MacArthur, R. H., & Wilson, E. O. (1967). <i>The Theory of Island Biogeography</i>. Princeton.",
        "Simberloff, D. S., & Wilson, E. O. (1969). <i>Ecology</i>, 50(2), 278–296.",
        "Simberloff, D. S., & Wilson, E. O. (1970). <i>Ecology</i>, 51(5), 934–937.",
        "Simberloff, D. S. (1976). <i>Ecology</i>, 57(4), 629–648.",
        "Brown, J. H., & Kodric-Brown, A. (1977). <i>Ecology</i>, 58(2), 445–449.",
        "Brown, M., & Dinsmore, J. J. (1988). <i>J. Wildl. Manage.</i>, 52(3), 443–447.",
        "Whittaker, R. J., Triantis, K. A., & Ladle, R. J. (2008). <i>J. Biogeogr.</i>, 35, 977–994.",
        "Hubbell, S. P. (2001). <i>The Unified Neutral Theory of Biodiversity and Biogeography</i>. Princeton University Press.",
        "Barroso, C. X. et al. (2016). <i>J. Mar. Biol.</i>",
        "Matthews, T. J. (2021). <i>Q. Rev. Biol.</i>, 96(2), 73–104.",
        "Schrader, J. (2021). <i>Biological Reviews</i>, 96(6), 2851–2870.",
        "Gleditsch, J. M. et al. (2022). <i>Global Ecol. Biogeogr.</i>",
        "Ávila, S. P. et al. (2025). <i>Frontiers of Biogeography</i>, 18, e141200.",
        "Helmus, M. R., & Behm, J. E. (2025). <i>Reference Module in Earth Systems and Environmental Sciences</i>.",
        "Rayfield, K. M. et al. (2026). <i>Evolutionary Journal of the Linnean Society</i>, 5(1).",
        "Schrader, J. (2026). <i>New Phytologist</i>, 249(2), 751–757.",
    ]
    rx = MX + 576 + 40
    add_text(s, rx, 180, 576, 20,
             [para("REFERÊNCIAS ESSENCIAIS", size=12.24, color=TURQ, bold=True,
                   spc=0.18)])
    colw = 271.0
    mid = (len(refs) + 1) // 2               # divide as refs em 2 colunas equilibradas
    for col, chunk in enumerate((refs[:mid], refs[mid:])):
        paras = []
        for r in chunk:
            runs = mk(r, 12.58, REFCLR)
            for rn in runs:
                if rn["i"]:
                    rn["c"] = REFITL
            paras.append(para(runs, line=1.4, after=4))
        add_text(s, rx + col * (colw + 34), 210, colw, 400, paras)
    pagenum(s, 10, dark=True)


# ================================================================ main
def main():
    prs = Presentation()
    prs.slide_width = E(SW)
    prs.slide_height = E(SH)
    for fn in (slide_01, slide_02, slide_03, slide_04, slide_05, slide_06,
               slide_07, slide_08, slide_09, slide_10):
        fn(prs)
    prs.save(OUT)
    print("gerado:", OUT, "(%.1f KB)" % (os.path.getsize(OUT) / 1024))


if __name__ == "__main__":
    main()
