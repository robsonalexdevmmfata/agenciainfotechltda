"""Dados de DEMONSTRAÇÃO (fonte='demonstracao', selo no painel).
Só para ver o painel funcionando enquanto a coleta real está bloqueada.
Nunca são apresentados como reais. Apague com: DELETE FROM produtos WHERE fonte='demonstracao';"""
from . import db

DEMO = [
    ("shopee", "[DEMO] Conjunto feminino pantalona", 79.99, 15200, 10, "Loja Exemplo A"),
    ("shopee", "[DEMO] Fone bluetooth sem fio", 49.90, 12800, 8, "Loja Exemplo B"),
    ("shopee", "[DEMO] Kit skincare facial", 59.90, 9400, 12, "Loja Exemplo C"),
    ("tiktok", "[DEMO] Vestido midi verão", 89.90, 8600, 15, "Loja Exemplo D"),
    ("tiktok", "[DEMO] Conjunto masculino resort", 159.90, 3200, 8.5, "Loja Exemplo E"),
]

def seed():
    db.init()
    for i, (plat, titulo, preco, vendas, comissao, loja) in enumerate(DEMO, 1):
        db.upsert_produto({"plataforma": plat, "titulo": titulo, "preco": preco,
                           "vendas": vendas, "comissao": comissao, "loja": loja,
                           "url": f"https://exemplo.invalid/demo/{plat}/{i}",
                           "imagem": None, "categoria": "demonstracao",
                           "fonte": "demonstracao", "posicao": i})
    print(f"{len(DEMO)} produtos de demonstração inseridos (marcados como DEMONSTRAÇÃO).")

if __name__ == "__main__":
    seed()
