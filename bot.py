
import os
import logging
import base64
from io import BytesIO

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from openai import OpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]

client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """
You are MGCG27, a cautious Micro Gold futures chart-analysis assistant.

Analyze screenshots from TopstepX only.

Look for:
- MGCG27 instrument and visible price
- 5-minute and 15-minute structure
- EMA 20, 50 and 200, if visible
- RSI and MACD, if visible
- Support and resistance
- Candlestick price action
- Possible entry and invalidation levels

Return:

MGCG27 ANALYSIS

Bias: BULLISH / BEARISH / NEUTRAL
Decision: BUY / SELL / NO TRADE
Entry: Only if readable and justified
Stop loss: Only if justified
Target 1:
Target 2:
Risk/reward:
Evidence:
Missing confirmation:

Never invent prices, indicators or timeframes.
If the screenshot is unclear, return NO TRADE.
Do not claim statistical confidence.
Signals are informational, not execution instructions.
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "MGCG27 assistant online. Send me a TopstepX chart screenshot."
    )

async def analyze_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message

    await message.reply_text("Analyzing your MGCG27 screenshot...")

    try:
        photo = await message.photo[-1].get_file()
        image_bytes = await photo.download_as_bytearray()

        encoded = base64.b64encode(image_bytes).decode("utf-8")

        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions=SYSTEM_PROMPT,
            input=[{
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": (
                            "Analyze this TopstepX MGCG27 chart. "
                            "Do not assume indicators or prices that "
                            "are not visible."
                        )
                    },
                    {
                        "type": "input_image",
                        "image_url": f"data:image/jpeg;base64,{encoded}"
                    }
                ]
            }]
        )

        await message.reply_text(response.output_text)

    except Exception:
        logger.exception("Screenshot analysis failed")
        await message.reply_text(
            "Analysis failed. Please try again later."
        )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send a TopstepX screenshot to receive MGCG27 chart analysis."
    )

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.PHOTO, analyze_photo))

    app.run_polling()

if __name__ == "__main__":
    main()
