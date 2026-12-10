"""Dados de DEMONSTRAÇÃO (fonte='demonstracao', selo no painel — inclusive
hashtags). Só p/ ver o radar funcionando enquanto a coleta real está
bloqueada neste ambiente. Nunca apresentados como reais.
Apagar: DELETE FROM produtos WHERE fonte='demonstracao';
        DELETE FROM hashtags WHERE fonte='demonstracao';"""
import urllib.parse
from datetime import datetime, timedelta, timezone
from . import db

def _img(emoji, c1, c2):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='600' height='600'>"
           f"<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
           f"<stop offset='0' stop-color='{c1}'/><stop offset='1' stop-color='{c2}'/>"
           f"</linearGradient></defs><rect width='600' height='600' fill='url(#g)'/>"
           f"<circle cx='300' cy='280' r='170' fill='rgba(255,255,255,.14)'/>"
           f"<text x='300' y='360' font-size='190' text-anchor='middle'>{emoji}</text>"
           f"<text x='300' y='545' font-size='34' fill='rgba(255,255,255,.85)' "
           f"font-family='sans-serif' font-weight='bold' text-anchor='middle'>DEMONSTRAÇÃO</text></svg>")
    return "data:image/svg+xml," + urllib.parse.quote(svg)

# plat, titulo, preco, vendas, comissao, loja, categoria, emoji, cores, hashtags[(tag,volume,tendencia)], crescimento/semana
DEMO = [
 ("tiktok","[DEMO] Conjunto pantalona alfaiataria marrom",79.99,48200,10,"Loja Exemplo A","Moda Feminina","👖","#7c3aed","#db2777",
  [("#achadinhos",98200000,38.5),("#tiktokshop",76400000,22.1),("#lookdodia",45100000,15.4),("#modafeminina",39800000,12.8)],1.42),
 ("shopee","[DEMO] Fone bluetooth sem fio com estojo",49.90,41700,8,"Loja Exemplo B","Eletrônicos","🎧","#0ea5e9","#2563eb",
  [("#shopeebrasil",52100000,9.6),("#achadosshopee",33700000,18.2),("#fonebluetooth",8900000,6.1)],1.18),
 ("tiktok","[DEMO] Vestido midi verão estampado",89.90,38900,15,"Loja Exemplo C","Moda Feminina","👗","#f59e0b","#ef4444",
  [("#vestido",28600000,31.7),("#achadinhos",98200000,38.5),("#verao2026",12400000,44.9)],1.67),
 ("shopee","[DEMO] Kit skincare facial completo",59.90,33400,12,"Loja Exemplo D","Beleza","🧴","#ec4899","#8b5cf6",
  [("#skincare",61300000,20.3),("#achadosshopee",33700000,18.2),("#beleza",47200000,8.4)],1.25),
 ("tiktok","[DEMO] Conjunto masculino camisa e bermuda resort",159.90,21800,8.5,"Loja Exemplo E","Moda Masculina","🩳","#059669","#0d9488",
  [("#modamasculina",19400000,26.6),("#tiktokshop",76400000,22.1),("#reveillon",9800000,57.3)],1.88),
 ("shopee","[DEMO] Mini projetor portátil full HD",299.90,19600,6,"Loja Exemplo F","Eletrônicos","📽️","#334155","#7c3aed",
  [("#shopeebrasil",52100000,9.6),("#gadgets",15800000,14.7)],1.09),
 ("tiktok","[DEMO] Escova secadora modeladora 3 em 1",119.90,18300,12,"Loja Exemplo G","Beleza","💇","#db2777","#f97316",
  [("#cabelo",32900000,17.9),("#achadinhos",98200000,38.5),("#beleza",47200000,8.4)],1.51),
 ("shopee","[DEMO] Garrafa térmica inox 1L com alça",39.90,17100,9,"Loja Exemplo H","Casa e Cozinha","🍶","#0891b2","#22c55e",
  [("#achadosshopee",33700000,18.2),("#casa",26400000,5.2)],1.12),
 ("tiktok","[DEMO] Tênis casual plataforma branco",139.90,15900,11,"Loja Exemplo I","Calçados","👟","#6366f1","#06b6d4",
  [("#tenis",22100000,19.8),("#lookdodia",45100000,15.4),("#tiktokshop",76400000,22.1)],1.34),
 ("shopee","[DEMO] Air fryer digital 5L antiaderente",349.90,14200,5,"Loja Exemplo J","Casa e Cozinha","🍟","#ea580c","#dc2626",
  [("#airfryer",18700000,11.3),("#cozinha",24300000,7.6),("#shopeebrasil",52100000,9.6)],1.15),
 ("tiktok","[DEMO] Bolsa transversal couro sintético",69.90,12800,14,"Loja Exemplo K","Moda Feminina","👜","#a16207","#b45309",
  [("#bolsa",16900000,23.4),("#modafeminina",39800000,12.8),("#achadinhos",98200000,38.5)],1.46),
 ("shopee","[DEMO] Relógio smartwatch tela AMOLED",129.90,11600,7,"Loja Exemplo L","Eletrônicos","⌚","#111827","#0ea5e9",
  [("#smartwatch",14200000,13.5),("#gadgets",15800000,14.7)],1.21),
 ("tiktok","[DEMO] Conjunto fitness legging e top",99.90,10400,13,"Loja Exemplo M","Esporte","🏋️","#16a34a","#84cc16",
  [("#fitness",38600000,16.2),("#academia",21500000,10.9),("#tiktokshop",76400000,22.1)],1.38),
 ("shopee","[DEMO] Organizador de maquiagem acrílico",44.90,9300,10,"Loja Exemplo N","Beleza","💄","#f472b6","#a78bfa",
  [("#maquiagem",54800000,9.1),("#achadosshopee",33700000,18.2)],1.08),
 ("tiktok","[DEMO] Luminária LED pôr do sol projetor",59.90,8700,16,"Loja Exemplo O","Casa e Cozinha","🌅","#f97316","#eab308",
  [("#decoracao",19800000,28.7),("#achadinhos",98200000,38.5),("#quarto",8600000,21.5)],1.73),
 ("shopee","[DEMO] Mochila impermeável notebook 15.6",89.90,7600,8,"Loja Exemplo P","Acessórios","🎒","#475569","#0284c7",
  [("#shopeebrasil",52100000,9.6),("#mochila",7200000,4.8)],1.06),
]

