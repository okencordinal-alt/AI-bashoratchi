# ==============================================================================
# BOSQICH 1: KUTUBXONALARNI O'RNATISH VA YUKLASH
# ==============================================================================

import numpy as np
import pandas as pd
import telebot
from telebot import types
import requests
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor

print("=" * 60)
print("🛰 AVTOMATLASHGAN ENTERPRISE AI TIZIMI ISHGA TUSHMOQDA...")
print("=" * 60)

# ==============================================================================
# BOSQICH 2: MODELNI O'QITISH (ORQA FONDA)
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
    'Ob_Havo': np.random.randint(1, 4, n_days), # 1-Quyosh, 2-Bulut, 3-Yomg'ir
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
auto_ai_model = RandomForestRegressor(n_estimators=100, random_state=42)
auto_ai_model.fit(X_train, y_train)

print("✅ AI Modeli orqa fonda muvaffaqiyatli o'qitildi!")

# ==============================================================================
# BOSQICH 3: OPENWEATHER API ORQALI OB-HAVONI AVTOMATIK OLISH FUNKSIYASI
# ==============================================================================
def get_ertangi_ob_havo():
    # Toshkent shahri uchun tekin API ulanmasi
    API_KEY = "b714be8064aa34fbd66e771c99026bb4"
    CITY = "Tashkent"
    URL = f"http://openweathermap.org{CITY}&appid={API_KEY}&units=metric"
    
    try:
        response = requests.get(URL).json()
        # Ertangi kun uchun (24 soatdan keyingi) ob-havo holatini olish
        ertangi_havo_kod = response['list'][8]['weather'][0]['main'].lower()
        gradus = response['list'][8]['main']['temp']
        
        # Ob-havoni AI model tushunadigan raqamga o'giramiz (1-Quyosh, 2-Bulut, 3-Yomg'ir)
        if 'clear' in ertangi_havo_kod or 'sun' in ertangi_havo_kod:
            return 1, f"Quyoshli / Issiq ({gradus}°C)"
        elif 'cloud' in ertangi_havo_kod or 'mist' in ertangi_havo_kod:
            return 2, f"Bulutli / Iliq ({gradus}°C)"
        else:
            return 3, f"Yomg'irli / Qor / Sovuq ({gradus}°C)"
    except Exception:
        # Agar internetda uzilish bo'lsa, xavfsizlik uchun "Bulutli" deb olib ketadi
        return 2, "Bulutli / Mo'tadil (Avtomatik aniqlashda xatolik)"

# ==============================================================================
# BOSQICH 4: TELEGRAM BOT INTEGRATSIYASI (FAQAT 3 TA SAVOL)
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
    markup.add('Kafe / Restoran', 'Kiyim-kechak do\'koni', 'Oziq-ovqat supermarketi', 'Dorixona')
    bot.reply_to(message, "🤖 **Aqlli Avtomatlashgan AI Bashoratchi v2.0**\n\n"
                          "Sana, Hafta kuni va Ob-havo ma'lumotlari sun'iy yo'ldosh orqali avtomatik aniqlanadi!\n\n"
                          "Iltimos, biznesingiz yo'nalishini tanlang:", reply_markup=markup)

# Savol 1: Ichki Bo'limni tanlash
@bot.message_handler(func=lambda message: message.text in soha_bolimlari.keys())
def get_biznes(message):
    user_data[message.chat.id] = {'soha': message.text}
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    for bolim in soha_bolimlari[message.text]:
        markup.add(bolim)
    bot.send_message(message.chat.id, f"📂 **{message.text}** bo'yicha ichki bo'limni tanlang:", reply_markup=markup)

# Savol 2: Chegirma bor-yo'qligini so'rash
@bot.message_handler(func=lambda message: any(message.text in bolimlar for bolimlar in soha_bolimlari.values()))
def get_bolim(message):
    user_data[message.chat.id]['bolim'] = message.text
    user_data[message.chat.id]['kategoriya_id'] = kategoriyalar.index(message.text) if message.text in kategoriyalar else 0
    
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.add('Ha (Chegirma bor)', 'Yo\'q (Oddiy kun)')
    bot.send_message(message.chat.id, "📢 Ertaga ushbu bo'limda aksiya yoki chegirmalar bo'ladimi?", reply_markup=markup)

# Savol 3: Bugungi mijozlar sonini so'rash
@bot.message_handler(func=lambda message: message.text in ['Ha (Chegirmalar bor)', 'Yo\'q (Oddiy kun)'])
def get_aksiya(message):
    user_data[message.chat.id]['aksiya'] = 1 if 'Ha' in message.text else 0
    user_data[message.chat.id]['aksiya_nomi'] = message.text
    
    markup = types.ReplyKeyboardRemove()
    msg = bot.send_message(message.chat.id, "📈 **Oxirgi qadam:** Bugun us'hbu bo'limga jami nechta mijoz keldi? (Faqat raqam kiriting):", reply_markup=markup)
    bot.register_next_step_handler(msg, calculate_prediction)

