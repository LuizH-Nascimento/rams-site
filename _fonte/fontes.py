"""Letras dos alfabetos que a Atkinson e a Bricolage não cobrem.

Uso (na pasta do repositório):  python -I _fonte/fontes.py
Rode depois do gerar.py quando um texto desses idiomas mudar: baixa do Google Fonts só os
caracteres que as páginas usam, grava em fontes/ e reescreve o bloco marcado do css/site.css.
Só vai para o Google o texto que já é público no site. Só usa a biblioteca padrão.
"""
import json
import pathlib
import re
import urllib.parse
import urllib.request

SITE = pathlib.Path(__file__).resolve().parent.parent
NAVEGADOR = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")
# idioma -> (letra, pasta dela em google/fonts, pesos)
LETRAS = {
    "ru": ("Golos Text", "golostext", (400, 700)),
    "ja": ("BIZ UDPGothic", "bizudpgothic", (400, 700)),
    "ko": ("IBM Plex Sans KR", "ibmplexsanskr", (400, 700)),
    "zh": ("Noto Sans SC", "notosanssc", (400, 700)),
    "ar": ("Readex Pro", "readexpro", (400, 700)),
    "hi": ("Anek Devanagari", "anekdevanagari", (400, 700)),
}
INICIO, FIM = "/* alfabetos: gerado por _fonte/fontes.py */", "/* alfabetos: fim */"


def caracteres(idioma):
    """Tudo que não é latino nas páginas desse idioma."""
    achados = set()
    for pagina in SITE.rglob("*.html"):
        texto = pagina.read_text(encoding="utf-8")
        if re.search(rf'<html[^>]* lang="{idioma}[-"]', texto):
            achados.update(c for c in texto if ord(c) > 0x24F and not c.isspace())
    return "".join(sorted(achados))


def baixar(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": NAVEGADOR})
    with urllib.request.urlopen(pedido, timeout=60) as resposta:
        return resposta.read()


def main():
    destino = SITE / "fontes"
    regras, cobertos = [INICIO], {}
    for idioma, (nome, pasta, pesos) in LETRAS.items():
        texto = caracteres(idioma)
        if not texto:
            raise SystemExit(f"nenhuma página em {idioma}")
        for peso in pesos:
            consulta = urllib.parse.urlencode({"family": f"{nome}:wght@{peso}", "text": texto})
            css = baixar("https://fonts.googleapis.com/css2?" + consulta).decode("utf-8")
            dados = baixar(re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", css)[1])
            if dados[:4] != b"wOF2":
                raise SystemExit(f"{nome} {peso}: o Google não devolveu woff2")
            arquivo = f"{idioma}-{peso}.woff2"
            (destino / arquivo).write_bytes(dados)
            print(arquivo, len(dados))
            regras.append(f'@font-face {{ font-family: "{nome}"; font-weight: {peso}; font-display: swap; '
                          f'src: url("../fontes/{arquivo}") format("woff2"); }}')
        licenca = baixar(f"https://raw.githubusercontent.com/google/fonts/main/ofl/{pasta}/OFL.txt")
        if b"SIL OPEN FONT LICENSE" not in licenca:
            raise SystemExit(f"{nome}: licença inesperada")
        (destino / f"OFL-{pasta}.txt").write_bytes(licenca.replace(b"\r\n", b"\n"))
        cobertos[idioma] = texto
        # o latino (RAMS, Claude) continua na letra do app; só o resto cai na do idioma
        regras.append(f'html:lang({idioma}) {{ --titulo: "Bricolage Grotesque", "{nome}", system-ui, sans-serif; }}')
        regras.append(f'html:lang({idioma}) body {{ font-family: "Atkinson Hyperlegible Next", "{nome}", system-ui, sans-serif; }}')
    regras.append(FIM)

    folha = SITE / "css" / "site.css"
    css = folha.read_bytes().decode("utf-8")
    fim_de_linha = "\r\n" if "\r\n" in css else "\n"
    css = re.sub(re.escape(INICIO) + ".*?" + re.escape(FIM) + r"\r?\n?", "", css, flags=re.S)
    folha.write_bytes((css.rstrip() + fim_de_linha * 2 + fim_de_linha.join(regras) + fim_de_linha).encode("utf-8"))
    (destino / "alfabetos.json").write_text(json.dumps(cobertos, ensure_ascii=False, indent=1) + "\n",
                                           encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
