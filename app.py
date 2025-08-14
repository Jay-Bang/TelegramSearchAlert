from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from telegram import Bot
import httpx
from datetime import datetime

app = FastAPI()

# CORS (필요시 운영 환경에 맞게 allow_origins 수정)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

def escape_markdown_v2(text: str) -> str:
    if text is None:
        return ""
    text = str(text)
    # 역슬래시 먼저
    text = text.replace("\\", "\\\\")
    # MarkdownV2 예약 문자 전체
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    for ch in escape_chars:
        text = text.replace(ch, f'\\{ch}')
    return text

async def get_realtime_rankings():
    api_url = "https://api.signal.bz/news/realtime"
    async with httpx.AsyncClient() as client:
        r = await client.get(api_url)
        r.raise_for_status()
    data = r.json()

    state_to_change = {"s": "maintain", "n": "new", "+": "up", "-": "down"}
    rankings_list = []
    for item in data.get("top10", []):
        rankings_list.append({
            "rank": item.get("rank"),
            "keyword": item.get("keyword"),
            "change": state_to_change.get(item.get("state"), "maintain"),
            "link": item.get("summary")
        })
    return rankings_list

async def send_telegram_message(message: str):
    bot = Bot(token=BOT_TOKEN)
    await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="MarkdownV2")

@app.get("/run")
async def run():
    rankings = await get_realtime_rankings()
    if rankings:
        header = "*⚡️ 시그널 실시간 검색어 순위 ⚡️*\n\n"
        state_to_icon = {"up": "⬆️", "down": "⬇️", "new": "🆕", "maintain": "➖"}
        body_lines = []
        for item in rankings:
            icon = state_to_icon.get(item.get("change"), "")
            rank = item.get("rank")
            # 키워드만 이스케이프, 링크는 그대로 둠
            escaped_keyword = escape_markdown_v2(item.get("keyword", ""))
            link = item.get("link", "") or ""
            # 원래 원하던 포맷: 아이콘 순위\. [키워드](링크)
            body_lines.append(f"{icon} {rank}\\. [{escaped_keyword}]({link})")
        body = "\n".join(body_lines)
        await send_telegram_message(header + body)
    return {"status": "done"}

@app.get("/rankings")
async def rankings():
    rankings_data = await get_realtime_rankings()
    return {
        "timestamp": datetime.now().isoformat(),
        "rankings": rankings_data
    }
