from flask import Flask, request, jsonify
import requests
import hmac
import hashlib
import json
import os

app = Flask(__name__)

CHARGILY_SECRET = os.environ.get('CHARGILY_SECRET', '')
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN', '')
CHAT_ID = os.environ.get('CHAT_ID', '')

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message}
    try:
        requests.post(url, json=data, timeout=10)
    except:
        pass

@app.route('/webhook', methods=['POST'])
def webhook():
    signature = request.headers.get('signature', '')
    payload = request.get_data(as_text=True)
    
    if signature and CHARGILY_SECRET:
        computed = hmac.new(CHARGILY_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, computed):
            return "Invalid signature", 403
    
    event = json.loads(payload)
    if event.get('type') == 'checkout.paid':
        send_telegram("✅ تم استلام دفعة جديدة!")
    
    return jsonify({}), 200

@app.route('/')
def home():
    return "Chargily Webhook is running!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=4000)
