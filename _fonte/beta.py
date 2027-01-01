"""Páginas da beta do celular (só pt-BR, por convite): condições, privacidade, instalar e perguntas. Chamado por gerar.py.

O texto vem de _fonte/textos/beta/*.md e sai igual na página: aqui só entram a estrutura, os links e o menu.
Quem cuida do texto mexe em D:\\Rams\\Saidas\\Beta\\textos. Para trazer uma mudança de lá e gerar o site de novo:
  python -I _fonte/beta.py [pasta dos textos]
O que ainda diz "[a preencher: ...]" aparece marcado na página, e conferir_beta.py não deixa publicar.
"""
import pathlib
import re
import sys
import unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
TEXTOS = AQUI / "textos" / "beta"
# Versão 3 (30/12): só no PC até o Luiz aprovar. No ar está a versão 2, de textos_cand2. Quem gera a versão 3 é o textos_v3\versao3.py.
ORIGEM = pathlib.Path(r"D:\Rams\Saidas\Beta\textos_v3\pronto")

# arquivo do texto, pasta da página, nome curto no rodapé, descrição para a aba e para quem compartilha
PAGINAS = [
    ("CONDICOES", "beta-condicoes", "Condições de uso", "As condições para testar o RAMS beta no celular."),
    ("PRIVACIDADE", "beta-privacidade", "Privacidade", "O que o RAMS beta guarda no celular, o que usa da internet e como apagar."),
    ("GUIA_INSTALAR", "beta-instalar", "Como instalar", "Do convite à primeira conversa com o Hades, passo a passo e sem depender de imagem."),
    ("PERGUNTAS", "beta-perguntas", "Perguntas", "Respostas curtas sobre o RAMS beta."),
]
# trechos em inglês: o leitor de tela troca a pronúncia
INGLES = ("Manage account", "Delete account")
# endereço escrito sem https:// no texto que também vira link
SEM_HTTPS = ("appdistribution.firebase.google.com",)

MARCA = r"\[a preencher: [^\[\]]+\]"
PECA = re.compile(
    rf"(?P<marca>{MARCA})"
    r"|\[(?P<nome>[^\[\]]+)\]\((?P<alvo>https://[^\s()]+)\)"
    r"|(?P<url>https://[^\s()\[\]]*[^\s()\[\].,;:!?\"'])"
    r"|(?P<email>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)"
    rf"|(?P<site>{'|'.join(map(re.escape, SEM_HTTPS))})"
    rf"|(?P<ingles>{'|'.join(map(re.escape, INGLES))})")


class TextoErrado(Exception):
    """O texto usa algo que esta página não sabe mostrar. Melhor parar do que sumir com um pedaço."""


def ler(texto, nome=""):
    """O texto em blocos: ("h1".."h3", frase), ("p", frase), ("ul" ou "ol", [frases])."""
    blocos, solto, nivel_antes = [], False, 0
    for n, linha in enumerate(texto.replace("\r\n", "\n").split("\n"), 1):
        def errado(motivo):
            raise TextoErrado(f"{nome}, linha {n}: {motivo}: {linha[:60]}")
        if not linha.strip():
            solto = False
            continue
        titulo = re.fullmatch(r"(#{1,3}) (\S.*)", linha)
        item = re.fullmatch(r"(?:-|(\d+)\.) (\S.*)", linha)
        if titulo:
            nivel = len(titulo[1])
            if (nivel == 1) != (not blocos):
                errado("o título principal vem uma vez só, na primeira linha")
            if nivel > nivel_antes + 1:
                errado("título pula um nível")
            blocos.append((f"h{nivel}", titulo[2].strip()))
            solto, nivel_antes = False, nivel
        elif not blocos:
            errado("o texto precisa começar pelo título")
        elif item:
            tipo = "ol" if item[1] else "ul"
            if not (solto and blocos[-1][0] == tipo):
                blocos.append((tipo, []))
            if item[1] and int(item[1]) != len(blocos[-1][1]) + 1:
                errado("a numeração da lista pulou")
            blocos[-1][1].append(item[2].strip())
            solto = True
        elif re.match(r"[#>|*+`<\s]|-{2,}", linha):
            errado("forma de Markdown que a página não mostra")
        elif solto and blocos[-1][0] == "p":
            blocos[-1] = ("p", blocos[-1][1] + " " + linha.strip())
        else:
            blocos.append(("p", linha.strip()))
            solto = True
    return blocos


def frase(e, s):
    """A frase com links, marcas do que falta e trechos em inglês. O que a pessoa lê continua igual."""
    fora, fim = [], 0
    for m in PECA.finditer(s):
        fora.append((None, s[fim:m.start()]))
        fora.append((m.lastgroup, m))
        fim = m.end()
    fora.append((None, s[fim:]))
    html = []
    for tipo, x in fora:
        if tipo is None:
            if re.search(r"[\[\]`]|\*\*", x):
                raise TextoErrado(f"colchete, crase ou negrito que a página não mostra: {x.strip()[:60]}")
            html.append(e(x))
        elif tipo == "marca":
            html.append(f'<mark class="preencher">{e(x[0])}</mark>')
        elif tipo == "alvo":
            html.append(f'<a href="{e(x["alvo"])}">{e(x["nome"])}</a>')
        elif tipo == "url":
            html.append(f'<a href="{e(x[0])}">{e(x[0])}</a>')
        elif tipo == "email":
            html.append(f'<a href="mailto:{e(x[0])}">{e(x[0])}</a>')
        elif tipo == "site":
            html.append(f'<a href="https://{e(x[0])}/">{e(x[0])}</a>')
        else:
            html.append(f'<span lang="en">{e(x[0])}</span>')
    return "".join(html)


