# Site do RAMS

Página estática, sem build para servir, no tema Ametista fixo, em 14 idiomas.

- `index.html`: página em português (Brasil) com O que é, Por que usar, Recursos, Perguntas e Download.
- `en/`, `es/`, `fr/`, `de/`, `it/`, `ru/`, `tr/`, `ar/` (da direita para a esquerda), `hi/`, `id/`, `ja/`, `ko/`, `zh/`: a mesma página em cada idioma.
- `css/site.css`: visual do app (degradê, botões sem borda, cartões de vidro). Contraste medido acima de 4,5:1.
- `js/idioma.js`: só melhora o seletor de idioma (Esc e clique fora fecham). Sem ele o seletor funciona igual.
- `img/hades/`: o mascote Hades v7 (pacote de D:\Rams\Saidas\Carneiro_Hades\pacote_v7\site). `hades_calmo.svg` no topo, `hades_feito.svg` no download, `favicon.svg` na marca e na aba, PNG dos ícones e `og-1200x630.png` para compartilhamento.
- `site.webmanifest`: ícones 192 e 512 (também maskable).
- `img/hades/anim/`: gerado por `_fonte/hades_quadros.py` (rodar à mão só se o desenho mudar; lê o pacote v7 em `D:\Rams\Saidas`). Hades reto e sem fundo; cada chama é uma tira de 10 desenhos trocados em degraus pelo CSS, como stop motion. `img/hefesto/`: gerado por `_fonte/hefesto_bolha.py`, bolha parada e os quadros da martelada. `js/animacoes.js`: para o Hades fora da tela e revela ao rolar. `js/hefesto.js`: balão do Hefesto. Com "reduzir movimento" só o fogo em quadros e o toque do Hefesto animam (trocas de desenho no lugar); entrada, respiração e revelar ao rolar ficam parados.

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

## Páginas da beta

`beta-condicoes/`, `beta-privacidade/`, `beta-instalar/` e `beta-perguntas/`: só em português, por convite, fora do menu e da busca (`noindex`), sem JavaScript.

- O texto fica em `_fonte/textos/beta/*.md` e sai igual na página. Quem cuida dele mexe em `D:\Rams\Saidas\Beta\textos`. Para trazer uma mudança e gerar tudo de novo: `python -I _fonte/beta.py`.
- O que ainda diz `[a preencher: ...]` aparece marcado na página. Preencha no texto de origem: e-mail e endereço `https://` viram link sozinhos, e `[nome do link](https://...)` também funciona.
- `css/beta.css` vale só nessas páginas. A letra acompanha o tamanho escolhido no navegador.

## Conferir antes de publicar

- `python -I _fonte/conferir_beta.py` confere o texto, os títulos, os links, o arquivo da trava e procura chaves na pasta e em toda a história da branch. **Rode antes de cada envio**: o repositório é público, e uma chave enviada já vazou.
- `python -I _fonte/conferir_beta.py publicar` faz o mesmo e falha enquanto sobrar algo a preencher. O GitHub roda isso em todo pedido de junção para a `main` (`.github/workflows/conferir.yml`). Para impedir a junção de verdade, a conferência `pode-publicar` precisa estar marcada como obrigatória na proteção da `main`.

## Trava remota da beta

`trava/beta.txt` é a cópia assinada de "nada parado", número 1. **Publicar este site não liga a trava**: o app lê `https://rams-oficial.pages.dev/trava/beta.txt`, que sai de outro projeto. O passo a passo está em `docs/app/mobile/TRAVA_REMOTA.md`, no projeto do app. Não edite o arquivo à mão: uma letra diferente e os celulares o ignoram. Nenhuma chave entra neste repositório.
