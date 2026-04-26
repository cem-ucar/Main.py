import asyncio
import httpx
import os
from datetime import datetime

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
URL = "https://basvuru.kosmosvize.com.tr/appointmentForm"
INTERVAL = 30  # saniye

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "tr-TR,tr;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Referer": "https://kosmosvize.com.tr",
}

SLOT_KEYWORDS = [
    "tarih seçin",
    "müsait",
    "uygun tarih",
    "select date",
    "available",
]

FULL_KEYWORDS = [
    "müsait randevu bulunmamaktadır",
    "randevu mevcut değil",
    "no appointment",
    "dolu",
]

async def send_telegram(msg: str):
    async with httpx.AsyncClient() as client:
        await client.get(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            params={
                "chat_id": CHAT_ID,
                "text": msg,
                "parse_mode": "HTML"
            }
        )

async def check():
    async with httpx.AsyncClient(headers=HEADERS, timeout=20, follow_redirects=True) as client:
        r = await client.get(URL)
        html = r.text.lower()

        for kw in SLOT_KEYWORDS:
            if kw in html:
                return "FOUND"

        for kw in FULL_KEYWORDS:
            if kw in html:
                return "FULL"

        return "UNKNOWN"

async def main():
    print("✅ KosmosTracker başlatıldı")
    await send_telegram("✅ <b>KosmosTracker başlatıldı!</b>\nRandevu açıldığında seni bilgilendireceğim.")

    check_count = 0
    while True:
        try:
            check_count += 1
            now = datetime.now().strftime("%H:%M:%S")
            result = await check()

            if result == "FOUND":
                print(f"[{now}] 🚨 RANDEVU BULUNDU!")
                await send_telegram(
                    f"🚨 <b>RANDEVU AÇILDI!</b>\n\n"
                    f"⏰ {now}\n"
                    f"🔗 https://basvuru.kosmosvize.com.tr/appointmentForm\n\n"
                    f"<b>Hemen gir ve randevunu al!</b>"
                )
            elif result == "FULL":
                print(f"[{now}] #{check_count} — Slot yok")
            else:
                print(f"[{now}] #{check_count} — Kontrol edildi (sayfa yapısı belirsiz)")

        except Exception as e:
            print(f"Hata: {e}")

        await asyncio.sleep(INTERVAL)

asyncio.run(main())
