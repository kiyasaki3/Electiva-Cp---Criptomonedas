from pymongo import MongoClient
from src.config import MONGO_URI, DB_NAME, COLLECTION_NAME
import logging

def save_to_mongo(data):
    """Guarda los datos en la base MongoDB."""
    if not data:
        logging.warning("⚠️ No hay datos para guardar.")
        return

    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    collection.insert_many(data)
    logging.info(f"{len(data)} registros guardados en MongoDB.")
    client.close()
