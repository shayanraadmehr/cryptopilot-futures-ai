import asyncio, logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config import BOT_TOKEN, ALLOWED_USER_ID, SYMBOLS, SCAN_INTERVAL_SECONDS, MIN_CONFIDENCE, COOLDOWN_MINUTES
from market_data import candles, funding_rate, open_interest
from strategy import analyze
from storage import init_db, recent, save

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("cryptopilot")

def allowed(update):
    return not ALLOWED_USER_ID or (update.effective_user and str(update.effective_user.id) == ALLOWED_USER_ID)

def price(x):
    return f"{x:,.4f}" if x < 100 else f"{x:,.2f}"

def message(s):
    side = "🟢 LONG" if s.side == "LONG" else "🔴 SHORT"
    why = "\n".join("• "+x for x in s.reasons)
    return (f"🚨 CryptoPilot Futures AI\n{side} | {s.symbol}\n"
            f"تایم‌فریم: 5m با تأیید 15m\n\n"
            f"Entry: {price(s.entry)}\nStop Loss: {price(s.stop)}\n"
            f"TP1 (2R): {price(s.tp1)}\nTP2 (3R): {price(s.tp2)}\n"
            f"امتیاز تطابق قواعد: {s.score}/100\nFunding: {s.funding:.6%}\n"
            f"Open Interest: {s.oi:,.4f}\n\nدلایل:\n{why}\n"
            f"کندل بسته‌شده: {s.candle_time}\n\n"
            "⚠️ امتیاز، احتمال برد نیست. سیگنال تحلیلی است؛ سفارش خودکار ثبت نمی‌شود.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update): return
    context.application.bot_data.setdefault("chats", set()).add(update.effective_chat.id)
    await update.message.reply_text("CryptoPilot فعال شد و این گفتگو مشترک دریافت سیگنال است.\nدستورات: /status /help\nحالت فقط تحلیل است؛ هیچ سفارشی ثبت نمی‌شود.")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update): return
    await update.message.reply_text(f"فعال | نمادها: {', '.join(SYMBOLS)} | حالت: فقط سیگنال | فاصله اسکن: {SCAN_INTERVAL_SECONDS} ثانیه")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update): return
    await update.message.reply_text("/start عضویت در سیگنال‌ها\n/status وضعیت ربات\n/help راهنما")

async def scanner(app):
    while True:
        for symbol in SYMBOLS:
            try:
                sig = analyze(symbol, candles(symbol,"5m"), candles(symbol,"15m"),
                              funding_rate(symbol), open_interest(symbol))
                if sig and sig.score >= MIN_CONFIDENCE and not recent(symbol,sig.side,COOLDOWN_MINUTES):
                    save(sig)
                    for chat in app.bot_data.get("chats", set()):
                        await app.bot.send_message(chat_id=chat, text=message(sig))
            except Exception:
                log.exception("Scan error for %s", symbol)
        await asyncio.sleep(SCAN_INTERVAL_SECONDS)

async def post_init(app):
    init_db()
    app.create_task(scanner(app))

def main():
    if not BOT_TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in .env (copy .env.example to .env).")
    init_db()
    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("help", help_cmd))
    app.run_polling()

if __name__ == "__main__":
    main()
