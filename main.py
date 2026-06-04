import os
import requests
import telebot
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from telebot import types
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor

print("=" * 60)
print("🤖 ENTERPRISE AI VA CHATGPT PREMIUM TIZIMI ISHGA TUSHMOQDA...")
print("=" * 60)

# ==============================================================================
# 1. MATEMATIK AI MODELINI O'QITISH (MIJOZLAR SONINI RAQAMDA HISOBLASH)
# ==============================================================================
np.random.seed(42)
n_days = 200
kategoriyalar = [
    'Oshxona/Pishiriqlar', 'Kofe/Ichimliklar', 
    'Ayollar kiyimlari', 'Erkaklar kiyimlari', 
    'Bolalar kiyimlari', 'Oyoq kiyimlar', 
    'Muzlatilgan mahsulotlar', 'Poliz ekinlari/Mevalar', 
    'Mavsumiy dorilar', 'Antibiotiklar'
]

raw_data = {
    'Hafta_Kuni': np.random.randint(1, 8, n_days),
    'Ob_Havo': np.random.randint(1, 4, n_days),
    'Aksiya_Bor': np.random.randint(0, 2, n_days),
    'Bugungi_Mijozlar': np.random.randint(40, 250, n_days),
    'Kategoriya_ID': np.random.randint(0, len(kategoriyalar), n_days)
}
df = pd.DataFrame(raw_data)
df['Ertangi_Mijozlar'] = (df['Bugungi_Mijozlar'] * 0.65) + (df['Aksiya_Bor'] * 35) - (df['Ob_Havo'] * 12) + np.random.randint(10, 40, n_days)
df['Ertangi_Mijozlar'] = df['Ertangi_Mijozlar'].astype(int)

X = df[['Hafta_Kuni', 'Ob_Havo', 'Aksiya_Bor', 'Bugungi_Mijozlar', 'Kategoriya_ID']]
y = df['Ertangi_Mijozlar']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=42)
enterprise_ai_model = RandomForestRegressor(n_estimators=100, random_state=42)
enterprise_ai_model.fit(X_train, y_train)

print("✅ Matematik AI modeli xotiraga muvaffaqiyatli yuklandi!")

# ==============================================================================
# 2. OPENWEATHER API AVTOMATIK OB-HAVO TIZIMI
# ==============================================================================
def get_ertangi_ob_havo():
    API_KEY = "b714be8064aa34fbd66e771c99026bb4"
    CITY = "Tashkent"
    URL = f"http://openweathermap.org{CITY}&appid={API_KEY}&units=metric"
    try:
        response = requests.get(URL, timeout=5).json()
        ertangi_havo_kod = response['list']['weather']['main'].lower()
        gradus = response['list']['main']['temp']
        
        if 'clear' in ertangi_havo_kod or 'sun' in ertangi_havo_kod:
            return 1, f"Quyoshli ({gradus}°C)"
        elif 'cloud' in ertangi_havo_kod or 'mist' in ertangi_havo_kod:
            return 2, f"Bulutli ({gradus}°C)"
        else:
            return 3, f"Yomg'irli ({gradus}°C)"
    except Exception:
        return 2, "Bulutli / Mo'tadil (Zaxira)"

# ==============================================================================
# 3. CHATGPT API INTEGRATSIYASI (FAQAT BIZNES CHKLOVI BILAN)
# ==============================================================================
def get_chatgpt_business_advice(soha, bolim, sana, kun, havo, aksiya, bugun, ertaga):
    OPENAI_API_KEY = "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"
    URL = "https://openai.com"
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "system", 
                "content": "Siz faqat va faqat kichik biznes subyektlariga savdo strategiyasi beruvchi professional AI konsultantsiz. Boshqa mavzularda javob bermang. Javobingiz qisqa, tushunarli va aniq 3 ta punktda o'zbek tilida bo'lsin."
            },
            {
                "role": "user",
                "content": f"Biznes: {soha} ({bolim}). Ertaga {sana} ({kun}). Ob-havo: {havo}. Chegirma: {aksiya}. Bugun {bugun} ta mijoz keldi. Bizning matematik AI modelimiz ertaga jami {ertaga} ta mijoz kelishini bashorat qildi. Ushbu ma'lumotlardan kelib chiqib, ertangi kun uchun mahsulot zaxirasi, marketing va xodimlar boshqaruvi bo'yicha menga professional va amaliy 3 ta qisqa maslahat bering."
            }
        ],
        "temperature": 0.7
    }
    
    try:
        response = requests.post(URL, json=payload, headers=headers, timeout=12).json()
        return response['choices']['message']['content']
    except Exception:
        return "💡 AI Tavsiyasi: Ertangi oqimni inobatga olib zaxiralarni hozirdan optimallashtiring (ChatGPT API ulana olmadi)."

# ==============================================================================
# 4. TELEGRAM BOT LOGIKASI VA DO'NDIRILGAN INTERFEYS
# ==============================================================================
TOKEN = "8941252532:AAFSQKeXCIuuDuytTjKGWjaNWnXCg-pu_T4"
bot = telebot.TeleBot(TOKEN)
user_data = {}

soha_bolimlari = {
    'Kafe / Restoran': ['Oshxona/Pishiriqlar', 'Kofe/Ichimliklar'],
    'Kiyim-kechak do\'koni': ['Ayollar kiyimlari', 'Erkaklar kiyimlari', 'Bolalar kiyimlari', 'Oyoq kiyimlar'],
    'Oziq-ovqat supermarketi': ['Muzlatilgan mahsulotlar', 'Poliz ekinlari/Mevalar'],
    'Dorixona': ['Mavsumiy dorilar', 'Antibiotiklar']
}

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.add(*soha_bolimlari.keys())
    bot.reply_to(message, "🤖 **Enterprise Savdo AI & ChatGPT Konsultant v4.0**\n\nSana va Ob-havo tizim tomonidan avtomatik aniqlanadi.\n\nIltimos, biznesingiz yo'nalishini tanlang:", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text in soha_bolimlari.keys())
