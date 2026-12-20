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
});
