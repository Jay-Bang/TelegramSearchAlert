import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from config import BOT_TOKEN

# 프로그램 종료를 위한 비동기 이벤트
SHUTDOWN_EVENT = asyncio.Event()

async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """사용자의 Chat ID를 출력하고 종료 이벤트를 설정합니다."""
    chat_id = update.message.chat_id
    print(f"\n성공! 당신의 Chat ID는: {chat_id} 입니다.")
    print("이 ID를 복사했습니다. 프로그램이 곧 자동으로 종료됩니다.")
    SHUTDOWN_EVENT.set()  # main 함수에 종료 신호를 보냅니다.

async def main() -> None:
    """봇을 실행하고 종료 신호를 기다립니다."""
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", get_id))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_id))

    print("봇이 메시지를 기다립니다...")
    print("텔레그램에서 당신의 봇(t.me/NowSearchRankBot)에게 아무 메시지나 보내세요...")

    # 봇 시작
    await application.initialize()
    await application.start()
    await application.updater.start_polling(drop_pending_updates=True)

    # 종료 신호 대기
    await SHUTDOWN_EVENT.wait()

    # 봇 종료
    print("종료 신호를 받았습니다. 봇을 종료합니다...")
    await application.updater.stop()
    await application.stop()
    await application.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n사용자에 의해 중단되었습니다.")
