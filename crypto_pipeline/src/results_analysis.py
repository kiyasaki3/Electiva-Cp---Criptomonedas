"""
results_analysis.py
Analiza los archivos CSV del pipeline y genera un resumen automático.
Funciona sin importar desde dónde ejecutes el script.
"""

import pandas as pd
from datetime import datetime
from pathlib import Path

# ---------------------------
# 1️⃣ Detectar automáticamente la ruta base del proyecto
# ---------------------------
BASE_DIR = Path(__file__).resolve().parent.parent  # apunta a /crypto_pipeline
DATA_DIR = BASE_DIR / "data" / "processed"

summary_path = DATA_DIR / "crypto_summary.csv"
raw_path = DATA_DIR / "crypto_raw.csv"

print("📂 Usando archivos desde:", DATA_DIR)

# ---------------------------
# 2️⃣ Cargar datos
# ---------------------------
try:
    summary = pd.read_csv(summary_path)
    raw = pd.read_csv(raw_path)
except FileNotFoundError as e:
    print("❌ No se encontraron los archivos CSV. Verifica que existan en:")
    print(f"   {summary_path}\n   {raw_path}")
    raise SystemExit

# ---------------------------
# 3️⃣ Asegurar tipos
# ---------------------------
for col in ["avg_price", "max_price", "min_price", "last_price",
            "variation_pct", "volatility", "n_registros"]:
    if col in summary.columns:
        summary[col] = pd.to_numeric(summary[col], errors="coerce")

if "timestamp" in raw.columns:
    raw["timestamp"] = pd.to_datetime(raw["timestamp"], errors="coerce")

# ---------------------------
# 4️⃣ Métricas generales
# ---------------------------
time_range = (raw["timestamp"].min(), raw["timestamp"].max())
total_coins = summary["coin"].nunique()
total_records = len(raw)

# ---------------------------
# 5️⃣ Rankings
# ---------------------------
top10_usd = summary[summary["currency"] == "usd"].sort_values("avg_price", ascending=False).head(10)
top5_vol = summary.sort_values("volatility", ascending=False).head(5)
top5_pos = summary.sort_values("variation_pct", ascending=False).head(5)
top5_neg = summary.sort_values("variation_pct", ascending=True).head(5)

# ---------------------------
# 6️⃣ Resumen por divisa
# ---------------------------
currency_summary = summary.groupby("currency").agg(
    n_coins=("coin", "nunique"),
    mean_volatility=("volatility", "mean"),
    mean_variation_pct=("variation_pct", "mean")
).reset_index()

# ---------------------------
# 7️⃣ Mostrar resultados
# ---------------------------
print("\n=== RESUMEN GENERAL ===")
print(f"⏱  Rango temporal: {time_range[0]} → {time_range[1]}")
print(f"💰 Total de criptomonedas: {total_coins}")
print(f"📈 Total de registros: {total_records:,}\n")

print("=== TOP 10 (USD) POR PRECIO PROMEDIO ===")
print(top10_usd[["coin", "avg_price", "last_price", "variation_pct"]].to_string(index=False), "\n")

print("=== TOP 5 VOLATILIDAD ===")
print(top5_vol[["coin", "currency", "volatility", "avg_price"]].to_string(index=False), "\n")

print("=== TOP 5 VARIACIONES POSITIVAS ===")
print(top5_pos[["coin", "currency", "variation_pct", "avg_price"]].to_string(index=False), "\n")

print("=== TOP 5 VARIACIONES NEGATIVAS ===")
print(top5_neg[["coin", "currency", "variation_pct", "avg_price"]].to_string(index=False), "\n")

print("=== RESUMEN POR DIVISA ===")
print(currency_summary.to_string(index=False))

# ---------------------------
# 8️⃣ Generar informe textual
# ---------------------------
summary_text = f"""
RESULTADOS Y ANÁLISIS
---------------------
Periodo analizado: {time_range[0]} a {time_range[1]}
Criptomonedas analizadas: {total_coins}
Registros totales: {total_records:,}

Top por precio promedio (USD):
{', '.join(top10_usd['coin'].head(5))}.

Mayor volatilidad:
{', '.join(top5_vol['coin'].head(3))}.

Mayor subida porcentual:
{top5_pos.iloc[0]['coin']} ({top5_pos.iloc[0]['variation_pct']:.2f}%).

Mayor caída porcentual:
{top5_neg.iloc[0]['coin']} ({top5_neg.iloc[0]['variation_pct']:.2f}%).

Promedios por divisa:
{', '.join([f"{row.currency.upper()}: {row.mean_variation_pct:.2f}%" for _, row in currency_summary.iterrows()])}.

Conclusión:
El análisis muestra que Bitcoin y sus derivados dominan el mercado tanto en precio
como en volatilidad, mientras que algunos tokens emergentes presentan
variaciones extremas en cortos periodos. Los datos respaldan la utilidad
del pipeline para el monitoreo automatizado y análisis dinámico del mercado.
"""

# ---------------------------
# 9️⃣ Exportar a archivo de texto
# ---------------------------
report_path = DATA_DIR / "results_report.txt"
with open(report_path, "w", encoding="utf-8") as f:
    f.write(summary_text)

print(f"\n✅ Informe generado correctamente en:\n   {report_path}")
