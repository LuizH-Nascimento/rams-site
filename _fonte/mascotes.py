"""Hades D (fogo animado), placa de ébano e ouro e Hefesto E, aprovados em 01/01/2027.

Uso (na pasta do repositório):  <python com PIL> -I -B _fonte/mascotes.py <python com Playwright>
Só lê D:\\Rams\\Saidas\\Carneiro_Hades\\v10_meio_termo; grava WebP e ícones em img/. Rodar só se o desenho mudar.
"""
import base64
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

SITE = pathlib.Path(__file__).resolve().parent.parent
ARTE = pathlib.Path(r"D:\Rams\Saidas\Carneiro_Hades\v10_meio_termo")
IMG = SITE / "img"
LARG, ALT = 600, 632  # o viewBox do Hades é 380 x 400
FOTOGRAFAR = """
import sys, pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    n = p.chromium.launch()
    for svg, png, w, h in zip(*[iter(sys.argv[1:])] * 4):
        g = n.new_page(viewport={"width": int(w), "height": int(h)})
        corpo = pathlib.Path(svg).read_text(encoding="utf-8").replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)
        g.set_content("<body style='margin:0'>" + corpo)
        g.screenshot(path=png, omit_background=True)
    n.close()
"""


def main():
    navegador = sys.argv[1]
    tmp = pathlib.Path(tempfile.mkdtemp())
    # a placa sozinha: o desenho com fogo menos as faces (o fogo e o carneiro entram quadro a quadro)
    svg = (ARTE / "hades_D_fogo.svg").read_text(encoding="utf-8")
    placa, tiradas = re.subn(r'<path d="M[^"]*Z" fill="[^"]*" stroke="[^"]*" stroke-width="\.3" stroke-linejoin="round"/>', "", svg)
    assert tiradas > 500, tiradas
    (tmp / "placa.svg").write_text(placa, encoding="utf-8")
    hef = (ARTE / "hefesto_E.svg").read_text(encoding="utf-8").replace('viewBox="-70 -50 380 400"', 'viewBox="-40 -30 320 320"')
    (tmp / "hefesto.svg").write_text(hef, encoding="utf-8")
    env = dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=r"D:\Rams\Ferramentas\Estudo\navegadores")
    subprocess.run([navegador, "-I", "-c", FOTOGRAFAR, str(tmp / "placa.svg"), str(tmp / "placa.png"), str(LARG * 2), str(ALT * 2),
                    str(tmp / "hefesto.svg"), str(tmp / "hefesto.png"), "512", "512"], check=True, env=env)

    base = Image.open(tmp / "placa.png").convert("RGBA")
    quadros = json.loads((ARTE / "_quadros.json").read_text(encoding="utf-8"))
    k = LARG * 2 / 380

    def desenha(faces):
        im = base.copy()
        d = ImageDraw.Draw(im)
        for pontos, cor in faces:
            q = [((x + 70) * k, (y + 50) * k) for x, y in pontos]
            d.polygon(q, fill=cor)
            d.line(q + [q[0]], fill=cor, width=2)
        return im.resize((LARG, ALT), Image.LANCZOS)

    (IMG / "templo").mkdir(parents=True, exist_ok=True)
    animado = [desenha(f) for f in quadros[::2]]  # 3 s, 45 desenhos
    animado[0].save(IMG / "templo" / "hades.webp", save_all=True, append_images=animado[1:], duration=67, loop=0,
                    quality=76, method=5, minimize_size=True)
    parado = animado[0]
    parado.resize((300, 316), Image.LANCZOS).save(IMG / "templo" / "hades-parado.webp", quality=84, method=6)
    Image.open(tmp / "hefesto.png").resize((256, 256), Image.LANCZOS).save(IMG / "hefesto" / "hefesto.webp", quality=86, method=6)

    # ícones: o mesmo Hades, quadrado
    corte = parado.crop(parado.getbbox())
    lado = max(corte.size)
    quadrado = Image.new("RGBA", (lado, lado))
    quadrado.paste(corte, ((lado - corte.width) // 2, (lado - corte.height) // 2))

    def icone(n, fundo=None):
        im = quadrado.resize((n, n), Image.LANCZOS)
        if fundo:
            chao = Image.new("RGBA", (n, n), fundo)
            chao.alpha_composite(im)
            im = chao
        return im

    h = IMG / "hades"
    icone(16).save(h / "favicon-16.png")
    icone(32).save(h / "favicon-32.png")
    icone(48).save(h / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    icone(180, "#0B0715").save(h / "apple-touch-icon-180.png")
    icone(192, "#0B0715").save(h / "icon-192.png")
    icone(512, "#0B0715").save(h / "icon-512.png")
    b = io.BytesIO()
    icone(96).save(b, "PNG")
    (h / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><image width="96" height="96" '
                                   f'href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/></svg>\n',
                                   encoding="utf-8", newline="\n")
    for f in (IMG / "templo" / "hades.webp", IMG / "templo" / "hades-parado.webp", IMG / "hefesto" / "hefesto.webp"):
        print(f.name, f.stat().st_size)


main()
