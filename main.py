import asyncio
import httpx
import os
from telegram import Bot

# --- 환경 변수 설정 ---
# 텔레그램 봇 토큰과 채팅 ID를 환경 변수에서 불러옵니다.
# 보안을 위해 코드에 직접 값을 입력하지 않는 것이 좋습니다.
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")


def escape_markdown_v2(text: str) -> str:
    """
    텔레그램 메시지의 MarkdownV2 형식에 맞게 텍스트 내 특수문자를 이스케이프 처리합니다.
    참고: https://core.telegram.org/bots/api#markdownv2-style
    """
    # 이스케이프 처리해야 할 특수문자 목록입니다.
    escape_chars = r'_*[]()~`>#+-=|{}.!'

    # 백슬래시(\)는 다른 특수문자를 이스케이프하는 데 사용되므로 가장 먼저 처리합니다.
    escaped_text = text.replace('\\', '\\\\')

    for char in escape_chars:
        escaped_text = escaped_text.replace(char, f'\\{char}')
    return escaped_text


async def get_realtime_rankings():
    """
    Signal.bz API를 사용하여 실시간 검색어 순위를 비동기적으로 가져옵니다.

    Returns:
        list[str]: MarkdownV2 형식으로 변환된 순위별 문자열 리스트.
                   오류 발생 시 빈 리스트를 반환합니다.
    """
    api_url = "https://api.signal.bz/news/realtime"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(api_url)
            response.raise_for_status()  # HTTP 오류 발생 시 예외 처리

        data = response.json()

        # API 응답의 'state' 값에 따라 표시할 아이콘
        state_to_icon = {
            "s": "➖",  # 순위 유지
            "n": "🆕",   # 신규 진입
            "+": "⬆️",  # 순위 상승
            "-": "⬇️"   # 순위 하락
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

                # 텔레그램 메시지 형식에 맞게 문자열 조합
                rankings_list.append(f"{icon} {rank}\\. [{escaped_keyword}]({summary_link})")

        return rankings_list

    except httpx.HTTPStatusError as e:
        print(f"API 요청 중 HTTP 오류가 발생했습니다: {e}")
        return []
    except Exception as e:
        print(f"실시간 순위 정보를 가져오는 중 오류가 발생했습니다: {e}")
        return []


async def send_telegram_message(message: str):
    """주어진 메시지를 텔레그램으로 비동기 전송합니다."""
    if not BOT_TOKEN or not CHAT_ID:
        print("텔레그램 봇 토큰(BOT_TOKEN) 또는 채팅 ID(CHAT_ID)가 설정되지 않았습니다.")
        return

    bot = Bot(token=BOT_TOKEN)
    try:
        await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="MarkdownV2")
    except Exception as e:
        print(f"텔레그램 메시지 전송에 실패했습니다: {e}")


async def main():
    """실시간 검색어 순위를 가져와 텔레그램으로 전송하는 메인 로직"""
    print("실시간 검색어 순위 확인을 시작합니다...")
    current_rankings = await get_realtime_rankings()

    if current_rankings:
        print("새로운 순위 정보를 발견하여 메시지를 전송합니다.")
        message_header = "*⚡️ 시그널 실시간 검색어 순위 ⚡️*\n\n"
        message_body = "\n".join(current_rankings)
        full_message = message_header + message_body
        await send_telegram_message(full_message)
        print("메시지 전송이 완료되었습니다.")
    else:
        print("새로운 순위 정보가 없거나 가져오는데 실패했습니다.")


if __name__ == "__main__":
    # 스크립트가 직접 실행될 때 main 함수를 실행합니다.
    asyncio.run(main())