import ccxt
import time
import requests
from flask import Flask
from threading import Thread
import pandas as pd
import pandas_ta as ta
import os

# --- Flask Server ---
app = Flask('')
@app.route('/')
def home(): return "Hunter Bot is Hunting Non-Stop!"
def run(): app.run(host='0.0.0.0', port=8080)

# --- सेटिंग्स (Binance API हम बाद में Render पर डालेंगे) ---
TOKEN = "8627026333:AAHphcIrEaJSW09pAdh5l0g5ts6ZKy_Uq_o"
CHAT_ID = "8399962913"
SYMBOL = 'SOL/USDT'

# API Keys को सुरक्षित तरीके से पढ़ना
API_KEY = os.getenv('BINANCE_API_KEY')
API_SECRET = os.getenv('BINANCE_API_SECRET')

exchange = ccxt.binance({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'options': {'defaultType': 'future'}
})

def send_tele(msg):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        params = {"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"}
        requests.get(url, params=params, timeout=10)
    except: pass

def get_signal():
    try:
        bars = exchange.fetch_ohlcv(SYMBOL, timeframe='1m', limit=50)
        df = pd.DataFrame(bars, columns=['t', 'o', 'h', 'l', 'c', 'v'])
        df['rsi'] = ta.rsi(df['c'], length=14)
        cp, lp = df['c'].iloc[-1], df['c'].iloc[-2]
        vol, avol = df['v'].iloc[-1], df['v'].tail(10).mean()
        rsi = df['rsi'].iloc[-1]
        change = ((cp - lp) / lp) * 100
        if change > 0.45 and vol > (avol * 1.8) and rsi > 62:
            return True, cp, rsi
    except: pass
    return False, 0, 0

def hunt():
    send_tele("🎯 *हंटर बॉट लाइव!* \nअब कोई ब्रेक नहीं, सीधा शिकार होगा।")
    while True:
        try:
            is_ready, entry_p, rsi_val = get_signal()
            if is_ready:
                send_tele(f"🔥 *सिग्नल मिला!* \nभाव: ${entry_p}\nट्रेड चालू कर रहा हूँ...")
                while True:
                    time.sleep(3)
                    ticker = exchange.fetch_ticker(SYMBOL)
                    curr_p = ticker['last']
                    pnl = (((curr_p - entry_p) / entry_p) * 500) - 12
                    if pnl >= 100:
                        send_tele(f"✅ *प्रॉफिट!* +₹{pnl:.2f}")
                        break
                    if pnl < -45:
                        send_tele(f"❌ *लॉस!* ₹{pnl:.2f}")
                        break
            time.sleep(5)
        except: time.sleep(10)

if __name__ == "__main__":
    Thread(target=run).start()
    hunt()
  
