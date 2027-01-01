"""Desenhos do visual "templo" (aprovado em 01/01/2027): mural facetado, meandro e templo.

Uso (na pasta do repositório):  python -I -B _fonte/templo.py
Grava em img/templo/. Os arquivos ficam no repositório; rodar de novo só se o desenho mudar.
"""
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = AQUI.parent / "img" / "templo"
NS = "http://www.w3.org/2000/svg"


def gravar(nome, view, corpo, extra=""):
    x, y, w, h = view
    (SAIDA / nome).write_text(f'<svg xmlns="{NS}" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}"{extra}>{corpo}</svg>\n',
                              encoding="utf-8", newline="\n")


def mistura(a, b, t):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))


def mural():
    """Malha de triângulos com a luz vindo do alto, no meio."""
    semente = 7

    def acaso():
        nonlocal semente
        semente = semente * 16807 % 2147483647
        return semente / 2147483647

    largura, altura, colunas = 1600, 1200, 12
    lado = largura / colunas
    linhas = int(altura / lado) + 1
    p = [[((x + ((acaso() - .5) * .7 if 0 < x < colunas else 0)) * lado, (y + ((acaso() - .5) * .7 if 0 < y < linhas else 0)) * lado)
          for x in range(colunas + 1)] for y in range(linhas + 1)]
    partes = []

    def tri(a, b, c):
        cx, cy = (a[0] + b[0] + c[0]) / 3 / largura, (a[1] + b[1] + c[1]) / 3 / altura
        luz = max(0.0, 1 - ((cx - .5) ** 2 + (cy * .9) ** 2) ** .5 * 1.35)
        cor = mistura("#0b0715", "#33195f", min(1.0, (acaso() * .6 + .4) * luz))
        d = " ".join(f"{v[0]:.0f},{v[1]:.0f}" for v in (a, b, c))
        partes.append(f'<polygon points="{d}" fill="{cor}" stroke="{cor}"/>')

    for y in range(linhas):
        for x in range(colunas):
            a, b, c, d = p[y][x], p[y][x + 1], p[y + 1][x + 1], p[y + 1][x]
            if acaso() > .5:
                tri(a, b, c), tri(a, c, d)
            else:
                tri(a, b, d), tri(b, c, d)
    gravar("mural.svg", (0, 0, largura, altura), "".join(partes), ' preserveAspectRatio="xMidYMin slice"')


def traco_meandro(x0, y0, quantos, h):
    u = h * 1.6
    return "".join(f"M{x0 + i * u:g} {y0 + h:g}V{y0 + 1:g}h{u * .8:g}v{h * .72 - 1:g}h{-u * .38:g}v{-h * .27:g}" for i in range(quantos))


def meandros():
    for nome, cor in (("meandro.svg", "#7A56C2"), ("meandro-brasa.svg", "#FFB370")):
        gravar(nome, (0, 0, 16, 11), f'<path d="{traco_meandro(0, 0, 1, 10)}" fill="none" stroke="{cor}" stroke-width="1.6"/>')


def templo():
    c = ('<path d="M20 100L220 14V100Z" fill="#33206a"/><path d="M220 14L420 100H220Z" fill="#231249"/>'
         '<path d="M20 100L220 14 420 100Z" fill="none" stroke="#7A56C2" stroke-width="2"/>'
         '<path d="M22 101H418V132H22Z" fill="#170C2E" stroke="#7A56C2" stroke-width="2"/>'
         f'<path d="{traco_meandro(36, 109, 23, 10)}" fill="none" stroke="#7A56C2" stroke-width="1.6"/>')
    for x in (28, 348):
        c += f'<path d="M{x} 133h64v13h-64zM{x - 2} 420h68v16h-68z" fill="#7A56C2"/>'
        c += "".join(f'<path d="M{x + 10 + i * 11} 146h11v274h-11z" fill="{cor}"/>'
                     for i, cor in enumerate(("#A884EB", "#6A45B5", "#4a2d8a", "#2c1857")))
    c += '<path d="M14 436H426V450H14Z" fill="#A884EB"/><path d="M2 450H438V466H2Z" fill="#482B82"/>'
    gravar("templo.svg", (0, 0, 440, 470), c)


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    mural()
    meandros()
    templo()
    for f in sorted(SAIDA.iterdir()):
        print(f.name, f.stat().st_size)


main()
