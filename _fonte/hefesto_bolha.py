"""Gera img/hefesto/: a bolha do Hefesto A (ferreiro de pilos, aprovado em 22/12) e os quadros do toque.

Só lê o gerar_hefesto_v1.py (Saidas/Hefesto/v1), sem alterar nada nele. Os SVG gerados ficam no repositório,
então o site não depende dessa pasta para ser montado. Rodar de novo só se o desenho mudar:
python -I -B _fonte/hefesto_bolha.py [pasta do Hefesto v1]

- bolha.svg: parado, calmo (viewBox -110..110, o disco com o aro).
- toque.svg: tira com QUADROS desenhos do toque (stop motion de 1,5 s), em viewBox maior (-140..140 cada) para
  caber as faíscas; o CSS troca em degraus. Ergue o martelo (foco), bate com clarão e faíscas, quica, abre o olho de
  boas-vindas, pisca e volta ao calmo (o último quadro é igual à bolha parada).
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


def salvar(nome, corpo, meia, largura=None):
    corpo = SOMBRA.sub("", corpo)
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
    larg = largura or lado
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-meia} {-meia} {larg} {lado}" width="{larg}" height="{lado}">'
           f'<defs>{"".join(pedacos)}</defs>{corpo}</svg>\n')
    (PASTA / nome).write_text(svg, encoding="utf-8", newline="\n")
    faltam = [i for i in set(re.findall(r'url\(#([^)]+)\)', svg)) if f'id="{i}"' not in svg]
    assert not faltam, (nome, faltam)
    print(nome, len(svg), "bytes")


def faiscas(u):
    """Faíscas do primeiro golpe do gerador, u segundos depois do impacto."""
    return hf.faiscas_golpe(hf.GOLPES[0] + u, *IMPACTO)


QUADROS = 18
DURACAO = 1.5
IMPACTO_T = 0.33


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def quadro(t, uid):
    """Um instante do toque: martelo, expressão, faíscas e o tranco do golpe."""
    R, S = hf.T_RESTO, hf.T_SOBE
    if t < 0.25:
        theta = R + (S - R) * suave(t / 0.25)
    elif t < IMPACTO_T:
        f = (t - 0.25) / (IMPACTO_T - 0.25)
        theta = S + (R - S) * f * f          # o golpe acelera
    elif t < 0.5:
        theta = R + 16 * suave(1 - abs((t - 0.42) / 0.08))  # quica
    else:
        theta = R
    if t < 0.06 or t >= 1.36:
        exp = "calmo"
    elif t < 0.45:
        exp = "foco"
    elif 1.1 <= t < 1.2:
        exp = "fechado"                       # piscada antes de voltar
    else:
        exp = "atento"                        # olho aberto e simpático (Luiz, 22/12; o arco "feliz" foi rejeitado)
    u = t - IMPACTO_T
    dy = 2.5 * (1 - u / 0.18) if 0 <= u < 0.18 else 0.0
    quente = 1.0 if 0 <= u < 0.25 else 0.8
    fora = faiscas(u) if 0 <= u < 0.56 else ""  # em 0.57 o gerador já solta as do segundo golpe
    return hf.bolha_a(exp, t=0.4 + t, uid=uid, theta=theta, quente=quente, dy=dy, fora=fora)


def main():
    PASTA.mkdir(parents=True, exist_ok=True)
    for velho in PASTA.glob("*.svg"):
        velho.unlink()
    salvar("bolha.svg", hf.bolha_a("calmo", t=0.4, uid="hs"), 110)
    # cada quadro recortado na sua caixa, para faísca de um não vazar no vizinho da tira
    tira = ['<clipPath id="caixa-q"><rect x="-140" y="-140" width="280" height="280"/></clipPath>']
    for k in range(QUADROS):
        t = k * DURACAO / QUADROS if k < QUADROS - 1 else DURACAO
        tira.append(f'<g transform="translate({k * 280},0)"><g clip-path="url(#caixa-q)">{quadro(t, f"t{k}")}</g></g>')
    salvar("toque.svg", "".join(tira), 140, largura=280 * QUADROS)


if __name__ == "__main__":
    main()