def seed():
    db.init()
    # limpa demonstração anterior p/ não duplicar histórico a cada seed
    with db.conn() as c:
        c.execute("DELETE FROM produto_hashtags WHERE produto_id IN (SELECT id FROM produtos WHERE fonte='demonstracao')")
        c.execute("DELETE FROM coletas WHERE produto_id IN (SELECT id FROM produtos WHERE fonte='demonstracao')")
        c.execute("DELETE FROM produtos WHERE fonte='demonstracao'")
        c.execute("DELETE FROM hashtags WHERE fonte='demonstracao'")
    agora = datetime.now(timezone.utc)
    ordenado = sorted(DEMO, key=lambda x: -x[3])
    for i, (plat, titulo, preco, vendas, comissao, loja, cat, emoji, c1, c2, tags, cresc) in enumerate(ordenado, 1):
        # histórico de demonstração: 6 coletas semanais subindo até o valor atual
        for semana in range(5, -1, -1):
            fator = cresc ** (-semana / 2)
            db.upsert_produto({
                "plataforma": plat, "titulo": titulo,
                "preco": round(preco * (1 + semana * 0.01), 2),
                "vendas": int(vendas * fator), "comissao": comissao, "loja": loja,
                "url": f"https://exemplo.invalid/demo/{plat}/{i}",
                "imagem": _img(emoji, c1, c2), "categoria": cat,
                "fonte": "demonstracao", "posicao": max(1, i + semana),
                "hashtags": [{"tag": t, "volume": v, "tendencia": tr} for t, v, tr in tags],
            }, coletado_em=(agora - timedelta(days=7 * semana)).isoformat())
    print(f"{len(DEMO)} produtos + hashtags de DEMONSTRAÇÃO inseridos (marcados).")

if __name__ == "__main__":
    seed()
