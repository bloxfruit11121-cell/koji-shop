import os
import asyncio
import requests
from flask import Flask, render_template, request, jsonify
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup

app = Flask(__name__)

# Render မှာ Environment Variable အနေနဲ့ ထည့်ဖို့ လိုပါမယ်
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9171745867:AAHQNJuxIiN2VA7bydaiszeUCw39AEiC1R8")
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "7394479006")

bot = Bot(token=BOT_TOKEN)

# ပုံသိမ်းဖို့ folder မရှိရင် အလိုအလျောက် ဆောက်မယ်
if not os.path.exists('temp'):
    os.makedirs('temp')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    try:
        username = request.form.get('username')
        amount = request.form.get('amount')
        slip_file = request.files.get('slip')

        if not username or not amount or not slip_file:
            return jsonify({"status": "error", "message": "အချက်အလက်အားလုံး ဖြည့်ပါ"}), 400

        # စလစ်ပုံကို ယာယီသိမ်းမယ်
        slip_path = os.path.join('temp', f"temp_{username}.jpg")
        slip_file.save(slip_path)

        # Telegram ဆီ ပို့မယ်
        async def send_to_telegram():
            admin_msg = (
                f"🔔 **Web Shop မှ Order အသစ် ရောက်လာပါပြီ!**\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"👤 Username: `{username}`\n"
                f"💰 Amount: `{amount}`\n"
                f"━━━━━━━━━━━━━━━━━━"
            )
            
            keyboard = [
                [
                    InlineKeyboardButton("✅ ဖြည့်ပြီးပါပြီ", callback_data=f"approve_{username}"),
                    InlineKeyboardButton("❌ မဖြည့်ရသေးပါ", callback_data=f"reject_{username}")
                ]
            ]
            
            with open(slip_path, 'rb') as photo:
                await bot.send_photo(
                    chat_id=ADMIN_CHAT_ID,
                    photo=photo,
                    caption=admin_msg,
                    parse_mode='Markdown',
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            os.remove(slip_path) # ပို့ပြီးရင် ဖျက်မယ်

        asyncio.run(send_to_telegram())
        return jsonify({"status": "success", "message": "Order တင်ပြီးပါပြီ"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    # Render အတွက် Port ကို Environment Variable ကနေ ယူရမယ်
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
