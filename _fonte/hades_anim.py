"""Separa o Hades v7 em corpo e camadas de chama para animar no site sem redesenhar o troféu a cada quadro.

Entrada: img/hades/hades_<humor>.svg (pacote v7, sem alteração).
Saída em img/hades/anim/:
- <humor>_corpo.svg: o troféu sem as duas chamas.
- <humor>_chama_<e|d>_<parte>.svg: cada parte da chama numa imagem parada: halo, l1 (fora) a l4 (núcleo) e brasas.
  Quem anima é o CSS da página, só com transform e opacity, então o navegador só recompõe camadas.
  (Animar por dentro do SVG custou ~135 ms de CPU por segundo sem placa de vídeo, porque o SVG é redesenhado
  a cada quadro; e dentro de <img> o Chromium trata a imagem como "reduzir movimento".)

As chamas são os dois últimos grupos de topo do SVG, por isso tirar e sobrepor dá o mesmo desenho.
Posições usadas no CSS (.chama-e e .chama-d): âncoras 50.96,68.28 e 170.19,55.75 no viewBox -30 -40 300 310,
caixa local da chama x -32..32 e y -54..22 (cabe o brilho do feito e a ponta esticada 12%).
"""

import pathlib
import re

AQUI = pathlib.Path(__file__).resolve().parent
SITE = AQUI.parent
HUMORES = ("calmo", "feito")
ANCORAS = {"e": "translate(50.96,68.28)", "d": "translate(170.19,55.75) scale(-1,1)"}
CAIXA = (-32, -54, 64, 76)

PARTES = ("halo", "l1", "l2", "l3", "l4", "brasas")


def grupo_fecha(t, ini):
    """Índice logo depois do </g> que fecha o <g> aberto em ini."""
    prof, i = 0, ini
    for m in re.compile(r"<g[\s>]|</g>").finditer(t, ini):
        prof += 1 if m.group(0) != "</g>" else -1
        if prof == 0:
            return m.end()
    raise ValueError("grupo sem fim")


def separar(humor):
    t = (SITE / f"img/hades/hades_{humor}.svg").read_text(encoding="utf-8")
    chamas = {}
    for lado, tr in ANCORAS.items():
        ini = t.index(f'<g transform="{tr}"><radialGradient id="h-')
        fim = grupo_fecha(t, ini)
        chamas[lado] = (ini, fim)
    assert chamas["d"][1] == t.rindex("</svg>"), "a chama direita devia ser o último grupo"
    assert chamas["e"][1] == chamas["d"][0], "as chamas deviam estar juntas no fim"
    corpo = t[:chamas["e"][0]] + t[chamas["d"][1]:]
    saidas = {f"{humor}_corpo.svg": corpo}
    for lado, (ini, fim) in chamas.items():
        bloco = t[ini:fim]
        interno = bloco[bloco.index(">") + 1:-len("</g>")]
        # brilho: o gradiente e o círculo do começo
        halo_fim = interno.index("/>", interno.index("<circle")) + 2
        halo, resto = interno[:halo_fim], interno[halo_fim:]
        pecas = re.findall(r'<polygon[^>]*/>|<g opacity="[\d.]+">.*?</g>', resto, re.S)
        assert "".join(pecas) == resto.replace("\n", ""), "sobrou algo na chama"
        xs, ys = [], []
        partes = {k: [] for k in PARTES}
        partes["halo"].append(halo)
        n_camada, y_ant = 1, None
        for p in pecas:
            for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", p.split('points="')[1].split('"')[0]):
                xs.append(float(x)); ys.append(float(y))
            if p.startswith("<g"):
                partes["brasas"].append(p)
                continue
            # As camadas vêm em ordem (fora -> núcleo). Dentro de uma camada o primeiro vértice fica
            # parado (leque) ou sobe (faixa); quando ele volta para perto da base, começou a próxima.
            y1 = float(re.search(r'points="-?[\d.]+,(-?[\d.]+)', p).group(1))
            if y_ant is not None and y1 > y_ant + 0.5:
                n_camada += 1
            y_ant = y1
            partes[f"l{n_camada}"].append(p)
        assert n_camada == 4, (humor, lado, n_camada)
        assert all(partes[k] for k in PARTES), (humor, lado, [k for k in PARTES if not partes[k]])
        x0, y0, w, h = CAIXA
        cx, cy, r = (float(v) for v in re.search(r'cx="(-?[\d.]+)" cy="(-?[\d.]+)" r="([\d.]+)"', halo).groups())
        xs += [cx - r * 1.04, cx + r * 1.04]; ys += [(cy - r) * 1.04, cy + r]
        ys.append(min(ys) * 1.12)
        assert min(xs) > x0 and max(xs) < x0 + w and min(ys) > y0 and max(ys) < y0 + h, (humor, lado, min(xs), max(xs), min(ys), max(ys))
        espelho = ' transform="scale(-1,1)"' if lado == "d" else ""
        cab = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" aria-hidden="true"><g{espelho}>'
        for k in PARTES:
            saidas[f"{humor}_chama_{lado}_{k}.svg"] = cab + "".join(partes[k]) + "</g></svg>\n"
    return saidas


def main():
    destino = SITE / "img/hades/anim"
    destino.mkdir(exist_ok=True)
    for velho in destino.glob("*.svg"):  # sem sobras de versões antigas
        velho.unlink()
    for humor in HUMORES:
        for nome, texto in separar(humor).items():
            (destino / nome).write_text(texto, encoding="utf-8", newline="\n")
            print("ok", nome, len(texto))


if __name__ == "__main__":
    main()
