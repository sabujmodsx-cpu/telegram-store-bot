import telebot
from telebot.types import *
import random
from datetime import datetime

BOT_TOKEN = "8550731069:AAHH4rBqy2WpXENZ6XFt7WgxAN6x8loEJx4"
ADMIN_ID = 8132676438

bot = telebot.TeleBot(BOT_TOKEN)

orders = {}

# =====================
# START
# =====================

@bot.message_handler(commands=['start'])
def start(message):

    markup = InlineKeyboardMarkup()

    markup.add(
    InlineKeyboardButton("🛒 Products",callback_data="products"),
    InlineKeyboardButton("📞 Support",callback_data="support")
    )

    bot.send_message(
    message.chat.id,
    "🏪 Welcome To Premium Store",
    reply_markup=markup)

# =====================
# PRODUCTS
# =====================

@bot.callback_query_handler(func=lambda call:True)
def callback(call):

    if call.data == "products":

        markup = InlineKeyboardMarkup()

        markup.add(
        InlineKeyboardButton("HG CHITE",callback_data="buy_hg"),
        InlineKeyboardButton("DRIP CLIENT",callback_data="buy_drip")
        )

        bot.edit_message_text(
        "Select Product",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup)

    elif call.data.startswith("buy_"):

        product = call.data.split("_")[1]

        order_id = random.randint(10000,99999)

        orders[order_id] = {
        "user":call.from_user.id,
        "product":product,
        "status":"waiting"
        }

        text=f"""
💳 PAYMENT

Product : {product}
Order ID : {order_id}

UPI
sabuj.maji@fam

Send Screenshot
"""

        bot.send_message(call.message.chat.id,text)

# =====================
# SCREENSHOT
# =====================

@bot.message_handler(content_types=['photo'])
def payment_proof(message):

    user = message.from_user.id

    for oid,data in orders.items():

        if data["user"] == user and data["status"] == "waiting":

            markup = InlineKeyboardMarkup()

            markup.add(
            InlineKeyboardButton("✅ Approve",callback_data=f"approve_{oid}"),
            InlineKeyboardButton("❌ Reject",callback_data=f"reject_{oid}")
            )

            bot.send_photo(
            ADMIN_ID,
            message.photo[-1].file_id,
            caption=f"""
New Order

Order ID : {oid}
User : {user}
Product : {data['product']}
""",
            reply_markup=markup)

            bot.reply_to(message,"Payment Sent To Admin")

# =====================
# ADMIN APPROVAL
# =====================

@bot.callback_query_handler(func=lambda call:call.data.startswith("approve_"))
def approve(call):

    oid=int(call.data.split("_")[1])

    user=orders[oid]["user"]

    orders[oid]["status"]="approved"

    bot.send_message(
    user,
    f"""
✅ Payment Approved

Send /getkey {oid}
"""
    )

    bot.answer_callback_query(call.id,"Approved")

# =====================
# REJECT
# =====================

@bot.callback_query_handler(func=lambda call:call.data.startswith("reject_"))
def reject(call):

    oid=int(call.data.split("_")[1])

    user=orders[oid]["user"]

    bot.send_message(user,"❌ Payment Rejected")

    bot.answer_callback_query(call.id,"Rejected")

# =====================
# ADMIN SEND KEY
# =====================

@bot.message_handler(commands=['sendkey'])
def send_key(message):

    if message.from_user.id != ADMIN_ID:
        return

    try:

        data=message.text.split(" ",2)

        order_id=int(data[1])
        key=data[2]

        user=orders[order_id]["user"]

        bot.send_message(
        user,
        f"""
🎁 YOUR KEY

{key}
""")

        bot.reply_to(message,"Key Sent")

    except:

        bot.reply_to(message,"Format\n/sendkey ORDERID KEY")

# =====================

print("BOT RUNNING")
bot.infinity_polling()