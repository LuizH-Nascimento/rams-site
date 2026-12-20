"""Gera as páginas do site do RAMS em cada idioma.

Uso (na pasta do repositório):  python -I site/_fonte/gerar.py
Lê site/_fonte/textos/<código>.json e grava:
  pt-BR  -> site/index.html
  outros -> site/<pasta>/index.html
O site continua estático: este script só roda quando um texto muda. Só usa a biblioteca padrão.
"""
import html
import json
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
SITE = AQUI.parent

# ordem do seletor: código BCP 47, pasta de saída ("" = raiz), nome no próprio idioma, sigla curta,
# bandeira (arquivo em img/bandeiras; é só enfeite, o nome do idioma é que informa)
IDIOMAS = [
    ("pt-BR", "", "Português (Brasil)", "PT", "br"),
    ("en", "en", "English", "EN", "us"),
    ("es", "es", "Español", "ES", "es"),
    ("fr", "fr", "Français", "FR", "fr"),
    ("de", "de", "Deutsch", "DE", "de"),
    ("it", "it", "Italiano", "IT", "it"),
    ("ru", "ru", "Русский", "RU", "ru"),
    ("tr", "tr", "Türkçe", "TR", "tr"),
    ("ar", "ar", "العربية", "AR", "sa"),
    ("hi", "hi", "हिन्दी", "HI", "in"),
    ("id", "id", "Bahasa Indonesia", "ID", "id"),
    ("ja", "ja", "日本語", "JA", "jp"),
    ("ko", "ko", "한국어", "KO", "kr"),
    ("zh-CN", "zh", "简体中文", "ZH", "cn"),
]
RTL = {"ar"}
# Endereço público das versões. Vazio = mostra "Download em breve" sem link.
RELEASES = ""


def e(s):
    return html.escape(s, quote=True)


def botao_download(t):
    if not RELEASES:
        return f'<p class="em-breve">{e(t["down_breve"])}</p>'
    return (f'<a class="botao forte" href="{e(RELEASES)}">{e(t["down_btn"])}'
            f'<span class="so-leitor"> {e(t["down_sr"])}</span></a>')


def caminho(de_pasta, para_pasta):
    """Link relativo de uma página para outra (funciona também abrindo o arquivo direto)."""
    raiz = "../" if de_pasta else ""
    return raiz + (para_pasta + "/" if para_pasta else "") + "index.html"


def seletor(t, pasta_atual, codigo_atual, sigla_atual, nome_atual, bandeira_atual):
    r = "../" if pasta_atual else ""
    itens = []
    for cod, pasta, nome, _, bandeira in IDIOMAS:
        atual = ' aria-current="page"' if cod == codigo_atual else ""
        itens.append(
            f'<li><a href="{caminho(pasta_atual, pasta)}" lang="{cod}" hreflang="{cod}"{atual}>'
            f'<img class="bandeira" src="{r}img/bandeiras/{bandeira}.svg" alt="" width="24" height="16">{e(nome)}</a></li>'
        )
    return (
        '<details class="idioma">\n'
        f'    <summary><img class="bandeira" src="{r}img/bandeiras/{bandeira_atual}.svg" alt="" width="24" height="16">'
        f'<span class="so-leitor">{e(t["idioma"])}: {e(nome_atual)}</span>'
        f'<span aria-hidden="true">{sigla_atual}</span></summary>\n'
        f'    <ul aria-label="{e(t["idioma"])}">\n      ' + "\n      ".join(itens) + "\n    </ul>\n  </details>"
    )


def lista(t, prefixo, n, campos):
    return [tuple(t[f"{prefixo}{i}_{c}"] for c in campos) for i in range(1, n + 1)]


