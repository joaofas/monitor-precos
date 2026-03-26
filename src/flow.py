import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from prefect import flow, task
from prefect.logging import get_run_logger
from scraper import coletar

# --------------------------------------------------
# Lista de produtos monitorados
# Adicione quantas URLs quiser aqui
# --------------------------------------------------
PRODUTOS = [
    "https://www.mercadolivre.com.br/celular-samsung-galaxy-a17-com-ia-128gb-4gb-ram-cm-de-50mp-tela-de-67-nfc-ip54-preto/p/MLB54987753",
]


# --------------------------------------------------
# Task — coleta um produto (Prefect rastreia cada um)
# --------------------------------------------------
@task(name="coletar-produto", retries=2, retry_delay_seconds=30)
def task_coletar(url: str):
    logger = get_run_logger()
    logger.info(f"Iniciando coleta: {url}")
    coletar(url)
    logger.info(f"Coleta finalizada: {url}")


# --------------------------------------------------
# Flow principal
# --------------------------------------------------
@flow(
    name="monitor-precos-ml",
    description="Coleta preços do Mercado Livre e dispara alertas de mínimo histórico",
)
def monitor_precos():
    for url in PRODUTOS:
        task_coletar(url)


# --------------------------------------------------
# Serve com agendamento — roda uma vez pra registrar
# Execute: python src/flow.py
# --------------------------------------------------
if __name__ == "__main__":
    monitor_precos.serve(
        name="monitor-precos-agendado",
        cron="0 */6 * * *",  # a cada 6 horas
        pause_on_shutdown=False,
    )
