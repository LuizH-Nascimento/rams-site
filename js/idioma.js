// Seletor de idioma: funciona sem JavaScript (é um <details> com links).
// Isto só melhora o uso: Esc fecha e devolve o foco, clicar fora fecha.
document.addEventListener("DOMContentLoaded", function () {
  var caixa = document.querySelector(".idioma");
  if (!caixa) return;
  var botao = caixa.querySelector("summary");
  caixa.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && caixa.open) { caixa.open = false; botao.focus(); }
  });
  document.addEventListener("click", function (ev) {
    if (caixa.open && !caixa.contains(ev.target)) caixa.open = false;
  });
  // guarda a escolha manual: a página inicial passa a abrir sempre neste idioma
  caixa.addEventListener("click", function (ev) {
    var link = ev.target.closest && ev.target.closest("a[lang]");
    if (link) { try { localStorage.setItem("rams-idioma", link.getAttribute("lang")); } catch (e) {} }
  });
});
