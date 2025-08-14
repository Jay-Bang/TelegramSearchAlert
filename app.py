from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from telegram import Bot
import httpx
from datetime import datetime

app = FastAPI()

# CORS 허용 (Flutter 웹 호환)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 필요시 특정 도메인만 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

# 마크다운 이스케이프
def escape_markdown_v2(text: str) -> str:
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    escaped_text = text.replace('\\', '\\\\')
    for char in escape_chars:
        escaped_text = escaped_text.replace(char, f'\\{char}')
    return escaped_text

# 실시간 순위 데이터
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
            "change": state_to_change.get(item.get("state"), "maintain"),  # 'change' 필드 사용
            "link": item.get("summary")
        })
    return rankings_list

# 텔레그램 전송
async def send_telegram_message(message: str):
    bot = Bot(token=BOT_TOKEN)
    await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="MarkdownV2")

# 텔레그램 실행
@app.get("/run")
async def run():
    rankings = await get_realtime_rankings()
    if rankings:
        header = "*⚡️ 시그널 실시간 검색어 순위 ⚡️*\n\n"
        # 'new' 상태에 대한 아이콘 수정
        state_to_icon = {"up": "⬆️", "down": "⬇️", "new": "🆕", "maintain": "➖"}
        body = "\n".join([
            f"{item['rank']}\\. {escape_markdown_v2(item['keyword'])} {state_to_icon.get(item['change'], '')}"
            for item in rankings
        ])
        await send_telegram_message(header + body)
    return {"status": "done"}

# Flutter 앱 호출용
@app.get("/rankings")
async def rankings():
    rankings_data = await get_realtime_rankings()
    return {
        "timestamp": datetime.now().isoformat(),
        "rankings": rankings_data
    }
