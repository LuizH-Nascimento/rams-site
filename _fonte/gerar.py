"""Gera as páginas do site do RAMS em cada idioma.

Uso (na pasta do repositório):  python -I site/_fonte/gerar.py
Lê site/_fonte/textos/<código>.json e grava:
  pt-BR  -> site/index.html
  outros -> site/<pasta>/index.html
O site continua estático: este script só roda quando um texto muda. Só usa a biblioteca padrão.
"""
import hashlib
import html
import json
import pathlib
import re
import unicodedata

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
# Caminhos de apoio. Cada um vazio = aparece como "Apoio em breve", sem link.
SPONSORS = ""        # ex.: https://github.com/sponsors/<usuário>
KOFI = "https://ko-fi.com/ramsoficial"  # ex.: https://ko-fi.com/<usuário> (o apoio mensal usa <endereço>/tiers)
# Pix: só na página em português. O site monta o código e o QR Code sozinho (js/pix.js), sem serviço de terceiro.
PIX_CHAVE = ""       # chave ALEATÓRIA (formato 123e4567-e89b-12d3-a456-426614174000). CPF, telefone e e-mail são recusados.
PIX_NOME = ""        # nome de quem recebe, como no banco (até 25 letras, sem acento)
PIX_CIDADE = ""      # cidade de quem recebe (até 15 letras, sem acento)
PIX_VALORES = ("5", "10", "25")  # valores sugeridos em reais, além de "outro valor"
# Recebedor dos pedidos de beta (Cloudflare Pages do projeto). Vazio = formulário não aparece.
BETA_URL = "https://rams-oficial.pages.dev/v1/pedido-beta"
# 31/12/2026: o Luiz fechou a beta. True mostra de novo o formulário e os textos de convite.
BETA_ABERTA = False
BETA_FECHADA = json.loads((AQUI / "beta_fechada.json").read_text(encoding="utf-8"))
# E-mail de contato do balão do Hefesto. Vazio = o balão mostra "em breve". Os textos legais (legal.py) citam o mesmo endereço.
CONTATO_EMAIL = "lh24nascimento@gmail.com"


def versao(rel):
    """Carimbo curto do conteúdo do arquivo: o navegador busca de novo sempre que ele muda."""
    return hashlib.sha256((SITE / rel).read_bytes()).hexdigest()[:8]


def e(s):
    return html.escape(s, quote=True)


def hades(r, humor, preguica=False):
    """Hades v7 reto e sem fundo: corpo parado + cada chama numa tira de 10 quadros que o CSS troca em degraus
    (stop motion; ver hades_quadros.py). O fogo anima também com 'reduzir movimento' (decisão do Luiz, 22/12); sem botão de pausa (decisão do Luiz, 23/12)."""
    lz = ' loading="lazy"' if preguica else ""
    def u(rel):
        return f'{r}{rel}?v={versao(rel)}'
    chamas = "".join(
        f'<div class="chama chama-{l}"><img src="{u(f"img/hades/anim/{humor}_chama_{l}.svg")}" alt="" width="960" height="114"{lz}></div>'
        for l in "ed")
    return (f'<div class="hades hades-{humor}"><picture>'
            f'<img class="ram" src="{u(f"img/hades/anim/{humor}_corpo.svg")}" alt="" width="300" height="310"{lz}></picture>{chamas}</div>')


def botao_download(t):
    if not RELEASES:
        return f'<p class="em-breve">{e(t["down_breve"])}</p>'
    return (f'<a class="botao forte" href="{e(RELEASES)}">{e(t["down_btn"])}'
            f'<span class="so-leitor"> {e(t["down_sr"])}</span></a>')


