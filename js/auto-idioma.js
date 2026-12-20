// Gerado por _fonte/gerar.py. Não edite à mão.
// Idioma automático, só na página raiz (português). Sem IP, sem rastreador, sem cookie.
// 1) Se a pessoa já escolheu um idioma no seletor (localStorage), respeita sempre.
// 2) Senão, usa o idioma do navegador (navigator.languages); fora dos 14, inglês.
// As páginas de cada idioma nunca redirecionam: o link de cada uma continua compartilhável e não há laço.
(function () {
  var PASTAS = {"pt-BR": "", "en": "en", "es": "es", "fr": "fr", "de": "de", "it": "it", "ru": "ru", "tr": "tr", "ar": "ar", "hi": "hi", "id": "id", "ja": "ja", "ko": "ko", "zh-CN": "zh"};
  try {
    if (navigator.webdriver || /bot|crawl|spider|slurp|preview/i.test(navigator.userAgent)) return;
    var alvo = localStorage.getItem("rams-idioma");
    if (!PASTAS.hasOwnProperty(alvo)) alvo = detectar();
    if (alvo === "pt-BR" || !PASTAS[alvo]) return;
    location.replace(PASTAS[alvo] + "/index.html" + location.hash);
  } catch (e) {}
  function detectar() {
    var lista = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
    for (var i = 0; i < lista.length; i++) {
      var l = String(lista[i]).toLowerCase(), base = l.split("-")[0];
      if (base === "pt") return "pt-BR";
      if (base === "zh") return "zh-CN";
      if (base === "in") base = "id";
      for (var c in PASTAS) if (c.toLowerCase() === l || c.split("-")[0].toLowerCase() === base) return c;
    }
    return "en";
  }
})();
