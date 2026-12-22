# Site do RAMS

Página estática, sem build para servir, no tema Ametista fixo, em 14 idiomas.

- `index.html`: página em português (Brasil) com O que é, Por que usar, Recursos, Perguntas e Download.
- `en/`, `es/`, `fr/`, `de/`, `it/`, `ru/`, `tr/`, `ar/` (da direita para a esquerda), `hi/`, `id/`, `ja/`, `ko/`, `zh/`: a mesma página em cada idioma.
- `css/site.css`: visual do app (degradê, botões sem borda, cartões de vidro). Contraste medido acima de 4,5:1.
- `js/idioma.js`: só melhora o seletor de idioma (Esc e clique fora fecham). Sem ele o seletor funciona igual.
- `img/hades/`: o mascote Hades v7 (pacote de D:\Rams\Saidas\Carneiro_Hades\pacote_v7\site). `hades_calmo.svg` no topo, `hades_feito.svg` no download, `favicon.svg` na marca e na aba, PNG dos ícones e `og-1200x630.png` para compartilhamento.
- `site.webmanifest`: ícones 192 e 512 (também maskable).
- `img/hades/anim/`: gerado por `_fonte/hades_quadros.py` (rodar à mão só se o desenho mudar; lê o pacote v7 em `D:\Rams\Saidas`). Hades reto e sem fundo; cada chama é uma tira de 10 desenhos trocados em degraus pelo CSS, como stop motion. `img/hefesto/`: gerado por `_fonte/hefesto_bolha.py`, bolha parada e os quadros da martelada. `js/animacoes.js`: botão de pausa (fica salvo), para fora da tela e revela ao rolar. `js/hefesto.js`: balão do Hefesto. Com "reduzir movimento" só o fogo em quadros e o toque do Hefesto animam (trocas de desenho no lugar); entrada, respiração e revelar ao rolar ficam parados.

## Textos e idiomas

As páginas são geradas a partir de `_fonte/textos/<idioma>.json`. Depois de mudar um texto, rode
`python -I site/_fonte/gerar.py` na raiz do repositório. Para um idioma novo, crie o JSON com as mesmas
chaves do `pt-BR.json` e acrescente uma linha em `IDIOMAS` no `gerar.py`.
As traduções foram feitas por IA e ainda não foram revisadas por falantes nativos.

Para ver localmente: `python -m http.server 8795 --directory site` e abrir http://127.0.0.1:8795/.
O botão Download aponta para a página de Releases do GitHub. O site ainda não está publicado.

## Ligar o apoio e o download

No topo do `gerar.py`, preencha e rode o gerador de novo. Cada item vazio aparece como "em breve", sem link.
- `RELEASES`: página de versões do GitHub.
- `SPONSORS`: `https://github.com/sponsors/<usuário>`. No nível de apoio, ligue o acesso ao repositório privado (é a recompensa prometida: acesso antecipado ao código).
- `KOFI`: `https://ko-fi.com/<usuário>`. Aparecem dois botões, "um café, uma vez" e "apoio mensal". Os dois abrem `<endereço>/tiers`, a página do Ko-fi que mostra a caixa de doação com as opções "One time" e "Monthly" (em 20/12/2026 a página principal não mostrava a caixa).
- `PIX_CHAVE` (chave **aleatória**; CPF, telefone e e-mail são recusados pelo gerador), `PIX_NOME` e `PIX_CIDADE` (como no banco). O site monta sozinho o código Pix Copia e Cola (BR Code, Pix estático, com CRC16) e desenha o QR Code no navegador (`js/pix.js`), sem serviço de terceiro. Valores sugeridos em `PIX_VALORES`, mais "outro valor". O Pix só aparece na página em português.
- `BETA_URL`: o recebedor do formulário de testador beta (o endereço dele entra sozinho na CSP).

## Idioma automático

Só a página inicial (português) escolhe o idioma: primeiro a escolha que a pessoa fez no seletor (guardada no navegador), senão o idioma do navegador, e inglês se não for um dos 14. Não usa IP nem rastreador. As páginas de cada idioma nunca redirecionam, então os links continuam compartilháveis. O `js/auto-idioma.js` é gerado pelo `gerar.py`.
