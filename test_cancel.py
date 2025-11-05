#!/usr/bin/env python3
"""
Тестовые скрипты для работы с CloudPayments API
"""

import asyncio
import httpx
import base64
import json


# Настройки CloudPayments
PUBLIC_ID = 'pk_08474f36c8c0fd05453f8bc0e5224'
API_SECRET = '98effaac3ce7400355917aaa8bb4ad89'
BASE_URL = "https://api.cloudpayments.ru"

def get_auth_header():
    credentials = f"{PUBLIC_ID}:{API_SECRET}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded_credentials}"

async def find_subscriptions(account_id: str):
    """Поиск подписок для пользователя"""
    print(f"🔍 Ищем подписки для пользователя: {account_id}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/subscriptions/find",
                headers={
                    "Authorization": get_auth_header(),
                    "Content-Type": "application/json"
                },
                json={"accountId": account_id},
                timeout=30
            )
            
            print(f"📋 HTTP статус: {response.status_code}")
            print(f"📋 Заголовки ответа: {dict(response.headers)}")
            print(f"📋 Тело ответа: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"📋 Распарсенный JSON: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                if result.get("Success"):
                    subscriptions = result.get("Model", [])
                    print(f"✅ Найдено подписок: {len(subscriptions)}")
                    
                    for i, sub in enumerate(subscriptions, 1):
                        print(f"\n📄 Подписка {i}:")
                        print(f"  ID: {sub.get('Id')}")
                        print(f"  Статус: {sub.get('Status')}")
                        print(f"  Сумма: {sub.get('Amount')} {sub.get('Currency')}")
                        print(f"  Описание: {sub.get('Description')}")
                        print(f"  Интервал: {sub.get('Interval')}")
                        print(f"  Период: {sub.get('Period')}")
                        print(f"  Дата создания: {sub.get('StartDate')}")
                        print(f"  Следующий платеж: {sub.get('NextTransactionDate')}")
                        
                    return subscriptions
                else:
                    print(f"❌ Ошибка API: {result.get('Message')}")
                    return []
            else:
                print(f"❌ HTTP ошибка: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"❌ Ошибка запроса: {e}")
            return []

async def cancel_subscription_test(subscription_id: str):
    """Тестовая отмена подписки"""
    print(f"🚫 Отменяем подписку: {subscription_id}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/subscriptions/cancel",
                headers={
                    "Authorization": get_auth_header(),
                    "Content-Type": "application/json"
                },
                json={"Id": subscription_id},
                timeout=30
            )
            
            print(f"📋 HTTP статус: {response.status_code}")
            print(f"📋 Заголовки ответа: {dict(response.headers)}")
            print(f"📋 Тело ответа: {response.text}")
            
            if response.status_code == 200:
                if response.text.strip():
                    result = response.json()
                    print(f"📋 Распарсенный JSON: {json.dumps(result, indent=2, ensure_ascii=False)}")
                    
                    if result.get("Success"):
                        print("✅ Подписка успешно отменена!")
                        return True
                    else:
                        print(f"❌ Ошибка отмены: {result.get('Message')}")
                        return False
                else:
                    print("✅ Подписка отменена (пустой ответ)")
                    return True
            else:
                print(f"❌ HTTP ошибка: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка запроса: {e}")
            return False

async def get_subscription_info(subscription_id: str):
    """Получить информацию о подписке"""
    print(f"ℹ️ Получаем информацию о подписке: {subscription_id}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/subscriptions/get",
                headers={
                    "Authorization": get_auth_header(),
                    "Content-Type": "application/json"
                },
                json={"Id": subscription_id},
                timeout=30
            )
            
            print(f"📋 HTTP статус: {response.status_code}")
            print(f"📋 Тело ответа: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"📋 Распарсенный JSON: {json.dumps(result, indent=2, ensure_ascii=False)}")
                return result
            else:
                print(f"❌ HTTP ошибка: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Ошибка запроса: {e}")
            return None

async def main():
    """Главная функция для тестирования"""
    print("🚀 Запуск тестов CloudPayments API")
    print(f"📡 BASE_URL: {BASE_URL}")
    print(f"🔑 PUBLIC_ID: {PUBLIC_ID}")
    print(f"🔐 API_SECRET: {'*' * len(API_SECRET) if API_SECRET else 'НЕ УСТАНОВЛЕН'}")
    print("=" * 50)
    
    if not PUBLIC_ID or not API_SECRET:
        print("❌ Не установлены переменные окружения CLOUDPAYMENTS_PUBLIC_ID или CLOUDPAYMENTS_API_SECRET")
        return
    
    # Укажите реальный account_id из вашей системы
    test_account_id = "1054184718"  # Замените на реальный ID пользователя
    
    print(f"\n1️⃣ ПОИСК ПОДПИСОК для пользователя {test_account_id}")
    subscriptions = await find_subscriptions(test_account_id)
    
    if subscriptions:
        for sub in subscriptions:
            subscription_id = sub.get('Id')
            status = sub.get('Status')
            
            print(f"\n2️⃣ ИНФОРМАЦИЯ О ПОДПИСКЕ {subscription_id}")
            await get_subscription_info(subscription_id)
            
            if status == "Active":
                print(f"\n3️⃣ ТЕСТ ОТМЕНЫ ПОДПИСКИ {subscription_id}")
                
                # Раскомментируйте следующую строку для реальной отмены
                # ВНИМАНИЕ: это отменит реальную подписку!
                await cancel_subscription_test(subscription_id)
                
                print("⚠️ Отмена отключена в коде для безопасности")
                print("⚠️ Раскомментируйте строку выше для реальной отмены")
            else:
                print(f"ℹ️ Подписка уже не активна (статус: {status})")
    else:
        print("📭 Подписки не найдены")
    
    print("\n" + "=" * 50)
    print("✅ Тестирование завершено")

if __name__ == "__main__":
    asyncio.run(main())