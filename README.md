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

O Sai, Salsicha! não tem conta nem recebe o progresso de ninguém, então não tem termos nem página de exclusão. Quem ainda vai ser lançado entra em `SOON`, em `tools/build.py`: ganha só privacidade e suporte, fora do catálogo. A política em espanhol fica em `content/es/` e entra no fim da página.

O desenho do cartão do Salsicha sai do repositório do jogo (teste `ArtesDaLojaTest.site`) e as telas, de `marketing/loja/artes/android`.

Para os outros, troque `capy` por `takeone` ou `cidinha`. Neles, a exclusão fica em `/excluir-conta/` e `/delete-account/`.

## Link para baixar o Capy

`/capy/baixar/` (e `/en/capy/download/`) é o link da bio e dos anúncios: no celular abre a loja do aparelho, e no computador mostra as duas. Para ver a página no celular sem sair dela, use `?escolher`. A origem vai no endereço, por exemplo `?utm_source=instagram&utm_medium=bio&utm_campaign=perfil`.

## Publicar

O GitHub Pages publica a branch `main`, pasta raiz: https://snvinni.github.io/jhf-labs/

## Vercel e domínio próprio

`vercel.json` já diz à Vercel que o site é só arquivos prontos, sem montagem. A barra no fim dos endereços (`trailingSlash`) é obrigatória: as páginas usam caminhos relativos e perdem o estilo sem ela. `.vercelignore` deixa de fora o que não é página. O desvio de `/jhf-labs/` serve à 404, que usa caminhos absolutos do endereço do GitHub enquanto o `BASE_URL` for ele.

O domínio é o `jhflabs.com` (`BASE_URL` em `tools/config.py`). Para mudar: troque ali, rode `python3 tools/build.py` e publique.

`app-ads.txt` autoriza os anúncios dos apps e precisa ficar na raiz do domínio que aparece como site do desenvolvedor nas lojas. É cópia do que está em `playtakeone.com`: se um mudar, mude o outro.

Não desligue o GitHub Pages nem crie um `CNAME`: os endereços antigos podem estar nas lojas e nos jogos já instalados.
