"""Política de privacidade e Termos do beta (só pt-BR; é a versão que vale). Gerado por gerar.py.

Fatos conferidos no código em 20/12/2026:
- relatório: apps/mobile/rams/.../beta/BetaLog.kt (campos, 30 dias no celular) e cloud-relatorios/src/index.js
  (Cloudflare D1, apaga depois de 90 dias, guarda o identificador aleatório da instalação, não guarda o IP);
- formulário: cloud-relatorios/src/index.js (nome, e-mail, aparelho, motivo, idioma e um resumo SHA-256 do IP
  para limitar abusos; apaga depois de 365 dias).
Se o app ou o recebedor mudarem, mude este texto junto.
"""

PRIVACIDADE_DE = "27 de dezembro de 2026"  # saiu a promessa sobre o app de banco aberto
TERMOS_DE = "20 de dezembro de 2026"

PRIVACIDADE = [
    ("resumo", "Em resumo", [
        """<ul class="lista">
          <li>Nada das suas conversas com o Hades sai do seu aparelho por causa deste beta.</li>
          <li>O relatório de uso do app só existe se você aceitar, e só é enviado quando você toca em <strong>Enviar agora</strong>.</li>
          <li>O formulário de testador serve só para convidar você para o beta.</li>
          <li>O site não tem rastreador, anúncio nem cookies de terceiros.</li>
          <li>Seus dados não são vendidos nem usados para propaganda.</li>
        </ul>""",
    ]),
    ("quem", "Quem cuida dos seus dados", [
        "<p>O RAMS é um projeto independente da Ram’s Studio, feito por um desenvolvedor brasileiro, que é o responsável (controlador) pelos dados descritos aqui, nos termos da Lei Geral de Proteção de Dados (LGPD, Lei 13.709/2018).</p>",
        "<p>Contato para assuntos de privacidade: <strong><a href='mailto:lh24nascimento@gmail.com'>lh24nascimento@gmail.com</a></strong>.</p>",
    ]),
    ("site", "No site", [
        "<p>O site não usa rastreador, ferramenta de estatística, anúncio nem cookies. Ele guarda no seu próprio navegador apenas o idioma que você escolheu, para abrir sempre nele. Isso não é enviado a ninguém e você apaga limpando os dados do site no navegador.</p>",
        "<p>Como em qualquer site, o serviço que hospeda as páginas recebe dados técnicos da conexão, como o endereço IP, para conseguir entregá-las.</p>",
    ]),
    ("formulario", "Formulário de testador", [
        "<p><strong>O que é guardado:</strong> seu nome, seu e-mail, o aparelho e o motivo (esses dois só se você preencher) e o idioma da página. Para evitar pedidos repetidos e abuso, também é guardado um código calculado a partir do endereço IP da conexão (um resumo criptográfico; o IP em si não é guardado).</p>",
        "<p><strong>Para quê:</strong> só para convidar você para o beta e entender que aparelhos as pessoas usam. O e-mail não entra em lista de propaganda.</p>",
        "<p><strong>Base legal:</strong> o seu consentimento, dado ao marcar a caixa do formulário.</p>",
        "<p><strong>Por quanto tempo:</strong> até você pedir para apagar. Mesmo sem pedido, cada pedido é apagado automaticamente <strong>12 meses</strong> depois de feito.</p>",
    ]),
    ("relatorio", "Relatório de uso do app (beta do celular)", [
        "<p>Na primeira vez, o app pergunta se você aceita ajudar. Sem o seu aceite, nada é anotado. Com o aceite, o app anota só neste celular, por até 30 dias, e <strong>nada sai do aparelho sem você tocar em Enviar agora</strong> (ou em Compartilhar).</p>",
        """<div class="dois">
          <div class="cartao">
            <h3>O que o relatório leva</h3>
            <ul>
              <li>Um identificador aleatório da instalação, que não tem o seu nome</li>
              <li>Versão do app, modelo do celular e versão do Android</li>
              <li>Faixa de memória do celular (por exemplo, 6 GB)</li>
              <li>Nível do Hades em uso, quanto tempo ele leva para responder e a velocidade</li>
              <li>Erros e travamentos do app (o tipo do erro e as linhas técnicas do código, nunca a mensagem)</li>
              <li>Quantas vezes cada parte do app foi usada</li>
              <li>O que você mesmo escrever para o desenvolvedor: notas, sugestões, pedido de treinamento e apelido</li>
            </ul>
          </div>
          <div class="cartao">
            <h3>O que nunca leva</h3>
            <ul>
              <li>Nada do que você escreve ou fala para o Hades</li>
              <li>Sua voz e qualquer áudio</li>
              <li>Contatos, fotos e telas</li>
              <li>Localização</li>
              <li>Quais apps você abre</li>
            </ul>
          </div>
        </div>""",
        "<p><strong>Para quê:</strong> achar erros, medir se o app está rápido e decidir o que melhorar primeiro.</p>",
        "<p><strong>Base legal:</strong> o seu consentimento, dado ao tocar em Aceito ajudar.</p>",
        "<p><strong>Por quanto tempo:</strong> no recebedor, cada relatório é apagado automaticamente depois de 90 dias. O endereço IP de quem envia não é guardado junto com o relatório.</p>",
        "<p>Você pode desligar e apagar tudo o que está no celular quando quiser, em <strong>Ajustes › Ajudar a melhorar o RAMS</strong>.</p>",
    ]),
    ("conversas", "Suas conversas", [
        "<p>As conversas com o Hades ficam no seu aparelho. Quando você aprova enviar uma tarefa para outra IA, como o Claude ou o GPT, o texto dessa tarefa vai para o serviço que você escolheu e segue as regras de privacidade dele. O RAMS sempre mostra o plano e pede o seu OK antes.</p>",
    ]),
    ("onde", "Onde os dados ficam", [
        "<p>Os pedidos do formulário e os relatórios ficam num banco de dados da Cloudflare (Cloudflare D1), um serviço contratado para guardar esses dados. Ele pode ficar em servidores fora do Brasil; nesse caso, a transferência segue as garantias do próprio fornecedor, como a LGPD permite. O recebedor só aceita dados: não existe página pública de leitura, e só o desenvolvedor consegue consultar.</p>",
        "<p>Os dados não são vendidos, alugados nem repassados para propaganda. Só os fornecedores necessários para o site e o recebedor funcionarem (hospedagem e Cloudflare) participam do tratamento.</p>",
    ]),
    ("direitos", "Seus direitos", [
        "<p>Pela LGPD, você pode pedir a qualquer momento:</p>",
        """<ul class="lista">
          <li>Confirmação de que existem dados seus e acesso a eles</li>
          <li>Correção de dados errados ou desatualizados</li>
          <li>Exclusão dos seus dados</li>
          <li>Informação sobre com quem os dados são compartilhados</li>
          <li>Retirada do consentimento, sem prejuízo do que foi feito antes</li>
        </ul>""",
        "<p>Para pedir qualquer um desses direitos, escreva para <strong><a href='mailto:lh24nascimento@gmail.com'>lh24nascimento@gmail.com</a></strong>. No caso do formulário, informe o e-mail que você usou. No caso do relatório, informe o seu apelido ou o identificador que aparece no assunto do relatório. Você também pode reclamar à Autoridade Nacional de Proteção de Dados (ANPD).</p>",
    ]),
    ("seguranca", "Segurança", [
        "<p>O site e o recebedor só aceitam conexões seguras (HTTPS). O recebedor confere cada envio, recusa campos desconhecidos e limita a quantidade de envios. Nenhum sistema é perfeito; se acontecer um incidente que possa afetar você, isso será comunicado como a LGPD manda.</p>",
    ]),
    ("mudancas", "Mudanças nesta política", [
        f"<p>Se o que é coletado mudar, esta página muda antes. A data da última atualização fica sempre no topo. Esta versão é de {PRIVACIDADE_DE}.</p>",
    ]),
]

