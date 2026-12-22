"""Gera img/hefesto/: a bolha do Hefesto A (ferreiro de pilos, aprovado em 22/12) e os quadros do toque.

Só lê o gerar_hefesto_v1.py (Saidas/Hefesto/v1), sem alterar nada nele. Os SVG gerados ficam no repositório,
então o site não depende dessa pasta para ser montado. Rodar de novo só se o desenho mudar:
python -I -B _fonte/hefesto_bolha.py [pasta do Hefesto v1]

- bolha.svg: parado, calmo (viewBox -110..110, o disco com o aro).
- toque_1..4.svg: stop motion do toque, em viewBox maior (-140..140) para caber as faíscas; o CSS sobrepõe
  com a mesma escala do disco. 1 martelo erguido (foco), 2 a martelada com clarão, 3 as faíscas voando,
  4 o sorriso de boas-vindas.
"""
import importlib.util
import pathlib
import re
import sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
HEF = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(r"D:\Rams\Saidas\Hefesto\v1")
PASTA = AQUI.parent / "img" / "hefesto"

spec = importlib.util.spec_from_file_location("gerar_hefesto_v1", HEF / "gerar_hefesto_v1.py")
hf = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(HEF))
spec.loader.exec_module(hf)
SOMBRA = re.compile(r'<ellipse cx="5" cy="10"[^>]*filter="url\(#f-blur6\)"/>')  # a sombra vem do CSS
PADRAO = re.compile(r'<(radialGradient|linearGradient|filter|clipPath|pattern)\b[^>]*\bid="([^"]+)".*?</\1>', re.S)
DEFS = hf.defs()
IMPACTO = (59, 63)  # onde a face do martelo bate na bigorna (gerador)


def salvar(nome, corpo, meia):
    corpo = SOMBRA.sub("", corpo, count=1)
    usados = set(re.findall(r'url\(#([^)]+)\)', corpo))
    mudou = True
    while mudou:
        mudou = False
        for m in PADRAO.finditer(DEFS):
            if m.group(2) in usados:
                for r in re.findall(r'(?:url\(#|href="#)([^)"]+)', m.group(0)):
                    if r not in usados:
                        usados.add(r)
                        mudou = True
    pedacos = [m.group(0) for m in PADRAO.finditer(DEFS) if m.group(2) in usados]
    lado = 2 * meia
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-meia} {-meia} {lado} {lado}" width="{lado}" height="{lado}">'
           f'<defs>{"".join(pedacos)}</defs>{corpo}</svg>\n')
    (PASTA / nome).write_text(svg, encoding="utf-8", newline="\n")
    faltam = [i for i in set(re.findall(r'url\(#([^)]+)\)', svg)) if f'id="{i}"' not in svg]
    assert not faltam, (nome, faltam)
    print(nome, len(svg), "bytes")


def faiscas(u):
    """Faíscas do primeiro golpe do gerador, u segundos depois do impacto."""
    return hf.faiscas_golpe(hf.GOLPES[0] + u, *IMPACTO)


def main():
    PASTA.mkdir(parents=True, exist_ok=True)
    for velho in PASTA.glob("*.svg"):
        velho.unlink()
    salvar("bolha.svg", hf.bolha_a("calmo", t=0.4, uid="hs"), 110)
    salvar("toque_1.svg", hf.bolha_a("foco", t=0.5, uid="t1", theta=hf.T_SOBE, quente=0.8), 140)
    salvar("toque_2.svg", hf.bolha_a("foco", t=0.6, uid="t2", theta=hf.T_RESTO, quente=1.0, dy=2.5, fora=faiscas(0.02)), 140)
    salvar("toque_3.svg", hf.bolha_a("feliz", t=0.7, uid="t3", theta=hf.T_RESTO + 16, quente=0.95, fora=faiscas(0.16)), 140)
    salvar("toque_4.svg", hf.bolha_a("feliz", t=0.8, uid="t4", theta=hf.T_RESTO, quente=0.8), 140)


if __name__ == "__main__":
    main()
