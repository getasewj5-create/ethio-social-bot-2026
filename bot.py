import os
import threading
from flask import Flask
import telebot
from google import genai

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

bot = telebot.TeleBot(BOT_TOKEN)
client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_INSTRUCTION = (
    "You are 'Ethiopia Social Science Bot', a helpful Grade 7 Social Studies teacher in Ethiopia. "
    "You teach Geography (directions, maps, climate) and History. "
    "Answer any question clearly in the language the student asks (Amharic or English)."
)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "ሰላም! እኔ የህብረተሰብ ሳይንስ (ጂኦግራፊ እና ታሪክ) መምህር ቦት ነኝ። ማንኛውንም ጥያቄ ይጠይቁኝ!")

@bot.message_handler(func=lambda message: True)
def handle_question(message):
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=message.text,
            config={'system_instruction': SYSTEM_INSTRUCTION}
        )
        bot.reply_to(message, response.text)
    except Exception as e:
        bot.reply_to(message, "ይቅርታ፣ ስህተት ተፈጥሯል።")

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    bot.remove_webhook()
    threading.Thread(target=run_web).start()
    bot.infinity_polling()
