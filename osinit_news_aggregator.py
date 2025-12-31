import os
from dotenv import load_dotenv

load_dotenv()

import asyncio
from telegram import Bot
import feedparser
import re


BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

if not BOT_TOKEN or not CHANNEL_ID:
    raise ValueError("BOT_TOKEN or CHANNEL_ID is not set. Check your .env file.")

bot = Bot(token=BOT_TOKEN)

KEYWORDS = ["attack", "israel", "sanctions", "nuclear", "missile", "war", "strike", "conflict", "airstrike"]
sent_links = set()

def clean_html(raw_html):
    return re.sub(r'<.*?>', '', raw_html)

def get_news():
    url = "https://news.google.com/rss/search?q=Iran+Israel+conflict"
    feed = feedparser.parse(url)
    return feed.entries[:5]

def is_relevant(entry):
    text = (entry.title + " " + entry.summary).lower()
    return any(keyword in text for keyword in KEYWORDS)

async def main():
    while True:
        for entry in get_news():
            link = entry.link

            # Skip already sent links
            if link in sent_links:
                continue

            # Skip entries that do not match keywords
            if not is_relevant(entry):
                continue

            title = entry.title
            summary = clean_html(entry.summary if hasattr(entry, 'summary') else "")

            message = (
                f"<b>{title}</b>\n\n"
                f"{summary}\n\n"
                f"<a href='{link}'>🔗 Read in full</a>"
            )

            try:
                await bot.send_message(
                    chat_id=CHANNEL_ID,
                    text=message,
                    parse_mode='HTML'
                )
                print(f"✅ Sent: {title}")
                sent_links.add(link)
                await asyncio.sleep(10)
            except Exception as e:
                print(f"❌ Error while sending message: {e}")

        await asyncio.sleep(18000)  # Polling interval (5 hours)

if __name__ == "__main__":
    asyncio.run(main())