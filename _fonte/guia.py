"""Guia do testador (só pt-BR, fora do menu e fora da busca). Gerado por gerar.py.

Os nomes de botões e telas vêm do app (apps/mobile/rams, ui/Screens.kt, branch lab/rams-mobile-ia-20261219).
Se o app mudar um nome, mude aqui também.
"""

SECOES = [
    ("convite", "1. Aceitar o convite", [
        "<p>O convite chega por e-mail, enviado pelo <strong>Firebase App Distribution</strong>, o serviço do Google que entrega versões de teste. O assunto fala em testar o RAMS.</p>",
        """<ol class="passos">
          <li>Abra o e-mail <strong>no celular Android</strong> onde você vai testar.</li>
          <li>Toque no botão do convite. Ele pode aparecer em inglês, como <strong>Get started</strong> ou <strong>Accept invitation</strong>.</li>
          <li>Entre com a <strong>mesma conta Google</strong> que recebeu o e-mail e aceite.</li>
          <li>A página mostra a versão do RAMS para baixar. Ela também pode oferecer o app <strong>App Tester</strong>, do Firebase. Vale instalar: ele avisa quando sai versão nova.</li>
        </ol>""",
        '<p class="aviso">Não achou o e-mail? Olhe no Spam e em Promoções. O convite só vale para o endereço que recebeu.</p>',
    ]),
    ("liberar", "2. Liberar a instalação", [
        "<p>O RAMS de teste ainda não está na Play Store. Por isso o Android pede uma liberação uma vez, para o app que baixou o arquivo, que pode ser o Chrome ou o App Tester.</p>",
        """<ol class="passos">
          <li>Ao abrir o arquivo baixado, o Android avisa que não pode instalar apps desta fonte. Toque em <strong>Configurações</strong>.</li>
          <li>Ligue <strong>Permitir desta fonte</strong>.</li>
          <li>Volte com o botão Voltar e toque em <strong>Instalar</strong>.</li>
        </ol>""",
        "<p>Se o aviso não aparecer, o caminho costuma ser: <strong>Configurações › Apps › Acesso especial › Instalar apps desconhecidos</strong>, e então o app que baixou o arquivo. Em alguns celulares os nomes mudam um pouco.</p>",
        '<h3>Se aparecer o aviso do Play Protect</h3>',
        "<p>O Play Protect é a proteção do Google que confere os apps do celular. Como o RAMS de teste chega por convite, e não pela Play Store, o Google ainda não conhece o app. Por isso ele pode avisar que o app é desconhecido ou que o desenvolvedor não foi verificado. Esse aviso não quer dizer que achou vírus: ele aparece para qualquer app novo instalado fora da loja.</p>",
        """<ol class="passos">
          <li>Toque em <strong>Mais detalhes</strong>.</li>
          <li>Toque em <strong>Instalar mesmo assim</strong>.</li>
          <li>Se ele perguntar se você quer enviar o app para o Google verificar, pode escolher qualquer opção. A instalação continua do mesmo jeito.</li>
        </ol>""",
        '<h3>Como instalar com segurança</h3>',
        """<ul class="lista">
          <li>Baixe o RAMS só pelo link do convite, que chega no seu e-mail, ou pelo App Tester.</li>
          <li>Nunca instale um arquivo do RAMS que alguém mandou por mensagem ou que você achou em outro site.</li>
          <li>Depois de instalar, confira que o app se chama <strong>RAMS</strong> e tem o carneiro roxo como ícone.</li>
          <li>Não desligue o Play Protect. Ele continua protegendo o resto do celular, e o RAMS não precisa disso.</li>
          <li>Depois de instalar, se quiser, desligue de novo a permissão de instalar desta fonte.</li>
        </ul>""",
        '<p class="aviso">Se o Play Protect bloquear a instalação sem mostrar <strong>Instalar mesmo assim</strong>, não insista nem procure outro arquivo: fale com quem te convidou.</p>',
    ]),
    ("instalar", "3. Instalar e atualizar", [
        """<ol class="passos">
          <li>Depois de instalar, abra o RAMS. Ele pergunta se você aceita ajudar com o relatório de teste. Toque em <strong>Aceito ajudar</strong>.</li>
          <li>Quando sair versão nova, chega outro e-mail e, se você tiver o App Tester, uma notificação.</li>
          <li>Para atualizar, baixe a versão nova e instale <strong>por cima</strong>. Não precisa desinstalar.</li>
        </ol>""",
        '<p class="aviso">Evite desinstalar: isso apaga o que o Hades aprendeu neste celular e o relatório que ainda não foi enviado.</p>',
    ]),
    ("testar", "4. O que testar", [
        "<p>Use do seu jeito, no seu dia a dia. Estes são os pontos que o desenvolvedor mais precisa ver:</p>",
        """<ul class="testes">
          <li><h3>Conversar com o Hades</h3><p>Toque em <strong>Falar com o Hades</strong> e peça coisas do seu dia. Repare se ele entende, se demora e se a resposta faz sentido. Marque <strong>Gostei</strong> nas respostas boas.</p></li>
          <li><h3>Voz</h3><p>No Início, toque no microfone e fale. Em <strong>Ajustes › Voz</strong>, experimente a resposta <strong>em voz alta</strong> e a <strong>conversa por voz</strong>. Repare se ele entende bem e se a voz fica clara.</p></li>
          <li><h3>Botão flutuante</h3><p>Em <strong>Ajustes</strong>, ligue o <strong>Botão flutuante do RAMS</strong>. O celular pede para ligar o serviço de acessibilidade do RAMS. Depois, o carneiro aparece sobre os outros apps: toque nele para o Hades ler a tela.</p></li>
          <li><h3>Modo escuro</h3><p>Em <strong>Ajustes › Tema</strong>, teste <strong>Escuro</strong>, <strong>Claro</strong> e <strong>Automático</strong>, e também o <strong>Contraste alto</strong>. Veja se dá para ler tudo e se nenhum botão some.</p></li>
        </ul>""",
        "<p>Achou algo estranho, um erro ou teve uma ideia? Escreva em <strong>Sugestões</strong> ou numa <strong>nota</strong>, em Ajustes. Vai junto no relatório.</p>",
    ]),
    ("relatorio", "5. Mandar o relatório do dia", [
        "<p>No fim de cada dia de teste, mande o relatório. É um toque só:</p>",
        """<ol class="passos">
          <li>Abra <strong>Ajustes</strong> e vá até <strong>Ajudar a melhorar o RAMS</strong>.</li>
          <li>Toque em <strong>Ver e enviar o relatório</strong>.</li>
          <li>Toque em <strong>Enviar agora</strong>. Pronto.</li>
        </ol>""",
        '<p class="aviso">Por enquanto, o app só lembra de vez em quando, então lembre você de mandar no fim do dia. Na versão 0.2.0, que está a caminho, o lembrete passa a ser diário: aí é só tocar em <strong>Enviar agora</strong> quando ele aparecer.</p>',
        "<p>Se quiser, coloque um <strong>apelido</strong> no mesmo lugar. Ele aparece no relatório e não precisa ser o seu nome real.</p>",
        '<p class="aviso">Nada sai do celular sozinho. O relatório só é enviado quando você toca em Enviar agora (ou em Compartilhar).</p>',
    ]),
    ("dados", "6. O que o relatório leva e o que não leva", [
        """<div class="dois">
          <div class="cartao">
            <h3>O que vai</h3>
            <ul>
              <li>Versão do app e modelo do celular</li>
              <li>Faixa de memória do celular (por exemplo, 6 GB)</li>
              <li>Nível do Hades em uso e quanto tempo ele leva para responder</li>
              <li>Erros e travamentos do app</li>
              <li>Quantas vezes cada parte do app foi usada</li>
              <li>O que você mesmo escrever para o desenvolvedor: notas, sugestões, pedido de treinamento e apelido</li>
            </ul>
          </div>
          <div class="cartao">
            <h3>O que nunca vai</h3>
            <ul>
              <li>Nada do que você escreve ou fala para o Hades</li>
              <li>Sua voz e qualquer áudio</li>
              <li>Contatos, fotos e telas</li>
              <li>Localização</li>
              <li>Quais apps você abre</li>
              <li>Nada enquanto um app de banco ou pagamento está aberto</li>
            </ul>
          </div>
        </div>""",
        "<p>Os dados ficam só no seu celular por até 30 dias. Em <strong>Ajustes › Ajudar a melhorar o RAMS</strong> você pode desligar e apagar tudo quando quiser. Nas notas e sugestões, não escreva senhas nem dados de banco.</p>",
    ]),
]


