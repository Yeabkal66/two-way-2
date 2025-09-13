import os
from flask import Flask, jsonify, send_from_directory
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID"))

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__, static_folder="static")
current_event = None

# --- Telegram Bot ---
def start(update, context):
    if update.effective_user.id != ADMIN_ID: return
    update.message.reply_text("Hello Admin! Use /newevent <name> to start.")

def new_event(update, context):
    global current_event
    if update.effective_user.id != ADMIN_ID: return
    if not context.args:
        update.message.reply_text("Usage: /newevent <event_name>")
        return
    current_event = "_".join(context.args)
    path = os.path.join(UPLOAD_FOLDER, current_event)
    os.makedirs(path, exist_ok=True)
    update.message.reply_text(f"📂 Event '{current_event}' started! Upload photos/videos now.")

def handle_photo(update, context):
    global current_event
    if update.effective_user.id != ADMIN_ID or not current_event: return
    file = context.bot.getFile(update.message.photo[-1].file_id)
    path = os.path.join(UPLOAD_FOLDER, current_event)
    file_path = os.path.join(path, f"{update.message.photo[-1].file_id}.jpg")
    file.download(file_path)
    update.message.reply_text("✅ Photo saved!")

def handle_video(update, context):
    global current_event
    if update.effective_user.id != ADMIN_ID or not current_event: return
    file = context.bot.getFile(update.message.video.file_id)
    path = os.path.join(UPLOAD_FOLDER, current_event)
    file_path = os.path.join(path, f"{update.message.video.file_id}.mp4")
    file.download(file_path)
    update.message.reply_text("🎬 Video saved!")

def done(update, context):
    global current_event
    if update.effective_user.id != ADMIN_ID or not current_event: return
    url = f"https://YOUR-FRONTEND-URL.vercel.app/?event={current_event}"
    update.message.reply_text(f"🎉 Event ready!\n🔗 Link: {url}")
    current_event = None

def run_bot():
    updater = Updater(BOT_TOKEN, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("newevent", new_event))
    dp.add_handler(CommandHandler("done", done))
    dp.add_handler(MessageHandler(Filters.photo, handle_photo))
    dp.add_handler(MessageHandler(Filters.video, handle_video))
    updater.start_polling()

# --- Flask API ---
@app.route("/api/<event>")
def list_files(event):
    path = os.path.join(UPLOAD_FOLDER, event)
    if not os.path.exists(path): return jsonify([])
    files = os.listdir(path)
    return jsonify([f"/static/uploads/{event}/{f}" for f in files])

@app.route("/static/uploads/<event>/<filename>")
def uploaded_file(event, filename):
    return send_from_directory(os.path.join(UPLOAD_FOLDER, event), filename)

# Entry for Cyclic
if __name__ == "__main__":
    run_bot()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
