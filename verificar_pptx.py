#!/usr/bin/env python3
"""Verifica docs/deck.pptx: limites do slide, estouro estimado de texto,
palavras-chave por slide e conformidade com as regras do seminário."""
import math
import re
import sys

from pptx import Presentation
from pptx.util import Emu

HERE = __file__.rsplit("/", 1)[0]
SW, SH = 12192000, 6858000          # 13.333 x 7.5 pol
PX = 9525                            # EMU por px de slide (1280x720)

KW = {
    1: ["Biogeografia de Ilhas", "Kaylân", "Diego Hoffmann", "Andros"],
    2: ["O que faz uma ilha", "ILHA OCEÂNICA", "ILHA DE HABITAT", "Matriz permeável"],
    3: ["analogia", "Isolamento da ilha", "Riqueza de equilíbrio", "extinção local"],
    4: ["MacArthur & Wilson (1967)", "Imigração (I)", "Relação espécie–área", "Turnover"],
    5: ["fumigação", "Simberloff", "BAÍA DA FLÓRIDA", "a partir do zero"],
    6: ["Riqueza de volta", "pré-fumigação", "Simberloff & Wilson"],
    7: ["conectividade histórica", "Barroso", "Ávila", "Gastrópodes"],
    8: ["Antropoceno", "Schrader", "Sapo-touro", "capacidade de dispersão"],
    9: ["Seis pilares", "Débito de extinção", "Rayfield", "Monitoramento distinto"],
    10: ["Encerramento", "Hubbell", "Obrigado pela atenção", "Antropoceno"],
}


def est_lines(text, width_px, size_px):
    plain = re.sub(r"<[^>]+>", "", text)
    cpl = max(8.0, width_px / (size_px * 0.50))
    return max(1, math.ceil(len(plain) / cpl))


def main():
    prs = Presentation(HERE + "/docs/deck.pptx")
    problemas, avisos = [], []
    if len(prs.slides) != 10:
        problemas.append("esperado 10 slides, encontrado %d" % len(prs.slides))

    todo_texto = []
    for i, slide in enumerate(prs.slides, 1):
        n_img = 0
        texto_slide = []
        for shp in slide.shapes:
            # --- limites ---
            l, t = shp.left, shp.top
            r, b = l + shp.width, t + shp.height
            if l < -PX or t < -PX or r > SW + PX or b > SH + PX:
                problemas.append(
                    "s%02d FORA DOS LIMITES %s: x=%.0f..%.0f y=%.0f..%.0f (px)"
                    % (i, shp.shape_type, l / PX, r / PX, t / PX, b / PX))
            if shp.shape_type == 13 or shp.__class__.__name__ == "Picture":
                n_img += 1
            if not shp.has_text_frame:
                continue
            tf = shp.text_frame
            txt = tf.text
            if txt.strip():
                todo_texto.append(txt)
                texto_slide.append(txt)
            # --- estouro estimado de texto ---
            w_px = shp.width / PX
            h_px = shp.height / PX
            total = 0.0
            for p in tf.paragraphs:
                ptxt = "".join(r.text for r in p.runs)
                if not ptxt:
                    continue
                sizes = [r.font.size.pt / 0.75 for r in p.runs if r.font.size]
                size_px = max(sizes) if sizes else 12
                ls = p.line_spacing if isinstance(p.line_spacing, float) else 1.2
                total += est_lines(ptxt, w_px, size_px) * size_px * ls
            if total > h_px + 6:
                avisos.append("s%02d texto pode transbordar (%.0f > %.0f px): %r"
                              % (i, total, h_px, txt[:60]))
        # --- palavras-chave ---
        blob = " ".join(texto_slide)
        for kw in KW.get(i, []):
            if kw.lower() not in blob.lower():
                problemas.append("s%02d palavra-chave ausente: %r" % (i, kw))
        print("s%02d: %2d shapes, %d imagem(ns)" % (i, len(slide.shapes), n_img))

    unido = "\n".join(todo_texto)
    # --- conformidade ---
    for padrao, rot in [(r"Bloco\s*\d", "prefixo de bloco"),
                        (r"\b\d{2}:\d{2}\b", "horário")]:
        achou = re.findall(padrao, unido)
        if achou:
            problemas.append("%s presente: %s" % (rot, achou[:5]))
    if re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", unido):
        problemas.append("data formatada dd/mm presente")

    print("\n=== PROBLEMAS (%d) ===" % len(problemas))
    for p in problemas:
        print(" !", p)
    print("\n=== AVISOS de transbordo (%d) ===" % len(avisos))
    for a in avisos[:25]:
        print(" ~", a)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
