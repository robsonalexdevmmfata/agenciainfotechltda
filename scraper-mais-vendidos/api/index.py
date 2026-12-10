"""Entrypoint serverless da Vercel.
SQLite aqui e' EFEMERO (/tmp): some a cada cold start/deploy.
Coleta real (Playwright) nao roda na Vercel — rode local/proxy e o
painel aqui mostra demonstracao marcada ate' existir fonte persistente.
"""
import os, sys
os.environ.setdefault("SCRAPER_DB", "/tmp/produtos.db")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.main import app  # noqa: E402
from app import db  # noqa: E402
try:
    if not db.ranking():
        from app.seed_demo import seed
        seed()
except Exception:
    pass
