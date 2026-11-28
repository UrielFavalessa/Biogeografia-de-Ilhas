#!/usr/bin/env python3
"""Rasteriza os gráficos SVG do deck para PNG @2x (para uso em docs/deck.pptx).

Os SVGs não carregam fontes próprias (a fonte vem do CSS da página), então cada
gráfico é embutido num wrapper HTML que importa fonts.css antes do screenshot.
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(ASSETS, "pptx")
WRAP = os.path.join(HERE, "_wrap_tmp.html")

# arquivo -> cor de fundo do slide onde o gráfico será inserido
CHARTS = {
    "mw_equilibrio.svg":     "#F8F9FA",
    "recolonizacao.svg":     "#F8F9FA",
    "fusao_fissao.svg":      "#F8F9FA",
    "matriz_permeavel.svg":  "#F8F9FA",
    "tenda_fumigacao.svg":   "#F8F9FA",
    "sar_especie_area.svg":  "#FFFFFF",   # dentro de cartão branco
    "antropoceno.svg":       "#FFFFFF",   # dentro de cartão branco
}

FF = ["firefox", "--headless", "-no-remote", "--profile", "/tmp/ffprof",
      "--window-size={w},{h}", "--screenshot={out}", "file://" + WRAP]

def main():
    os.makedirs(OUT, exist_ok=True)
    falhas = []
    for fname, bg in CHARTS.items():
        svg = open(os.path.join(ASSETS, fname), encoding="utf-8").read()
        m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
        w, h = float(m.group(1)), float(m.group(2))
        W, H = int(w * 2), int(h * 2)
        # tamanho explícito no <svg> (o CSS da página não acompanha o wrapper)
        svg2 = re.sub(r'<svg ', f'<svg width="{W}" height="{H}" ', svg, count=1)
        html = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="fonts.css">
<style>
  html, body {{ margin: 0; padding: 0; background: {bg}; }}
  svg {{ display: block; }}
  svg text {{ font-family: 'Inter', sans-serif; }}
  svg text.titulo {{ font-family: 'Montserrat', sans-serif; font-weight: 700; }}
</style></head><body>{svg2}</body></html>"""
        open(WRAP, "w", encoding="utf-8").write(html)
        out = os.path.join(OUT, fname.replace(".svg", ".png"))
        cmd = [c.format(w=W, h=H, out=out) for c in FF]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if not os.path.exists(out) or os.path.getsize(out) < 5000:
            falhas.append(fname)
            print(f"  FALHA {fname}: {r.stderr[-200:]}")
        else:
            print(f"  ok {fname} -> {W}x{H} ({os.path.getsize(out)//1024} KB)")
    if os.path.exists(WRAP):
        os.remove(WRAP)
    if falhas:
        print("falhas:", falhas); sys.exit(1)
    print("rasterização concluída")

if __name__ == "__main__":
    main()