def hefesto(t, r):
    """Balão flutuante do Hefesto: só leva a pessoa ao download, ao beta, ao e-mail, ao apoio e às perguntas.
    Sem IA e sem rede: são links da própria página. Fica escondido até o js/hefesto.js ligar (sem JS, nada some)."""
    def item(href, rotulo, icone):
        return f'<li><a href="{e(href)}" data-icone="{icone}">{e(rotulo)}</a></li>'
    itens = [item("#download", t["hef_baixar"], "baixar")]
    if BETA_URL and BETA_ABERTA:
        itens.append(item("#beta", t["hef_beta"], "beta"))
    if CONTATO_EMAIL:
        itens.append(item("mailto:" + CONTATO_EMAIL, t["hef_email"], "email"))
    else:
        itens.append(f'<li><span class="breve" data-icone="email">{e(t["hef_email_breve"])}</span></li>')
    itens.append(item("#apoie", t["hef_apoiar"], "apoiar"))
    itens.append(item("#perguntas", t["hef_perg"], "perg"))
    bolha = f'{r}img/hefesto/bolha.svg?v={versao("img/hefesto/bolha.svg")}'
    lista = "\n      ".join(itens)
    # quadros do toque (stop motion: tira de 18 desenhos), por cima da bolha parada; o js/hefesto.js só baixa a tira
    # depois que a página carrega, para não pesar a primeira visita
    quadros = (f'<span class="hef-quadros"><img data-src="{r}img/hefesto/toque.svg?v={versao("img/hefesto/toque.svg")}" '
               f'alt="" width="5040" height="280"></span>')
    return f"""<div class="hefesto" hidden>
  <div class="hef-painel" id="hef-painel" role="dialog" aria-labelledby="hef-ola" hidden>
    <button class="hef-fechar" type="button"><span class="so-leitor">{e(t["hef_fechar"])}</span></button>
    <p class="hef-ola" id="hef-ola"><img src="{bolha}" alt="" width="64" height="64">{e(t["hef_ola"])}</p>
    <ul class="hef-lista">
      {lista}
    </ul>
  </div>
  <button class="hef-bolha" type="button" aria-expanded="false" aria-controls="hef-painel">
    <img class="hef-base" src="{bolha}" alt="" width="112" height="112">{quadros}<span class="so-leitor">{e(t["hef_abrir"])}</span>
  </button>
</div>"""


SEP_CAMINHO = "\n          "
SEP_LISTA = "\n        "


def em_breve(t):
    return f'<p class="em-breve">{e(t["apoio_breve"])}</p>'


def link_externo(url, rotulo, sr, classe="botao forte"):
    return (f'<a class="{classe}" href="{e(url)}" target="_blank" rel="noopener">{e(rotulo)}'
            f'<span class="so-leitor"> {e(sr)}</span></a>')


def sem_acento(texto, limite):
    t = unicodedata.normalize("NFD", texto)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Za-z0-9 ]", "", t).strip().upper()[:limite]


def pix_ligado():
    if not PIX_CHAVE:
        return False
    if not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", PIX_CHAVE.strip().lower()):
        raise SystemExit("PIX_CHAVE precisa ser uma chave ALEATÓRIA do Pix. Não use CPF, telefone nem e-mail.")
    if not (sem_acento(PIX_NOME, 25) and sem_acento(PIX_CIDADE, 15)):
        raise SystemExit("Preencha PIX_NOME e PIX_CIDADE, como aparecem no banco.")
    return True


def caminho_pix(r):
    """Só na página em português. Sem chave, aparece como "Apoio em breve"."""
    topo = """<h3>Pix</h3>
          <p>Na hora e sem taxa, de qualquer banco do Brasil.</p>"""
    if not pix_ligado():
        return f"""<li class="caminho pix">
          {topo}
          {em_breve({"apoio_breve": "Apoio em breve"})}
        </li>"""
    chave = PIX_CHAVE.strip().lower()
    opcoes = SEP_CAMINHO.join(
        f'<label><input type="radio" name="pix-valor" value="{v}"{" checked" if i == 1 else ""}> R$ {v}</label>'
        for i, v in enumerate(PIX_VALORES))
    return f"""<li class="caminho pix" data-chave="{e(chave)}" data-nome="{e(sem_acento(PIX_NOME, 25))}" data-cidade="{e(sem_acento(PIX_CIDADE, 15))}">
          {topo}
          <fieldset class="pix-valores">
            <legend>Valor do apoio</legend>
          {opcoes}
          <label><input type="radio" name="pix-valor" value="outro"> Outro valor</label>
          </fieldset>
          <p class="pix-outro" hidden>
            <label for="pix-outro-valor">Outro valor, em reais</label>
            <input id="pix-outro-valor" class="pix-outro-valor" type="text" inputmode="decimal" autocomplete="off" maxlength="9" aria-describedby="pix-outro-dica">
            <span id="pix-outro-dica" class="dica">Em branco, você escolhe o valor no app do banco.</span>
          </p>
          <div class="pix-qr" aria-live="off"></div>
          <button class="botao forte copiar" type="button"
            data-ok="Código copiado. Agora cole no app do seu banco, na opção Pix Copia e Cola."
            data-falha="Não deu para copiar sozinho. Use a chave aleatória abaixo no app do seu banco.">Copiar código Pix</button>
          <p class="estado-copia" role="status" aria-live="polite"></p>
          <p class="pix">Chave aleatória: <span class="chave">{e(chave)}</span></p>
        </li>"""