def pagina_guia(e, versao):
    indice = "\n".join(f'      <li><a href="#{i}">{e(t)}</a></li>' for i, t, _ in SECOES)
    corpo = "\n".join(
        f'  <section class="bloco" id="{i}" aria-labelledby="t-{i}">\n    <h2 id="t-{i}">{e(t)}</h2>\n    '
        + "\n    ".join(partes) + "\n  </section>"
        for i, t, partes in SECOES
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Guia do testador do RAMS</title>
<meta name="description" content="Como instalar, testar e mandar o relatório da versão de teste do RAMS.">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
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
  <section class="bloco guia-topo" aria-labelledby="t-guia">
    <h1 id="t-guia">Guia do testador</h1>
    <p class="intro">Obrigado por testar o RAMS! O beta é só do celular, por convite. Este guia mostra, em seis passos, como instalar a versão de teste no Android, o que testar e como mandar o relatório do dia.</p>
    <nav aria-label="Passos do guia">
      <ol class="indice">
{indice}
      </ol>
    </nav>
  </section>

{corpo}

  <section class="bloco" aria-labelledby="t-ajuda">
    <h2 id="t-ajuda">Precisa de ajuda?</h2>
    <p>Mande suas dúvidas e ideias pela área <strong>Sugestões</strong>, dentro do app, em <strong>Ajustes › Ajudar a melhorar o RAMS</strong>. Elas vão junto com o relatório. Ou fale com quem te convidou. Se puder, diga o modelo do celular e o que você estava fazendo quando aconteceu.</p>
  </section>
</main>

<footer class="rodape">
  <nav class="rodape-links" aria-label="Documentos"><a href="../privacidade/index.html">Política de privacidade</a><a href="../termos/index.html">Termos do beta</a></nav>
  <p>RAMS, da Ram’s Studio. Versão de testes, em desenvolvimento.</p>
</footer>
</body>
</html>
"""
