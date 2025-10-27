import pandas as pd
from pymongo import MongoClient
from datetime import datetime, timedelta
from src.config import MONGO_URI, DB_NAME, COLLECTION_NAME
import os

def run_analysis():
    """Extrae los datos recientes, limpia, analiza y exporta métricas automáticamente."""
    print("📊 Ejecutando análisis automático...")

    # Conexión a MongoDB
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    # Extrae los datos de las últimas 24 horas
    last_24h = datetime.utcnow() - timedelta(hours=24)
    data = list(collection.find({"timestamp": {"$gte": last_24h.isoformat()}}))

    if not data:
        print("⚠️ No hay datos recientes para analizar.")
        client.close()
        return

    # Convertir datos a DataFrame
    df = pd.DataFrame(data)
    df.dropna(subset=["price", "coin", "currency"], inplace=True)

    # Conversión de tipos
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["change_24h"] = pd.to_numeric(df.get("change_24h", pd.Series()), errors="coerce")
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # Eliminar registros sin fecha válida
    df = df.dropna(subset=["timestamp"])

    # ---- MÉTRICAS PRINCIPALES ----
    summary = (
        df.groupby(["coin", "currency"])
        .agg(
            avg_price=("price", "mean"),          # Promedio de precios
            max_price=("price", "max"),           # Precio máximo
            min_price=("price", "min"),           # Precio mínimo
            last_price=("price", "last"),         # Último precio registrado
            avg_change_24h=("change_24h", "mean"),# Promedio de cambio 24h
            n_registros=("price", "count"),       # Número de registros
            volatility=("price", "std")           # Desviación estándar (volatilidad)
        )
        .reset_index()
    )

    # ---- MÉTRICAS DERIVADAS ----
    # Variación porcentual (último precio vs promedio)
    summary["variation_pct"] = (
        (summary["last_price"] - summary["avg_price"]) / summary["avg_price"] * 100
    )

    # Rango de precios (diferencia entre máximo y mínimo)
    summary["price_range"] = summary["max_price"] - summary["min_price"]

    # Ranking global dentro de cada moneda
    summary["rank_global"] = summary.groupby("currency")["avg_price"].rank(ascending=False, method="min")

    # ---- EXPORTAR RESULTADOS ----
    os.makedirs("data/processed", exist_ok=True)

    # Guardar archivos CSV actualizados
    summary.to_csv("data/processed/crypto_summary.csv", index=False)
    df.to_csv("data/processed/crypto_raw.csv", index=False)

    print(f"✅ Análisis completado. {len(summary)} filas exportadas.")
    print("📂 Archivos generados en: data/processed/")
    client.close()


# Permite ejecutar este archivo manualmente si se desea probar
if __name__ == "__main__":
    run_analysis()
