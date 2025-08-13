import asyncio
import httpx
import json
from telegram import Bot
from config import BOT_TOKEN, CHAT_ID

# MarkdownV2 특수문자 이스케이프 헬퍼 함수
def escape_markdown_v2(text: str) -> str:
    """
    Telegram MarkdownV2 형식에 맞게 텍스트 내 특수문자를 이스케이프합니다.
    """
    # MarkdownV2에서 이스케이프해야 하는 문자들
    # 백슬래시(\) 자체도 이스케이프해야 하므로 먼저 처리
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    escaped_text = text.replace('\\', '\\\\')
    for char in escape_chars:
        escaped_text = escaped_text.replace(char, f'\\{char}')
    return escaped_text

async def get_realtime_rankings():
    """
    Signal.bz API를 사용하여 실시간 검색어 순위를 가져옵니다.
    각 순위 항목을 MarkdownV2 형식의 문자열 리스트로 반환합니다.
    """
    api_url = "https://api.signal.bz/news/realtime"

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(api_url)
            response.raise_for_status()

        data = response.json()

        state_to_icon = {
            "s": "➖",  # 동일
            "n": "🆕",   # 신규
            "+": "⬆️",     # 상승
            "-": "⬇️"    # 하락
        }

        rankings_list = []
        if "top10" in data and data["top10"]:
            for item in data["top10"]:
                rank = item.get("rank")
                keyword = item.get("keyword")
                state = item.get("state")
                summary_link = item.get("summary")

                icon = state_to_icon.get(state, "")
                escaped_keyword = escape_markdown_v2(keyword)

                rankings_list.append(f"{icon} {rank}\\. [{escaped_keyword}]({summary_link})")

        return rankings_list

    except httpx.HTTPStatusError as e:
        print(f"HTTP 오류 발생: {e}")
        return []
    except Exception as e:
        print(f"오류 발생: {e}")
        return []

async def send_telegram_message(message: str):
    """
    지정된 Chat ID로 텔레그램 메시지를 전송합니다.
    """
    bot = Bot(token=BOT_TOKEN)
    try:
        await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="MarkdownV2")
    except Exception as e:
        print(f"텔레그램 메시지 전송 실패: {e}")

async def main():
    """
    봇의 메인 실행 함수. 10분 간격으로 순위를 확인하고 변동 시 알림을 전송합니다.
    """
    last_rankings = []

    while True:
        print("순위 정보를 확인 중...")
        current_rankings = await get_realtime_rankings()

        if current_rankings:
            if str(current_rankings) != str(last_rankings):
                print("순위 변동 감지. 메시지 전송.")
                message_header = "*시그널 실시간 검색어 순위*\n\n"
                message_body = "\n".join(current_rankings)
                full_message = message_header + message_body
                await send_telegram_message(full_message)
                last_rankings = current_rankings
            else:
                print("순위 변동 없음.")
        else:
            print("가져올 순위 정보 없음.")

        print("10분 후 다시 확인합니다.")
        await asyncio.sleep(600)

if __name__ == "__main__":
    asyncio.run(main())
