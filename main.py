# -*- coding: utf-8 -*-
import json
import os
import asyncio
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# ====== सेट करने वाली लाइन ======
# TOKEN को यहाँ अपने BotFather token से replace करो (quotes के अंदर)
TOKEN = "8436670017:AAEz5RB79Mhzsbtu5bXGc70WFEsbiM1tJ1g"
# =================================

DATA_FILE = "data.json"
START_COINS = 2000
COST_PER_CLICK = 7
DELETE_DELAY = 4
OWNER_TEXT = "👑 𝗢𝗪𝗡𝗘𝗥: 𝗦𝗬𝗦𝗧𝗘𝗠 𝗛𝗔𝗖𝗞𝗭"

# 20 buttons — नाम और लिंक आवश्यकता अनुसार बदल लो
BUTTONS = [
    {"name": "💀 𝐆𝐀𝐋𝐋𝐄𝐑𝐘 𝐇𝐀𝐂𝐊 🎭", "url": "https://example.com/1"},
    {"name": "⚡ 𝐈𝐍𝐒𝐓𝐀𝐆𝐑𝐀𝐌 𝐓𝐑𝐀𝐂𝐄 ⚡", "url": "https://example.com/2"},
    {"name": "🕶️ 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐋𝐎𝐂𝐊 🧠", "url": "https://example.com/3"},
    {"name": "🔥 𝐎𝐅𝐅𝐄𝐑𝐒 𝐁𝐎𝐌𝐁 💣", "url": "https://example.com/4"},
    {"name": "💻 𝐍𝐄𝐖𝐒 𝐒𝐘𝐒𝐓𝐄𝐌 🛰️", "url": "https://example.com/5"},
    {"name": "🧨 𝐒𝐄𝐓𝐓𝐈𝐍𝐆𝐒 𝐒𝐄𝐂𝐑𝐄𝐓 🧩", "url": "https://example.com/6"},
    {"name": "🎧 𝐘𝐎𝐔𝐓𝐔𝐁𝐄 𝐁𝐎𝐓𝐙 🎬", "url": "https://example.com/7"},
    {"name": "👾 𝐓𝐄𝐋𝐄𝐆𝐑𝐀𝐌 𝐋𝐈𝐍𝐊𝐙 🧿", "url": "https://example.com/8"},
    {"name": "📞 𝐖𝐇𝐀𝐓𝐒𝐀𝐏𝐏 𝐒𝐄𝐑𝐕𝐄𝐑 ☠️", "url": "https://example.com/9"},
    {"name": "🌐 𝐖𝐄𝐁𝐒𝐈𝐓𝐄 𝐂𝐎𝐍𝐓𝐑𝐎𝐋 💻", "url": "https://example.com/10"},
    {"name": "🔒 𝐏𝐑𝐈𝐕𝐀𝐂𝐘 𝐆𝐔𝐀𝐑𝐃 🛡️", "url": "https://example.com/11"},
    {"name": "🚀 𝐁𝐎𝐎𝐒𝐓 𝐓𝐎𝐎𝐋𝐒 ⚙️", "url": "https://example.com/12"},
    {"name": "🧭 𝐆𝐄𝐎 𝐏𝐑𝐎 𝐒𝐔𝐈𝐓𝐄 🌍", "url": "https://example.com/13"},
    {"name": "📡 𝐍𝐄𝐓 𝐃𝐈𝐀𝐆 𝐌𝐀𝐓𝐑𝐈𝐗 📊", "url": "https://example.com/14"},
    {"name": "🛠️ 𝐁𝐎𝐓 𝐔𝐓𝐈𝐋𝐒 🔧", "url": "https://example.com/15"},
    {"name": "📁 𝐅𝐈𝐋𝐄 𝐌𝐀𝐍𝐀𝐆𝐄𝐑 📂", "url": "https://example.com/16"},
    {"name": "📥 𝐃𝐎𝐖𝐍𝐋𝐎𝐀𝐃𝐄𝐑 ⬇️", "url": "https://example.com/17"},
    {"name": "🧾 𝐋𝐎𝐆𝐒 𝐕𝐈𝐄𝐖𝐄𝐑 📑", "url": "https://example.com/18"},
    {"name": "🔔 𝐍𝐎𝐓𝐈𝐅 𝐂𝐄𝐍𝐓𝐑𝐄 📣", "url": "https://example.com/19"},
    {"name": "🗝️ 𝐌𝐀𝐒𝐓𝐄𝐑 𝐏𝐀𝐍𝐄𝐋 🚪", "url": "https://example.com/20"},
]

