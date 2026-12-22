"""Gera img/hefesto/bolha.svg: a bolha do Hefesto A (ferreiro de pilos, aprovado em 22/12) para o balao do site.

So le o gerar_hefesto_v1.py (Saidas/Hefesto/v1), sem alterar nada nele. O SVG gerado fica no repositorio,
entao o site nao depende dessa pasta para ser montado. Rodar de novo so se o desenho mudar:
python -I -B _fonte/hefesto_bolha.py [pasta do Hefesto v1]
"""
import importlib.util
import pathlib
import re
import sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
HEF = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(r"D:\Rams\Saidas\Hefesto\v1")
SAIDA = AQUI.parent / "img" / "hefesto" / "bolha.svg"

spec = importlib.util.spec_from_file_location("gerar_hefesto_v1", HEF / "gerar_hefesto_v1.py")
hf = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(HEF))
spec.loader.exec_module(hf)

corpo = hf.bolha_a("calmo", t=0.4, uid="hs")
corpo = re.sub(r'<ellipse cx="5" cy="10"[^>]*filter="url\(#f-blur6\)"/>', "", corpo, count=1)  # sombra vem do CSS
defs = hf.defs()
# Mantem so os defs usados (o gerador traz os da prancha inteira).
usados = set(re.findall(r'url\(#([^)]+)\)', corpo))
mudou = True
while mudou:
    mudou = False
    for m in re.finditer(r'<(radialGradient|linearGradient|filter|clipPath|pattern)\b[^>]*\bid="([^"]+)".*?</\1>', defs, re.S):
        if m.group(2) in usados:
            for r in re.findall(r'(?:url\(#|href="#)([^)"]+)', m.group(0)):
                if r not in usados:
                    usados.add(r)
                    mudou = True
pedacos = [m.group(0) for m in re.finditer(r'<(radialGradient|linearGradient|filter|clipPath|pattern)\b[^>]*\bid="([^"]+)".*?</\1>', defs, re.S)
           if m.group(2) in usados]
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-110 -110 220 220" width="220" height="220">'
       f'<defs>{"".join(pedacos)}</defs>{corpo}</svg>\n')
SAIDA.parent.mkdir(parents=True, exist_ok=True)
SAIDA.write_text(svg, encoding="utf-8", newline="\n")
print(SAIDA, len(svg), "bytes,", len(pedacos), "defs")
