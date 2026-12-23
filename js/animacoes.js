// Animações do site: o Hades para fora da tela e os blocos revelam ao rolar.
// Sem nada disto a página continua completa: o CSS já mostra tudo, e quem pede menos movimento não vê animação.
(function () {
  "use strict";
  var reduz = window.matchMedia("(prefers-reduced-motion: reduce)");
  var todos = Array.prototype.slice.call(document.querySelectorAll(".hades"));

  // Fora da tela o Hades para (CPU de graça); volta a animar quando aparece.
  if ("IntersectionObserver" in window) {
    var vista = new IntersectionObserver(function (itens) {
      itens.forEach(function (it) { it.target.classList.toggle("fora", !it.isIntersecting); });
    });
    todos.forEach(function (h) { vista.observe(h); });
  }

  if (reduz.matches || !("IntersectionObserver" in window)) return;

  var obs = new IntersectionObserver(function (itens) {
    itens.forEach(function (it) {
      if (!it.isIntersecting) return;
      it.target.classList.add("visto");
      obs.unobserve(it.target);
    });
  }, { rootMargin: "0px 0px -8% 0px" });

  var alvos = document.querySelectorAll(".bloco h2, .bloco .intro, .cartao:not(form)");
  Array.prototype.forEach.call(alvos, function (el) {
    if (el.getBoundingClientRect().top < window.innerHeight) return; // já visível: não esconde
    var irmaos = el.parentNode ? Array.prototype.indexOf.call(el.parentNode.children, el) : 0;
    el.style.transitionDelay = Math.min(irmaos, 5) * 70 + "ms"; // cascata curta entre cartões vizinhos
    el.classList.add("revela");
    obs.observe(el);
  });
})();
