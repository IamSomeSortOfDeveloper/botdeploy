from pydantic import BaseModel
from typing import Optional, Dict, Any
import hashlib
import hmac
import json
import httpx
from datetime import datetime, timedelta
import base64
import time

class OrderCreateRequest(BaseModel):
    Amount: float
    Currency: str = "RUB"
    Description: str
    Email: Optional[str] = None
    RequireConfirmation: bool = False
    SendEmail: bool = True
    AccountId: Optional[str] = None
    SubscriptionBehavior: Optional[str] = None
    JsonData: Optional[Dict[str, Any]] = None

class SubscriptionUpdateRequest(BaseModel):
    Id: str
    Description: Optional[str] = None
    Amount: Optional[float] = None
    Currency: Optional[str] = None
    RequireConfirmation: Optional[bool] = None
    StartDate: Optional[str] = None
    Interval: Optional[str] = None
    Period: Optional[int] = None
    MaxPeriods: Optional[int] = None
    CultureName: Optional[str] = None

class PaymentNotification(BaseModel):
    TransactionId: str
    Amount: float
    Currency: str
    Status: str
    Token: Optional[str] = None
    AccountId: str
    SubscriptionId: Optional[str] = None
    Email: Optional[str] = None
    DateTime: str
    TestMode: Optional[bool] = None

class CloudPaymentsConfig:
    def __init__(self, public_id: str, api_secret: str, base_url: str = "https://api.cloudpayments.ru"):
        self.PUBLIC_ID = public_id
        self.API_SECRET = api_secret
        self.BASE_URL = base_url

config = None

def init_cloudpayments(public_id: str, api_secret: str):
    global config
    config = CloudPaymentsConfig(public_id, api_secret)

def get_auth_header() -> str:
    credentials = f"{config.PUBLIC_ID}:{config.API_SECRET}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded_credentials}"

def verify_webhook_signature(data: bytes, signature: str) -> bool:
    try:
        expected_signature = base64.b64encode(
            hmac.new(
                config.API_SECRET.encode('utf-8'),
                data,
                hashlib.sha256
            ).digest()
        ).decode('utf-8')
        
        return hmac.compare_digest(signature, expected_signature)
    except Exception as e:
        print(f"Ошибка проверки подписи: {e}")
        return False

async def create_subscription_payment_link(user_id: str, amount: float, description: str, months: int) -> str:
    order_data = OrderCreateRequest(
        Amount=amount,
        Description=description,
        AccountId=user_id,
        SendEmail=True,
        RequireConfirmation=False,
        JsonData={
            "cloudpayments": {
                "recurrent": {
                    "interval": "Month",
                    "period": months
                }
            },
            "months": months,
            "setup_future_subscription": True
        }
    )
    
    result = await create_payment_order(order_data)
    
    if result.get("Success"):
        return result["Model"]["Url"]
    else:
        raise Exception(f"Ошибка создания заказа: {result.get('Message')}")

async def create_payment_order(order_data: OrderCreateRequest) -> Dict[str, Any]:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{config.BASE_URL}/orders/create",
            headers={
                "Authorization": get_auth_header(),
                "Content-Type": "application/json"
            },
            json=order_data.dict(exclude_none=True)
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"Success": False, "Message": f'{await response.json()}'}

async def cancel_subscription(subscription_id: str) -> Dict[str, Any]:
    if not config:
        return {"Success": False, "Message": "CloudPayments не инициализирован"}
        
    async with httpx.AsyncClient() as client:
        try:
            print(f"🔄 Отменяем подписку {subscription_id}")
            
            response = await client.post(
                f"{config.BASE_URL}/subscriptions/cancel",
                headers={
                    "Authorization": get_auth_header(),
                    "Content-Type": "application/json"
                },
                json={"Id": subscription_id},
                timeout=30
            )
            
            print(f"📋 HTTP статус: {response.status_code}")
            print(f"📋 Ответ: {response.text}")
            
            if response.status_code != 200:
                return {"Success": False, "Message": f"HTTP {response.status_code}"}
            
            result = response.json()
            print(f"📋 JSON ответ: {result}")
            
            if result.get("Success") is True:
                return {"Success": True, "Message": "Подписка отменена"}
            else:
                return {"Success": False, "Message": result.get("Message", "Ошибка CloudPayments")}
                
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return {"Success": False, "Message": f"Ошибка запроса: {str(e)}"}
        

async def process_payment_notification(raw_data: Dict[str, Any], database) -> Dict[str, Any]:
    try:
        notification = PaymentNotification(**raw_data)
        
        if notification.Status == "Completed":
            user_id = int(notification.AccountId)
            
            if notification.SubscriptionId:
                await database.save_user_subscription(user_id, notification.SubscriptionId, notification.Token)
            
            await database.handle_successful_payment(user_id, notification.Amount, notification.SubscriptionId)
        
        elif notification.Status == "Declined":
            user_id = int(notification.AccountId)
            await database.handle_failed_payment(user_id, notification.TransactionId)
        
        return {"code": 0}
        
    except Exception as e:
        print(f"Ошибка обработки уведомления: {e}")
        return {"code": 1, "message": str(e)}

async def process_payment_check(account_id: str, amount: float, database) -> Dict[str, Any]:
    try:
        user_id = int(account_id)
        user_exists = await database.user_exists(user_id)
        
        if user_exists:
            return {"code": 0}
        else:
            return {"code": 10, "message": "User not found"}
            
    except Exception as e:
        return {"code": 1, "message": str(e)}

async def process_payment_fail(raw_data: Dict[str, Any], database) -> Dict[str, Any]:
    try:
        user_id = int(raw_data.get('AccountId'))
        transaction_id = raw_data.get('TransactionId')
        
        await database.handle_failed_payment(user_id, transaction_id)
        return {"code": 0}
        
    except Exception as e:
        return {"code": 1, "message": str(e)}