# JHF Labs

Site da JHF Labs: catálogo, página de cada jogo e app, contato, sobre, suporte, privacidade, termos e exclusão de conta, em português e inglês.

## Como mudar

As páginas são geradas. Não edite os `index.html`: eles são refeitos a cada geração.

1. Edite o texto ou o dado:
   - `tools/config.py`: e-mail, domínio, LinkedIn, foto e links das lojas
   - `tools/textos_pt.py` e `tools/textos_en.py`: textos das páginas
   - `content/pt/` e `content/en/`: políticas e termos
   - `assets/site.css`: fonte, layout e as cores de cada jogo e app (no começo do arquivo)
2. Rode `python3 tools/build.py`. Só precisa do Python, sem instalar nada.
3. Veja no computador: `python3 -m http.server 8792` e abra http://localhost:8792

Mudou uma política? Troque também a data em `updated` e `updated_m`, nos dois arquivos de textos.

## Endereços para as lojas

| Página | Português | Inglês |
|---|---|---|
| Privacidade | `/capy/privacidade/` | `/en/capy/privacy/` |
| Suporte | `/capy/suporte/` | `/en/capy/support/` |
| Termos | `/capy/termos/` | `/en/capy/terms/` |
| Exclusão | `/capy/apagar-dados/` | `/en/capy/delete-data/` |

Para os outros, troque `capy` por `takeone` ou `cidinha`. Neles, a exclusão fica em `/excluir-conta/` e `/delete-account/`.

## Publicar

O GitHub Pages publica a branch `main`, pasta raiz: https://snvinni.github.io/jhf-labs/

Para usar um domínio próprio, troque `BASE_URL` em `tools/config.py`, gere de novo, crie o arquivo `CNAME` na raiz com o domínio e configure o domínio em Settings, Pages.
