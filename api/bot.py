
import asyncio
import httpx
import os
from telegram import Bot

# Environment variables
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

# MarkdownV2 special character escape helper function
def escape_markdown_v2(text: str) -> str:
    """
    Escapes special characters in text for Telegram MarkdownV2 format.
    Ref: https://core.telegram.org/bots/api#markdownv2-style
    """
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    escaped_text = text.replace('\\', '\\\\')
    for char in escape_chars:
        escaped_text = escaped_text.replace(char, f'\\{char}')
    return escaped_text

async def get_realtime_rankings():
    """
    Asynchronously fetches real-time search rankings using the Signal.bz API.

    Returns:
        list[str]: A list of ranking strings formatted for MarkdownV2.
                   Returns an empty list on error.
    """
    api_url = "https://api.signal.bz/news/realtime"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(api_url)
            response.raise_for_status()

        data = response.json()

        state_to_icon = {
            "s": "➖",  # Rank maintained
            "n": "🆕",   # New entry
            "+": "⬆️",  # Rank up
            "-": "⬇️"   # Rank down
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
        print(f"API request failed with HTTP error: {e}")
        return []
    except Exception as e:
        print(f"Error fetching real-time rankings: {e}")
        return []

async def send_telegram_message(message: str):
    """Asynchronously sends the given message to Telegram."""
    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram bot token (BOT_TOKEN) or chat ID (CHAT_ID) is not set.")
        return

    bot = Bot(token=BOT_TOKEN)
    try:
        await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode="MarkdownV2")
    except Exception as e:
        print(f"Failed to send Telegram message: {e}")

async def handler(request):
    """
    Vercel serverless function handler for the Telegram bot.
    Fetches real-time search rankings and sends them to Telegram.
    """
    print("Starting real-time search ranking check...")
    current_rankings = await get_realtime_rankings()

    if current_rankings:
        print("Found new ranking information and sending message.")
        message_header = "*⚡️ 시그널 실시간 검색어 순위 ⚡️*\n\n"
        message_body = "\n".join(current_rankings)
        full_message = message_header + message_body
        await send_telegram_message(full_message)
        print("Message sending completed.")
    else:
        print("No new ranking information or failed to fetch.")

    # Vercel serverless functions expect a response
    return "OK"
