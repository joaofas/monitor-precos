import httpx
from bs4 import BeautifulSoup
import psycopg
import os
from datetime import datetime

# --------------------------------------------------
# Conexão com o banco
# --------------------------------------------------
def get_connection():
    return psycopg.connect(os.getenv("DATABASE_URL", "postgresql://monitor:monitor123@localhost:5432/monitor_precos"))


# --------------------------------------------------
# Coleta o preço de um anúncio do Mercado Livre
# --------------------------------------------------
def scrape_produto(url: str) -> dict:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/123.0.0.0 Safari/537.36"
        )
    }

    response = httpx.get(url, headers=headers, follow_redirects=True, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Nome do produto
    nome = None
    tag_nome = soup.find("h1", class_="ui-pdp-title")
    if tag_nome:
        nome = tag_nome.get_text(strip=True)

    # Preço à vista (parte inteira + centavos)
    preco_avista = None
    tag_preco = soup.find("span", class_="andes-money-amount__fraction")
    tag_centavos = soup.find("span", class_="andes-money-amount__cents")
    if tag_preco:
        inteiro = tag_preco.get_text(strip=True).replace(".", "")
        centavos = tag_centavos.get_text(strip=True) if tag_centavos else "00"
        preco_avista = float(f"{inteiro}.{centavos}")

    # Frete (tenta capturar se for grátis ou valor)
    frete = 0.0
    tag_frete = soup.find("span", class_="ui-pdp-shipping__title")
    if tag_frete:
        texto_frete = tag_frete.get_text(strip=True).lower()
        if "grátis" in texto_frete or "gratis" in texto_frete:
            frete = 0.0

    # Disponibilidade
    disponivel = preco_avista is not None

    return {
        "nome": nome,
        "preco_avista": preco_avista,
        "frete": frete,
        "disponivel": disponivel,
    }


# --------------------------------------------------
# Salva ou atualiza produto no banco
# --------------------------------------------------
def upsert_produto(conn, url: str, nome: str) -> int:
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO produtos (url, nome)
            VALUES (%s, %s)
            ON CONFLICT (url) DO UPDATE SET nome = EXCLUDED.nome
            RETURNING id
        """, (url, nome))
        produto_id = cur.fetchone()[0]
    conn.commit()
    return produto_id


# --------------------------------------------------
# Salva a coleta no banco
# --------------------------------------------------
def salvar_coleta(conn, produto_id: int, dados: dict):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO coletas (produto_id, preco_avista, frete, disponivel)
            VALUES (%s, %s, %s, %s)
        """, (
            produto_id,
            dados["preco_avista"],
            dados["frete"],
            dados["disponivel"],
        ))
    conn.commit()


# --------------------------------------------------
# Verifica se o preço atual é o menor histórico
# --------------------------------------------------
def is_minimo_historico(conn, produto_id: int, preco_total: float) -> bool:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT MIN(preco_total)
            FROM coletas
            WHERE produto_id = %s
        """, (produto_id,))
        row = cur.fetchone()
        minimo = row[0] if row and row[0] is not None else None

    # Se não há histórico ainda, não dispara alerta
    if minimo is None:
        return False

    return preco_total < float(minimo)


# --------------------------------------------------
# Envia alerta via Telegram
# --------------------------------------------------
def enviar_alerta(produto_id: int, nome: str, preco_total: float, url: str):
    import httpx as _httpx

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("⚠️  Telegram não configurado, pulando alerta.")
        return

    mensagem = (
        f"🔥 *Novo mínimo histórico!*\n\n"
        f"*{nome}*\n"
        f"💰 R$ {preco_total:.2f}\n"
        f"🔗 [Ver anúncio]({url})"
    )

    _httpx.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={
            "chat_id": chat_id,
            "text": mensagem,
            "parse_mode": "Markdown",
        },
        timeout=10,
    )
    print(f"✅ Alerta enviado para o Telegram: {nome} — R$ {preco_total:.2f}")


# --------------------------------------------------
# Registra que o alerta foi enviado
# --------------------------------------------------
def registrar_alerta(conn, produto_id: int, preco: float):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO alertas (produto_id, preco)
            VALUES (%s, %s)
        """, (produto_id, preco))
    conn.commit()


# --------------------------------------------------
# Função principal — coleta e processa um produto
# --------------------------------------------------
def coletar(url: str):
    print(f"\n🔍 Coletando: {url}")

    dados = scrape_produto(url)

    if not dados["disponivel"] or dados["preco_avista"] is None:
        print("⚠️  Produto indisponível ou preço não encontrado.")
        return

    preco_total = dados["preco_avista"] + dados["frete"]
    print(f"📦 {dados['nome']}")
    print(f"💰 R$ {preco_total:.2f} (à vista: {dados['preco_avista']:.2f} + frete: {dados['frete']:.2f})")

    conn = get_connection()

    produto_id = upsert_produto(conn, url, dados["nome"])
    salvar_coleta(conn, produto_id, dados)

    if is_minimo_historico(conn, produto_id, preco_total):
        print("🚨 Novo mínimo histórico detectado!")
        enviar_alerta(produto_id, dados["nome"], preco_total, url)
        registrar_alerta(conn, produto_id, preco_total)

    conn.close()
    print(f"✅ Coleta salva às {datetime.now().strftime('%H:%M:%S')}")


# --------------------------------------------------
# Teste direto — rode com: python src/scraper.py
# --------------------------------------------------
if __name__ == "__main__":
    urls = [
        "https://www.mercadolivre.com.br/celular-samsung-galaxy-a17-com-ia-128gb-4gb-ram-cm-de-50mp-tela-de-67-nfc-ip54-preto/p/MLB54987753",
    ]

    for url in urls:
        coletar(url)