def get_biznes(message):
    user_data[message.chat.id] = {'soha': message.text}
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    for bolim in soha_bolimlari[message.text]:
        markup.add(bolim)
    bot.send_message(message.chat.id, f"📂 Aniq ichki bo'limni tanlang:", reply_markup=markup)

@bot.message_handler(func=lambda message: any(message.text in bolimlar for bolimlar in soha_bolimlari.values()))
def get_bolim(message):
    user_data[message.chat.id]['bolim'] = message.text
    user_data[message.chat.id]['kategoriya_id'] = kategoriyalar.index(message.text) if message.text in kategoriyalar else 0
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.add('Ha (Chegirma bor)', 'Yo\'q (Oddiy kun)')
    bot.send_message(message.chat.id, "📢 Ertaga ushbu bo'limda aksiya yoki chegirmalar bo'ladimi?", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text in ['Ha (Chegirmalar bor)', 'Yo\'q (Oddiy kun)', 'Ha (Chegirma bor)'])
def get_aksiya(message):
    user_data[message.chat.id]['aksiya'] = 1 if 'Ha' in message.text else 0
    user_data[message.chat.id]['aksiya_nomi'] = message.text
    markup = types.ReplyKeyboardRemove()
    msg = bot.send_message(message.chat.id, "📈 **Bugun** ushbu bo'limga jami nechta mijoz keldi? (Faqat raqam kiriting, masalan: 130):", reply_markup=markup)
    bot.register_next_step_handler(msg, calculate_prediction)

def calculate_prediction(message):
    chat_id = message.chat.id
    try:
        bugungi_mijozlar = int(message.text)
        
        # Kalendardan ertangi kun ma'lumotlarini hisoblash
        ertangi_sana_obj = datetime.now() + timedelta(days=1)
        ertangi_sana_matn = ertangi_sana_obj.strftime('%Y-%m-%d')
        ertangi_hafta_kuni = ertangi_sana_obj.weekday() + 1
        
        kunlar = {1:'Dushanba', 2:'Seshanba', 3:'Chorshanba', 4:'Payshanba', 5:'Juma', 6:'Shanba', 7:'Yakshanba'}
        ertangi_kun_nomi = kunlar[ertangi_hafta_kuni]
        
        # Sun'iy yo'ldosh API orqali ob-havoni olish
        havo_id, havo_nomi = get_ertangi_ob_havo()
        
        soha = user_data[chat_id]['soha']
        bolim = user_data[chat_id]['bolim']
        aksiya = user_data[chat_id]['aksiya']
        kat_id = user_data[chat_id]['kategoriya_id']
        
        # 1. Matematik modeldan aniq raqamli bashorat olish
        yangi_sharoit = [[ertangi_hafta_kuni, havo_id, aksiya, bugungi_mijozlar, kat_id]]
        bashorat = enterprise_ai_model.predict(yangi_sharoit)
        res_soni = int(bashorat)
        
        # Foydalanuvchiga jarayon ketayotgani haqida bildirishnoma yuborish
        bot.send_message(chat_id, "🧠 Matematik hisob-kitob yakunlandi. ChatGPT chuqur biznes-tahlil tayyorlamoqda, iltimos kuting...")
        
        # 2. ChatGPT API yordamida professional tahlilni generatsiya qilish
        aksiya_matn = "Mavjud" if aksiya == 1 else "Mavjud emas"
        chatgpt_advice = get_chatgpt_business_advice(soha, bolim, ertangi_sana_matn, ertangi_kun_nomi, havo_nomi, aksiya_matn, bugungi_mijozlar, res_soni)
        
        # Uchta qo'shtirnoqli xavfsiz va chiroyli f-string bloki
        javob_matni = f"""🔮 **MUKAMMAL AI VA CHATGPT NATIJASI** 🔮

Store/Yo'nalish: {soha}
Bo'lim (Kategoriya): {bolim}
Ertangi Sana: {ertangi_sana_matn} ({ertangi_kun_nomi})
Ertangi Ob-havo (API): {havo_nomi}
Chegirmalar: {user_data[chat_id]['aksiya_nomi']}
Bugungi oqim: {bugungi_mijozlar} ta mijoz
-----------------------------------
🎯 AI Ertangi Kun Bashorati: *{res_soni}* ta mijoz kelishi kutilmoqda.

📋 ChatGPT Professional Ekspert Maslahati:
{chatgpt_advice}"""
        
        markup = types.ReplyKeyboardMarkup(row_width=1, resize_keyboard=True)
        markup.add('/start')
        bot.send_message(chat_id, javob_matni, parse_mode="Markdown", reply_markup=markup)
        
    except Exception as e:
        msg = bot.send_message(chat_id, "⚠️ Iltimos, faqat butun son ko'rinishida raqam kiriting! (Masalan: 95):")
        bot.register_next_step_handler(msg, calculate_prediction)

# Render.com serverining ochiq veb-portini band qilib turish moduli (Timeout xatoligini yo'qotadi)
if __name__ == "__main__":
    import threading
import http.server
import socketserver
def run_dummy_server():
    PORT = int(os.environ.get("PORT", 10000))
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"🌍 Port eshitilmoqda: {PORT}")
        httpd.serve_forever()
        server_thread = threading.Thread(target=run_dummy_server, daemon=True)
        server_thread.start()
        print("🚀 PREMIUM CHATGPT BOT SERVERDA ISHGA TUSHDI!")
        bot.infinity_polling()
