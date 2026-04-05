import os
import telebot
from flask import Flask
from threading import Thread
from openai import OpenAI

# 1. Setup Environment Variables
# These will be configured in the Render Dashboard
BOT_TOKEN = os.environ.get('BOT_TOKEN')
HF_TOKEN = os.environ.get('HF_TOKEN')

# 2. Initialize OpenAI client for Hugging Face
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN
)

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# Flask Health Check Route (Required for Render)
@app.route('/')
def index():
    return "Bot is running!"

def run_flask():
    # Render provides a PORT environment variable
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# 3. Telegram Bot Logic
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "🎓 **College Study Material Bot**\n\nAsk me anything about your subjects, topics, or to explain complex concepts! I am powered by DeepSeek-R1.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        # Send a "typing..." action to indicate the bot is working
        bot.send_chat_action(message.chat.id, 'typing')
        
        # Call the Hugging Face Router
        chat_completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {"role": "system", "content": "You are a helpful college study assistant. Provide clear, academic, and detailed explanations."},
                {"role": "user", "content": message.text}
            ],
            stream=False
        )

        response_text = chat_completion.choices[0].message.content
        
        # Telegram has a 4096 character limit per message
        if len(response_text) > 4000:
            for i in range(0, len(response_text), 4000):
                bot.reply_to(message, response_text[i:i+4000])
        else:
            bot.reply_to(message, response_text)

    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Sorry, I encountered an error processing your request. Please try again later.")

# 4. Start the Bot and Web Server
if __name__ == "__main__":
    # Start Flask in a separate thread so it doesn't block the bot
    t = Thread(target=run_flask)
    t.start()
    
    print("Bot is starting...")
    bot.infinity_polling()
