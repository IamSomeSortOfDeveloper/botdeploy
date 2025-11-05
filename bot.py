from handlers import main_handler, ai_handler, payment_handler, subscription_handlers, admin_statistic
from webhook_server import create_webhook_app
from database.base import Base
from database.Database import Database
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from middleware.DatabaseMiddleware import DatabaseMiddleware
from config import bot, dp, base_aunt, cloudpayments_public_id, cloudpayments_api_secret
from utils.payment_service import init_cloudpayments
import asyncio
import logging
import uvicorn
from threading import Thread
from aiogram.types import BotCommand


def start_webhook_server(app):
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    await bot.set_my_commands(commands=[
        BotCommand(command='pay', description='Купить подписку'),
        BotCommand(command='my_sub', description='Моя подписка')
    ])

    if cloudpayments_public_id and cloudpayments_api_secret:
        init_cloudpayments(cloudpayments_public_id, cloudpayments_api_secret)
        print("✅ CloudPayments инициализирован")
    else:
        print("⚠️ CloudPayments не настроен - проверьте переменные окружения")

    engine = create_async_engine(base_aunt, future=True, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session = async_sessionmaker(engine, expire_on_commit=False)()
    database = Database(session=session)

    dp.update.outer_middleware(DatabaseMiddleware(database=database))

    dp.include_router(router=main_handler.router)
    dp.include_router(router=payment_handler.router)
    dp.include_router(router=ai_handler.router)
    dp.include_router(router=subscription_handlers.router)
    dp.include_router(router=admin_statistic.router)

    if cloudpayments_public_id and cloudpayments_api_secret:
        webhook_app = create_webhook_app(base_aunt)
        webhook_thread = Thread(target=start_webhook_server, args=(webhook_app,), daemon=True)
        webhook_thread.start()
        print("🚀 Webhook сервер запущен на порту 8000")

    print("🤖 Запускаем Telegram бота...")

    try:
        await dp.start_polling(bot)
    finally:
        await session.close()
        await engine.dispose()


if __name__ == '__main__':
    asyncio.run(main())
