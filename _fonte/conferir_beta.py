"""Confere as páginas da beta, o arquivo da trava e o repositório. Só usa a biblioteca padrão e o git.

  python -I _fonte/conferir_beta.py            roda os testes
  python -I _fonte/conferir_beta.py publicar   roda os testes e barra enquanto sobrar algo "a preencher"

Rode antes de cada envio ao GitHub. O repositório é público: uma chave enviada já vazou, mesmo que alguém apague depois.
"""
import base64
import html
import importlib.util
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
SITE = AQUI.parent
NO_AR = "https://luizh-nascimento.github.io/rams-site/"  # um link para o próprio site também tem de achar a página aqui


def modulo(nome):
    spec = importlib.util.spec_from_file_location(nome, AQUI / f"{nome}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


gerar, beta = modulo("gerar"), modulo("beta")


# ---------- o que a pessoa encontra na página ----------

class Leitor(HTMLParser):
    """A página na ordem em que o leitor de tela passa: blocos de texto, títulos, links e marcas."""
    BLOCOS = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "title"}
    SEM_FIM = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self, fonte):
        super().__init__(convert_charrefs=True)
        self.pilha, self.blocos, self.links, self.ids, self.marcas, self.ingles = [], [], [], [], [], []
        self.imagens_no_texto, self.embutidos, self.atributos = [], [], []
        self.feed(fonte)
        self.close()

    def dentro(self, tag):
        return any(t == tag for t, _ in self.pilha)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.atributos += [v for v in a.values() if v]
        if "id" in a:
            self.ids.append(a["id"])
        if tag in ("script", "style") or "style" in a or any(n.startswith("on") for n in a):
            self.embutidos.append(tag)
        if tag in ("img", "picture", "svg", "video", "canvas", "object", "iframe") and self.dentro("main"):
            self.imagens_no_texto.append(tag)
        if tag in self.BLOCOS:
            onde = "indice" if self.dentro("nav") else "texto" if self.dentro("main") else "fora"
            self.blocos.append([tag, "", onde, "ol" if self.pilha and self.pilha[-1][0] == "ol" else ""])
        if tag == "a":
            self.links.append([a.get("href", ""), ""])
        if tag == "mark":
            self.marcas.append("")
        if a.get("lang") == "en":
            self.ingles.append("")
        if tag not in self.SEM_FIM:
            self.pilha.append((tag, a))

    def handle_endtag(self, tag):
        assert self.pilha and self.pilha[-1][0] == tag, f"etiqueta fora de ordem: {tag}"
        self.pilha.pop()

    def handle_data(self, texto):
        if any(t in self.BLOCOS for t, _ in self.pilha):
            self.blocos[-1][1] += texto
        if self.dentro("a"):
            self.links[-1][1] += texto
        if self.dentro("mark"):
            self.marcas[-1] += texto
        if any(a.get("lang") == "en" for _, a in self.pilha):
            self.ingles[-1] += texto

    def texto(self):
        return [t.strip() for _, t, onde, _ in self.blocos if onde == "texto"]

    def titulos(self):
        return [(int(tag[1]), t.strip()) for tag, t, _, _ in self.blocos if re.fullmatch(r"h[1-6]", tag)]


def linhas_do_texto(md):
    """As frases do arquivo de texto, sem os sinais de título e de lista. De propósito, não usa o leitor do beta.py."""
    fora = []
    for linha in md.splitlines():
        linha = re.sub(r"^(#+|-|\d+\.) ", "", linha.strip())
        if linha:
            fora.append(re.sub(r"\[([^\[\]]+)\]\(https://[^)]+\)", r"\1", linha))
    return fora


# ---------- o que falta preencher ----------

FALTA = re.compile(r"\[[^\[\]]*preencher[^\[\]]*\]|a\s+preencher", re.I)
VAZIO = re.compile(r"[\s:]\.(?=\s|$)")
PUBLICADOS = {".html", ".txt", ".js", ".webmanifest", ".json", ".xml"}


