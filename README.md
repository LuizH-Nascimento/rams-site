# Site do RAMS

Página estática, sem build para servir, no tema Ametista fixo, em 14 idiomas.

- `index.html`: página em português (Brasil) com O que é, Por que usar, Recursos, Perguntas e Download.
- `en/`, `es/`, `fr/`, `de/`, `it/`, `ru/`, `tr/`, `ar/` (da direita para a esquerda), `hi/`, `id/`, `ja/`, `ko/`, `zh/`: a mesma página em cada idioma.
- `css/site.css`: visual do app (degradê, botões sem borda, cartões de vidro). Contraste medido acima de 4,5:1.
- `js/idioma.js`: só melhora o seletor de idioma (Esc e clique fora fecham). Sem ele o seletor funciona igual.
- `img/ram-ativo.svg`: carneiro oficial ativo, olho afiado (opção B).
- `img/ram-ativo-pequeno.svg`: versão para tamanhos pequenos (favicon e logo do topo), olhos maiores e contorno grosso (opção C).

## Textos e idiomas

As páginas são geradas a partir de `_fonte/textos/<idioma>.json`. Depois de mudar um texto, rode
`python -I _fonte/gerar.py` na raiz do repositório. Para um idioma novo, crie o JSON com as mesmas
chaves do `pt-BR.json` e acrescente uma linha em `IDIOMAS` no `gerar.py`.
As traduções foram feitas por IA e ainda não foram revisadas por falantes nativos.

Para ver localmente: `python -m http.server 8795` e abrir http://127.0.0.1:8795/.
O botão Download mostra "Download em breve" enquanto `RELEASES` estiver vazio no `gerar.py`.

## Contribuir

A branch `main` é protegida: mudanças entram só por pull request, sem push direto, sem force push e sem apagar a branch.
