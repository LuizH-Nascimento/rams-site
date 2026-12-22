"""Hades v7 do site: cabeça reta, sem fundo, e fogo em quadros de stop motion.

Só lê o hades_v7.py do pacote (Saidas/Carneiro_Hades/pacote_v7/fonte), sem alterar nada nele. Os arquivos gerados
ficam no repositório, então o site não depende dessa pasta para ser montado. Rodar de novo só se o desenho mudar:
python -I -B _fonte/hades_quadros.py [pasta fonte do pacote_v7]

Saída em img/hades/anim/:
- <humor>_corpo.svg: tábua, busto e cabeça reta (sem a inclinação de 6 graus do pacote), sem chamas e sem fundo.
- <humor>_parado.svg: o mesmo com as chamas do quadro 0 (para quem pede menos movimento).
- <humor>_chama_<e|d>.svg: tira com QUADROS desenhos da chama lado a lado, um por instante t. O CSS troca de
  quadro em degraus (steps), como stop motion, só com transform: o navegador não redesenha nada.
E atualiza em css/site.css o bloco entre "hades-ancoras:inicio" e "hades-ancoras:fim" (onde cada chama fica).
"""
import importlib.util
import pathlib
import re
import sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
SITE = AQUI.parent
FONTE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(r"D:\Rams\Saidas\Carneiro_Hades\pacote_v7\fonte")
ANIM = SITE / "img" / "hades" / "anim"
VIEW = (-30, -40, 300, 310)       # o mesmo viewBox dos SVG do pacote
ESCALA = 1.5                      # chama média no uso comum (decisão do Luiz, 22/12); a pequena (1.0) fica para dormir e descanso
CAIXA = (-48, -81, 96, 114)       # caixa de um quadro da chama já na ESCALA, com a base em (0, 0)
QUADROS = 10                      # 10 desenhos; o CSS passa um a cada ~120 ms
PASSO = 0.12                      # segundos de "tempo do fogo" entre dois desenhos
HUMORES = {"calmo": "calmo", "feito": "feito"}

sys.path.insert(0, str(FONTE))
spec = importlib.util.spec_from_file_location("hades_v7", FONTE / "hades_v7.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
g = h.g
RETA = (1, 0, 0, 1, 0, 0)         # sem rotate(-6) nem translate(-3): o Hades fica reto


def doc(view, corpo):
    x, y, w, hh = view
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {hh}" width="{w}" height="{hh}">'
            f'{g.defs()}{corpo}</svg>\n')


def enxuto(svg):
    """Tira dos <defs> o que o desenho não usa (o gerador traz os da prancha inteira)."""
    corpo = re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)
    usados = set(re.findall(r'url\(#([^)]+)\)', corpo)) | set(re.findall(r'href="#([^"]+)"', corpo))
    padrao = r'<(radialGradient|linearGradient|filter|clipPath|pattern|symbol)\b[^>]*\bid="([^"]+)".*?</\1>'
    blocos = [(m.group(2), m.group(0)) for d in re.findall(r"<defs>(.*?)</defs>", svg, flags=re.S)
              for m in re.finditer(padrao, d, flags=re.S)]
    mudou = True
    while mudou:
        mudou = False
        for i, b in blocos:
            if i in usados:
                for r in re.findall(r'(?:url\(#|href="#)([^)"]+)', b):
                    if r not in usados:
                        usados.add(r)
                        mudou = True
    manter = "".join(b for i, b in blocos if i in usados)
    sem = re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)
    return sem.replace(">", f"><defs>{manter}</defs>", 1) if manter else sem


def escrever(nome, texto):
    (ANIM / nome).write_text(enxuto(texto), encoding="utf-8", newline="\n")


def main():
    ANIM.mkdir(parents=True, exist_ok=True)
    for velho in ANIM.glob("*.svg"):
        velho.unlink()
    (xe, ye), (xd, yd) = h.ancoras(RETA)
    for humor, estado in HUMORES.items():
        corpo = g.tabua() + g.busto() + h.cabeca(estado, "obsidiana", RETA)
        escrever(f"{humor}_corpo.svg", doc(VIEW, corpo))
        paradas = "".join(f'<g transform="translate({x:.2f},{y:.2f}) scale({ESCALA * sx},{ESCALA})">{h.chama_do_estado(estado, 0.0, sem, f"p{l}")}</g>'
                          for l, (x, y), sem, sx in (("e", (xe, ye), 0.0, 1), ("d", (xd, yd), 0.43, -1)))
        escrever(f"{humor}_parado.svg", doc(VIEW, corpo + paradas))
        cx, cy, cw, ch = CAIXA
        for lado, semente, espelho in (("e", 0.0, f" scale({ESCALA})"), ("d", 0.43, f" scale({-ESCALA},{ESCALA})")):
            quadros = []
            for k in range(QUADROS):
                fogo = h.chama_do_estado(estado, k * PASSO, semente, f"q{lado}{k}")
                quadros.append(f'<g transform="translate({k * cw - cx},{-cy}){espelho}">{fogo}</g>')
            escrever(f"{humor}_chama_{lado}.svg", doc((0, 0, cw * QUADROS, ch), "".join(quadros)))
    # posição de cada chama em % da caixa do Hades (o CSS não aceita estilo dentro do HTML por causa da CSP)
    def pct(v, o, t):
        return f"{(v - o) / t * 100:.3f}%"
    bloco = (f"/* hades-ancoras:inicio (gerado por _fonte/hades_quadros.py) */\n"
             f".chama {{ position: absolute; width: {CAIXA[2] / VIEW[2] * 100:.3f}%; aspect-ratio: {CAIXA[2]} / {CAIXA[3]}; overflow: hidden; }}\n"
             f".chama-e {{ left: {pct(xe + CAIXA[0], VIEW[0], VIEW[2])}; top: {pct(ye + CAIXA[1], VIEW[1], VIEW[3])}; }}\n"
             f".chama-d {{ left: {pct(xd + CAIXA[0], VIEW[0], VIEW[2])}; top: {pct(ye + CAIXA[1], VIEW[1], VIEW[3]) if abs(yd - ye) < 1e-6 else pct(yd + CAIXA[1], VIEW[1], VIEW[3])}; }}\n"
             f".chama img {{ position: absolute; top: 0; left: 0; width: {QUADROS * 100}%; max-width: none; height: 100%; }}\n"
             f"/* hades-ancoras:fim */")
    css = SITE / "css" / "site.css"
    texto = css.read_text(encoding="utf-8")
    novo, n = re.subn(r"/\* hades-ancoras:inicio.*?hades-ancoras:fim \*/", lambda m: bloco, texto, flags=re.S)
    assert n == 1, "marcador hades-ancoras não achado em css/site.css"
    css.write_text(novo, encoding="utf-8", newline="\n")
    print("ancoras", (round(xe, 2), round(ye, 2)), (round(xd, 2), round(yd, 2)))
    for f in sorted(ANIM.glob("*.svg")):
        print(f.name, f.stat().st_size)


if __name__ == "__main__":
    main()