def pagina(t, cod, pasta, sigla, nome, bandeira):
    r = "../" if pasta else ""
    direcao = ' dir="rtl"' if cod in RTL else ""
    alternativos = "\n".join(
        f'<link rel="alternate" hreflang="{c}" href="{caminho(pasta, p)}">' for c, p, _, _, _ in IDIOMAS
    )
    fluxo = "\n".join(
        f'      <li class="cartao"><span class="passo" aria-hidden="true">{i}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>'
        for i, (a, b) in enumerate(lista(t, "f", 4, ("t", "p")), 1)
    )
    tres = "\n".join(
        f'      <li class="cartao"><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in lista(t, "p", 3, ("t", "p"))
    )
    grade = "\n".join(
        f'      <li class="cartao"><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in lista(t, "r", 10, ("t", "p"))
    )
    faq = "\n".join(
        f'      <details class="cartao">\n        <summary><h3>{e(q)}</h3></summary>\n        <p>{e(a)}</p>\n      </details>'
        for q, a in lista(t, "q", 8, ("q", "a"))
    )
    garantias = "\n".join(f"      <li>{e(t[f'g{i}'])}</li>" for i in range(1, 5))
    return f"""<!DOCTYPE html>
<html lang="{cod}"{direcao}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["titulo"])}</title>
<meta name="description" content="{e(t["descricao"])}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#1E0E38">
<meta property="og:title" content="{e(t["titulo"])}">
<meta property="og:description" content="{e(t["og"])}">
<meta property="og:type" content="website">
{alternativos}
<link rel="icon" href="{r}img/ram-ativo-pequeno.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}css/site.css">
<script src="{r}js/idioma.js" defer></script>
</head>
<body>
<a class="pular" href="#conteudo">{e(t["pular"])}</a>

<header class="topo">
  <a class="marca" href="#inicio" aria-label="{e(t["marca"])}">
    <img src="{r}img/ram-ativo-pequeno.svg" alt="" width="36" height="30">
    <span>RAMS</span>
  </a>
  <nav aria-label="{e(t["nav"])}">
    <ul>
      <li><a href="#o-que-e">{e(t["nav_oque"])}</a></li>
      <li><a href="#recursos">{e(t["nav_rec"])}</a></li>
      <li><a href="#perguntas">{e(t["nav_perg"])}</a></li>
      <li><a class="nav-baixar" href="#download">{e(t["nav_down"])}</a></li>
    </ul>
  </nav>
  {seletor(t, pasta, cod, sigla, nome, bandeira)}
</header>

<main id="conteudo" tabindex="-1">

  <section class="hero" id="inicio" aria-labelledby="titulo">
    <img class="ram" src="{r}img/ram-ativo.svg" alt="">
    <p class="selo">{e(t["selo"])}</p>
    <h1 id="titulo"><span class="nome">RAMS</span><span class="so-leitor">: </span><span class="lema">{e(t["lema"])}</span></h1>
    <p class="sub">{e(t["sub"])}</p>
    <div class="acoes">
      <a class="botao forte" href="#download">{e(t["btn_baixar"])}</a>
      <a class="botao" href="#o-que-e">{e(t["btn_como"])}</a>
    </div>
    <ul class="garantias" aria-label="{e(t["garantias"])}">
{garantias}
    </ul>
  </section>

  <section class="bloco" id="o-que-e" aria-labelledby="t-o-que-e">
    <h2 id="t-o-que-e">{e(t["oque_t"])}</h2>
    <p class="intro">{e(t["oque_intro"])}</p>
    <ol class="fluxo" aria-label="{e(t["fluxo"])}">
{fluxo}
    </ol>
  </section>

  <section class="bloco" id="por-que" aria-labelledby="t-por-que">
    <h2 id="t-por-que">{e(t["porque_t"])}</h2>
    <ul class="tres">
{tres}
    </ul>
  </section>

  <section class="bloco" id="recursos" aria-labelledby="t-recursos">
    <h2 id="t-recursos">{e(t["rec_t"])}</h2>
    <ul class="grade">
{grade}
    </ul>
  </section>

  <section class="bloco" id="perguntas" aria-labelledby="t-perguntas">
    <h2 id="t-perguntas">{e(t["perg_t"])}</h2>
    <div class="faq">
{faq}
    </div>
  </section>

  <section class="bloco" id="download" aria-labelledby="t-download">
    <h2 id="t-download">{e(t["down_t"])}</h2>
    <div class="cartao baixar">
      <img class="ram-p" src="{r}img/ram-ativo.svg" alt="">
      <div>
        <p class="destaque">{e(t["down_dest"])}</p>
        <p>{e(t["down_p1"])}</p>
        <p>{e(t["down_p2"])}</p>
        {botao_download(t)}
      </div>
    </div>
  </section>

</main>

<footer class="rodape">
  <p>{e(t["rodape"])}</p>
</footer>
</body>
</html>
"""


def main():
    base = json.loads((AQUI / "textos" / "pt-BR.json").read_text(encoding="utf-8"))
    for cod, pasta, nome, sigla, bandeira in IDIOMAS:
        t = json.loads((AQUI / "textos" / f"{cod}.json").read_text(encoding="utf-8"))
        faltam = sorted(set(base) - set(t))
        sobram = sorted(set(t) - set(base))
        if faltam or sobram:
            raise SystemExit(f"{cod}: faltam {faltam} sobram {sobram}")
        destino = SITE / pasta / "index.html" if pasta else SITE / "index.html"
        destino.parent.mkdir(exist_ok=True)
        destino.write_text(pagina(t, cod, pasta, sigla, nome, bandeira), encoding="utf-8", newline="\n")
        print(f"ok {cod} -> {destino.relative_to(SITE)}")


if __name__ == "__main__":
    main()
