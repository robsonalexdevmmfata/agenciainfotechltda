"""SQLite local — sem Supabase. Tabelas: produtos, coletas (histórico),
hashtags + produto_hashtags (hashtags virais), execucoes (log).
fonte='real'|'demonstracao' — demonstração nunca é exibida como real."""
import os, sqlite3
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.environ.get("SCRAPER_DB", os.path.join(BASE, "data", "produtos.db"))

def conn():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row; return c

def init():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS produtos(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          plataforma TEXT NOT NULL, titulo TEXT NOT NULL,
          preco REAL, vendas INTEGER, comissao REAL, loja TEXT,
          url TEXT, imagem TEXT, categoria TEXT,
          fonte TEXT NOT NULL DEFAULT 'real', criado_em TEXT, atualizado_em TEXT,
          UNIQUE(plataforma, url));
        CREATE TABLE IF NOT EXISTS coletas(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          produto_id INTEGER REFERENCES produtos(id),
          plataforma TEXT, preco REAL, vendas INTEGER, posicao INTEGER,
          coletado_em TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS hashtags(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          tag TEXT NOT NULL, plataforma TEXT NOT NULL DEFAULT 'tiktok',
          categoria TEXT, volume INTEGER, tendencia REAL,
          fonte TEXT NOT NULL DEFAULT 'real', atualizado_em TEXT,
          UNIQUE(plataforma, tag));
        CREATE TABLE IF NOT EXISTS produto_hashtags(
          produto_id INTEGER REFERENCES produtos(id),
          hashtag_id INTEGER REFERENCES hashtags(id),
          PRIMARY KEY(produto_id, hashtag_id));
        CREATE TABLE IF NOT EXISTS execucoes(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          plataforma TEXT, status TEXT, detalhe TEXT, qtd INTEGER,
          iniciado_em TEXT, finalizado_em TEXT);
        """)

def agora(): return datetime.now(timezone.utc).isoformat()

def _upsert_hashtag(c, h):
    tag = h["tag"].strip().lower()
    if not tag.startswith("#"): tag = "#" + tag
    c.execute("""INSERT INTO hashtags(tag,plataforma,categoria,volume,tendencia,fonte,atualizado_em)
        VALUES(?,?,?,?,?,?,?) ON CONFLICT(plataforma,tag) DO UPDATE SET
        categoria=COALESCE(excluded.categoria,hashtags.categoria),
        volume=COALESCE(excluded.volume,hashtags.volume),
        tendencia=COALESCE(excluded.tendencia,hashtags.tendencia),
        fonte=excluded.fonte, atualizado_em=excluded.atualizado_em""",
        (tag, h.get("plataforma","tiktok"), h.get("categoria"), h.get("volume"),
         h.get("tendencia"), h.get("fonte","real"), agora()))
    return c.execute("SELECT id FROM hashtags WHERE plataforma=? AND tag=?",
                     (h.get("plataforma","tiktok"), tag)).fetchone()["id"]

def upsert_hashtag(h):
    with conn() as c: return _upsert_hashtag(c, h)

def upsert_produto(p, coletado_em=None):
    with conn() as c:
        c.execute("""INSERT INTO produtos(plataforma,titulo,preco,vendas,comissao,loja,url,imagem,categoria,fonte,criado_em,atualizado_em)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(plataforma,url) DO UPDATE SET
            titulo=excluded.titulo,preco=excluded.preco,vendas=excluded.vendas,
            comissao=excluded.comissao,loja=excluded.loja,imagem=excluded.imagem,
            categoria=excluded.categoria,fonte=excluded.fonte,atualizado_em=excluded.atualizado_em""",
            (p["plataforma"], p["titulo"], p.get("preco"), p.get("vendas"), p.get("comissao"),
             p.get("loja"), p["url"], p.get("imagem"), p.get("categoria"),
             p.get("fonte","real"), agora(), agora()))
        pid = c.execute("SELECT id FROM produtos WHERE plataforma=? AND url=?",
                        (p["plataforma"], p["url"])).fetchone()["id"]
        c.execute("INSERT INTO coletas(produto_id,plataforma,preco,vendas,posicao,coletado_em) VALUES(?,?,?,?,?,?)",
                  (pid, p["plataforma"], p.get("preco"), p.get("vendas"), p.get("posicao"), coletado_em or agora()))
        for h in (p.get("hashtags") or []):
            if isinstance(h, str):
                h = {"tag": h, "plataforma": p["plataforma"], "categoria": p.get("categoria"), "fonte": p.get("fonte","real")}
            else:
                h = {**h, "plataforma": h.get("plataforma", p["plataforma"]),
                     "categoria": h.get("categoria", p.get("categoria")), "fonte": h.get("fonte", p.get("fonte","real"))}
            c.execute("INSERT OR IGNORE INTO produto_hashtags VALUES(?,?)", (pid, _upsert_hashtag(c, h)))
        return pid

def registrar_execucao(plataforma, status, detalhe, qtd=0):
    with conn() as c:
        c.execute("INSERT INTO execucoes(plataforma,status,detalhe,qtd,iniciado_em,finalizado_em) VALUES(?,?,?,?,?,?)",
                  (plataforma, status, detalhe, qtd, agora(), agora()))

def _enriquecer(rows):
    if not rows: return rows
    ids = [r["id"] for r in rows]; ph = ",".join("?"*len(ids))
    with conn() as c:
        hist, tags = {}, {}
        for r in c.execute(f"SELECT * FROM coletas WHERE produto_id IN ({ph}) ORDER BY coletado_em", ids):
            hist.setdefault(r["produto_id"], []).append(dict(r))
        for r in c.execute(f"""SELECT ph.produto_id,h.tag FROM produto_hashtags ph
                JOIN hashtags h ON h.id=ph.hashtag_id WHERE ph.produto_id IN ({ph})
                ORDER BY COALESCE(h.volume,0) DESC""", ids):
            tags.setdefault(r["produto_id"], []).append(r["tag"])
    for r in rows:
        h = hist.get(r["id"], [])
        r["spark"] = [x["vendas"] for x in h if x["vendas"] is not None][-12:]
        r["hashtags"] = tags.get(r["id"], [])[:4]
        r["variacao_pct"] = r["subiu_posicoes"] = None
        if len(h) >= 2:
            a, b = h[-2], h[-1]
            if a["vendas"] and b["vendas"]:
                r["variacao_pct"] = round((b["vendas"]-a["vendas"])/a["vendas"]*100, 1)
            if a["posicao"] and b["posicao"]:
                r["subiu_posicoes"] = a["posicao"] - b["posicao"]
    return rows

def ranking(plataforma=None, busca=None, categoria=None, limite=100):
    q, args = "SELECT * FROM produtos WHERE 1=1", []
    if plataforma: q += " AND plataforma=?"; args.append(plataforma)
    if categoria: q += " AND categoria=?"; args.append(categoria)
    if busca: q += " AND titulo LIKE ?"; args.append(f"%{busca}%")
    q += " ORDER BY COALESCE(vendas,0) DESC LIMIT ?"; args.append(limite)
    with conn() as c: rows = [dict(r) for r in c.execute(q, args)]
    return _enriquecer(rows)

def em_alta(limite=8):
    rows = [r for r in ranking(limite=200) if r["variacao_pct"] is not None]
    return sorted(rows, key=lambda r: r["variacao_pct"], reverse=True)[:limite]

def hashtags_virais(plataforma=None, limite=24):
    q, args = """SELECT h.*, COUNT(ph.produto_id) produtos FROM hashtags h
        LEFT JOIN produto_hashtags ph ON ph.hashtag_id=h.id WHERE 1=1""", []
    if plataforma: q += " AND h.plataforma=?"; args.append(plataforma)
    q += " GROUP BY h.id ORDER BY COALESCE(h.volume,0) DESC, COALESCE(h.tendencia,0) DESC LIMIT ?"
    args.append(limite)
    with conn() as c: return [dict(r) for r in c.execute(q, args)]

def categorias_em_alta(limite=10):
    with conn() as c:
        return [dict(r) for r in c.execute(
            """SELECT COALESCE(categoria,'Outros') categoria, COUNT(*) produtos,
               COALESCE(SUM(vendas),0) vendas FROM produtos
               GROUP BY categoria ORDER BY vendas DESC LIMIT ?""", (limite,))]

def stats():
    with conn() as c:
        r = dict(c.execute("""SELECT COUNT(*) produtos, COALESCE(SUM(vendas),0) vendas,
            SUM(plataforma='shopee') shopee, SUM(plataforma='tiktok') tiktok,
            SUM(fonte='demonstracao') demo FROM produtos""").fetchone())
        r["hashtags"] = c.execute("SELECT COUNT(*) n FROM hashtags").fetchone()["n"]
        e = c.execute("SELECT * FROM execucoes ORDER BY id DESC LIMIT 1").fetchone()
        r["ultima_coleta"] = dict(e) if e else None
        return r

def historico(produto_id):
    with conn() as c:
        p = c.execute("SELECT * FROM produtos WHERE id=?", (produto_id,)).fetchone()
        h = [dict(r) for r in c.execute("SELECT * FROM coletas WHERE produto_id=? ORDER BY coletado_em", (produto_id,))]
        tags = [dict(r) for r in c.execute("""SELECT h.* FROM produto_hashtags ph
            JOIN hashtags h ON h.id=ph.hashtag_id WHERE ph.produto_id=?
            ORDER BY COALESCE(h.volume,0) DESC""", (produto_id,))]
        return (dict(p) if p else None), h, tags

def execucoes(limite=20):
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM execucoes ORDER BY id DESC LIMIT ?", (limite,))]
