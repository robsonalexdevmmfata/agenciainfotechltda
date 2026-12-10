# Mais Vendidos — Shopee & TikTok Shop (sem API, sem Firecrawl)

Protótipo da Agencia Info Tech: monitora produtos mais vendidos salvando
tudo em **SQLite local** (`data/produtos.db`) — sem Supabase, sem servidor externo.

## Como rodar

```bash
cd scraper-mais-vendidos
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
.venv/bin/python -m app.seed_demo        # opcional: dados de DEMONSTRAÇÃO
.venv/bin/uvicorn app.main:app --port 8000
# abrir http://127.0.0.1:8000
```

Coleta pela linha de comando: `.venv/bin/python -m app.coletor shopee "vestido"`
ou pelo botão **Coletar agora** no painel.

## Como funciona a coleta (app/coletor.py)

1. Playwright abre a página pública de busca ordenada por vendas, com
   user-agent real, pausas aleatórias e rolagem humana.
2. **Intercepta o JSON interno** que a própria página pede
   (Shopee `/api/v4/search/search_items`) — sem API oficial.
3. Fallback: parsing do DOM renderizado.
4. Captcha/bloqueio/login → **para e registra o erro** (tabela `execucoes`),
   sem resolver captcha e sem usar login de ninguém.

## Banco (SQLite)

- `produtos`: plataforma, título, preço, vendas, comissão, loja, URL,
  imagem, categoria, `fonte` (`real` ou `demonstracao`).
- `coletas`: histórico por produto com timestamp (preço/vendas/posição)
  → página do produto mostra a evolução.
- `execucoes`: log de cada coleta (ok/bloqueado + motivo).

## ⚠️ Teste real feito em 10/12/2026 — BLOQUEADO NESTE AMBIENTE

A coleta real foi testada uma vez (Shopee, termo "vestido") e **não
funcionou neste servidor**: a rede da VM não tem saída direta para
shopee.com.br/tiktok.com (`ERR_TUNNEL_CONNECTION_FAILED`). Não foi
captcha da Shopee — foi a rede do ambiente. Por isso o painel vem com
5 produtos marcados **DEMONSTRAÇÃO** (selo laranja), nunca como reais.

Para coletar de verdade, em ordem de chance:
1. **Rodar na máquina do Alex** (IP residencial de Andradina) — maior chance.
2. Proxy residencial rotativo plugado no Playwright (`proxy=` no contexto).
3. Se cair captcha mesmo assim: reduzir frequência (1 coleta/hora por
   termo), variar termos, e aceitar que TikTok Shop costuma exigir
   login para ver vitrine — sem login, pode vir vazio.

Respeite os termos das plataformas e ritmo humano: coleta espaçada,
nada de rajada. Comissão de afiliado normalmente **não** aparece na
página pública — esse campo tende a ficar vazio na coleta real e pode
ser preenchido manualmente depois.

## Vercel + GitHub (10/12/2026)

- Painel publicado na Vercel (team infotech9) via `api/index.py` (ASGI serverless) + `vercel.json`.
- **SQLite na Vercel é efêmero** (`/tmp/produtos.db`): apaga a cada cold start/deploy. Serve para mostrar o painel; persistência de verdade é o SQLite local rodando na máquina do Alex.
- **Coleta real NÃO roda na Vercel** (sem Playwright/Chromium no serverless e IP de datacenter é bloqueado por Shopee/TikTok). O painel online mostra produtos de **DEMONSTRAÇÃO** marcados com selo. Para dados reais: rodar o coletor local (IP residencial) ou com proxy residencial — ver seção de bloqueio acima.
- `requirements.txt` = dependências leves da Vercel; `requirements-local.txt` = completo (Playwright + uvicorn) para rodar local.
- O banco `data/produtos.db` não vai para o GitHub (`.gitignore`); ele só contém demonstração.

## Render (Docker) — passo a passo p/ o Alex

O projeto já vem pronto: `Dockerfile` (Python + Playwright/Chromium,
FastAPI na porta `$PORT`) e `render.yaml` (Blueprint). Como não há
conector Render aqui, o login e a conexão do GitHub são do Alex:

1. Entre em https://render.com e crie conta / faça login (pode usar o GitHub).
2. **New + → Blueprint** e conecte o repositório
   `robsonalexdevmmfata/agenciainfotechltda`.
3. Quando pedir o caminho do Blueprint, informe
   `scraper-mais-vendidos/render.yaml` e confirme a criação.
   - Alternativa manual: **New + → Web Service**, mesmo repo,
     Runtime **Docker**, **Root Directory** `scraper-mais-vendidos`,
     Health Check Path `/health`.
4. Aguarde o build (instala Chromium, demora alguns minutos) e abra a
   URL `https://scraper-mais-vendidos.onrender.com` que o Render gerar.
5. Variáveis de ambiente: `SCRAPER_DB=/data/produtos.db` (já no
   Blueprint) e, opcional, `SCRAPER_PROXY` com um proxy residencial
   (formato `http://usuario:senha@host:porta`) para a coleta.

### ⚠️ Limitações honestas no Render
- **Disco persistente é recurso PAGO no Render.** No plano **free** não
  há disco: o SQLite em `/data` **apaga a cada restart/deploy** e o
  serviço dorme após inatividade (primeiro acesso demora ~1 min).
  Para persistir de verdade: upgrade p/ plano pago + descomentar o
  bloco `disk:` no `render.yaml`. Sem isso, persistência real continua
  sendo o SQLite local na máquina do Alex.
- **Coleta real pode ser bloqueada mesmo no Render**: o IP é de
  datacenter e Shopee/TikTok Shop bloqueiam esse tipo de IP com
  frequência (captcha/página vazia). O coletor para e registra o erro
  em `execucoes`, sem forçar. Para dado real consistente, o caminho é
  **proxy residencial** (`SCRAPER_PROXY`) ou rodar o coletor local
  (IP residencial) e usar o Render só como painel.
- Produtos com selo **DEMONSTRAÇÃO** não são dados reais.

## Radar v2 — visual premium + hashtags virais (10/12/2026)

Front refeito estilo **radar de produtos virais** (dark premium, responsivo):
cards com imagem, badge Shopee/TikTok Shop, posição no ranking, variação
▲▼ vs coleta anterior, sparkline de evolução, busca e filtros por
plataforma/categoria. Seções: **Radar (mais vendidos)**, **🔥 Produtos em
alta** (maior crescimento), **#️⃣ Hashtags virais** (volume + tendência,
ligadas a produtos/categorias) e **🏷️ Categorias em alta**. Página do
produto com gráfico de evolução e hashtags p/ usar no vídeo.

Banco ganhou tabelas `hashtags` e `produto_hashtags`; o coletor extrai
hashtags que a própria fonte traz (título/descrição/texto do card), sem
inventar. APIs: `/api/ranking`, `/api/hashtags`, `/api/em-alta`,
`/api/categorias`. Demonstração (produtos E hashtags) continua marcada
**DEMONSTRAÇÃO**; dado real depende de coleta local/proxy residencial.