TERMOS = [
    ("teste", "É uma versão de testes", [
        "<p>O RAMS beta é uma versão de testes, ainda em desenvolvimento. Ele pode ter erros, travar, ficar lento ou perder o que estiver guardado nele. Não use o beta como único lugar para nada importante.</p>",
    ]),
    ("gratis", "É grátis", [
        "<p>Testar o RAMS é gratuito. Apoiar o projeto é opcional e não muda estes termos.</p>",
    ]),
    ("acabar", "Pode mudar ou acabar", [
        "<p>O beta pode mudar, ser pausado ou terminar a qualquer momento. Recursos podem aparecer, mudar ou sumir entre uma versão e outra.</p>",
    ]),
    ("responsabilidade", "O uso é responsabilidade de quem testa", [
        "<p>Você usa o beta por sua conta e responsabilidade. Confira as respostas e as ações do Hades antes de confiar nelas, principalmente em assuntos de saúde, dinheiro ou trabalho. O RAMS mostra o plano antes de agir e nunca toca em Enviar, Pagar ou Confirmar por você, mas a decisão final é sempre sua.</p>",
    ]),
    ("opiniao", "Sua opinião", [
        "<p>Sugestões, notas e relatos que você mandar podem ser usados para melhorar o RAMS, sem custo e sem obrigação de pagamento.</p>",
    ]),
    ("privacidade", "Privacidade", [
        '<p>O que é coletado e como você exerce os seus direitos está na <a href="../privacidade/index.html">Política de privacidade</a>.</p>',
    ]),
    ("lei", "Lei aplicável", [
        f"<p>Estes termos seguem a lei brasileira. Dúvidas: <a href='mailto:lh24nascimento@gmail.com'>lh24nascimento@gmail.com</a>. Versão de {TERMOS_DE}.</p>",
    ]),
]


