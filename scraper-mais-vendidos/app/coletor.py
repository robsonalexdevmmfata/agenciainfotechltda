"""
Coletor SEM API oficial e SEM Firecrawl.

Estratégia (isolada neste módulo — troque aqui sem mexer no painel):
1. Playwright (Chromium headless) abre a página pública de busca/ranking
   com user-agent real, pausas aleatórias e rolagem humana.
2. Intercepta respostas JSON internas que a própria página pede
   (Shopee: /api/v4/search/search_items; TikTok: endpoints de produto)
   — é o dado mais limpo, sem API oficial.
3. Fallback: parsing do DOM renderizado (links de produto + texto).
4. Se aparecer captcha/bloqueio/login: PARA, registra o erro em
   `execucoes` e NÃO força (sem resolver captcha, sem login do Alex).

Anti-bot real: Shopee e TikTok Shop bloqueiam IP de datacenter com
frequência. Para uso sério: proxy residencial rotativo e/ou rodar na
máquina do Alex (IP residencial). Ver README.
"""
import asyncio, os, random, re
from . import db

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

ALVOS = {
    "shopee": "https://shopee.com.br/search?keyword={q}&sortBy=sales",
    "tiktok": "https://www.tiktok.com/shop/br/search?q={q}",
}
SINAIS_BLOQUEIO = ["captcha", "verify", "verifique", "robot", "access denied",
                   "too many requests", "faça login", "log in to continue"]

def extrair_hashtags(*textos):
    """Hashtags que a própria fonte traz (título/descrição/texto do card).
    Sem inventar: só o que aparece no texto coletado."""
    tags, vistos = [], set()
    for t in textos:
        for m in re.findall(r"#([\wÀ-ÿ]{2,40})", t or ""):
            tag = "#" + m.lower()
            if tag not in vistos:
                vistos.add(tag); tags.append(tag)
    return tags[:10]

def _num(txt):
    if not txt: return None
    t = txt.lower().replace(".", "").replace(",", ".")
    m = re.search(r"([\d.]+)\s*(mil|k)?", t)
    if not m: return None
    v = float(m.group(1))
    if m.group(2): v *= 1000
    return v

def _extrair_shopee_json(data):
    itens = []
    for it in (data.get("items") or []):
        b = it.get("item_basic") or it
        if not b.get("name"): continue
        itens.append({
            "plataforma": "shopee", "titulo": b["name"],
            "preco": (b.get("price") or 0) / 100000 or None,
            "vendas": b.get("historical_sold") or b.get("sold"),
            "comissao": None, "loja": b.get("shop_name"),
            "url": f"https://shopee.com.br/product/{b.get('shopid')}/{b.get('itemid')}",
            "imagem": (f"https://down-br.img.susercontent.com/file/{b['image']}"
                       if b.get("image") else None),
            "categoria": None, "fonte": "real",
            "hashtags": extrair_hashtags(b["name"], b.get("description"))})
    return itens

async def _coletar(plataforma, termo, limite=30):
    from playwright.async_api import async_playwright
    capturados, json_hits = [], []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        proxy = os.environ.get("SCRAPER_PROXY")
        ctx = await browser.new_context(user_agent=UA, locale="pt-BR",
                                        proxy={"server": proxy} if proxy else None,
                                        viewport={"width": 1366, "height": 900})
        page = await ctx.new_page()

        async def on_response(resp):
            u = resp.url
            if "search_items" in u or "/api/v4/" in u:
                try:
                    data = await resp.json()
                    json_hits.extend(_extrair_shopee_json(data))
                except Exception:
                    pass
        page.on("response", on_response)

        url = ALVOS[plataforma].format(q=termo.replace(" ", "%20"))
        resp = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        status = resp.status if resp else 0
        await page.wait_for_timeout(random.randint(2500, 4500))
        for _ in range(4):  # rolagem humana
            await page.mouse.wheel(0, random.randint(600, 1100))
            await page.wait_for_timeout(random.randint(900, 1800))

        texto = (await page.inner_text("body"))[:4000].lower()
        titulo = await page.title()
        if status in (403, 429) or any(s in texto for s in SINAIS_BLOQUEIO):
            await browser.close()
            raise RuntimeError(f"Bloqueio/captcha detectado (HTTP {status}, título: {titulo!r}). "
                               "Coleta interrompida sem forçar.")

        if json_hits:
            capturados = json_hits
        else:  # fallback DOM: links de produto
            links = await page.eval_on_selector_all(
                "a[href*='/product/'], a[href*='-i.'], a[href*='/pdp/']",
                """els => els.slice(0,60).map(a => ({href:a.href,
                     texto:(a.innerText||'').slice(0,300),
                     img:(a.querySelector('img')||{}).src||null}))""")
            for l in links:
                linhas = [x.strip() for x in l["texto"].split("\n") if x.strip()]
                if not linhas: continue
                preco = next((_num(x) for x in linhas if "R$" in x), None)
                vendas = next((_num(x) for x in linhas if "vendid" in x.lower()), None)
                capturados.append({
                    "plataforma": plataforma, "titulo": linhas[0][:160],
                    "preco": preco, "vendas": int(vendas) if vendas else None,
                    "comissao": None, "loja": None, "url": l["href"].split("?")[0],
                    "imagem": l["img"], "categoria": termo, "fonte": "real",
                    "hashtags": extrair_hashtags(l["texto"])})
        await browser.close()
    # dedup por url + posição no ranking
    vistos, out = set(), []
    for p in capturados:
        if p["url"] in vistos: continue
        vistos.add(p["url"]); p["posicao"] = len(out) + 1; out.append(p)
        if len(out) >= limite: break
    return out

def coletar(plataforma="shopee", termo="mais vendidos", limite=30):
    """Roda 1 coleta, salva no SQLite e registra a execução. Retorna dict."""
    db.init()
    try:
        produtos = asyncio.run(_coletar(plataforma, termo, limite))
        if not produtos:
            raise RuntimeError("Página abriu mas nenhum produto foi extraído "
                               "(layout mudou ou anti-bot silencioso).")
        for p in produtos:
            db.upsert_produto(p)
        db.registrar_execucao(plataforma, "ok", f"termo={termo!r}", len(produtos))
        return {"status": "ok", "qtd": len(produtos)}
    except Exception as e:
        db.registrar_execucao(plataforma, "bloqueado_ou_erro", str(e), 0)
        return {"status": "bloqueado_ou_erro", "detalhe": str(e), "qtd": 0}

if __name__ == "__main__":
    import sys
    print(coletar(sys.argv[1] if len(sys.argv) > 1 else "shopee",
                  sys.argv[2] if len(sys.argv) > 2 else "mais vendidos"))
