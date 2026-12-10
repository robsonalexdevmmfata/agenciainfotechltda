"""Painel web — FastAPI + SQLite. Rode: uvicorn app.main:app --port 8000"""
import html, os
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from . import db, coletor

app = FastAPI(title="Mais Vendidos — Shopee & TikTok Shop")
db.init()

CSS = """body{font-family:system-ui,sans-serif;margin:24px;background:#f6f7f9;color:#111}
table{border-collapse:collapse;width:100%;background:#fff}td,th{padding:8px;border-bottom:1px solid #e5e7eb;text-align:left}
.badge{background:#f59e0b;color:#fff;border-radius:6px;padding:2px 7px;font-size:12px;font-weight:700}
.real{background:#16a34a}.card{background:#fff;padding:16px;border-radius:10px;margin-bottom:16px}
input,select,button{padding:8px;margin-right:6px}img{width:52px;height:52px;object-fit:cover;border-radius:8px}"""

def pagina(corpo):
    aviso = ("<div class=card style='border:2px solid #f59e0b'><b>⚠️ Ambiente Vercel:</b> "
             "SQLite efêmero (/tmp) e coleta real bloqueada neste ambiente — "
             "produtos exibidos são <b>DEMONSTRAÇÃO</b>. Coleta de verdade: rodar local (IP residencial) ou proxy.</div>"
             if os.environ.get("VERCEL") else "")
    return HTMLResponse(f"<meta charset=utf-8><title>Mais Vendidos</title><style>{CSS}</style>{aviso}{corpo}")

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/", response_class=HTMLResponse)
def home(plataforma: str = "", busca: str = ""):
    rows = db.ranking(plataforma or None, busca or None)
    execs = db.execucoes(5)
    trs = ""
    for i, p in enumerate(rows, 1):
        selo = ('<span class="badge">DEMONSTRAÇÃO</span>' if p["fonte"] == "demonstracao"
                else '<span class="badge real">REAL</span>')
        preco = f"R$ {p['preco']:.2f}" if p["preco"] else "—"
        trs += (f"<tr><td>{i}</td><td>{'<img src='+html.escape(p['imagem'])+'>' if p['imagem'] else ''}</td>"
                f"<td><a href='/produto/{p['id']}'>{html.escape(p['titulo'])}</a> {selo}<br>"
                f"<small>{html.escape(p['plataforma'])} · {html.escape(p['loja'] or '')}</small></td>"
                f"<td>{preco}</td><td>{p['vendas'] or '—'}</td>"
                f"<td>{str(p['comissao'])+'%' if p['comissao'] else '—'}</td>"
                f"<td><a target=_blank href='{html.escape(p['url'])}'>abrir</a></td></tr>")
    hist = "".join(f"<li>{e['finalizado_em'][:19]} — {e['plataforma']}: <b>{e['status']}</b> "
                   f"({e['qtd']} produtos) {html.escape(e['detalhe'] or '')}</li>" for e in execs)
    return pagina(f"""
    <h1>🏆 Mais vendidos — Shopee & TikTok Shop</h1>
    <div class=card><form method=post action=/coletar>
      <select name=plataforma><option value=shopee>Shopee</option><option value=tiktok>TikTok Shop</option></select>
      <input name=termo value="mais vendidos" size=28>
      <button>▶ Coletar agora</button>
      <small>Sem API oficial/Firecrawl · Playwright + JSON interno · para em captcha</small></form></div>
    <div class=card><form method=get>
      <select name=plataforma><option value="">Todas</option>
      <option value=shopee {'selected' if plataforma=='shopee' else ''}>Shopee</option>
      <option value=tiktok {'selected' if plataforma=='tiktok' else ''}>TikTok Shop</option></select>
      <input name=busca value="{html.escape(busca)}" placeholder="Buscar produto...">
      <button>Filtrar</button></form></div>
    <table><tr><th>#</th><th></th><th>Produto</th><th>Preço</th><th>Vendas</th><th>Comissão</th><th></th></tr>{trs}</table>
    <div class=card><h3>Últimas coletas</h3><ul>{hist or '<li>nenhuma ainda</li>'}</ul></div>""")

@app.post("/coletar")
def coletar(plataforma: str = Form(...), termo: str = Form("mais vendidos")):
    coletor.coletar(plataforma, termo)
    return RedirectResponse("/", status_code=303)

@app.get("/produto/{pid}", response_class=HTMLResponse)
def produto(pid: int):
    p, h = db.historico(pid)
    if not p: return pagina("<h1>Produto não encontrado</h1><a href=/>voltar</a>")
    linhas = "".join(f"<tr><td>{x['coletado_em'][:19]}</td><td>{x['preco']}</td>"
                     f"<td>{x['vendas']}</td><td>{x['posicao']}</td></tr>" for x in h)
    return pagina(f"<a href=/>← voltar</a><h1>{html.escape(p['titulo'])}</h1>"
                  f"<p>{p['plataforma']} · fonte: <b>{p['fonte']}</b> · "
                  f"<a target=_blank href='{html.escape(p['url'])}'>ver na loja</a></p>"
                  f"<h3>Histórico de preço/vendas</h3><table><tr><th>Quando</th><th>Preço</th>"
                  f"<th>Vendas</th><th>Posição</th></tr>{linhas}</table>")

@app.get("/api/ranking")
def api_ranking(plataforma: str = "", busca: str = ""):
    return db.ranking(plataforma or None, busca or None)
