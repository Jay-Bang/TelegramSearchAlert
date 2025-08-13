from fastapi import FastAPI
import asyncio
import os
from telegram import Bot
import httpx

app = FastAPI()

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

async def escape_markdown_v2(text: str) -> str:
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    escaped_text = text.replace('\\', '\\')
    for char in escape_chars:
        escaped_text = escaped_text.replace(char, f'\\{char}')
    return escaped_text

async def get_realtime_rankings():
    api_url = "https://api.signal.bz/news/realtime"
    async with httpx.AsyncClient() as client:
        r = await client.get(api_url)
        r.raise_for_status()
    data = r.json()
    state_to_icon = {"s": "➖", "n": "🆕", "+": "⬆️", "-": "⬇️"}
    rankings_list = []
    for item in data.get("top10", []):
        rank = item.get("rank")
        keyword = await escape_markdown_v2(item.get("keyword"))
        icon = state_to_icon.get(item.get("state"), "")
        rankings_list.append(f"{icon} {rank}\\. [{keyword}]({item.get('summary')})")
    return rankings_list

async def send_telegram_message(message: str):
    bot = Bot(token=BOT_TOKEN)
    await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="MarkdownV2")

@app.get("/run")
async def run():
    rankings = await get_realtime_rankings()
    if rankings:
        header = "*⚡️ 시그널 실시간 검색어 순위 ⚡️*\n\n"
        body = "\n".join(rankings)
        await send_telegram_message(header + body)
    return {"status": "done"}