# 🔮 AVTOMATIK HISOBLASH VA AI JAVOBI
def calculate_prediction(message):
    chat_id = message.chat.id
    try:
        bugungi_mijozlar = int(message.text)
        
        # 🗓 1. Sanani va Hafta kunini avtomatik aniqlash (Ertangi kun uchun)
        ertangi_sana_obj = datetime.now() + timedelta(days=1)
        ertangi_sana_matn = ertangi_sana_obj.strftime('%Y-%m-%d')
        # Python weekday dushanba=0 dan boshlanadi, AI model uchun 1 qo'shamiz (1-7)
        ertangi_hafta_kuni = ertangi_sana_obj.weekday() + 1
        
        hafta_kunlari_uz = {1:'Dushanba', 2:'Seshanba', 3:'Chorshanba', 4:'Payshanba', 5:'Juma', 6:'Shanba', 7:'Yakshanba'}
        ertangi_kun_nomi = hafta_kunlari_uz[ertangi_hafta_kuni]
        
        # 🌤 2. Ob-havoni sun'iy yo'ldosh API orqali orqa fonda avtomatik olish
        havo_id, havo_nomi = get_ertangi_ob_havo()
        
        # Ma'lumotlarni yig'ish
        soha = user_data[chat_id]['soha']
        bolim = user_data[chat_id]['bolim']
        aksiya = user_data[chat_id]['aksiya']
        kat_id = user_data[chat_id]['kategoriya_id']
        
        # 🤖 AI Modelga uzatish: [Hafta_Kuni, Ob_Havo, Aksiya_Bor, Bugungi_Mijozlar, Kategoriya_ID]
        yangi_sharoit = [[ertangi_hafta_kuni, havo_id, aksiya, bugungi_mijozlar, kat_id]]
        bashorat_ertaga = auto_ai_model.predict(yangi_sharoit)
        res_soni = int(bashorat_ertaga)
        
        # Biznes tavsiyalar
        if bolim in ['Ayollar kiyimlari', 'Erkaklar kiyimlari', 'Bolalar kiyimlari', 'Oyoq kiyimlar']:
            tavsiya = "💡 **AI Tavsiyasi:** Ertangi oqimga asosan savdo zallarida mahsulotlar taqsimotini nazorat qiling va sotuvchilarni ogohlantiring."
        elif bolim in ['Oshxona/Pishiriqlar', 'Kofe/Ichimliklar']:
            tavsiya = f"💡 **AI Tavsiyasi:** Ertangi {res_soni} ta mijoz uchun masalliqlar va xomashyo zaxirasini taxt qiling."
        else:
            tavsiya = f"💡 **AI Tavsiyasi:** Kutilayotgan oqimni inobatga olib, xizmat ko'rsatish tezligini oshirish choralarini ko'ring."

        javob_matni = (
            "🔮 **MUKAMMAL AI BASHORAT NATIJASI** 🔮\n\n"
            f"🏪 **Soha / Yo'nalish:** {soha}\n"
            f"📂 **Bo'lim (Kategoriya):** {bolim}\n"
            f"📅 **Ertangi Sana:** {ertangi_sana_matn} ({ertangi_kun_nomi})\n"
            f"🌤 **Ertangi Ob-havo (API):** {havo_nomi}\n"
            f"📢 **Chegirmalar:** {user_data[chat_id]['aksiya_nomi']}\n"
            f"📉 **Bugungi oqim:** {bugungi_mijozlar} ta mijoz\n"
            "-----------------------------------\n"
            f"🎯 **AI Ertangi Kun Bashorati:** *{res_soni}* ta mijoz kelishi kutilmoqda.\n\n"
            f"{tavsiya}"
        )
        
        markup = types.ReplyKeyboardMarkup(row_width=1, resize_keyboard=True)
        markup.add('/start')
        bot.send_message(chat_id, javob_matni, parse_mode="Markdown", reply_markup=markup)
        
    except Exception as e:
        msg = bot.send_message(chat_id, "⚠️ Iltimos, faqat butun son ko'rinishida raqam kiriting! (Masalan: 110):")
        bot.register_next_step_handler(msg, calculate_prediction)

print("🚀 4. DOIMIYLIKKA TAYYOR AVTOMAT BOT ISH REJIMIDA! Telegramda sinab ko'ring.")
bot.polling(none_stop=True)
