"""Radar de Produtos Virais — FastAPI + SQLite.
Shopee & TikTok Shop: mais vendidos, em alta, hashtags virais, categorias.
Rode: uvicorn app.main:app --port 8000"""
import html, os
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from . import db, coletor

app = FastAPI(title="Radar de Produtos Virais — Shopee & TikTok Shop")
db.init()

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#070b14;--bg2:#0b1220;--card:#101a2e;--card2:#0d1626;--line:#1e2c47;
--txt:#e8eefc;--mut:#8fa3c8;--acc:#22d3ee;--acc2:#a78bfa;--hot:#fb7185;
--ok:#34d399;--warn:#fbbf24;--shopee:#ee4d2d;--tiktok:#25f4ee}
body{font-family:'Segoe UI',system-ui,-apple-system,sans-serif;background:
 radial-gradient(1100px 500px at 85% -10%,rgba(167,139,250,.22),transparent 60%),
 radial-gradient(900px 480px at -10% 0%,rgba(34,211,238,.16),transparent 55%),var(--bg);
 color:var(--txt);min-height:100vh}
a{color:inherit;text-decoration:none}
.wrap{max-width:1280px;margin:0 auto;padding:20px 16px 60px}
header{display:flex;align-items:center;gap:16px;flex-wrap:wrap;padding:14px 0 6px}
.radar{width:64px;height:64px;border-radius:50%;flex:none;position:relative;
 background:radial-gradient(circle,transparent 0 30%,rgba(34,211,238,.18) 31% 32%,transparent 33% 55%,rgba(34,211,238,.18) 56% 57%,transparent 58%),
 conic-gradient(from 0deg,rgba(34,211,238,.85),transparent 70deg,transparent);
 border:2px solid rgba(34,211,238,.55);animation:girar 4s linear infinite;
 box-shadow:0 0 26px rgba(34,211,238,.35)}
.radar:after{content:'';position:absolute;inset:46%;border-radius:50%;background:var(--acc)}
@keyframes girar{to{transform:rotate(360deg)}}
h1{font-size:clamp(24px,4.5vw,38px);letter-spacing:-.5px;line-height:1.05}
h1 .grad{background:linear-gradient(90deg,var(--acc),var(--acc2),var(--hot));
 -webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--mut);margin-top:4px;font-size:14px}
.live{margin-left:auto;display:flex;align-items:center;gap:8px;background:var(--card);
 border:1px solid var(--line);padding:9px 14px;border-radius:999px;font-size:13px;color:var(--mut)}
.dot{width:9px;height:9px;border-radius:50%;background:var(--ok);box-shadow:0 0 10px var(--ok);animation:pulso 1.6s infinite}
@keyframes pulso{50%{opacity:.35}}
.aviso{margin:16px 0;padding:13px 16px;border-radius:14px;font-size:14px;line-height:1.5;
 background:linear-gradient(90deg,rgba(251,191,36,.14),rgba(251,113,133,.10));
 border:1px solid rgba(251,191,36,.45)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0}
.stat{background:linear-gradient(160deg,var(--card),var(--card2));border:1px solid var(--line);
 border-radius:16px;padding:16px}
.stat b{font-size:26px;display:block}
.stat span{color:var(--mut);font-size:12.5px;text-transform:uppercase;letter-spacing:.6px}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;background:var(--card2);
 border:1px solid var(--line);border-radius:16px;padding:12px;margin:14px 0}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{padding:8px 15px;border-radius:999px;border:1px solid var(--line);background:var(--card);
 color:var(--mut);font-size:13.5px;font-weight:600;transition:.15s}
