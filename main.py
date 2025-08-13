import asyncio
import httpx
import json
import os # os 모듈 임포트
from telegram import Bot

# 환경 변수에서 BOT_TOKEN과 CHAT_ID 가져오기
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

# MarkdownV2 특수문자 이스케이프 헬퍼 함수
def escape_markdown_v2(text: str) -> str:
    """
    Telegram MarkdownV2 형식에 맞게 텍스트 내 특수문자를 이스케이프합니다.
    """
    # MarkdownV2에서 이스케이프해야 하는 문자들
    # 백슬래시(\) 자체도 이스케이프해야 하므로 먼저 처리
    escape_chars = r'_*[]()~`>#+-=|{}.!'

    # 백슬래시를 두 개로 이스케이프 (파이썬 문자열 리터럴에서 \는 \를 의미)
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
    """텔레그램 봇으로 메시지를 전송합니다."""
    bot = Bot(token=BOT_TOKEN)
    try:
        await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="MarkdownV2")
    except Exception as e:
        print(f"텔레그램 메시지 전송 실패: {e}")

# main 함수를 한 번만 실행되도록 수정 (PythonAnywhere 예약 작업용)
async def main(): # main_pa에서 main으로 이름 변경 (GitHub Actions는 main 함수를 직접 실행)
    """
    GitHub Actions 예약 작업용 메인 실행 함수. 순위를 확인하고 알림을 전송합니다.
    """
    # last_rankings는 GitHub Actions에서는 매번 새로 시작되므로 중복 방지 로직은 제거

    print("순위 정보를 확인 중...")
    current_rankings = await get_realtime_rankings()

    if current_rankings:
        print("순위 변동 감지. 메시지 전송.") # 항상 변동 감지로 출력
        message_header = "*시그널 실시간 검색어 순위*\n\n"
        message_body = "\n".join(current_rankings)
        full_message = message_header + message_body
        await send_telegram_message(full_message)
    else:
        print("가져올 순위 정보 없음.")

    # asyncio.sleep(600) 제거 (GitHub Actions 스케줄러가 주기적으로 실행)

if __name__ == "__main__":
    # GitHub Actions에서는 main() 함수를 직접 호출하므로, main_pa() 대신 main()으로 변경
    asyncio.run(main())