def bloco_apoio(t, cod, r):
    itens = "\n".join(f"          <li>{e(t[f'apoio_l{i}'])}</li>" for i in range(1, 4))
    caminhos = []
    if cod == "pt-BR":
        caminhos.append(caminho_pix(r))
    if KOFI:
        base = KOFI.rstrip("/")
        # a página principal do Ko-fi pode esconder a caixa de doação; /tiers mostra "uma vez" e "mensal"
        cafe = (f'<p class="botoes">{link_externo(base + "/tiers", t["apoio_cafe_unico"], t["apoio_cafe_sr"])}'
                f'{link_externo(base + "/tiers", t["apoio_cafe_mensal"], t["apoio_cafe_sr"], "botao")}</p>')
    else:
        cafe = em_breve(t)
    caminhos.append(f"""<li class="caminho">
          <h3>{e(t["apoio_cafe_t"])}</h3>
          <p>{e(t["apoio_cafe_p"])}</p>
          {cafe}
        </li>""")
    gh = link_externo(SPONSORS, t["apoio_btn"], t["apoio_sr"]) if SPONSORS else em_breve(t)
    caminhos.append(f"""<li class="caminho dev">
          <h3>GitHub Sponsors</h3>
          <p class="selo-dev">{e(t["apoio_gh_selo"])}</p>
          <p>{e(t["apoio_gh_p"])}</p>
          {gh}
        </li>""")
    return f"""<div class="cartao apoio">
        <p class="destaque">{e(t["apoio_dest"])}</p>
        <p class="apoio-br"><img src="{r}img/bandeiras/br.svg" alt="" width="24" height="16">{e(t["apoio_br"])}</p>
        <p>{e(t["apoio_p"])}</p>
        <ul class="paga" aria-label="{e(t["apoio_l"])}">
{itens}
        </ul>
        <ul class="caminhos" aria-label="{e(t["apoio_cam"])}">
        {SEP_LISTA.join(caminhos)}
        </ul>
        <p class="livre">{e(t["apoio_livre"])}</p>
      </div>"""


def link_doc(t, r, chave, pasta):
    """Link para a política ou os termos (só existem em pt-BR; nas outras línguas avisa isso)."""
    aviso = f' <span class="so-pt">{e(t["doc_pt"])}</span>' if t["doc_pt"] else ""
    return f'<a href="{r}{pasta}/index.html" hreflang="pt-BR">{e(t[chave])}{aviso}</a>'


def leia_docs(t, r):
    return e(t["beta_leia"]).replace("{priv}", link_doc(t, r, "doc_priv", "privacidade")).replace(
        "{termos}", link_doc(t, r, "doc_termos", "termos"))


def rodape_docs(t, r):
    return (f'<nav class="rodape-links" aria-label="{e(t["doc_nav"])}">'
            f'{link_doc(t, r, "doc_priv", "privacidade")}{link_doc(t, r, "doc_termos", "termos")}</nav>')


def origem(url):
    return "/".join(url.split("/")[:3])


