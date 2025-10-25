import os
from dotenv import load_dotenv
import telebot
from google import genai
from datetime import datetime

# تحميل المفاتيح من ملف .env
load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_KEY = os.getenv("GEMINI_API_KEY")

bot = telebot.TeleBot(BOT_TOKEN)
client = genai.Client(api_key=API_KEY)

ADMIN_ID = 8248632724  # ضع هنا ID الخاص بك من @userinfobot

# تخزين بيانات المستخدمين
users_data = {}
user_chats = {}
user_languages = {}
total_messages = 0

# قائمة اللغات المدعومة
LANGUAGES = {
    "🇸🇦 العربية": "ar",
    "🇬🇧 English": "en",
    "🇫🇷 Français": "fr",
    "🇪🇸 Español": "es",
    "🇩🇪 Deutsch": "de",
    "🇷🇺 Русский": "ru",
    "🇨🇳 中文": "zh",
    "🇯🇵 日本語": "ja",
    "🇰🇷 한국어": "ko",
    "🇮🇹 Italiano": "it"
}


def get_chat_session(user_id):
    if user_id not in user_chats:
        user_chats[user_id] = client.chats.create(model="gemini-2.0-flash")
    return user_chats[user_id]


# 1️⃣ عند كتابة /start أو /stats
@bot.message_handler(commands=['start', 'stats'])
def send_welcome(message):
    user_id = message.from_user.id
    name = message.from_user.first_name or "مستخدم"
    today = datetime.now().strftime("%A %d-%m-%Y")

    # عرض لوحة اختيار اللغة
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for lang in LANGUAGES.keys():
        markup.add(lang)

    bot.send_message(
        message.chat.id,
        f"👋 أهلاً {name}!\n"
        f"يرجى اختيار لغتك المفضلة للتحدث معي 🌍\n\n"
        f"📅 اليوم: {today}\n"
        f"تم إنشائي بواسطة المطور OS / Created by Developer OS",
        reply_markup=markup
    )

    if user_id != ADMIN_ID:
        bot.send_message(ADMIN_ID, f"🆕 مستخدم جديد دخل البوت!\n👤 الاسم: {name}\n🆔 ID: {user_id}")


# 2️⃣ عند اختيار اللغة
@bot.message_handler(func=lambda msg: msg.text in LANGUAGES.keys())
def set_language(message):
    user_id = message.from_user.id
    chosen_lang = LANGUAGES[message.text]
    user_languages[user_id] = chosen_lang

    bot.send_message(
        message.chat.id,
        f"✅ تم اختيار اللغة: {message.text}\nيمكنك الآن التحدث معي بهذه اللغة!"
    )


# 3️⃣ أمر المطور فقط /admin
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    global total_messages
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "🚫 هذا الأمر مخصص للمطور فقط.")
        return

    user_count = len(users_data)
    latest_user = list(users_data.values())[-1] if users_data else {"name": "لا أحد"}

    reply = (
        "📊 **لوحة المطور - Developer Panel**\n\n"
        f"عدد المستخدمين: {user_count}\n"
        f"إجمالي الرسائل: {total_messages}\n"
        f"آخر مستخدم دخل: {latest_user['name']}\n"
        f"الوقت الآن: {datetime.now().strftime('%H:%M:%S')}"
    )

    bot.reply_to(message, reply)


# 4️⃣ الرد على الأسئلة
@bot.message_handler(func=lambda msg: True)
def handle_message(message):
    global total_messages
    user_id = message.from_user.id
    text = message.text.strip()
    total_messages += 1

    if user_id not in user_languages:
        bot.reply_to(message, "⚠️ يرجى اختيار لغة أولاً باستخدام /start")
        return

    user_lang = user_languages[user_id]
    chat = get_chat_session(user_id)

    # نخبر الذكاء الاصطناعي أن يرد بنفس اللغة
    prompt = f"الرجاء الرد بلغة المستخدم ({user_lang}) على هذا النص:\n{text}"

    response = chat.send_message(prompt)
    bot.reply_to(message, response.text)


print("🚀 البوت يعمل الآن وينتظر الرسائل...")
bot.infinity_polling()