.chip:hover{color:var(--txt);border-color:var(--acc)}
.chip.on{background:linear-gradient(90deg,var(--acc),var(--acc2));color:#06121f;border-color:transparent}
.chip.shopee.on{background:var(--shopee);color:#fff}
.chip.tiktok.on{background:linear-gradient(90deg,#25f4ee,#fe2c55);color:#0b0b12}
form.busca{display:flex;gap:8px;flex:1;min-width:220px}
input,select{background:#0a1322;border:1px solid var(--line);color:var(--txt);
 border-radius:11px;padding:10px 13px;font-size:14px;outline:none}
input:focus,select:focus{border-color:var(--acc)}
input{flex:1;min-width:0}
button{background:linear-gradient(90deg,var(--acc),var(--acc2));color:#06121f;border:0;
 border-radius:11px;padding:10px 18px;font-weight:800;cursor:pointer;font-size:14px}
button:hover{filter:brightness(1.12)}
h2{font-size:21px;margin:30px 0 4px;display:flex;align-items:center;gap:9px}
.h2sub{color:var(--mut);font-size:13.5px;margin-bottom:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(255px,1fr));gap:16px}
.card{background:linear-gradient(165deg,var(--card),var(--card2));border:1px solid var(--line);
 border-radius:18px;overflow:hidden;transition:.18s;position:relative}
.card:hover{transform:translateY(-4px);border-color:rgba(34,211,238,.55);
 box-shadow:0 14px 34px rgba(0,0,0,.45)}
.thumb{position:relative;aspect-ratio:1.25;background:#0a1322}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.pos{position:absolute;top:10px;left:10px;background:rgba(4,8,16,.82);backdrop-filter:blur(4px);
 border:1px solid var(--line);border-radius:10px;padding:4px 10px;font-weight:900;font-size:15px}
.pos.top{background:linear-gradient(90deg,#f59e0b,#f97316);color:#1a1002;border:0}
.plat{position:absolute;top:10px;right:10px;border-radius:999px;padding:4px 11px;
 font-size:11.5px;font-weight:900;letter-spacing:.4px}
.plat.shopee{background:var(--shopee);color:#fff}
.plat.tiktok{background:#0b0b12;color:var(--tiktok);border:1px solid rgba(37,244,238,.6)}
.demo{position:absolute;bottom:10px;left:10px;background:var(--warn);color:#241a02;
 border-radius:7px;padding:3px 8px;font-size:10.5px;font-weight:900;letter-spacing:.5px}
.real{position:absolute;bottom:10px;left:10px;background:var(--ok);color:#03251a;
 border-radius:7px;padding:3px 8px;font-size:10.5px;font-weight:900}
.corpo{padding:14px 15px 15px}
.titulo{font-weight:700;font-size:15px;line-height:1.35;min-height:40px;
 display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.loja{color:var(--mut);font-size:12.5px;margin-top:3px}
.linha{display:flex;align-items:flex-end;justify-content:space-between;gap:8px;margin-top:11px}
.preco{font-size:21px;font-weight:900;color:var(--acc)}
.vendas{text-align:right;font-size:13px;color:var(--mut)}
.vendas b{color:var(--txt);font-size:15px;display:block}
.var{font-weight:800;font-size:12.5px}
.up{color:var(--ok)} .down{color:var(--hot)} .flat{color:var(--mut)}
.meta{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:10px;
 padding-top:10px;border-top:1px dashed var(--line);font-size:12.5px;color:var(--mut)}
.comissao{color:var(--warn);font-weight:800}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.tag{font-size:11.5px;color:var(--acc);background:rgba(34,211,238,.10);
 border:1px solid rgba(34,211,238,.3);padding:3px 8px;border-radius:999px}
.alta{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.alta .item{display:flex;gap:13px;align-items:center;background:linear-gradient(160deg,var(--card),var(--card2));
 border:1px solid var(--line);border-radius:16px;padding:12px;transition:.15s}
.alta .item:hover{border-color:rgba(251,113,133,.6);transform:translateY(-2px)}
.alta img{width:62px;height:62px;border-radius:12px;object-fit:cover;flex:none}
.alta .t{font-weight:700;font-size:14px;line-height:1.3;display:-webkit-box;
 -webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.fogo{font-size:20px}
.hashgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}
.hash{background:linear-gradient(160deg,var(--card),var(--card2));border:1px solid var(--line);
 border-radius:16px;padding:15px}
.hash .tagname{font-size:18px;font-weight:900;color:var(--acc)}
.hash .vol{color:var(--mut);font-size:13px;margin-top:2px}
.barra{height:8px;border-radius:99px;background:#0a1322;margin:11px 0 8px;overflow:hidden}
.barra i{display:block;height:100%;border-radius:99px;
 background:linear-gradient(90deg,var(--acc),var(--acc2),var(--hot))}
.hash .rod{display:flex;justify-content:space-between;font-size:12.5px;color:var(--mut)}
.catgrid{display:flex;gap:10px;flex-wrap:wrap}
.cat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:13px 16px;min-width:150px}
.cat b{display:block;font-size:15px}.cat span{color:var(--mut);font-size:12.5px}
.coletar{display:flex;gap:9px;flex-wrap:wrap;align-items:center;background:var(--card2);
 border:1px solid var(--line);border-radius:16px;padding:13px;margin-top:26px}
.coletar small{color:var(--mut)}
.log{margin-top:18px;color:var(--mut);font-size:13px;line-height:1.9}
.log b{color:var(--txt)}
footer{margin-top:38px;color:var(--mut);font-size:12.5px;text-align:center;line-height:1.7}
.vazio{padding:34px;text-align:center;color:var(--mut);background:var(--card2);
 border:1px dashed var(--line);border-radius:16px}
@media(max-width:640px){.live{display:none}.grid{grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:11px}
 .preco{font-size:17px}.titulo{font-size:13.5px;min-height:36px}}
"""

def fmt(n):
    if n is None: return "—"
    n = float(n)
    if n >= 1_000_000: return f"{n/1_000_000:.1f}".replace(".", ",") + " mi"
    if n >= 1_000: return f"{n/1_000:.1f}".replace(".", ",") + " mil"
    return f"{int(n)}"

def spark_svg(valores, w=92, h=30):
    if not valores or len(valores) < 2: return ""
    mn, mx = min(valores), max(valores); rg = (mx - mn) or 1
    pts = " ".join(f"{i*(w/(len(valores)-1)):.1f},{h-3-((v-mn)/rg)*(h-6):.1f}"
                   for i, v in enumerate(valores))
    cor = "#34d399" if valores[-1] >= valores[0] else "#fb7185"
    return (f"<svg width='{w}' height='{h}' viewBox='0 0 {w} {h}'>"
            f"<polyline points='{pts}' fill='none' stroke='{cor}' stroke-width='2.4' "
            f"stroke-linejoin='round' stroke-linecap='round'/></svg>")

def variacao_html(p):
    v = p.get("variacao_pct")
    if v is None: return "<span class='var flat'>— sem histórico</span>"
    cls, seta = ("up", "▲") if v > 0 else (("down", "▼") if v < 0 else ("flat", "●"))
    return f"<span class='var {cls}'>{seta} {abs(v):.1f}%</span>".replace(".", ",")

def plat_badge(p):
    return ("<span class='plat shopee'>🛍️ SHOPEE</span>" if p["plataforma"] == "shopee"
            else "<span class='plat tiktok'>♪ TIKTOK SHOP</span>")

def selo(p):
    return ("<span class='demo'>DEMONSTRAÇÃO</span>" if p["fonte"] == "demonstracao"
            else "<span class='real'>REAL</span>")

def card_html(p, pos):
    preco = f"R$ {p['preco']:.2f}".replace(".", ",") if p["preco"] else "—"
    com = f"<span class='comissao'>💰 {p['comissao']}% comissão</span>" if p["comissao"] else "<span>comissão —</span>"
    tags = "".join(f"<span class='tag'>{html.escape(t)}</span>" for t in p.get("hashtags", []))
    img = html.escape(p["imagem"]) if p["imagem"] else ""
    return f"""<article class='card'><a href='/produto/{p['id']}'>
      <div class='thumb'>{'<img loading=lazy src="'+img+'">' if img else ''}
        <span class='pos {"top" if pos<=3 else ""}'>#{pos}</span>{plat_badge(p)}{selo(p)}</div>
      <div class='corpo'><div class='titulo'>{html.escape(p['titulo'])}</div>
        <div class='loja'>{html.escape(p['loja'] or 'loja não informada')} · {html.escape(p['categoria'] or 'geral')}</div>
        <div class='linha'><div><div class='preco'>{preco}</div>{variacao_html(p)}</div>
          <div class='vendas'><b>{fmt(p['vendas'])}</b>vendidos</div></div>
        <div class='meta'>{com}{spark_svg(p.get('spark'))}</div>
        {'<div class=tags>'+tags+'</div>' if tags else ''}
      </div></a></article>"""

def pagina(titulo, corpo):
    return HTMLResponse(f"""<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<title>{titulo}</title><style>{CSS}</style></head><body><div class='wrap'>{corpo}
<footer>Radar de Produtos Virais · Agencia Info Tech · sem API oficial, sem Firecrawl —
coleta via navegador + JSON interno, para em captcha.<br>
Dado real depende de coleta local (IP residencial) ou proxy; demonstração vem marcada.</footer>
</div></body></html>""")

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/", response_class=HTMLResponse)
def home(plataforma: str = "", busca: str = "", categoria: str = ""):
    rows = db.ranking(plataforma or None, busca or None, categoria or None)
    alta = db.em_alta(6)
    tags = db.hashtags_virais(plataforma or None, 12)
    cats = db.categorias_em_alta(10)
    st = db.stats(); execs = db.execucoes(5)
    maxvol = max([t["volume"] or 0 for t in tags], default=1) or 1
    aviso = ""
    if st["demo"]:
        aviso = ("<div class='aviso'>⚠️ <b>Modo demonstração:</b> os produtos e hashtags abaixo "
                 "são <b>exemplos marcados DEMONSTRAÇÃO</b> para você ver o radar funcionando. "
                 "A coleta real está bloqueada neste ambiente — dado de verdade vem rodando o "
                 "coletor na tua máquina (IP residencial) ou com proxy residencial no Render.</div>")
    def chip(valor, rotulo, cls=""):
        on = " on" if plataforma == valor else ""
        return f"<a class='chip {cls}{on}' href='/?plataforma={valor}'>{rotulo}</a>"
    cards = "".join(card_html(p, i) for i, p in enumerate(rows, 1)) or \
        "<div class='vazio'>Nenhum produto encontrado. Rode uma coleta ou limpe os filtros.</div>"
    alta_html = "".join(f"""<a class='item' href='/produto/{p['id']}'>
        {'<img src="'+html.escape(p['imagem'])+'">' if p['imagem'] else ''}
        <div style='flex:1;min-width:0'><div class='t'>{html.escape(p['titulo'])}</div>
        <div class='loja'>{'Shopee' if p['plataforma']=='shopee' else 'TikTok Shop'} · {fmt(p['vendas'])} vendidos</div>
        {variacao_html(p)} <span class='loja'>na última coleta</span></div>
        <span class='fogo'>🔥</span></a>""" for p in alta) or "<div class='vazio'>Sem histórico suficiente ainda.</div>"
    hash_html = "".join(f"""<div class='hash'><div class='tagname'>{html.escape(t['tag'])}</div>
        <div class='vol'>{'♪ TikTok' if t['plataforma']=='tiktok' else '🛍️ Shopee'} · {html.escape(t['categoria'] or 'geral')}
        {' · <b style=color:var(--warn)>DEMONSTRAÇÃO</b>' if t['fonte']=='demonstracao' else ''}</div>
        <div class='barra'><i style='width:{max(4, (t['volume'] or 0)/maxvol*100):.0f}%'></i></div>
        <div class='rod'><span>👁️ {fmt(t['volume'])} visualizações</span>
        <span class='var {"up" if (t['tendencia'] or 0)>=0 else "down"}'>{'▲' if (t['tendencia'] or 0)>=0 else '▼'} {abs(t['tendencia'] or 0):.1f}%</span>
        <span>{t['produtos']} produto(s)</span></div></div>""".replace(".", ",", 1) for t in tags) or \
        "<div class='vazio'>Nenhuma hashtag coletada ainda.</div>"
    cat_html = "".join(f"""<a class='cat' href='/?categoria={html.escape(c['categoria'])}'>
        <b>{html.escape(c['categoria'])}</b><span>{c['produtos']} produtos · {fmt(c['vendas'])} vendas</span></a>"""
        for c in cats)
    hist = "".join(f"<div>• {(e['finalizado_em'] or '')[:16].replace('T',' ')} — {e['plataforma']}: "
                   f"<b>{e['status']}</b> ({e['qtd']} produtos) {html.escape((e['detalhe'] or '')[:110])}</div>"
                   for e in execs) or "<div>Nenhuma coleta registrada ainda.</div>"
    return pagina("Radar de Produtos Virais", f"""
    <header><div class='radar'></div>
      <div><h1>Radar de <span class='grad'>Produtos Virais</span></h1>
      <div class='sub'>Shopee & TikTok Shop · mais vendidos, em alta e hashtags que estão bombando</div></div>
      <div class='live'><span class='dot'></span> monitorando</div></header>
    {aviso}
    <section class='stats'>
      <div class='stat'><b>{st['produtos']}</b><span>produtos no radar</span></div>
      <div class='stat'><b>{fmt(st['vendas'])}</b><span>vendas somadas</span></div>
      <div class='stat'><b>{st['tiktok'] or 0}</b><span>TikTok Shop</span></div>
      <div class='stat'><b>{st['shopee'] or 0}</b><span>Shopee</span></div>
      <div class='stat'><b>{st['hashtags']}</b><span>hashtags virais</span></div>
    </section>
    <div class='toolbar'><div class='chips'>{chip('','🌐 Todas')}{chip('tiktok','♪ TikTok Shop','tiktok')}{chip('shopee','🛍️ Shopee','shopee')}</div>
      <form class='busca' method='get'><input type='hidden' name='plataforma' value='{html.escape(plataforma)}'>
      <input name='busca' value='{html.escape(busca)}' placeholder='🔎 Buscar produto no radar...'>
      <button>Buscar</button></form></div>
    <h2>📡 Radar — mais vendidos</h2>
    <div class='h2sub'>Ranking por vendas{(' · categoria '+html.escape(categoria)) if categoria else ''} · variação vs coleta anterior</div>
    <section class='grid'>{cards}</section>
    <h2>🔥 Produtos em alta</h2>
    <div class='h2sub'>Maior crescimento de vendas entre as últimas coletas</div>
    <section class='alta'>{alta_html}</section>
    <h2>#️⃣ Hashtags virais</h2>
    <div class='h2sub'>Hashtags dos vídeos/produtos com volume e tendência — usa nos teus vídeos</div>
    <section class='hashgrid'>{hash_html}</section>
    <h2>🏷️ Categorias em alta</h2>
    <div class='h2sub'>Onde o dinheiro está girando agora</div>
    <section class='catgrid'>{cat_html}</section>
    <form class='coletar' method='post' action='/coletar'>
      <select name='plataforma'><option value='tiktok'>♪ TikTok Shop</option><option value='shopee'>🛍️ Shopee</option></select>
      <input name='termo' value='mais vendidos' style='max-width:260px'>
      <button>▶ Coletar agora</button>
      <small>Sem API oficial/Firecrawl · Playwright + JSON interno · para em captcha, sem forçar</small></form>
    <div class='log'><b>Últimas coletas</b>{hist}</div>""")

@app.post("/coletar")
def coletar(plataforma: str = Form(...), termo: str = Form("mais vendidos")):
    coletor.coletar(plataforma, termo)
    return RedirectResponse("/", status_code=303)

@app.get("/produto/{pid}", response_class=HTMLResponse)
def produto(pid: int):
    p, h, tags = db.historico(pid)
    if not p:
        return pagina("Não encontrado", "<h1>Produto não encontrado</h1><p><a href='/'>← voltar ao radar</a></p>")
    valores = [x["vendas"] for x in h if x["vendas"] is not None]
    linhas = "".join(f"<div>• {(x['coletado_em'] or '')[:16].replace('T',' ')} — "
                     f"R$ {x['preco']:.2f} · {fmt(x['vendas'])} vendas · posição #{x['posicao'] or '—'}</div>"
                     if x["preco"] else f"<div>• {(x['coletado_em'] or '')[:16]} — {fmt(x['vendas'])} vendas</div>"
                     for x in reversed(h))
    hash_html = "".join(f"""<div class='hash'><div class='tagname'>{html.escape(t['tag'])}</div>
        <div class='vol'>👁️ {fmt(t['volume'])} visualizações · tendência {t['tendencia'] or 0}%</div></div>"""
        for t in tags) or "<div class='vazio'>Sem hashtags ligadas a este produto ainda.</div>"
    preco = f"R$ {p['preco']:.2f}".replace(".", ",") if p["preco"] else "—"
    return pagina(html.escape(p["titulo"]), f"""
    <p style='margin:10px 0'><a href='/'>← voltar ao radar</a></p>
    <section class='grid' style='grid-template-columns:minmax(260px,420px) 1fr'>
      <article class='card'><div class='thumb'>{'<img src="'+html.escape(p['imagem'])+'">' if p['imagem'] else ''}
        {plat_badge(p)}{selo(p)}</div>
        <div class='corpo'><div class='titulo' style='min-height:0'>{html.escape(p['titulo'])}</div>
        <div class='loja'>{html.escape(p['loja'] or '')} · {html.escape(p['categoria'] or 'geral')}</div>
        <div class='linha'><div class='preco'>{preco}</div>
        <div class='vendas'><b>{fmt(p['vendas'])}</b>vendidos</div></div>
        <div class='meta'><span class='comissao'>💰 {p['comissao'] or '—'}% comissão</span>
        <a target='_blank' href='{html.escape(p['url'])}' style='color:var(--acc);font-weight:700'>ver na loja ↗</a></div>
        </div></article>
      <div><h2 style='margin-top:2px'>📈 Evolução de vendas</h2>
        <div class='h2sub'>Histórico das coletas salvas no SQLite</div>
        <div class='stat' style='margin-bottom:14px'>{spark_svg(valores, 520, 130)}</div>
        <div class='log'>{linhas or 'Sem histórico ainda.'}</div>
        <h2>#️⃣ Hashtags deste produto</h2><div class='h2sub'>Pra usar no vídeo de divulgação</div>
        <section class='hashgrid'>{hash_html}</section></div>
    </section>""")

@app.get("/api/ranking")
def api_ranking(plataforma: str = "", busca: str = "", categoria: str = ""):
    return db.ranking(plataforma or None, busca or None, categoria or None)

@app.get("/api/hashtags")
def api_hashtags(plataforma: str = ""):
    return db.hashtags_virais(plataforma or None)

@app.get("/api/em-alta")
def api_em_alta():
    return db.em_alta()

@app.get("/api/categorias")
def api_categorias():
    return db.categorias_em_alta()