def formulario_beta(t, cod):
    if not BETA_ABERTA:
        f = BETA_FECHADA[cod]
        return f"""<div class="cartao" id="beta">
      <h3 id="t-beta">{e(f["t"])}</h3>
      <p>{e(f["p"])}</p>
    </div>"""
    if not BETA_URL:
        return ""
    msgs = " ".join(f'data-{k.replace("_", "-")}="{e(t[k])}"' for k in (
        "beta_e_nome", "beta_e_email", "beta_e_motivo", "beta_e_aceite", "beta_e_dados",
        "beta_e_limite", "beta_e_falha", "beta_e_resumo", "beta_enviando"))
    op = f' <span class="opcional">{e(t["beta_opcional"])}</span>'
    return f"""<form class="cartao beta" id="beta" novalidate aria-labelledby="t-beta" data-url="{e(BETA_URL)}" data-idioma="{cod.split("-")[0].lower()}" {msgs}>
      <h3 id="t-beta">{e(t["beta_t"])}</h3>
      <p>{e(t["beta_p"])}</p>
      <p class="vagas">{e(t["beta_vagas"])}</p>
      <div class="campo">
        <label for="beta-nome">{e(t["beta_nome"])}</label>
        <input id="beta-nome" name="nome" type="text" maxlength="60" autocomplete="name" required aria-describedby="beta-nome-erro">
        <p class="erro" id="beta-nome-erro" hidden></p>
      </div>
      <div class="campo">
        <label for="beta-email">{e(t["beta_email"])}</label>
        <input id="beta-email" name="email" type="email" maxlength="254" autocomplete="email" inputmode="email" required aria-describedby="beta-email-erro">
        <p class="erro" id="beta-email-erro" hidden></p>
      </div>
      <div class="campo">
        <label for="beta-aparelho">{e(t["beta_aparelho"])}{op}</label>
        <input id="beta-aparelho" name="aparelho" type="text" maxlength="80" aria-describedby="beta-aparelho-dica">
        <p class="dica" id="beta-aparelho-dica">{e(t["beta_aparelho_ex"])}</p>
      </div>
      <div class="campo">
        <label for="beta-motivo">{e(t["beta_motivo"])}{op}</label>
        <textarea id="beta-motivo" name="motivo" rows="3" maxlength="500" aria-describedby="beta-motivo-dica beta-motivo-erro"></textarea>
        <p class="dica" id="beta-motivo-dica">{e(t["beta_motivo_ex"])}</p>
        <p class="erro" id="beta-motivo-erro" hidden></p>
      </div>
      <div class="armadilha" aria-hidden="true">
        <label for="beta-site">{e(t["beta_robo"])}</label>
        <input id="beta-site" name="site" type="text" tabindex="-1" autocomplete="off">
      </div>
      <div class="campo aceite">
        <input id="beta-aceite" name="aceite" type="checkbox" required aria-describedby="beta-leia beta-aceite-erro">
        <label for="beta-aceite">{e(t["beta_aceite"])}</label>
        <p class="leia" id="beta-leia">{leia_docs(t, "" if cod == "pt-BR" else "../")}</p>
        <p class="erro" id="beta-aceite-erro" hidden></p>
      </div>
      <button class="botao forte" type="submit">{e(t["beta_btn"])}</button>
      <p class="estado" role="status" aria-live="polite"></p>
      <div class="sucesso" hidden>
        <h3 tabindex="-1">{e(t["beta_ok_t"])}</h3>
        <p>{e(t["beta_ok_p"])}</p>
      </div>
    </form>"""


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
            f'<img class="bandeira" src="{r}img/bandeiras/{bandeira}.svg" alt="" width="24" height="16" loading="lazy">{e(nome)}</a></li>'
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
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; manifest-src 'self'{"; connect-src " + origem(BETA_URL) if BETA_URL else ""}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#1E0E38">
<meta property="og:title" content="{e(t["titulo"])}">
<meta property="og:description" content="{e(t["og"])}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://luizh-nascimento.github.io/rams-site/img/hades/og-1200x630.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Hades · RAMS">
<meta name="twitter:card" content="summary_large_image">
{alternativos}
{AUTO.format(v=versao("js/auto-idioma.js")) if cod == "pt-BR" else ""}<link rel="icon" href="{r}img/hades/favicon.svg?v={versao("img/hades/favicon.svg")}" type="image/svg+xml">
<link rel="icon" href="{r}img/hades/favicon-32.png?v={versao("img/hades/favicon-32.png")}" sizes="32x32" type="image/png">
<link rel="icon" href="{r}img/hades/favicon-16.png?v={versao("img/hades/favicon-16.png")}" sizes="16x16" type="image/png">
<link rel="apple-touch-icon" href="{r}img/hades/apple-touch-icon-180.png?v={versao("img/hades/apple-touch-icon-180.png")}">
<link rel="manifest" href="{r}site.webmanifest?v={versao("site.webmanifest")}">
<link rel="stylesheet" href="{r}css/site.css?v={versao("css/site.css")}">
<script src="{r}js/idioma.js?v={versao("js/idioma.js")}" defer></script>
<script src="{r}js/beta.js?v={versao("js/beta.js")}" defer></script>
<script src="{r}js/animacoes.js?v={versao("js/animacoes.js")}" defer></script>
<script src="{r}js/hefesto.js?v={versao("js/hefesto.js")}" defer></script>{PIXJS.format(v=versao("js/pix.js")) if cod == "pt-BR" and pix_ligado() else ""}
</head>
<body>
<a class="pular" href="#conteudo">{e(t["pular"])}</a>

