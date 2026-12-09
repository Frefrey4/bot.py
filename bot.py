import logging
import os
from google import genai
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)

TELEGRAM_TOKEN = os.environ.get("9121269823:AAHEIHDyFPxZN5CtBN98OSntdqF01VeUmPg")
GEMINI_API_KEY = os.environ.get("AQ.Ab8RN6LS17TpJ4Bsq4AtsTHwLHF2vs8tgBfJXGSF9SE_-EDkyg")
TRIGGER_WORD = "coglione"

if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
  raise ValueError("Mancano TELEGRAM_TOKEN o GEMINI_API_KEY!")

client = genai.Client(api_key=GEMINI_API_KEY)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
  if not update.message or not update.message.text:
    return
  parts = update.message.text.strip().split(maxsplit=1)
  if not parts or parts[0].lower() != TRIGGER_WORD.lower():
    return
  if len(parts) < 2 or not parts[1].strip():
    await update.message.reply_text(
        f"Scrivi pure cosa ti serve dopo '{TRIGGER_WORD}'!"
    )
    return

  await update.message.chat.send_action(action="typing")
  try:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=parts[1].strip()
    )
    text = response.text.strip() if response.text else "Nessuna risposta."
    for i in range(0, len(text), 4000):
      await update.message.reply_text(text[i : i + 4000])
  except Exception as e:
    logging.error(f"Errore Gemini: {e}")
    await update.message.reply_text("Errore nel contattare l'IA.")


if __name__ == "__main__":
  app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
  app.add_handler(
      MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
  )
  print("Bot avviato e in ascolto...")
  app.run_polling()
