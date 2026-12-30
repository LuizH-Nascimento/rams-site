// Balão do Hefesto: um botão redondo no canto que abre um painel curto com os caminhos da página
// (baixar, beta, e-mail, apoio e perguntas). Sem IA, sem rede e sem guardar nada: só links da própria página.
// Sem este arquivo o balão continua escondido e a página fica completa.
(function () {
  "use strict";
  var caixa = document.querySelector(".hefesto");
  if (!caixa) return;
  var bolha = caixa.querySelector(".hef-bolha");
  var painel = caixa.querySelector(".hef-painel");
  var fechar = caixa.querySelector(".hef-fechar");
  var reduz = window.matchMedia("(prefers-reduced-motion: reduce)");

  function aberto() { return !painel.hidden; }

  function abre() {
    painel.hidden = false;
    bolha.setAttribute("aria-expanded", "true");
    caixa.classList.add("aberto");
    // martelada e sorriso de boas-vindas no toque (o CSS só anima quando a pessoa aceita movimento)
    bolha.classList.remove("bate");
    void bolha.offsetWidth;
    bolha.classList.add("bate");
    var primeiro = painel.querySelector(".hef-lista a");
    if (primeiro) primeiro.focus({ preventScroll: true });
  }

  function fecha(devolveFoco) {
    if (!aberto()) return;
    painel.hidden = true;
    bolha.setAttribute("aria-expanded", "false");
    caixa.classList.remove("aberto");
    if (devolveFoco) bolha.focus();
  }

  bolha.addEventListener("click", function () { aberto() ? fecha(true) : abre(); });
  fechar.addEventListener("click", function () { fecha(true); });
  bolha.addEventListener("animationend", function (ev) {
    if (ev.target === bolha) bolha.classList.remove("bate", "acena");
  });

  // Escolheu um caminho: fecha e deixa o link levar (a rolagem suave vem do CSS).
  painel.addEventListener("click", function (ev) {
    var link = ev.target.closest("a");
    if (!link) return;
    fecha(false);
    var alvo = link.getAttribute("href");
    if (alvo.charAt(0) === "#") {
      var destino = document.getElementById(alvo.slice(1));
      if (destino) {
        // o foco vai para o destino, para o leitor de tela continuar dali
        if (!destino.hasAttribute("tabindex")) destino.setAttribute("tabindex", "-1");
        setTimeout(function () { destino.focus({ preventScroll: true }); }, reduz.matches ? 0 : 450);
      }
    }
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && aberto()) { ev.preventDefault(); fecha(true); }
  });
  document.addEventListener("click", function (ev) {
    if (aberto() && !caixa.contains(ev.target)) fecha(false);
  });

  // A tira do toque (18 desenhos) só é baixada depois que a página carregou; até lá o toque só dá o tranco.
  var tira = bolha.querySelector(".hef-quadros img");
  function baixaTira() {
    if (!tira || tira.src) return;
    tira.addEventListener("load", function () { bolha.classList.add("pronto"); }, { once: true });
    tira.src = tira.getAttribute("data-src");
  }
  if (document.readyState === "complete") setTimeout(baixaTira, 1500);
  else window.addEventListener("load", function () { setTimeout(baixaTira, 1500); }, { once: true });
  bolha.addEventListener("pointerenter", baixaTira);
  bolha.addEventListener("focus", baixaTira);

  // No celular o balão cobria o texto da primeira tela: só aparece depois que a pessoa rola um pouco.
  var estreito = window.matchMedia("(max-width: 48rem)");
  function lugar() {
    caixa.classList.toggle("no-topo", estreito.matches && window.scrollY < window.innerHeight * 0.4 && !aberto());
  }
  window.addEventListener("scroll", lugar, { passive: true });
  window.addEventListener("resize", lugar);
  lugar();

  // Aparece depois que a página assenta e acena uma vez, sem repetir.
  caixa.hidden = false;
  if (!reduz.matches) {
    caixa.classList.add("chega");
    setTimeout(function () {
      if (!aberto()) bolha.classList.add("acena");
    }, 6000);
  }
})();