def publicados(site=SITE):
    """O que vai ao ar: tudo, menos as pastas que o GitHub Pages não publica (começam com _ ou .)."""
    for f in sorted(site.rglob("*")):
        rel = f.relative_to(site)
        if f.is_file() and f.suffix in PUBLICADOS and not any(p[0] in "_." for p in rel.parts):
            yield rel.as_posix(), f.read_text(encoding="utf-8")


def faltas_em(nome, fonte):
    """O que falta numa página: marca "a preencher" no texto ou num atributo, e campo que ficou em branco."""
    if not nome.endswith(".html"):
        return [m[0] for m in FALTA.finditer(fonte)]
    pag = Leitor(fonte)
    textos = [t for _, t, _, _ in pag.blocos] + pag.atributos
    achadas = [m[0] for t in textos for m in FALTA.finditer(t)]
    if not achadas and FALTA.search(html.unescape(re.sub(r"<[^>]*>", "", fonte))):
        achadas = ["[a preencher, fora de parágrafo, título ou lista]"]
    return achadas + [f"campo vazio: {t.strip()}" for _, t, _, _ in pag.blocos if VAZIO.search(t)]


def pendencias(paginas):
    """{o que falta: [páginas]}"""
    fora = {}
    for nome, fonte in paginas:
        for falta in faltas_em(nome, fonte):
            fora.setdefault(re.sub(r"\s+", " ", falta), []).append(nome.removesuffix("/index.html"))
    return fora


# ---------- chaves que não podem entrar ----------

ARQUIVO_DE_CHAVE = re.compile(
    r"\.(pem|key|jks|keystore|bks|p12|pfx|p8|der|ppk|gpg|asc)$"
    r"|(^|/)(id_(rsa|dsa|ecdsa|ed25519)(\.pub)?|local\.json|\.env(\.[^/]*)?|google-services\.json|[^/]*credentials?\.json)$", re.I)
CABECALHO = re.compile(
    rb"-----BEGIN [A-Z0-9 ]*(PRIVATE KEY|PUBLIC KEY|CERTIFICATE)|PuTTY-User-Key-File-\d"
    rb"|(ssh-(rsa|ed25519|dss)|ecdsa-sha2-nistp\d+) AAAA")
SENHA_DE_SERVICO = re.compile(
    rb"gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}|AIza[0-9A-Za-z_-]{35}|(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{32,}"
    rb"|(?<![A-Z0-9])AKIA[0-9A-Z]{16}(?![A-Z0-9])|xox[abprs]-[A-Za-z0-9-]{10,}|hf_[A-Za-z0-9]{30,}")
# o que toda chave tem por dentro; em pedaços, para este arquivo não acusar a si mesmo
MIOLO = [bytes.fromhex(a + b) for a, b in (
    ("2a86", "48ce3d"),            # curva elíptica, a família da chave da trava
    ("2a864886", "f70d010101"),    # RSA
    ("020100", "0282010100"),      # RSA de 2048 no formato antigo
    ("020100", "0282020100"),      # RSA de 4096 no formato antigo
    ("300506", "032b6570"),        # Ed25519
    ("2a864886", "f70d010701"),    # PKCS#12
)] + [b"openssh-key" + b"-v1"]
MIOLO_HEX = re.compile(b"|".join(m.hex().encode() for m in MIOLO), re.I)
BASE64 = re.compile(rb"[A-Za-z0-9+/_-]{40,}")


