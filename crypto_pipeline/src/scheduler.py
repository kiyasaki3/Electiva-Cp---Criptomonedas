import schedule
import time
import logging
from datetime import datetime
from src.api_client import fetch_crypto_prices
from src.storage import save_to_mongo
from src.analysis import run_analysis

# Configurar logs
log_filename = f"data/logs/pipeline_{datetime.now().strftime('%Y%m%d')}.log"
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

def job():
    """Captura y guarda precios cada minuto."""
    logging.info("⏳ Extrayendo precios...")
    data = fetch_crypto_prices()
    if data:
        save_to_mongo(data)
        logging.info("✅ Datos guardados correctamente.")
    else:
        logging.error("❌ No se obtuvieron datos de la API.")

def start_scheduler():
    """Ejecuta extracción y análisis de forma continua."""
    schedule.every(1).minutes.do(job)           # captura de datos
    schedule.every(5).minutes.do(run_analysis)  # análisis automático

    print("🟢 Scheduler iniciado (captura cada 1 min / análisis cada 5 min). Ctrl+C para detener.")
    logging.info("Pipeline iniciado.")

    while True:
        schedule.run_pending()
        time.sleep(1)