<header class="topo">
  <a class="marca" href="#inicio" aria-label="{e(t["marca"])}">
    <img src="{r}img/hades/favicon.svg?v={versao("img/hades/favicon.svg")}" alt="" width="40" height="28">
    <span>RAMS</span>
  </a>
  <nav aria-label="{e(t["nav"])}">
    <ul>
      <li><a href="#o-que-e">{e(t["nav_oque"])}</a></li>
      <li><a href="#recursos">{e(t["nav_rec"])}</a></li>
      <li><a href="#perguntas">{e(t["nav_perg"])}</a></li>
      <li><a href="#apoie">{e(t["nav_apoio"])}</a></li>
      <li><a class="nav-baixar" href="#download">{e(t["nav_down"])}</a></li>
    </ul>
  </nav>
  {seletor(t, pasta, cod, sigla, nome, bandeira)}
</header>

<main id="conteudo" tabindex="-1">

  <section class="hero" id="inicio" aria-labelledby="titulo">
    <div class="caverna">
      {hades(r, "calmo")}
    </div>
    {f'<p class="selo"><a href="#beta">{e(BETA_FECHADA[cod]["t"])}</a></p>' if not BETA_ABERTA else f'<p class="selo"><a href="#beta">{e(t["selo"])}</a></p>' if BETA_URL else f'<p class="selo">{e(t["selo"])}</p>'}
    <p class="selo-br"><img src="{r}img/bandeiras/br.svg" alt="" width="24" height="16">{e(t["selo_br"])}</p>
    <h1 id="titulo"><span class="nome">RAMS</span><span class="so-leitor">: </span><span class="lema">{e(t["lema"])}</span></h1>
    <p class="sub">{e(t["sub"])}</p>
    <div class="acoes">
      {f'<a class="botao forte" href="{"#beta" if BETA_URL else "#download"}">{e(t["btn_baixar"])}</a>' if BETA_ABERTA else ""}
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
    <p class="intro">{e(t["porque_intro"])}</p>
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
      <div class="caverna caverna-p">{hades(r, "feito", preguica=True)}</div>
      <div>
        {f'<p class="destaque">{e(t["down_dest"])}</p>' if BETA_ABERTA else ""}
        {f'<p>{e(t["down_p1"])}</p>' if BETA_ABERTA else ""}
        <p>{e(t["down_p2"])}</p>
        {botao_download(t)}
      </div>
    </div>
    {formulario_beta(t, cod)}
  </section>

  <section class="bloco" id="apoie" aria-labelledby="t-apoie">
    <h2 id="t-apoie">{e(t["apoio_t"])}</h2>
    {bloco_apoio(t, cod, r)}
  </section>

</main>

<footer class="rodape">
  {rodape_docs(t, r)}
  <p>{e(t["rodape"])}</p>