def chave_em(nome, dados):
    """Por que este arquivo parece uma chave, ou None. Vale para chave privada, pública e senha de serviço."""
    if ARQUIVO_DE_CHAVE.search(nome):
        return "nome de arquivo de chave"
    if CABECALHO.search(dados):
        return "cabeçalho de chave"
    if SENHA_DE_SERVICO.search(dados):
        return "senha de serviço"
    if dados[:4] in (b"\xfe\xed\xfe\xed", b"\xce\xce\xce\xce") or any(m in dados for m in MIOLO) or MIOLO_HEX.search(dados):
        return "chave em formato binário ou hexadecimal"
    for trecho in BASE64.findall(dados) + BASE64.findall(re.sub(rb"\s+", b"", dados)):
        trecho = trecho.replace(b"-", b"+").replace(b"_", b"/")
        for k in range(4):
            parte = trecho[k:]
            cru = base64.b64decode(parte[:len(parte) // 4 * 4])
            if any(m in cru for m in MIOLO):
                return "chave em base64, sem cabeçalho"
    return None


def git(raiz, *args, entrada=None):
    return subprocess.run(["git", "-C", str(raiz), *args], input=entrada, capture_output=True, check=True).stdout


def tudo_que_entrou(raiz=SITE):
    """(nome, bytes) da pasta de hoje, do que está separado para commit e de cada versão guardada na história da branch."""
    if git(raiz, "rev-parse", "--is-shallow-repository").strip() == b"true":
        raise AssertionError("a cópia do repositório veio sem a história: baixe completa para procurar chaves")
    topo = pathlib.Path(git(raiz, "rev-parse", "--show-toplevel").decode("utf-8").strip())
    for nome in git(topo, "ls-files", "-z", "-co", "--exclude-standard").decode("utf-8").split("\0"):
        if nome and (topo / nome).is_file():
            yield nome, (topo / nome).read_bytes()
    nomes = {}
    for linha in git(topo, "-c", "core.quotepath=off", "ls-files", "-s").decode("utf-8").splitlines():
        dados, nome = linha.split("\t", 1)
        nomes[dados.split()[1]] = nome
    if subprocess.run(["git", "-C", str(topo), "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode == 0:
        yield "mensagens dos commits", git(topo, "log", "--format=%B", "HEAD")
        for linha in git(topo, "rev-list", "--objects", "HEAD").decode("utf-8").splitlines():
            codigo, _, nome = linha.partition(" ")
            if nome:
                nomes.setdefault(codigo, nome)
    saida, i = git(topo, "cat-file", "--batch", entrada="\n".join(nomes).encode() + b"\n"), 0
    while i < len(saida):
        fim = saida.index(b"\n", i)
        codigo, tipo, tamanho = saida[i:fim].decode().split()
        i = fim + 1 + int(tamanho)
        if tipo == "blob":
            yield f"{nomes[codigo]} (na história)", saida[fim + 1:i]
        i += 1


def chaves_no_repositorio(raiz=SITE):
    """{nome: motivo}. O nome vem sem o aviso "(na história)" na hora de olhar a extensão."""
    fora = {}
    for nome, dados in tudo_que_entrou(raiz):
        motivo = chave_em(nome.removesuffix(" (na história)"), dados)
        if motivo:
            fora[nome] = motivo
    return fora


# ---------- o programa da trava, que fica no projeto do app ----------

def programa_da_trava():
    """O trava.py: o caminho em TRAVA_PY ou o mais novo do laboratório. None fora desta máquina."""
    if os.environ.get("TRAVA_PY"):
        return pathlib.Path(os.environ["TRAVA_PY"])
    achados = pathlib.Path(r"D:\Rams\Lab").glob("*/apps/mobile/tools/trava/trava.py")
    return max(achados, key=lambda f: f.stat().st_mtime, default=None)


# ---------- testes ----------

class Paginas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.todas = []
        for arquivo, pasta, *_ in beta.PAGINAS:
            fonte = (SITE / pasta / "index.html").read_text(encoding="utf-8")
            cls.todas.append((pasta, (beta.TEXTOS / f"{arquivo}.md").read_text(encoding="utf-8"), fonte, Leitor(fonte)))

    def test_o_texto_e_igual_ao_original(self):
        for pasta, md, _, pag in self.todas:
            with self.subTest(pagina=pasta):
                self.assertEqual(pag.texto(), linhas_do_texto(md))

    def test_a_pagina_esta_em_dia_com_o_texto(self):
        for pasta, conteudo in beta.paginas(gerar.e, gerar.versao):
            with self.subTest(pagina=pasta):
                self.assertEqual((SITE / pasta / "index.html").read_text(encoding="utf-8"), conteudo, "rode python -I _fonte/gerar.py")

    def test_o_texto_guardado_e_o_de_quem_cuida_dele(self):
        if not beta.ORIGEM.is_dir():
            self.skipTest("a pasta de origem dos textos só existe na máquina do RAMS")
        for arquivo, *_ in beta.PAGINAS:
            with self.subTest(texto=arquivo):
                self.assertEqual((beta.TEXTOS / f"{arquivo}.md").read_text(encoding="utf-8"),
                                 (beta.ORIGEM / f"{arquivo}.md").read_text(encoding="utf-8"), "rode python -I _fonte/beta.py")

    def test_titulos_de_verdade_e_sem_pular_nivel(self):
        for pasta, md, fonte, pag in self.todas:
            with self.subTest(pagina=pasta):
                niveis = [n for n, _ in pag.titulos()]
                self.assertEqual((niveis[0], niveis.count(1)), (1, 1), "um título principal só, antes dos outros")
                self.assertTrue(all(b <= a + 1 for a, b in zip(niveis, niveis[1:])), niveis)
                self.assertEqual(pag.titulos(), [(len(m[1]), m[2]) for m in re.finditer(r"^(#+) (.+)$", md, re.M)])
                self.assertIn('<html lang="pt-BR">', fonte)

    def test_listas_numeradas_sao_listas_numeradas(self):
        for pasta, md, _, pag in self.todas:
            with self.subTest(pagina=pasta):
                self.assertEqual([t.strip() for _, t, onde, lista in pag.blocos if lista == "ol" and onde == "texto"],
                                 re.findall(r"^\d+\. (.+)$", md, re.M))

    def test_nada_depende_de_imagem_nem_de_script(self):
        for pasta, _, _, pag in self.todas:
            with self.subTest(pagina=pasta):
                self.assertEqual((pag.imagens_no_texto, pag.embutidos), ([], []))

    def test_o_que_falta_esta_marcado(self):
        for pasta, md, _, pag in self.todas:
            with self.subTest(pagina=pasta):
                self.assertEqual(pag.marcas, re.findall(beta.MARCA, md))

    def test_trechos_em_ingles_trocam_a_pronuncia(self):
        for pasta, md, _, pag in self.todas:
            with self.subTest(pagina=pasta):
                self.assertEqual(sorted(pag.ingles), sorted(t for t in beta.INGLES for _ in range(md.count(t))))

    def test_links_levam_a_algum_lugar(self):
        for pasta, _, _, pag in self.todas:
            with self.subTest(pagina=pasta):
                self.assertEqual(len(pag.ids), len(set(pag.ids)), "endereço repetido na página")
                for destino, nome in pag.links:
                    self.assertTrue(nome.strip(), f"link sem nome: {destino}")
                    if destino.startswith(NO_AR):
                        destino = "../" + destino.removeprefix(NO_AR) + ("index.html" if destino.endswith("/") else "")
                    if destino.startswith("#"):
                        self.assertIn(destino[1:], pag.ids)
                    elif not re.match(r"(https://|mailto:)", destino):
                        self.assertTrue((SITE / pasta / destino.partition("#")[0]).resolve().is_file(), destino)
        abas = [next(t for tag, t, _, _ in pag.blocos if tag == "title") for *_, pag in self.todas]
        self.assertEqual(len(set(abas)), len(abas), "cada página tem o seu título na aba")

    def test_o_gerador_para_em_vez_de_sumir_com_um_pedaco(self):
        for ruim in ("sem título", "# A\n\n### pulou", "# A\n\n# B", "# A\n\n1. um\n3. três", "# A\n\n> citação", "# A\n\n#### fundo"):
            with self.assertRaises(beta.TextoErrado, msg=ruim):
                beta.ler(ruim)
        for ruim in ("um **negrito**", "um [colchete] solto", "um `código`"):
            with self.assertRaises(beta.TextoErrado, msg=ruim):
                beta.frase(gerar.e, ruim)

    def test_o_que_for_preenchido_vira_link(self):
        f = lambda s: beta.frase(gerar.e, s)
        self.assertEqual(f("Contato: rams@exemplo.com."), 'Contato: <a href="mailto:rams@exemplo.com">rams@exemplo.com</a>.')
        self.assertEqual(f("Abra https://exemplo.com/i/a1."), 'Abra <a href="https://exemplo.com/i/a1">https://exemplo.com/i/a1</a>.')
        self.assertEqual(f("Abra o [link do convite](https://exemplo.com/i/a1)."), 'Abra o <a href="https://exemplo.com/i/a1">link do convite</a>.')


class Publicar(unittest.TestCase):
    """A barreira: enquanto sobrar algo "a preencher", publicar falha."""

    def test_marca_esquecida_barra(self):
        for ruim in ("<p>Responsável: [a preencher: nome completo].</p>", "<p>[A  PREENCHER]</p>", "<p>a&nbsp;preencher</p>",
                     '<p>a <b>preencher</b></p>', '<meta name="description" content="[a preencher: texto]">', "<p>Contato: .</p>", "<li>Pare e escreva para . Obrigado.</li>",
                     "<div>a preencher</div>"):
            self.assertTrue(pendencias([("x/index.html", ruim)]), ruim)
        self.assertTrue(pendencias([("trava/beta.txt", "aviso: [a preencher: aviso]")]))

    def test_pagina_completa_passa(self):
        self.assertEqual(pendencias([("x/index.html", "<p>Contato: rams@exemplo.com.</p><p>Se der errado:</p><p>Preencha o seu nome.</p>")]), {})

    def test_acha_todas_as_marcas_dos_textos(self):
        marcas = [m for arquivo, *_ in beta.PAGINAS for m in re.findall(beta.MARCA, (beta.TEXTOS / f"{arquivo}.md").read_text(encoding="utf-8"))]
        achadas = pendencias(publicados())
        self.assertEqual(sum(len(p) for p in achadas.values()), len(marcas))
        self.assertEqual(set(achadas), set(marcas))


class Trava(unittest.TestCase):
    ARQUIVO = SITE / "trava" / "beta.txt"

    def test_formato(self):
        dados = self.ARQUIVO.read_bytes()
        self.assertNotIn(b"\r", dados)
        self.assertLessEqual(len(dados), 4096)
        self.assertRegex(dados.decode("utf-8"), r"\ARAMS-TRAVA-1\ncanal: beta\nnumero: [1-9]\d*\nminima: [1-9]\d*\naviso: .{1,300}\nassinatura: [A-Za-z0-9+/]+=*\n\Z")

    def test_assinatura_conferida_pelo_programa(self):
        programa = programa_da_trava()
        if programa is None:
            self.skipTest("o trava.py fica no projeto do app; a assinatura só é conferida na máquina do RAMS")

        def conferir(arquivo):
            return subprocess.run([sys.executable, "-I", "-B", str(programa), "conferir", str(arquivo)], capture_output=True).returncode
        self.assertEqual(conferir(self.ARQUIVO), 0)
        with tempfile.TemporaryDirectory() as d:
            mexido = pathlib.Path(d) / "beta.txt"
            mexido.write_text(re.sub(r"minima: \d+", "minima: 999", self.ARQUIVO.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
            self.assertNotEqual(conferir(mexido), 0, "o programa aceitou um arquivo mexido")


def chave_falsa(antiga=False):
    """Só o formato de uma chave EC, com o miolo sorteado: não abre nada."""
    if antiga:
        return (bytes.fromhex("30770201010420") + os.urandom(32) + bytes.fromhex("a00a06082a86" + "48ce3d030107a14403420004") + os.urandom(64))
    return (bytes.fromhex("308187020100301306072a86" + "48ce3d020106082a86" + "48ce3d030107046d306b0201010420") + os.urandom(32)
            + bytes.fromhex("a14403420004") + os.urandom(64))


class Chaves(unittest.TestCase):
    def test_nenhuma_chave_no_repositorio(self):
        self.assertEqual(chaves_no_repositorio(), {})

    def test_reconhece_chaves(self):
        der = chave_falsa()
        b64, velha = base64.b64encode(der), base64.b64encode(chave_falsa(antiga=True))
        casos = {
            "com cabeçalho": ("a.txt", b"-----BEGIN " + b"PRIVATE KEY-----\n" + base64.encodebytes(der)),
            "só o miolo, dentro de uma página": ("a.html", b'<p data-x="' + b64 + b'">oi</p>'),
            "em linhas, sem cabeçalho": ("a.txt", b"\n".join(b64[i:i + 64] for i in range(0, len(b64), 64))),
            "formato antigo, em linhas curtas": ("a.txt", b"\n".join(velha[i:i + 20] for i in range(0, len(velha), 20))),
            "RSA antiga, sem cabeçalho": ("a.txt", base64.b64encode(bytes.fromhex("308204a4020100" + "0282010100") + os.urandom(1180))),
            "base64 de endereço": ("a.js", base64.urlsafe_b64encode(der)),
            "binária com nome inocente": ("foto.png", b"\x89PNG" + der),
            "hexadecimal": ("a.txt", der.hex().encode()),
            "só pelo nome": ("trava-beta-privada.pem", b""),
            "config da máquina": ("local.json", b"{}"),
            "senha do GitHub": ("a.yml", b"token: ghp" + b"_" + b"a1B2" * 9),
        }
        for caso, (nome, dados) in casos.items():
            with self.subTest(caso=caso):
                self.assertIsNotNone(chave_em(nome, dados))

    def test_nao_acusa_o_que_e_publico(self):
        for nome, dados in (("trava/beta.txt", Trava.ARQUIVO.read_bytes()), ("css/site.css", (SITE / "css" / "site.css").read_bytes()),
                            ("a.html", b'<img src="data:image/png;base64,' + base64.b64encode(os.urandom(3000)) + b'">')):
            self.assertIsNone(chave_em(nome, dados), nome)

    def test_acha_chave_apagada_e_chave_ainda_nao_salva(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = pathlib.Path(d)

            def salvar(mensagem):
                git(raiz, "add", "-A")
                git(raiz, "-c", "user.name=t", "-c", "user.email=t@exemplo.com", "-c", "commit.gpgsign=false", "commit", "-qm", mensagem)
            git(raiz, "init", "-q")
            (raiz / "ola.txt").write_text("oi\n", encoding="utf-8")
            salvar("limpo")
            self.assertEqual(chaves_no_repositorio(raiz), {})
            (raiz / "nota.txt").write_bytes(base64.b64encode(chave_falsa()))
            self.assertEqual(list(chaves_no_repositorio(raiz)), ["nota.txt"])
            salvar("entrou")
            (raiz / "nota.txt").unlink()
            salvar("apagou, mas a história guarda")
            self.assertEqual(list(chaves_no_repositorio(raiz)), ["nota.txt (na história)"])


def principal(args):
    if args not in ([], ["publicar"]):
        sys.exit(__doc__)
    ok = unittest.TextTestRunner(stream=sys.stdout).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules["__main__"])).wasSuccessful()
    if not args:
        return 0 if ok else 1
    faltas = pendencias(publicados())
    if faltas:
        print(f"\nNÃO PUBLIQUE AINDA. Falta preencher {len(faltas)} informações, em {sum(map(len, faltas.values()))} lugares:")
        for falta, paginas in faltas.items():
            print(f"- {falta} em {', '.join(paginas)}")
    elif ok:
        print("\nNada a preencher e testes certos. Publicar ainda depende do OK do Luiz.")
    return 0 if ok and not faltas else 1


class Letras(unittest.TestCase):
    def test_as_letras_dos_outros_alfabetos_estao_em_dia(self):
        import json
        spec = importlib.util.spec_from_file_location("fontes", AQUI / "fontes.py")
        fontes = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fontes)
        cobertos = json.loads((SITE / "fontes" / "alfabetos.json").read_text(encoding="utf-8"))
        for idioma in fontes.LETRAS:
            faltam = set(fontes.caracteres(idioma)) - set(cobertos[idioma])
            self.assertFalse(faltam, f"{idioma}: rode python -I _fonte/fontes.py")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(principal(sys.argv[1:]))
