"""SQLite local — sem Supabase, sem servidor externo. Arquivo: data/produtos.db"""
import os, sqlite3
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.environ.get("SCRAPER_DB", os.path.join(BASE, "data", "produtos.db"))

def conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS produtos(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          plataforma TEXT NOT NULL, titulo TEXT NOT NULL,
          preco REAL, vendas INTEGER, comissao REAL, loja TEXT,
          url TEXT, imagem TEXT, categoria TEXT,
          fonte TEXT NOT NULL DEFAULT 'real',  -- 'real' | 'demonstracao'
          criado_em TEXT, atualizado_em TEXT,
          UNIQUE(plataforma, url));
        CREATE TABLE IF NOT EXISTS coletas(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          produto_id INTEGER REFERENCES produtos(id),
          plataforma TEXT, preco REAL, vendas INTEGER, posicao INTEGER,
          coletado_em TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS execucoes(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          plataforma TEXT, status TEXT, detalhe TEXT, qtd INTEGER,
          iniciado_em TEXT, finalizado_em TEXT);
        """)

def agora():
    return datetime.now(timezone.utc).isoformat()

def upsert_produto(p):
    with conn() as c:
        cur = c.execute(
            """INSERT INTO produtos(plataforma,titulo,preco,vendas,comissao,loja,url,imagem,categoria,fonte,criado_em,atualizado_em)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(plataforma,url) DO UPDATE SET titulo=excluded.titulo,preco=excluded.preco,
                 vendas=excluded.vendas,comissao=excluded.comissao,loja=excluded.loja,
                 imagem=excluded.imagem,categoria=excluded.categoria,fonte=excluded.fonte,
                 atualizado_em=excluded.atualizado_em""",
            (p["plataforma"], p["titulo"], p.get("preco"), p.get("vendas"), p.get("comissao"),
             p.get("loja"), p["url"], p.get("imagem"), p.get("categoria"),
             p.get("fonte", "real"), agora(), agora()))
        row = c.execute("SELECT id FROM produtos WHERE plataforma=? AND url=?",
                        (p["plataforma"], p["url"])).fetchone()
        pid = row["id"]
        c.execute("INSERT INTO coletas(produto_id,plataforma,preco,vendas,posicao,coletado_em) VALUES(?,?,?,?,?,?)",
                  (pid, p["plataforma"], p.get("preco"), p.get("vendas"), p.get("posicao"), agora()))
        return pid

def registrar_execucao(plataforma, status, detalhe, qtd=0):
    with conn() as c:
        c.execute("INSERT INTO execucoes(plataforma,status,detalhe,qtd,iniciado_em,finalizado_em) VALUES(?,?,?,?,?,?)",
                  (plataforma, status, detalhe, qtd, agora(), agora()))

def ranking(plataforma=None, busca=None, limite=100):
    q = "SELECT * FROM produtos WHERE 1=1"; args = []
    if plataforma: q += " AND plataforma=?"; args.append(plataforma)
    if busca: q += " AND titulo LIKE ?"; args.append(f"%{busca}%")
    q += " ORDER BY COALESCE(vendas,0) DESC LIMIT ?"; args.append(limite)
    with conn() as c:
        return [dict(r) for r in c.execute(q, args)]

def historico(produto_id):
    with conn() as c:
        p = c.execute("SELECT * FROM produtos WHERE id=?", (produto_id,)).fetchone()
        h = [dict(r) for r in c.execute(
            "SELECT * FROM coletas WHERE produto_id=? ORDER BY coletado_em", (produto_id,))]
        return (dict(p) if p else None), h

def execucoes(limite=20):
    with conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM execucoes ORDER BY id DESC LIMIT ?", (limite,))]
