// Pix do RAMS: monta o código "Pix Copia e Cola" (BR Code, padrão EMV, Pix estático) e desenha o QR Code
// aqui mesmo, no navegador. Nada vai para serviço de terceiro. Só a página em português carrega este arquivo.
(function () {
  "use strict";

  // ---------- BR Code (EMV) ----------
  function campo(id, valor) {
    var n = String(valor.length);
    return id + (n.length < 2 ? "0" + n : n) + valor;
  }

  // CRC-16/CCITT-FALSE (polinômio 0x1021, início 0xFFFF), como pede o manual do BR Code
  function crc16(texto) {
    var crc = 0xffff;
    for (var i = 0; i < texto.length; i++) {
      crc ^= texto.charCodeAt(i) << 8;
      for (var b = 0; b < 8; b++) crc = crc & 0x8000 ? ((crc << 1) ^ 0x1021) & 0xffff : (crc << 1) & 0xffff;
    }
    var h = crc.toString(16).toUpperCase();
    return "0000".slice(h.length) + h;
  }

  // valor: texto "10.00" ou "" (sem valor: a pessoa digita no app do banco)
  function codigoPix(chave, nome, cidade, valor) {
    var s = campo("00", "01") + campo("01", "11") +
      campo("26", campo("00", "br.gov.bcb.pix") + campo("01", chave)) +
      campo("52", "0000") + campo("53", "986") +
      (valor ? campo("54", valor) : "") +
      campo("58", "BR") + campo("59", nome) + campo("60", cidade) +
      campo("62", campo("05", "***")) + "6304";
    return s + crc16(s);
  }

  // ---------- QR Code (modo byte, correção M, versões 1 a 10) ----------
  var ECC_M = [0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26];  // códigos de correção por bloco
  var BLOCOS_M = [0, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5];

  function modulosBrutos(v) {
    var r = (16 * v + 128) * v + 64;
    if (v >= 2) { var na = Math.floor(v / 7) + 2; r -= (25 * na - 10) * na - 55; if (v >= 7) r -= 36; }
    return r;
  }
  function capacidade(v) { return Math.floor(modulosBrutos(v) / 8) - ECC_M[v] * BLOCOS_M[v]; }

  function gfMul(x, y) {
    var z = 0;
    for (var i = 7; i >= 0; i--) { z = (z << 1) ^ ((z >>> 7) * 0x11d); z ^= ((y >>> i) & 1) * x; }
    return z & 0xff;
  }
  function divisorRS(grau) {
    var r = []; for (var i = 0; i < grau; i++) r.push(0);
    r[grau - 1] = 1; var raiz = 1;
    for (i = 0; i < grau; i++) {
      for (var j = 0; j < r.length; j++) { r[j] = gfMul(r[j], raiz); if (j + 1 < r.length) r[j] ^= r[j + 1]; }
      raiz = gfMul(raiz, 0x02);
    }
    return r;
  }
  function restoRS(dados, div) {
    var r = div.map(function () { return 0; });
    dados.forEach(function (b) {
      var f = b ^ r.shift(); r.push(0);
      div.forEach(function (c, i) { r[i] ^= gfMul(c, f); });
    });
    return r;
  }

  function qr(texto) {
    var bytes = [];
    var u = unescape(encodeURIComponent(texto));
    for (var i = 0; i < u.length; i++) bytes.push(u.charCodeAt(i));
    var v;
    for (v = 1; v <= 10; v++) {
      var bitsCont = v < 10 ? 8 : 16;
      if (4 + bitsCont + bytes.length * 8 <= capacidade(v) * 8) break;
    }
    if (v > 10) throw new Error("código longo demais");
    var cap = capacidade(v) * 8, bits = [];
    function poe(val, n) { for (var k = n - 1; k >= 0; k--) bits.push((val >>> k) & 1); }
    poe(4, 4); poe(bytes.length, v < 10 ? 8 : 16);
    bytes.forEach(function (b) { poe(b, 8); });
    poe(0, Math.min(4, cap - bits.length));
    poe(0, (8 - bits.length % 8) % 8);
    for (var pad = 0xec; bits.length < cap; pad ^= 0xec ^ 0x11) poe(pad, 8);
    var dados = [];
    for (i = 0; i < bits.length; i += 8) { var by = 0; for (var k = 0; k < 8; k++) by = (by << 1) | bits[i + k]; dados.push(by); }

    // blocos e intercalação
    var nb = BLOCOS_M[v], le = ECC_M[v], brutos = Math.floor(modulosBrutos(v) / 8);
    var curtos = nb - brutos % nb, tamCurto = Math.floor(brutos / nb), div = divisorRS(le), blocos = [];
    for (var b = 0, p = 0; b < nb; b++) {
      var d = dados.slice(p, p + tamCurto - le + (b < curtos ? 0 : 1)); p += d.length;
      var ecc = restoRS(d, div);
      if (b < curtos) d.push(0);
      blocos.push(d.concat(ecc));
    }
    var final = [];
    for (i = 0; i < blocos[0].length; i++)
      for (var j = 0; j < nb; j++)
        if (i !== tamCurto - le || j >= curtos) final.push(blocos[j][i]);

    // matriz
    var n = v * 4 + 17, m = [], fn = [];
    for (i = 0; i < n; i++) { m.push(new Array(n).fill(false)); fn.push(new Array(n).fill(false)); }
    function liga(x, y, escuro) { m[y][x] = escuro; fn[y][x] = true; }
    for (i = 0; i < n; i++) { liga(6, i, i % 2 === 0); liga(i, 6, i % 2 === 0); }
    function localizador(cx, cy) {
      for (var dy = -4; dy <= 4; dy++) for (var dx = -4; dx <= 4; dx++) {
        var x = cx + dx, y = cy + dy, dist = Math.max(Math.abs(dx), Math.abs(dy));
        if (x >= 0 && x < n && y >= 0 && y < n) liga(x, y, dist !== 2 && dist !== 4);
      }
    }
    localizador(3, 3); localizador(n - 4, 3); localizador(3, n - 4);
    var al = [];
    if (v > 1) {
      var na = Math.floor(v / 7) + 2, passo = Math.ceil((v * 4 + 4) / (na * 2 - 2)) * 2;
      al = [6];
      for (var pos = n - 7; al.length < na; pos -= passo) al.splice(1, 0, pos);
    }
    al.forEach(function (ax, ia) {
      al.forEach(function (ay, ib) {
        if ((ia === 0 && ib === 0) || (ia === 0 && ib === al.length - 1) || (ia === al.length - 1 && ib === 0)) return;
        for (var dy = -2; dy <= 2; dy++) for (var dx = -2; dx <= 2; dx++)
          liga(ax + dx, ay + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1);
      });
    });
    function formato(mask) {
      var dado = (0 << 3) | mask, rem = dado;  // correção M = 00
      for (var q = 0; q < 10; q++) rem = (rem << 1) ^ ((rem >>> 9) * 0x537);
      var f = ((dado << 10) | rem) ^ 0x5412;
      function bit(q) { return ((f >>> q) & 1) !== 0; }
      for (q = 0; q <= 5; q++) liga(8, q, bit(q));
      liga(8, 7, bit(6)); liga(8, 8, bit(7)); liga(7, 8, bit(8));
      for (q = 9; q < 15; q++) liga(14 - q, 8, bit(q));
      for (q = 0; q < 8; q++) liga(n - 1 - q, 8, bit(q));
      for (q = 8; q < 15; q++) liga(8, n - 15 + q, bit(q));
      liga(8, n - 8, true);
    }
    formato(0);
    if (v >= 7) {
      var rv = v;
      for (i = 0; i < 12; i++) rv = (rv << 1) ^ ((rv >>> 11) * 0x1f25);
      var vb = (v << 12) | rv;
      for (i = 0; i < 18; i++) {
        var bt = ((vb >>> i) & 1) !== 0, a = n - 11 + i % 3, c = Math.floor(i / 3);
        liga(a, c, bt); liga(c, a, bt);
      }
    }
    // dados em zigue-zague
    var idx = 0;
    for (var dir = n - 1; dir >= 1; dir -= 2) {
      if (dir === 6) dir = 5;
      for (var vert = 0; vert < n; vert++) for (j = 0; j < 2; j++) {
        var x = dir - j, sobe = ((dir + 1) & 2) === 0, y = sobe ? n - 1 - vert : vert;
        if (!fn[y][x] && idx < final.length * 8) { m[y][x] = ((final[idx >>> 3] >>> (7 - (idx & 7))) & 1) !== 0; idx++; }
      }
    }
    // máscara com menor penalidade
    var MASC = [
      function (x, y) { return (x + y) % 2 === 0; }, function (x, y) { return y % 2 === 0; },
      function (x) { return x % 3 === 0; }, function (x, y) { return (x + y) % 3 === 0; },
      function (x, y) { return (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0; },
      function (x, y) { return x * y % 2 + x * y % 3 === 0; },
      function (x, y) { return (x * y % 2 + x * y % 3) % 2 === 0; },
      function (x, y) { return ((x + y) % 2 + x * y % 3) % 2 === 0; }
    ];
    function aplica(k) {
      for (var y = 0; y < n; y++) for (var x = 0; x < n; x++) if (!fn[y][x] && MASC[k](x, y)) m[y][x] = !m[y][x];
    }
    function penalidade() {
      var pen = 0, x, y, escuros = 0;
      function linhas(get) {
        for (var a = 0; a < n; a++) {
          var corrida = 1, seq = "";
          for (var b = 0; b < n; b++) {
            var cor = get(a, b); seq += cor ? "1" : "0";
            if (b > 0) { if (cor === get(a, b - 1)) { corrida++; if (corrida === 5) pen += 3; else if (corrida > 5) pen++; } else corrida = 1; }
          }
          var padroes = ["10111010000", "00001011101"];
          padroes.forEach(function (pd) { var s = 0; while ((s = seq.indexOf(pd, s)) !== -1) { pen += 40; s++; } });
        }
      }
      linhas(function (a, b) { return m[a][b]; });
      linhas(function (a, b) { return m[b][a]; });
      for (y = 0; y < n - 1; y++) for (x = 0; x < n - 1; x++) {
        var c = m[y][x];
        if (c === m[y][x + 1] && c === m[y + 1][x] && c === m[y + 1][x + 1]) pen += 3;
      }
      for (y = 0; y < n; y++) for (x = 0; x < n; x++) if (m[y][x]) escuros++;
      var total = n * n;
      pen += (Math.ceil(Math.abs(escuros * 20 - total * 10) / total) - 1) * 10;
      return pen;
    }
    var melhor = 0, menor = Infinity;
    for (var k2 = 0; k2 < 8; k2++) {
      aplica(k2); formato(k2);
      var pz = penalidade();
      if (pz < menor) { menor = pz; melhor = k2; }
      aplica(k2);
    }
    aplica(melhor); formato(melhor);
    return m;
  }

  // ---------- página ----------
  function desenha(alvo, matriz, rotulo) {
    var NS = "http://www.w3.org/2000/svg", n = matriz.length, borda = 4, d = "";
    for (var y = 0; y < n; y++) for (var x = 0; x < n; x++) if (matriz[y][x]) d += "M" + (x + borda) + " " + (y + borda) + "h1v1h-1z";
    var svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 " + (n + borda * 2) + " " + (n + borda * 2));
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", rotulo);
    svg.setAttribute("shape-rendering", "crispEdges");
    var fundo = document.createElementNS(NS, "rect");
    fundo.setAttribute("width", "100%"); fundo.setAttribute("height", "100%"); fundo.setAttribute("fill", "#fff");
    var tinta = document.createElementNS(NS, "path");
    tinta.setAttribute("d", d); tinta.setAttribute("fill", "#000");
    svg.appendChild(fundo); svg.appendChild(tinta);
    alvo.replaceChildren(svg);
  }

  // "12,5" -> "12.50"; vazio ou inválido -> ""
  function normalizaValor(t) {
    t = String(t || "").replace(/\s|R\$/gi, "").replace(/\.(?=\d{3}(\D|$))/g, "").replace(",", ".");
    if (!/^\d{1,5}(\.\d{1,2})?$/.test(t)) return "";
    var num = Number(t);
    return num > 0 ? num.toFixed(2) : "";
  }
  function emReais(v) {
    var partes = v.split("."), inteiro = partes[0].replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    return "R$ " + inteiro + "," + partes[1];
  }

  function liga_cartao(c) {
    var chave = c.dataset.chave, nome = c.dataset.nome, cidade = c.dataset.cidade;
    var alvo = c.querySelector(".pix-qr"), botao = c.querySelector("button.copiar");
    var outro = c.querySelector(".pix-outro"), campoOutro = c.querySelector("input.pix-outro-valor");
    var aviso = c.querySelector(".estado-copia");
    function atual() {
      var marcado = c.querySelector("input[name=pix-valor]:checked");
      if (!marcado) return "";
      if (marcado.value === "outro") return normalizaValor(campoOutro.value);
      return normalizaValor(marcado.value);
    }
    function atualiza() {
      var marcado = c.querySelector("input[name=pix-valor]:checked");
      outro.hidden = !(marcado && marcado.value === "outro");
      var valor = atual(), codigo = codigoPix(chave, nome, cidade, valor);
      botao.dataset.copiar = codigo;
      desenha(alvo, qr(codigo), valor ? "QR Code do Pix de " + emReais(valor) + " para apoiar o RAMS"
        : "QR Code do Pix para apoiar o RAMS, com o valor escolhido no app do banco");
      if (aviso) aviso.textContent = "";
    }
    c.addEventListener("change", atualiza);
    campoOutro.addEventListener("input", atualiza);
    botao.addEventListener("click", function () {
      var texto = botao.dataset.copiar;
      function dizer(msg) { if (aviso) aviso.textContent = msg; }
      function antigo() {
        var caixa = document.createElement("textarea");
        caixa.value = texto; caixa.setAttribute("readonly", ""); caixa.style.position = "fixed"; caixa.style.opacity = "0";
        document.body.appendChild(caixa); caixa.select();
        var ok = false; try { ok = document.execCommand("copy"); } catch (e) {}
        document.body.removeChild(caixa); botao.focus();
        dizer(ok ? botao.dataset.ok : botao.dataset.falha);
      }
      if (navigator.clipboard && navigator.clipboard.writeText)
        navigator.clipboard.writeText(texto).then(function () { dizer(botao.dataset.ok); }, antigo);
      else antigo();
    });
    c.classList.add("pix-pronto");
    atualiza();
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { codigoPix: codigoPix, crc16: crc16, qr: qr, normalizaValor: normalizaValor };
  } else {
    document.addEventListener("DOMContentLoaded", function () {
      Array.prototype.forEach.call(document.querySelectorAll(".caminho.pix[data-chave]"), liga_cartao);
    });
  }
})();
