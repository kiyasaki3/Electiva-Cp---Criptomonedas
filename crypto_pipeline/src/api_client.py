import requests
from datetime import datetime
from src.config import COINGECKO_URL, CURRENCIES

def fetch_crypto_prices(limit=100):
    """
    Obtiene las N criptomonedas principales (por capitalización)
    en USD, EUR y COP.
    """
    results = []

    for currency in CURRENCIES:
        url = COINGECKO_URL + "coins/markets"
        params = {
            "vs_currency": currency,
            "order": "market_cap_desc",
            "per_page": limit,
            "page": 1,
            "sparkline": False
        }

        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            timestamp = datetime.utcnow().isoformat()

            for coin in data:
                results.append({
                    "coin": coin["id"],
                    "symbol": coin["symbol"],
                    "currency": currency,
                    "price": coin["current_price"],
                    "market_cap": coin["market_cap"],
                    "change_24h": coin["price_change_percentage_24h"],
                    "rank": coin["market_cap_rank"],
                    "timestamp": timestamp
                })
        else:
            print(f"❌ Error al obtener datos para {currency}: {response.status_code}")

    print(f"✅ Capturadas {len(results)} combinaciones cripto/moneda (USD, EUR, COP).")
    return results
