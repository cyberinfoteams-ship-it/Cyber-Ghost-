# =====================================================================
# 24/7 PERMANENT MULTI-BOT HOSTING SERVER (Supports up to 10 Bots)
# Deploy on Railway.app / Render.com for Non-Stop 24/7 Uptime!
# =====================================================================
import os
import json
import threading
import time
import telebot
from flask import Flask, jsonify

app = Flask(__name__)

# All hosted bots exported from your Control Panel
HOSTED_BOTS = json.loads(r'''[
    {
        "label": "ASGARD Cyber info",
        "token": "8647846478:AAFMsMV60EDAOgq-VaCYDrSIHRKQe3QOiqo",
        "admin_chat_id": "5463189708",
        "support_username": "asgardx5",
        "welcome_logo": "https://user21249.na.imgto.link/public/20261221/96ff41c74bbfa4f7d28f05d6-123631.avif",
        "welcome_message": "👋 Welcome {target}!\n\n🚀 Ye bot 24/7 Hosting Panel par live hai.\n🆘 Support: @asgardx5\n\nCommands:\n/start - Welcome Menu\n/status - Check Server Status\n/support - Contact Support",
        "maintenance_msg": "🛠️ Server Maintenance Break!Bot abhi update ho raha hai. Thodi der baad try karein.",
        "maintenance_mode": false
    }
]''')

bot_instances = {}

def start_single_bot(cfg):
    token = cfg.get("token", "").strip()
    if not token or token == "YOUR_BOT_TOKEN" or ":" not in token:
        print(f"⚠️ Skipping {cfg.get('label')} (No valid token)")
        return

    bot = telebot.TeleBot(token, threaded=False)
    bot_instances[cfg["label"]] = {"bot": bot, "cfg": cfg}

    @bot.message_handler(func=lambda m: True)
    def handle_all(message):
        text = (message.text or "").strip()
        username = message.from_user.username or message.from_user.first_name or "User"

        # 1. Maintenance Break Check
        if cfg.get("maintenance_mode"):
            bot.reply_to(message, cfg.get("maintenance_msg", "🛠️ Under Maintenance Break!"))
            return

        # 2. /start with Welcome Logo + Welcome Message
        if text == "/start":
            caption = cfg.get("welcome_message", "👋 Welcome {username}!").replace("{username}", f"@{username}")
            logo_url = cfg.get("welcome_logo", "").strip()
            if logo_url:
                try:
                    bot.send_photo(message.chat.id, logo_url, caption=caption)
                    return
                except Exception:
                    pass
            bot.reply_to(message, caption)
        elif text == "/support":
            bot.reply_to(message, f"🆘 Support: @{cfg.get('support_username', 'admin')}")
        elif text == "/status":
            bot.reply_to(message, f"🟢 {cfg.get('label')} is LIVE 24/7 on Cloud Server!")
        else:
            bot.reply_to(message, f"✅ Received: {text}\nUse /start for menu.")

    print(f"🚀 Starting 24/7 polling for {cfg.get('label')}...")
    while True:
        try:
            bot.infinity_polling(timeout=20, long_polling_timeout=20)
        except Exception as e:
            print(f"⚠️ {cfg.get('label')} error: {e} — Reconnecting in 5s...")
            time.sleep(5)

@app.route("/")
def health():
    return jsonify({
        "status": "LIVE 24/7",
        "hosted_bots_count": len(HOSTED_BOTS),
        "bots": [b["label"] for b in HOSTED_BOTS]
    })

if __name__ == "__main__":
    # Start all hosted bots (up to 10) in parallel background threads
    for bot_cfg in HOSTED_BOTS[:10]:
        t = threading.Thread(target=start_single_bot, args=(bot_cfg,), daemon=True)
        t.start()

    # Keep-Alive Web Server (Required by Railway / Render)
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