def ancora(titulo):
    """Endereço da parte, sem o número: continua o mesmo se a ordem mudar."""
    s = unicodedata.normalize("NFD", re.sub(r"^\d+\.\s*", "", titulo).lower())
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip("-")


def corpo(e, blocos):
    """(abertura, partes, índice): a abertura vem antes do índice; cada parte começa num h2."""
    abertura, partes, indice, usados = [], [], [], {"conteudo", "titulo"}
    for tipo, x in blocos[1:]:
        if tipo in ("h2", "h3"):
            i = ancora(x)
            if not i or i in usados:
                raise TextoErrado(f"dois títulos dariam o mesmo endereço: {x}")
            usados.add(i)
            if tipo == "h2":
                partes.append([])
                indice.append((i, x))
            pedaco = f'<{tipo} id="{i}">{frase(e, x)}</{tipo}>'
        elif tipo == "p":
            pedaco = f"<p>{frase(e, x)}</p>"
        else:
            classe = "passos" if tipo == "ol" else "lista"
            itens = "\n".join(f"      <li>{frase(e, i)}</li>" for i in x)
            pedaco = f'<{tipo} class="{classe}">\n{itens}\n    </{tipo}>'
        (partes[-1] if partes else abertura).append(pedaco)
    return abertura, partes, indice


def link_da_beta(e, pasta, nome, atual):
    aqui = ' aria-current="page"' if atual else ""
    return f'<a href="../{pasta}/index.html"{aqui}>{e(nome)}</a>'


def pagina(e, versao, arquivo, pasta, descricao):
    blocos = ler((TEXTOS / f"{arquivo}.md").read_text(encoding="utf-8"), f"{arquivo}.md")
    titulo = blocos[0][1]
    abertura, partes, indice = corpo(e, blocos)
    itens = "\n".join(f'        <li><a href="#{i}">{e(t)}</a></li>' for i, t in indice)
    secoes = "\n\n".join('  <section class="bloco">\n    ' + "\n    ".join(p) + "\n  </section>" for p in partes)
    comeco = "\n    ".join(abertura)
    menu = "".join(link_da_beta(e, p, nome, p == pasta) for _, p, nome, _ in PAGINAS)

    def u(rel):
        return f"../{rel}?v={versao(rel)}"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#1E0E38">
<link rel="icon" href="{u("img/hades/favicon.svg")}" type="image/svg+xml">
<link rel="icon" href="{u("img/hades/favicon-32.png")}" sizes="32x32" type="image/png">
<link rel="icon" href="{u("img/hades/favicon-16.png")}" sizes="16x16" type="image/png">
<link rel="apple-touch-icon" href="{u("img/hades/apple-touch-icon-180.png")}">
<link rel="stylesheet" href="{u("css/site.css")}">
<link rel="stylesheet" href="{u("css/beta.css")}">
</head>
<body class="guia beta-doc">
<a class="pular" href="#conteudo">Pular para o conteúdo</a>

<header class="topo">
  <a class="marca" href="../index.html" aria-label="RAMS, página inicial">
    <img src="{u("img/hades/favicon.svg")}" alt="" width="40" height="28">
    <span>RAMS</span>
  </a>
</header>

<main id="conteudo" tabindex="-1">
  <div class="bloco guia-topo">
    <h1 id="titulo">{e(titulo)}</h1>
    {comeco}
    <nav aria-label="Partes desta página">
      <ol class="indice">
{itens}
      </ol>
    </nav>
  </div>

{secoes}
</main>

<footer class="rodape">
  <nav class="rodape-links" aria-label="Páginas da beta">{menu}</nav>
  <p>RAMS, da Ram’s Studio. Versão de testes, em desenvolvimento.</p>
</footer>
</body>
</html>
"""


def paginas(e, versao):
    """(pasta, html) de cada página da beta."""
    return [(pasta, pagina(e, versao, arquivo, pasta, descricao)) for arquivo, pasta, _, descricao in PAGINAS]


def trazer(origem):
    """Copia os textos de quem cuida deles, sem mudar uma letra (só garante o fim de linha LF)."""
    TEXTOS.mkdir(parents=True, exist_ok=True)
    for arquivo, *_ in PAGINAS:
        texto = (origem / f"{arquivo}.md").read_text(encoding="utf-8")
        ler(texto, f"{arquivo}.md")  # confere antes de gravar
        (TEXTOS / f"{arquivo}.md").write_text(texto, encoding="utf-8", newline="\n")
        print(f"texto {arquivo}.md")


if __name__ == "__main__":
    import importlib.util
    try:
        trazer(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ORIGEM)
    except TextoErrado as erro:
        sys.exit(f"Parei: {erro}")
    spec = importlib.util.spec_from_file_location("gerar", AQUI / "gerar.py")
    gerar = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gerar)
    gerar.main()
