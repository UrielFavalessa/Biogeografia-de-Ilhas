#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera os 6 gráficos SVG da apresentação (paleta oficial do guia de design)
e monta o index.html final a partir de index.template.html.

Uso:  python3 build.py
"""
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- paleta
AZUL     = "#0A2540"
TURQUESA = "#00A896"
CORAL    = "#E0A96D"
MATA     = "#2A5C43"
PAPEL    = "#F8F9FA"
LINHA    = "#DFE4EA"
SUAVE    = "#5A6B7B"


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def polyline(points, **kw):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    attrs = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
    return f'<polyline points="{d}" {attrs} fill="none"/>'


def txt(x, y, s, size=13, fill=AZUL, anchor="start", weight=400,
        cls=None, transform=None, spacing=None, opacity=None):
    a = [f'x="{x}"', f'y="{y}"', f'font-size="{size}"', f'fill="{fill}"',
         f'text-anchor="{anchor}"', f'font-weight="{weight}"']
    if cls:
        a.append(f'class="{cls}"')
    if transform:
        a.append(f'transform="{transform}"')
    if spacing:
        a.append(f'letter-spacing="{spacing}"')
    if opacity:
        a.append(f'opacity="{opacity}"')
    return f'<text {" ".join(a)}>{esc(s)}</text>'


def arrow_head(x, y, ang_deg, size=7, fill=AZUL):
    """Seta simples na ponta de um eixo."""
    import math as m
    a = m.radians(ang_deg)
    p1 = (x, y)
    p2 = (x - size * m.cos(a - 0.42), y - size * m.sin(a - 0.42))
    p3 = (x - size * m.cos(a + 0.42), y - size * m.sin(a + 0.42))
    return (f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} '
            f'{p3[0]:.1f},{p3[1]:.1f}" fill="{fill}"/>')


# ================================================================ 1. M&W
def svg_equilibrio() -> str:
    """Curvas clássicas de imigração/extinção — MacArthur & Wilson (1967)."""
    W, H = 680, 470
    x0, x1, y0, y1 = 78, 648, 52, 372
    S_MAX, V_MAX = 48.0, 105.0
    X = lambda s: x0 + (s / S_MAX) * (x1 - x0)
    Y = lambda v: y1 - (v / V_MAX) * (y1 - y0)

    I_near = lambda s: 100 * math.exp(-0.06 * s)
    I_far  = lambda s: 55 * math.exp(-0.06 * s)
    E_peq  = lambda s: 5 * math.exp(0.05 * s)
    E_gra  = lambda s: 1.5 * math.exp(0.05 * s)

    def curve(f, color, width=3.2, dash=None, op=1.0):
        pts = [(X(s), Y(f(s))) for s in [i * 0.5 for i in range(int(S_MAX * 2) + 1)]]
        style = f'stroke-dasharray="{dash}" ' if dash else ""
        return (f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" '
                f'fill="none" stroke="{color}" stroke-width="{width}" '
                f'stroke-linecap="round" {style}opacity="{op}"/>')

    def cross(fa, fb):
        """resolve fa(s) = fb(s) exponenciais: a*e^(u s) = b*e^(v s)"""
        # usa bisseção simples sobre [0, S_MAX]
        lo, hi = 0.0, S_MAX
        for _ in range(80):
            mid = (lo + hi) / 2
            if fa(mid) - fb(mid) > 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    eq = [
        (cross(I_far,  E_peq), "distante + pequena",  "mín."),
        (cross(I_near, E_peq), "próxima + pequena",   None),
        (cross(I_far,  E_gra), "distante + grande",   None),
        (cross(I_near, E_gra), "próxima + grande",    "máx."),
    ]

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'class="grafico" role="img" aria-label="Curvas de imigração e extinção do modelo de equilíbrio dinâmico">']

    # eixos
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{AZUL}" stroke-width="1.6"/>')
    parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{AZUL}" stroke-width="1.6"/>')
    parts.append(arrow_head(x0, y0, -90, 8, AZUL))
    parts.append(arrow_head(x1, y1, 0, 8, AZUL))
    parts.append(txt((x0 + x1) / 2, 448, "Riqueza de espécies (S)", 14, AZUL, "middle", 600))
    parts.append(txt(22, (y0 + y1) / 2, "Taxa  (I  ou  E)", 14, AZUL, "middle", 600,
                     transform=f"rotate(-90 22 {(y0 + y1) / 2})"))

    # curvas
    parts.append(curve(I_near, TURQUESA, 3.4))
    parts.append(curve(I_far,  TURQUESA, 3.4, dash="7 5", op=0.75))
    parts.append(curve(E_peq,  CORAL, 3.4))
    parts.append(curve(E_gra,  CORAL, 3.4, dash="7 5", op=0.85))

    # legenda das curvas (caixa limpa, NÃO sobre as linhas)
    _lx, _ly, _lw, _lh = 142, 52, 196, 100
    parts.append(f'<rect x="{_lx}" y="{_ly}" width="{_lw}" height="{_lh}" rx="8" '
                 f'fill="#FFFFFF" stroke="#D6DEE7" stroke-width="1.3"/>')
    _items = [("I · ilha próxima", TURQUESA, None, 0.95),
              ("I · ilha distante", TURQUESA, "7 5", 0.75),
              ("E · ilha pequena", CORAL, None, 1.0),
              ("E · ilha grande", CORAL, "7 5", 0.85)]
    for _k, (_t, _c, _dash, _op) in enumerate(_items):
        _y = _ly + 22 + _k * 22
        _da = f' stroke-dasharray="{_dash}"' if _dash else ''
        parts.append(f'<line x1="{_lx+12}" y1="{_y}" x2="{_lx+38}" y2="{_y}" stroke="{_c}" '
                     f'stroke-width="3.4"{_da} opacity="{_op}"/>')
        parts.append(txt(_lx + 46, _y + 4, _t, 12.5, AZUL, "start", 600))

    # pontos de equilíbrio
    for s, nome, marca in eq:
        px = X(s)
        py = Y(E_peq(s) if "pequena" in nome else E_gra(s))
        if marca:
            parts.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{y1}" '
                         f'stroke="{CORAL}" stroke-width="1.4" stroke-dasharray="4 4"/>')
            parts.append(txt(px, y1 + 42, f"S* {marca}", 13, AZUL, "middle", 700))
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{CORAL}" '
                     f'stroke="{PAPEL}" stroke-width="2.2"/>')

    # caixa de nota (turnover) — canto superior direito vazio
    parts.append(f'<rect x="398" y="56" width="242" height="64" rx="9" fill="#FFFFFF" '
                 f'stroke="{CORAL}" stroke-width="1.6"/>')
    parts.append(txt(414, 78, "Equilíbrio dinâmico:", 13, AZUL, "start", 700, cls="titulo"))
    parts.append(txt(414, 97, "A riqueza oscila em torno de S*.", 12.5, SUAVE))
    parts.append(txt(414, 113, "A composição muda (turnover).", 12.5, SUAVE))

    parts.append("</svg>")
    return "".join(parts)


# ================================================================ 2. SAR
def svg_sar() -> str:
    """Relação espécie-área em escala log-log (esquema ilustrativo)."""
    W, H = 440, 250
    x0, x1, y0, y1 = 58, 418, 30, 192
    A_MIN, A_MAX = 1.0, 1000.0     # km²
    S_MIN, S_MAX = 3.0, 120.0      # espécies
    X = lambda a: x0 + (math.log10(a) - math.log10(A_MIN)) / \
        (math.log10(A_MAX) - math.log10(A_MIN)) * (x1 - x0)
    Y = lambda s: y1 - (math.log10(s) - math.log10(S_MIN)) / \
        (math.log10(S_MAX) - math.log10(S_MIN)) * (y1 - y0)

    c, z = 6.0, 0.30
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'class="grafico" role="img" aria-label="Relação espécie-área em escala logarítmica">']

    # grade leve
    for a in (1, 10, 100, 1000):
        parts.append(f'<line x1="{X(a):.1f}" y1="{y0}" x2="{X(a):.1f}" y2="{y1}" '
                     f'stroke="{AZUL}" stroke-width="1" opacity="0.10"/>')
        parts.append(txt(X(a), y1 + 17, ("1" if a == 1 else f"{a:,}".replace(",", ".")), 11.5, SUAVE, "middle"))
    for s in (10, 100):
        parts.append(f'<line x1="{x0}" y1="{Y(s):.1f}" x2="{x1}" y2="{Y(s):.1f}" '
                     f'stroke="{AZUL}" stroke-width="1" opacity="0.10"/>')
        parts.append(txt(x0 - 8, Y(s) + 4, str(s), 11.5, SUAVE, "end"))

    # eixos
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{AZUL}" stroke-width="1.5"/>')
    parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{AZUL}" stroke-width="1.5"/>')

    # reta de regressão
    pts = []
    a = A_MIN
    while a <= A_MAX * 1.001:
        pts.append((X(a), Y(c * a ** z)))
        a *= 1.06
    parts.append(polyline(pts, stroke=MATA, stroke_width="3", stroke_linecap="round"))

    # dispersão (pontos em torno da reta)
    import random
    rnd = random.Random(7)
    data = [1.4, 2.3, 3.6, 5.2, 8.1, 12., 18., 27., 44., 68., 105., 160., 260., 420., 640., 900.]
    for a in data:
        s = c * a ** z * (10 ** rnd.uniform(-0.13, 0.13))
        s = max(S_MIN * 1.05, min(S_MAX * 0.95, s))
        parts.append(f'<circle cx="{X(a):.1f}" cy="{Y(s):.1f}" r="4" fill="{AZUL}" opacity="0.72"/>')

    # anotações
    parts.append(txt(x0 + 12, y0 + 16, "log S = log c + z · log A", 13, MATA, "start", 700, cls="titulo"))
    parts.append(txt(X(50), Y(c * 50 ** z) - 22, "z ≈ 0,30", 13, MATA, "middle", 700))
    parts.append(txt((x0 + x1) / 2, y1 + 36, "Área (km²) — escala log", 12.5, AZUL, "middle", 600))
    parts.append(txt(18, (y0 + y1) / 2, "Riqueza (S) — log", 12.5, AZUL, "middle", 600,
                     transform=f"rotate(-90 18 {(y0 + y1) / 2})"))
    parts.append("</svg>")
    return "".join(parts)


# ================================================================ 3. RECOLONIZAÇÃO
def svg_recolonizacao() -> str:
    """Defaunação e recolonização — Simberloff & Wilson (1969, 1970)."""
    W, H = 680, 470
    x0, x1, y0, y1 = 84, 650, 44, 366
    T_MAX, S_MAX = 730.0, 15.0
    X = lambda t: x0 + (t / T_MAX) * (x1 - x0)
    Y = lambda s: y1 - (s / S_MAX) * (y1 - y0)

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'class="grafico" role="img" aria-label="Curvas esquemáticas da recolonização das ilhas de manguezal">']

    # grade
    for s in (5, 10, 15):
        parts.append(f'<line x1="{x0}" y1="{Y(s):.1f}" x2="{x1}" y2="{Y(s):.1f}" '
                     f'stroke="{AZUL}" stroke-width="1" opacity="0.10"/>')
        parts.append(txt(x0 - 9, Y(s) + 4, str(s), 12, SUAVE, "end"))
    parts.append(txt(x0 - 9, y1 + 4, "0", 12, SUAVE, "end"))

    # eixos
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{AZUL}" stroke-width="1.6"/>')
    parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{AZUL}" stroke-width="1.6"/>')

    for t in (0, 250, 500, 730):
        parts.append(f'<line x1="{X(t):.1f}" y1="{y1}" x2="{X(t):.1f}" y2="{y1 + 6}" stroke="{AZUL}" stroke-width="1.4"/>')
        parts.append(txt(X(t), y1 + 22, str(t), 12, AZUL, "middle", 600))

    # nível pré-fumigação
    pre = 11.6
    parts.append(f'<line x1="{x0}" y1="{Y(pre):.1f}" x2="{x1}" y2="{Y(pre):.1f}" '
                 f'stroke="{AZUL}" stroke-width="1.6" stroke-dasharray="6 5" opacity="0.75"/>')
    parts.append(txt(x0 + 6, Y(pre) - 9, "riqueza de referência", 12.5, AZUL, "start", 600))

    # marco de 250 dias
    parts.append(f'<line x1="{X(250):.1f}" y1="{y0}" x2="{X(250):.1f}" y2="{y1}" '
                 f'stroke="{CORAL}" stroke-width="1.8" stroke-dasharray="5 4"/>')
    parts.append(txt(X(250) + 8, y0 + 14, "≈ 250 dias", 12.5, AZUL, "start", 700))

    # curvas
    def colonize(tau, plateau, phase=0.0, amp=0.0):
        pts = []
        t = 0.0
        while t <= T_MAX + 0.1:
            v = plateau * (1 - math.exp(-t / tau))
            if amp:
                v += amp * math.sin(t / 26.0 + phase) * min(1.0, t / 60.0)
            pts.append((X(t), Y(max(0.0, v))))
            t += 6
        return pts

    cinco = [(44, 11.9, 0.0), (50, 11.4, 1.1), (56, 12.2, 2.2), (47, 11.1, 3.3), (62, 11.7, 4.4)]
    for tau, pl, ph in cinco:
        parts.append(polyline(colonize(tau, pl, ph, 0.16), stroke=TURQUESA,
                              stroke_width="2.6", stroke_linecap="round", opacity="0.9"))
    # ilha mais distante
    parts.append(polyline(colonize(150, 11.5, 0.5, 0.1), stroke=CORAL,
                          stroke_width="3.4", stroke_linecap="round"))
    parts.append(txt(X(704), Y(11.5) + 52, "ilha mais distante", 12.5, CORAL, "end", 700))

    # eixos labels
    parts.append(txt((x0 + x1) / 2, y1 + 44, "Dias após a defaunação", 14, AZUL, "middle", 600))
    parts.append(txt(22, (y0 + y1) / 2, "Número de espécies de artrópodes", 14, AZUL, "middle", 600,
                     transform=f"rotate(-90 22 {(y0 + y1) / 2})"))

    # legenda (duas linhas empilhadas, abaixo do rótulo do eixo X)
    parts.append(f'<circle cx="{x0 + 6}" cy="430" r="5.5" fill="{TURQUESA}"/>')
    parts.append(txt(x0 + 20, 434, "5 ilhas — riqueza semelhante à das ilhas não tratadas em ≈ 250 dias", 13, AZUL, "start", 500))
    parts.append(f'<circle cx="{x0 + 6}" cy="452" r="5.5" fill="{CORAL}"/>')
    parts.append(txt(x0 + 20, 456, "ilha mais distante — recolonização mais lenta", 13, AZUL, "start", 500))
    parts.append("</svg>")
    return "".join(parts)


# ================================================================ 4. FUSÃO-FISSÃO
def svg_fusao_fissao() -> str:
    """Diagrama hipsométrico — Ávila et al. (2025)."""
    W, H = 560, 348
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'class="grafico" role="img" aria-label="Diagrama de fusão e fissão de ilhas rasas durante ciclos glaciais">']

    def painel(top, base, pico_y1, pico_y2, prateleira_top, nivel_mar,
               titulo, subtitulo, nota, cor_nota):
        g = []
        # mar
        g.append(f'<rect x="34" y="{nivel_mar}" width="492" height="{base - nivel_mar}" '
                 f'fill="{TURQUESA}" opacity="0.16"/>')
        # corpo continental/rochoso
        poly = [(34, base), (34, prateleira_top + 6),
                (96, prateleira_top + 6)]
        # ilha 1
        poly += [(140, pico_y1), (248, prateleira_top + 6)]
        # prateleira rasa
        poly += [(312, prateleira_top), (312, prateleira_top + 6)]
        poly += [(318, prateleira_top), (420, pico_y2), (526, prateleira_top + 6), (526, base)]
        d = " ".join(f"{x:.0f},{y:.0f}" for x, y in poly)
        g.append(f'<polygon points="{d}" fill="{MATA}" opacity="0.92"/>')
        # linha da costa / nível do mar
        g.append(f'<line x1="34" y1="{nivel_mar}" x2="526" y2="{nivel_mar}" '
                 f'stroke="{TURQUESA}" stroke-width="2.4"/>')
        # rótulos
        g.append(txt(38, top + 12, titulo, 12.5, AZUL, "start", 700, cls="titulo", spacing="0.08em"))
        g.append(txt(38, top + 30, subtitulo, 12, SUAVE))
        g.append(txt(526, top + 12, nota, 12, cor_nota, "end", 700))
        return "".join(g)

    # ---- Pleistoceno (nível do mar baixo: prateleira exposta)
    parts.append(painel(
        top=14, base=152, pico_y1=44, pico_y2=56,
        prateleira_top=126, nivel_mar=140,
        titulo="PLEISTOCENO — nível do mar baixo",
        subtitulo="plataforma rasa exposta · ilhas vizinhas conectadas",
        nota="ponte terrestre temporária", cor_nota=MATA))
    # seta apontando a prateleira
    parts.append(f'<line x1="272" y1="112" x2="276" y2="128" stroke="{MATA}" stroke-width="1.6"/>')

    # ---- Holoceno (nível do mar alto: prateleira submersa)
    parts.append(painel(
        top=178, base=316, pico_y1=208, pico_y2=220,
        prateleira_top=290, nivel_mar=276,
        titulo="HOLOCENO — nível do mar alto",
        subtitulo="prateleira submersa · isolamento funcional restaurado",
        nota="ilhas isoladas", cor_nota=CORAL))
    parts.append(f'<line x1="272" y1="262" x2="276" y2="282" stroke="{CORAL}" stroke-width="1.6"/>')

    # seta de elevação do nível do mar entre os painéis
    parts.append(f'<line x1="536" y1="272" x2="536" y2="146" stroke="{TURQUESA}" stroke-width="2"/>')
    parts.append(arrow_head(536, 144, -90, 8, TURQUESA))
    parts.append(txt(516, 214, "elevação do mar", 11, TURQUESA, "end", 600,
                     transform="rotate(-90 516 214)"))

    parts.append(txt(34, 338, "A distância atual entre ilhas não reflete a conectividade histórica.",
                     12, AZUL, "start", 500))
    parts.append("</svg>")
    return "".join(parts)


# ================================================================ 5. MATRIZ
def svg_matriz() -> str:
    """Permeabilidade heterogênea da matriz — Matthews (2021)."""
    W, H = 560, 236
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'class="grafico" role="img" aria-label="Esquema de permeabilidade da matriz entre dois fragmentos">']

    y0, y1 = 54, 158

    # fragmentos
    for x, nome, sub in ((18, "FRAGMENTO A", "área-fonte"), (452, "FRAGMENTO B", "população isolada")):
        parts.append(f'<rect x="{x}" y="{y0}" width="90" height="{y1 - y0}" rx="9" fill="{MATA}"/>')
        parts.append(txt(x + 45, y0 - 22, nome, 11.5, MATA, "middle", 700, spacing="0.06em"))
        parts.append(txt(x + 45, y0 - 7, sub, 11, SUAVE, "middle"))

    # zonas da matriz
    zonas = [(108, 224, "mata ciliar", MATA, 0.30),
             (224, 340, "pastagem", CORAL, 0.40),
             (340, 452, "estrada / cidade", AZUL, 0.22)]
    for xa, xb, nome, cor, op in zonas:
        parts.append(f'<rect x="{xa}" y="{y0}" width="{xb - xa}" height="{y1 - y0}" '
                     f'fill="{cor}" opacity="{op}"/>')
        parts.append(txt((xa + xb) / 2, y1 + 20, nome, 11.5, AZUL, "middle", 600))

    # linha divisória
    for xa in (224, 340):
        parts.append(f'<line x1="{xa}" y1="{y0}" x2="{xa}" y2="{y1}" stroke="{PAPEL}" stroke-width="2"/>')

    # setas de deslocamento (espessura = permeabilidade percebida)
    setas = [(76, 6.5, TURQUESA, "bom dispersor", None),
             (104, 4.0, CORAL, "dispersor intermediário", None),
             (132, 2.4, AZUL, "mau dispersor", "5 4")]
    for yy, w, cor, rot, dash in setas:
        dashattr = f'stroke-dasharray="{dash}" ' if dash else ""
        parts.append(f'<line x1="110" y1="{yy}" x2="444" y2="{yy}" stroke="{cor}" '
                     f'stroke-width="{w}" {dashattr}stroke-linecap="round" opacity="0.95"/>')
        parts.append(f'<polygon points="444,{yy - 5} 454,{yy} 444,{yy + 5}" fill="{cor}"/>')
        parts.append(f'<text x="278" y="{yy - 7}" font-size="11" fill="{cor}" text-anchor="middle" '
                     f'font-weight="700" stroke="{PAPEL}" stroke-width="3.2" '
                     f'paint-order="stroke">{esc(rot)}</text>')

    # legenda inferior
    parts.append(txt(18, 200, "A mesma matriz oferece resistências diferentes para cada organismo —",
                     12, AZUL, "start", 500))
    parts.append(txt(18, 218, "a conectividade efetiva depende dos traços de dispersão.",
                     12, AZUL, "start", 500))
    parts.append(txt(542, 200, "Matthews, 2021", 11, SUAVE, "end", 600))
    parts.append("</svg>")
    return "".join(parts)


# ================================================================ 6. TENDA
def svg_tenda() -> str:
    """Esquema do método de fumigação — Simberloff & Wilson (1969)."""
    W, H = 560, 214
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'class="grafico" role="img" aria-label="Esquema da tenda de plástico usada na fumigação das ilhas">']

    # água
    parts.append(f'<rect x="0" y="150" width="{W}" height="64" fill="{TURQUESA}" opacity="0.16"/>')
    parts.append(f'<path d="M0,150 Q70,144 140,150 T280,150 T420,150 T560,150 L560,156 L0,156 Z" '
                 f'fill="{TURQUESA}" opacity="0.45"/>')

    # ilha de manguezal
    parts.append(f'<ellipse cx="280" cy="152" rx="210" ry="26" fill="{MATA}" opacity="0.9"/>')
    # árvores
    for tx, s in ((170, 1.0), (232, 1.25), (330, 1.15), (392, 0.95)):
        parts.append(f'<rect x="{tx - 3}" y="{124 - 22 * s:.0f}" width="6" height="{26 * s:.0f}" fill="#4A3B2A"/>')
        parts.append(f'<circle cx="{tx}" cy="{118 - 22 * s:.0f}" r="{15 * s:.0f}" fill="{MATA}"/>')

    # tenda
    parts.append(f'<path d="M108,150 L176,52 L384,52 L452,150 Z" fill="{PAPEL}" opacity="0.72" '
                 f'stroke="{AZUL}" stroke-width="2" stroke-dasharray="7 5"/>')
    parts.append(f'<line x1="176" y1="52" x2="384" y2="52" stroke="{AZUL}" stroke-width="2.4"/>')

    # rótulos
    parts.append(f'<line x1="300" y1="58" x2="356" y2="34" stroke="{SUAVE}" stroke-width="1.3"/>')
    parts.append(txt(362, 32, "tenda de plástico", 12, AZUL, "start", 700))
    parts.append(f'<line x1="196" y1="96" x2="150" y2="70" stroke="{SUAVE}" stroke-width="1.3"/>')
    parts.append(txt(144, 66, "fumigação controlada", 12, CORAL, "end", 700))
    parts.append(txt(20, 196, "6 ilhas de Rhizophora mangle · Baía da Flórida", 12, AZUL, "start", 600))
    parts.append(txt(540, 196, "esquema do método · S & W, 1969", 11, SUAVE, "end", 500))
    parts.append("</svg>")
    return "".join(parts)


# ================================================================ 7. ANTROPOCENO
def svg_antropoceno() -> str:
    """Imigração antropogênica e homogeneização biótica — Gleditsch et al. (2023)."""
    W, H = 460, 232
    x0, x1, y0, y1 = 62, 436, 34, 168
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'class="grafico" role="img" aria-label="Curva de imigração natural e antropogênica ao longo do tempo">']

    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{AZUL}" stroke-width="1.5"/>')
    parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{AZUL}" stroke-width="1.5"/>')

    # I natural (basal, praticamente constante)
    natural = [(x0, y1 - 26), (x0 + 140, y1 - 24), (x0 + 250, y1 - 27), (x1 - 30, y1 - 25), (x1, y1 - 26)]
    parts.append(polyline(natural, stroke=TURQUESA, stroke_width="3", stroke_linecap="round"))
    parts.append(txt(x0 + 12, y1 - 36, "I natural", 12.5, TURQUESA, "start", 700))

    # marco de 1950
    xm = x0 + 0.68 * (x1 - x0)
    parts.append(f'<line x1="{xm:.1f}" y1="{y0}" x2="{xm:.1f}" y2="{y1}" '
                 f'stroke="{SUAVE}" stroke-width="1.2" stroke-dasharray="4 4"/>')
    parts.append(txt(xm + 6, y0 + 12, "1950", 11.5, SUAVE, "start", 600))

    # I antropogênico
    anti = [(x0, y1 - 24), (xm - 20, y1 - 22)]
    for i in range(1, 25):
        t = i / 24
        xx = xm - 20 + t * (x1 - xm + 20)
        yy = (y1 - 22) - (t ** 2.4) * (y1 - 22 - (y0 + 16))
        anti.append((xx, yy))
    parts.append(polyline(anti, stroke=CORAL, stroke_width="3.4", stroke_linecap="round"))
    # rótulos à ESQUERDA da linha de 1950, para não serem cruzados por ela
    parts.append(txt(xm - 12, y0 + 26, "I com espécies exóticas", 12.5, CORAL, "end", 700))
    parts.append(txt(xm - 12, y0 + 43, "(tráfico e comércio global)", 11.5, SUAVE, "end", 500))

    # eixos
    parts.append(txt((x0 + x1) / 2, y1 + 20, "tempo", 12, AZUL, "middle", 600))
    parts.append(txt(20, (y0 + y1) / 2, "taxa de imigração aparente", 12, AZUL, "middle", 600,
                     transform=f"rotate(-90 20 {(y0 + y1) / 2})"))
    parts.append(txt(x0, 214, "riqueza local ↑  ·  homogeneização biótica", 12, AZUL, "start", 600))
    parts.append(txt(W - 4, 214, "Gleditsch et al., 2023", 10.5, SUAVE, "end", 500))
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------- chart registry
CHARTS = {
    "MW":    ("mw_equilibrio.svg",    svg_equilibrio),
    "SAR":   ("sar_especie_area.svg", svg_sar),
    "RECOL": ("recolonizacao.svg",    svg_recolonizacao),
    "FISSAO": ("fusao_fissao.svg",    svg_fusao_fissao),
    "MATRIZ": ("matriz_permeavel.svg", svg_matriz),
    "TENDA": ("tenda_fumigacao.svg",  svg_tenda),
    "ANTRO": ("antropoceno.svg",      svg_antropoceno),
}


def main():
    os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
    for key, (fname, fn) in CHARTS.items():
        svg = fn()
        with open(os.path.join(HERE, "assets", fname), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"  svg  assets/{fname}")

    tpl_path = os.path.join(HERE, "index.template.html")
    with open(tpl_path, encoding="utf-8") as f:
        html = f.read()

    for key, (fname, fn) in CHARTS.items():
        svg = fn()
        marker = f"<!--SVG:{key}-->"
        if marker in html:
            html = html.replace(marker, svg)

    pendentes = re.findall(r"<!--SVG:\w+-->", html)
    out_path = os.path.join(HERE, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  html index.html ({os.path.getsize(out_path)//1024} KB)")
    if pendentes:
        print("  AVISO: marcadores não substituídos:", pendentes)
    else:
        print("  todos os gráficos injetados com sucesso.")


if __name__ == "__main__":
    main()
