// Formulário "Quero ser testador beta": valida, envia em JSON ao recebedor e fala o resultado.
(function () {
  var form = document.getElementById("beta");
  if (!form || !window.fetch) return;
  var d = form.dataset;
  var botao = form.querySelector("button[type=submit]");
  var estado = form.querySelector(".estado");
  var sucesso = form.querySelector(".sucesso");
  var campos = { nome: form.nome, email: form.email, motivo: form.motivo, aceite: form.aceite };

  function erro(nome, msg) {
    var el = document.getElementById("beta-" + nome + "-erro");
    var campo = campos[nome];
    if (msg) { el.textContent = msg; el.hidden = false; campo.setAttribute("aria-invalid", "true"); }
    else { el.textContent = ""; el.hidden = true; campo.removeAttribute("aria-invalid"); }
  }
  function validar() {
    var problemas = [];
    var nome = campos.nome.value.trim(), email = campos.email.value.trim();
    erro("nome", nome && nome.length <= 60 ? "" : d.betaENome); if (!nome || nome.length > 60) problemas.push("nome");
    var emailOk = email.length <= 254 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    erro("email", emailOk ? "" : d.betaEEmail); if (!emailOk) problemas.push("email");
    var motivoOk = campos.motivo.value.length <= 500;
    erro("motivo", motivoOk ? "" : d.betaEMotivo); if (!motivoOk) problemas.push("motivo");
    erro("aceite", campos.aceite.checked ? "" : d.betaEAceite); if (!campos.aceite.checked) problemas.push("aceite");
    return problemas;
  }
  function avisar(msg, urgente) {
    estado.setAttribute("role", urgente ? "alert" : "status");
    estado.textContent = msg;
  }
  // tira o erro assim que a pessoa corrige o campo
  ["nome", "email", "motivo"].forEach(function (n) {
    campos[n].addEventListener("input", function () { if (campos[n].getAttribute("aria-invalid")) validar(); });
  });
  campos.aceite.addEventListener("change", function () { if (campos.aceite.checked) erro("aceite", ""); });

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var problemas = validar();
    if (problemas.length) { avisar(d.betaEResumo, true); campos[problemas[0]].focus(); return; }
    var corpo = { nome: campos.nome.value.trim(), email: campos.email.value.trim(), idioma: d.idioma, aceite: true, site: form.site.value };
    var aparelho = form.aparelho.value.trim(), motivo = campos.motivo.value.trim();
    if (aparelho) corpo.aparelho = aparelho;
    if (motivo) corpo.motivo = motivo;
    botao.disabled = true; form.setAttribute("aria-busy", "true"); avisar(d.betaEnviando, false);
    fetch(d.url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo) })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (res) {
        if (res && res.ok) {
          Array.prototype.forEach.call(form.children, function (el) { if (el !== sucesso && el !== estado) el.hidden = true; });
          estado.textContent = "";
          sucesso.hidden = false;
          sucesso.querySelector("h3").focus();
          return;
        }
        var e = res && res.erro;
        var msg = e === "aceite" ? d.betaEAceite : e === "limite" ? d.betaELimite : (e === "dados" || e === "campo") ? d.betaEDados : d.betaEFalha;
        avisar(msg, true);
        if (e === "aceite") campos.aceite.focus(); else if (e === "dados") campos.email.focus();
      })
      .catch(function () { avisar(d.betaEFalha, true); })
      .then(function () { botao.disabled = false; form.removeAttribute("aria-busy"); });
  });
})();