def rodape_legal():
    return ('<nav class="rodape-links" aria-label="Documentos">'
            '<a href="../privacidade/index.html">Política de privacidade</a>'
            '<a href="../termos/index.html">Termos do beta</a></nav>')


def _pagina(e, versao, titulo, descricao, intro, secoes, atualizada):
    indice = "\n".join(f'      <li><a href="#{i}">{e(t)}</a></li>' for i, t, _ in secoes)
    corpo = "\n".join(
        f'  <section class="bloco" id="{i}" aria-labelledby="t-{i}">\n    <h2 id="t-{i}">{e(t)}</h2>\n    '
        + "\n    ".join(partes) + "\n  </section>"
        for i, t, partes in secoes
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)} do RAMS</title>
<meta name="description" content="{e(descricao)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#1E0E38">
<link rel="icon" href="../img/hades/favicon.svg?v={versao("img/hades/favicon.svg")}" type="image/svg+xml">
<link rel="icon" href="../img/hades/favicon-32.png?v={versao("img/hades/favicon-32.png")}" sizes="32x32" type="image/png">
<link rel="icon" href="../img/hades/favicon-16.png?v={versao("img/hades/favicon-16.png")}" sizes="16x16" type="image/png">
<link rel="apple-touch-icon" href="../img/hades/apple-touch-icon-180.png?v={versao("img/hades/apple-touch-icon-180.png")}">
<link rel="stylesheet" href="../css/site.css?v={versao("css/site.css")}">
</head>
<body class="guia">
<a class="pular" href="#conteudo">Pular para o conteúdo</a>

<header class="topo">
  <a class="marca" href="../index.html" aria-label="RAMS, página inicial">
    <img src="../img/hades/favicon.svg?v={versao("img/hades/favicon.svg")}" alt="" width="40" height="28">
    <span>RAMS</span>
  </a>
</header>

<main id="conteudo" tabindex="-1">
  <section class="bloco guia-topo" aria-labelledby="t-doc">
    <h1 id="t-doc">{e(titulo)}</h1>
    <p class="atualizada">Atualizada em {atualizada}. Esta versão em português é a que vale.</p>
    <p class="intro">{intro}</p>
    <nav aria-label="Partes deste documento">
      <ol class="indice">
{indice}
      </ol>
    </nav>
  </section>

{corpo}
</main>

<footer class="rodape">
  {rodape_legal()}
  <p>RAMS, da Ram’s Studio. Versão de testes, em desenvolvimento.</p>
</footer>
</body>
</html>
"""


def pagina_privacidade(e, versao):
    return _pagina(e, versao, "Política de privacidade",
                   "Que dados o RAMS beta coleta, para quê, por quanto tempo e como pedir acesso ou exclusão.",
                   "Este texto explica, de forma simples, que dados o site e o beta do RAMS coletam, para quê, por quanto tempo e como você controla tudo.",
                   PRIVACIDADE, PRIVACIDADE_DE)


def pagina_termos(e, versao):
    return _pagina(e, versao, "Termos do beta",
                   "Regras curtas para testar o RAMS beta.",
                   "Regras curtas para quem testa o RAMS. Ao usar o beta, você concorda com elas.",
                   TERMOS, TERMOS_DE)