</footer>
{hefesto(t, r)}
</body>
</html>
"""


PIXJS = '\n<script src="js/pix.js?v={v}" defer></script>'
# só na página raiz (português): escolhe o idioma antes de desenhar, para não piscar
AUTO = '<script src="js/auto-idioma.js?v={v}"></script>\n'


def script_auto_idioma():
    """Gera js/auto-idioma.js a partir de IDIOMAS, para as duas listas nunca divergirem."""
    mapa = ", ".join(f'"{c}": "{p}"' for c, p, _, _, _ in IDIOMAS)
    return f"""// Gerado por _fonte/gerar.py. Não edite à mão.
// Idioma automático, só na página raiz (português). Sem IP, sem rastreador, sem cookie.
// 1) Se a pessoa já escolheu um idioma no seletor (localStorage), respeita sempre.
// 2) Senão, usa o idioma do navegador (navigator.languages); fora dos 14, inglês.
// As páginas de cada idioma nunca redirecionam: o link de cada uma continua compartilhável e não há laço.
(function () {{
  var PASTAS = {{{mapa}}};
  try {{
    if (navigator.webdriver || /bot|crawl|spider|slurp|preview/i.test(navigator.userAgent)) return;
    var alvo = localStorage.getItem("rams-idioma");
    if (!PASTAS.hasOwnProperty(alvo)) alvo = detectar();
    if (alvo === "pt-BR" || !PASTAS[alvo]) return;
    location.replace(PASTAS[alvo] + "/index.html" + location.hash);
  }} catch (e) {{}}
  function detectar() {{
    var lista = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
    for (var i = 0; i < lista.length; i++) {{
      var l = String(lista[i]).toLowerCase(), base = l.split("-")[0];
      if (base === "pt") return "pt-BR";
      if (base === "zh") return "zh-CN";
      if (base === "in") base = "id";
      for (var c in PASTAS) if (c.toLowerCase() === l || c.split("-")[0].toLowerCase() === base) return c;
    }}
    return "en";
  }}
}})();
"""


def main():
    base = json.loads((AQUI / "textos" / "pt-BR.json").read_text(encoding="utf-8"))
    (SITE / "js" / "auto-idioma.js").write_text(script_auto_idioma(), encoding="utf-8", newline="\n")
    print("ok js/auto-idioma.js")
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
    # mapa para os buscadores: só as páginas públicas (as do beta e o guia são noindex e ficam fora)
    paginas = [p + "/" if p else "" for _, p, _, _, _ in IDIOMAS] + ["privacidade/", "termos/"]
    urls = "".join(f"  <url><loc>https://luizh-nascimento.github.io/rams-site/{p}</loc></url>\n" for p in paginas)
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8", newline="\n")
    # guia do testador: só pt-BR, sem link no menu e fora da busca (noindex)
    import importlib.util
    spec = importlib.util.spec_from_file_location("guia", AQUI / "guia.py")
    guia_mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(guia_mod)
    guia = SITE / "guia-testador" / "index.html"
    guia.parent.mkdir(exist_ok=True)
    guia.write_text(guia_mod.pagina_guia(e, versao), encoding="utf-8", newline="\n")
    print("ok guia-testador/index.html")
    spec = importlib.util.spec_from_file_location("legal", AQUI / "legal.py")
    legal = importlib.util.module_from_spec(spec); spec.loader.exec_module(legal)
    for pasta, fn in (("privacidade", legal.pagina_privacidade), ("termos", legal.pagina_termos)):
        alvo = SITE / pasta / "index.html"
        alvo.parent.mkdir(exist_ok=True)
        alvo.write_text(fn(e, versao), encoding="utf-8", newline="\n")
        print(f"ok {pasta}/index.html")
    # páginas da beta: só pt-BR, por convite, sem link no menu e fora da busca (noindex)
    spec = importlib.util.spec_from_file_location("beta", AQUI / "beta.py")
    beta = importlib.util.module_from_spec(spec); spec.loader.exec_module(beta)
    for pasta, conteudo in beta.paginas(e, versao):
        alvo = SITE / pasta / "index.html"
        alvo.parent.mkdir(exist_ok=True)
        alvo.write_text(conteudo, encoding="utf-8", newline="\n")
        print(f"ok {pasta}/index.html")


if __name__ == "__main__":
    main()
