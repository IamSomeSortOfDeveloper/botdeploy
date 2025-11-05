from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import json
from typing import Dict, Any
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from database.Database import Database
from aiogram import Bot
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import price_sub
from aiogram.types import InlineKeyboardButton
import os

from utils.payment_service import (
    verify_webhook_signature,
    process_payment_notification,
    process_payment_check,
    process_payment_fail
)

def create_webhook_app(database_url: str):
    app = FastAPI()
    
    engine = create_async_engine(database_url, future=True, echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    
    # Создаем экземпляр бота для webhook
    webhook_bot = Bot(token=os.getenv('TOKEN'))

    @app.get('/')
    async def webhook_health():
        return {"status": "ok"}

    @app.post('/cloudpayments/notification')
    async def payment_notification(request: Request):
        try:
            body = await request.body()
            
            content_hmac = request.headers.get('Content-HMAC', '')
            x_content_hmac = request.headers.get('X-Content-HMAC', '')
            
            print(f"=== Payment Notification ===")
            print(f"Content-HMAC: {content_hmac}")
            print(f"X-Content-HMAC: {x_content_hmac}")
            print(f"Body: {body.decode('utf-8', errors='ignore')}")
            
            signature_valid = False
            if content_hmac:
                signature_valid = verify_webhook_signature(body, content_hmac)
                print(f"Content-HMAC verification: {signature_valid}")
                
            if not signature_valid and x_content_hmac:
                signature_valid = verify_webhook_signature(body, x_content_hmac)  
                print(f"X-Content-HMAC verification: {signature_valid}")
                
            if (content_hmac or x_content_hmac) and not signature_valid:
                print("❌ Обе подписи не прошли проверку!")
                return JSONResponse(
                    content={"code": 1, "message": "Invalid signature"},
                    status_code=400
                )
            print("✅ Подпись проверена успешно")
            
            form_data = await request.form()
            raw_data = dict(form_data)
            
            print(f"Parsed data: {raw_data}")
            
            async with async_session() as session:
                database = Database(session)
                result = await process_payment_notification(raw_data, database)
                
                # Отправляем уведомление пользователю при успешном платеже
                if result.get('code') == 0 and raw_data.get('Status') == 'Completed':
                    user_id = int(raw_data.get('AccountId'))
                    
                    success_text = f"""✅ Подписка с автопродлением активна! 🎉

🔄 Автопродление включено - подписка будет продлеваться автоматически
💳 Списание: {price_sub}₽ каждый месяц
⚙️ Управление подпиской доступно в меню

📸 Отправляй задания без ограничений!"""
                    
                    keyboard = InlineKeyboardBuilder()
                    keyboard.add(InlineKeyboardButton(text="✏️ Отправить задание", callback_data="new_zadanie"))
                    
                    try:
                        await webhook_bot.send_message(
                            chat_id=user_id,
                            text=success_text,
                            reply_markup=keyboard.as_markup(),
                            parse_mode="HTML"
                        )
                        print(f"✅ Уведомление отправлено пользователю {user_id}")
                    except Exception as e:
                        print(f"❌ Ошибка отправки уведомления: {e}")
            
            print(f"Processing result: {result}")
            
            return JSONResponse(content=result)
            
        except Exception as e:
            print(f"❌ Ошибка обработки Pay уведомления: {e}")
            import traceback
            traceback.print_exc()
            
            return JSONResponse(
                content={"code": 1, "message": str(e)},
                status_code=500
            )

    @app.post('/cloudpayments/check')
    async def payment_check(request: Request):
        try:
            body = await request.body()
            signature = request.headers.get('Content-HMAC') or request.headers.get('X-Content-HMAC', '')
            
            print(f"=== Payment Check ===")
            print(f"Body: {body.decode('utf-8', errors='ignore')}")
            
            if signature:
                signature_valid = verify_webhook_signature(body, signature)
                if not signature_valid:
                    return JSONResponse(
                        content={"code": 10, "message": "Invalid signature"},
                        status_code=400
                    )
            
            form_data = await request.form()
            account_id = form_data.get('AccountId')
            amount = float(form_data.get('Amount', 0))
            
            print(f"Check for AccountId: {account_id}, Amount: {amount}")
            
            async with async_session() as session:
                database = Database(session)
                result = await process_payment_check(account_id, amount, database)
            
            return JSONResponse(content=result)
                
        except Exception as e:
            print(f"❌ Ошибка Payment Check: {e}")
            return JSONResponse(
                content={"code": 10, "message": str(e)},
                status_code=500
            )

    @app.post('/cloudpayments/fail')
    async def payment_fail(request: Request):
        try:
            body = await request.body()
            signature = request.headers.get('Content-HMAC') or request.headers.get('X-Content-HMAC', '')
            
            print(f"=== Payment Fail ===")
            print(f"Body: {body.decode('utf-8', errors='ignore')}")
            
            if signature:
                signature_valid = verify_webhook_signature(body, signature)
                if not signature_valid:
                    return JSONResponse(
                        content={"code": 1, "message": "Invalid signature"},
                        status_code=400
                    )
            
            form_data = await request.form()
            raw_data = dict(form_data)
            
            async with async_session() as session:
                database = Database(session)
                result = await process_payment_fail(raw_data, database)
                
                # Отправляем уведомление о неудачном платеже
                if result.get('code') == 0:
                    user_id = int(raw_data.get('AccountId'))
                    fail_text = "❌ Платеж не прошел. Попробуйте еще раз или обратитесь в поддержку."
                    
                    try:
                        await webhook_bot.send_message(
                            chat_id=user_id,
                            text=fail_text,
                            parse_mode="HTML"
                        )
                        print(f"✅ Уведомление о неудачном платеже отправлено пользователю {user_id}")
                    except Exception as e:
                        print(f"❌ Ошибка отправки уведомления: {e}")
            
            return JSONResponse(content=result)
            
        except Exception as e:
            print(f"❌ Ошибка Payment Fail: {e}")
            return JSONResponse(
                content={"code": 1, "message": str(e)},
                status_code=500
            )

    return app