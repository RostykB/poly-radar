import requests
import time

# --- ТВОЇ НАЛАШТУВАННЯ (ВЖЕ ВПИСАНО) ---
TG_TOKEN = "8292439323:AAE7yumZ9h6y9Ho7N6GtP9cN9f1RfGxREBg"
CH_ID = "717410870"
POLY_KEY = "Y3RWES8CXKKGUY2ZGFJWU86HUISWNHQ6FJ"


# ---------------------------------------

def check_wallet(addr):
    # Питаємо у Polygonscan історію гаманця
    url = f"https://api.polygonscan.com/api?module=account&action=txlist&address={addr}&startblock=0&endblock=99999999&page=1&offset=10&sort=asc&apikey={POLY_KEY}"
    try:
        r = requests.get(url).json()
        txs = r.get("result", [])
        return len(txs) if isinstance(txs, list) else 999
    except:
        return 999


def send_tg(text):
    # Відправка сповіщення тобі в Телеграм
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    requests.get(url, params={"chat_id": CH_ID, "text": text})


def start_bot():
    print("🚀 РАДАР ЗАПУЩЕНО! Шукаю інсайдерів на Polymarket...")
    # Відправимо тестове повідомлення, щоб ти знав, що бот на зв'язку
    send_tg("✅ Радар успішно запущено! Чекаю на жирні ставки...")

    seen_ids = set()
    while True:
        try:
            # Отримуємо дані з Polymarket
            res = requests.get("https://clob.polymarket.com/live-activity").json()
            for trade in res:
                t_id = trade.get('id')
                if t_id in seen_ids: continue
                seen_ids.add(t_id)

                price = float(trade.get('price', 0))
                size = float(trade.get('size', 0))
                usd_val = price * size
                addr = trade.get('address')

                # Фільтр: показувати ставки від $300
                if usd_val > 300:
                    tx_count = check_wallet(addr)
                    # Якщо у гаманця менше 5 транзакцій - це "свіжак" (інсайдер)
                    status = "⚠️ ІНСАЙДЕР (НОВИЙ ГАМАНЕЦЬ!)" if tx_count < 5 else "👤 Старий гравець"

                    msg = (f"{status}\n"
                           f"💰 Сума: ${usd_val:.2f}\n"
                           f"📍 Ринок: {trade.get('market_title')}\n"
                           f"🔗 Операцій у нього: {tx_count}\n"
                           f"👤 Адреса: {addr}")

                    send_tg(msg)
                    print(f"📡 Знайдено сигнал на ${usd_val:.2f}")

            time.sleep(5)  # Перевірка кожні 5 секунд
        except Exception as e:
            print(f"Помилка: {e}")
            time.sleep(10)


if __name__ == "__main__":
    start_bot()