active_messages = {}

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"users": {}}
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {"users": {}}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def ensure_user(data, user_id):
    uid = str(user_id)
    if uid not in data["users"]:
        data["users"][uid] = {"coins": START_COINS}
        save_data(data)

def get_coins(data, user_id):
    return data["users"].get(str(user_id), {}).get("coins", 0)

def deduct_coins(data, user_id, amount):
    uid = str(user_id)
    u = data["users"].get(uid, {"coins":0})
    u["coins"] = max(0, u.get("coins", 0) - amount)
    data["users"][uid] = u
    save_data(data)

def build_keyboard():
    kb = [[InlineKeyboardButton(b["name"], callback_data=f"btn_{i}")] for i,b in enumerate(BUTTONS)]
    return InlineKeyboardMarkup(kb)

async def delete_message_later(app, chat, mid, delay=DELETE_DELAY):
    await asyncio.sleep(delay)
    try:
        await app.bot.delete_message(chat_id=chat, message_id=mid)
    except:
        pass
    # cleanup active_messages entries referencing this message
    for uid, lst in list(active_messages.items()):
        newlist = [t for t in lst if not (t[0] == chat and t[1] == mid)]
        if newlist:
            active_messages[uid] = newlist
        else:
            active_messages.pop(uid, None)

async def delete_all_active_for_user(app, uid):
    for chat, mid in active_messages.get(str(uid), []):
        try:
            await app.bot.delete_message(chat_id=chat, message_id=mid)
        except:
            pass
    active_messages.pop(str(uid), None)

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    d = load_data()
    u = update.effective_user
    ensure_user(d, u.id)
    c = get_coins(d, u.id)
    t = f"🎭 𝐇𝐀𝐂𝐊𝐄𝐑 𝐒𝐘𝐒𝐓𝐄𝐌 𝐀𝐂𝐓𝐈𝐕𝐄 🎭\n\n{OWNER_TEXT}\n🪙 Coins: {c}"
    await update.message.reply_text(t, reply_markup=build_keyboard())

async def coins_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    d = load_data()
    u = update.effective_user
    ensure_user(d, u.id)
    c = get_coins(d, u.id)
    await update.message.reply_text(f"🪙 आपके Coins: {c}")

async def button_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    d = load_data()
    u = q.from_user
    ensure_user(d, u.id)
    uid = str(u.id)
    c = get_coins(d, u.id)
    # extract index: callback_data like "btn_3"
    try:
        idx = int(q.data.split("_", 1)[1])
    except:
        await q.message.reply_text("Invalid button!")
        return
    if c <= 0:
        await delete_all_active_for_user(ctx.application, u.id)
        m = await q.message.reply_text("❌ Coins खत्म — admin से बढ़वाएँ।")
        asyncio.create_task(delete_message_later(ctx.application, m.chat_id, m.message_id))
        return
    deduct_coins(d, u.id, COST_PER_CLICK)
    c2 = get_coins(d, u.id)
    if idx < 0 or idx >= len(BUTTONS):
        await q.message.reply_text("Invalid selection.")
        return
    it = BUTTONS[idx]
    t = f"✅ चुना: {it['name']}\n{COST_PER_CLICK} coins कटे।\n🪙 बचे: {c2}\n🔗 Open Link"
    s = await q.message.reply_text(
        t,
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔗 𝐎𝐏𝐄𝐍 𝐋𝐈𝐍𝐊 ⚡", url=it['url'])]])
    )
    active_messages.setdefault(uid, []).append((s.chat.id, s.message_id))
    asyncio.create_task(delete_message_later(ctx.application, s.chat.id, s.message_id))
    if c2 <= 0:
        await delete_all_active_for_user(ctx.application, u.id)
        m = await q.message.reply_text("❌ Coins खत्म — सभी लिंक हटा दिए गए।")
        asyncio.create_task(delete_message_later(ctx.application, m.chat_id, m.message_id))

def main():
    if TOKEN.startswith("PASTE_"):
        print("❌ TOKEN नहीं डाला गया — ~/.creditbot.py में TOKEN बदलो और फिर दोबारा रन करो.")
        return
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("coins", coins_cmd))
    app.add_handler(CallbackQueryHandler(button_callback))
    print("🤖 𝐇𝐀𝐂𝐊𝐄𝐑 𝐁𝐎𝐓 चालू है...")
    app.run_polling()

if __name__ == "__main__":
    main()