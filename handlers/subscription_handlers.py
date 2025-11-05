from aiogram.types import CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.Database import Database
from aiogram import Router, F
from config import (
    price_sub
)
from keyboards.keyboards import keyboard_subpay, keyboard_subscription_active_with_recurring, otmena_pay
from utils.payment_service import (
    cancel_subscription,
)
from datetime import datetime

router = Router()

@router.callback_query(F.data == "manage_subscription")
async def manage_subscription(callback: CallbackQuery, database: Database):
    subscription = await database.get_user_subscription(callback.from_user.id)
    
    if not subscription:
        await callback.message.edit_text(
            text="❌ У вас нет активной подписки",
            reply_markup=keyboard_subpay()
        )
        await callback.answer()
        return
    
    end_date = datetime.fromtimestamp(subscription.time_sub).strftime("%d.%m.%Y в %H:%M")
    
    if subscription.is_recurring:
        # Автопродление включено
        text = f"""⚙️ Управление подпиской

📊 Информация о подписке:
• Статус: ✅ Активна
• Действует до: {end_date}
• Автопродление: 🔄 Включено
• Сумма: {price_sub}₽

Подписка будет автоматически продлеваться каждый месяц."""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.add(InlineKeyboardButton(text="❌ Отменить автопродление", callback_data="cancel_recurring"))
        keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_start"))
        keyboard.adjust(1)
        
    else:
        # Автопродление выключено
        text = f"""⚙️ Управление подпиской

📊 Информация о подписке:
• Статус: ✅ Активна
• Действует до: {end_date}
• Автопродление: ❌ Отключено
• Сумма: {price_sub}₽

⚠️ После окончания подписка не продлится автоматически.
Для продления используйте команду /pay"""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.add(InlineKeyboardButton(text="💳 Продлить подписку", callback_data="sub_pay"))
        keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_start"))
        keyboard.adjust(1)
    
    await callback.message.edit_text(
        text=text,
        reply_markup=keyboard.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

@router.callback_query(F.data == "cancel_recurring")
async def cancel_recurring(callback: CallbackQuery, database: Database):
    subscription = await database.get_user_subscription(callback.from_user.id)
    
    if not subscription or not subscription.subscription_id:
        await callback.message.edit_text(
            text="❌ Подписка не найдена",
            reply_markup=otmena_pay()
        )
        await callback.answer()
        return
    
    await callback.message.edit_text("⏳ Отменяем автопродление...")
    
    try:
        result = await cancel_subscription(subscription.subscription_id)
        
        if result.get("Success"):
            await database.cancel_user_subscription(callback.from_user.id)
            
            end_date = datetime.fromtimestamp(subscription.time_sub).strftime("%d.%m.%Y в %H:%M")
            
            text = f"""⚙️ Управление подпиской

📊 Информация о подписке:
• Статус: ✅ Активна
• Действует до: {end_date}
• Автопродление: ❌ Отключено
• Сумма: {price_sub}₽

✅ Автопродление успешно отменено!

⚠️ После окончания подписка не продлится автоматически.
Для продления используйте команду /pay"""
            
            keyboard = InlineKeyboardBuilder()
            keyboard.add(InlineKeyboardButton(text="💳 Продлить подписку", callback_data="sub_pay"))
            keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_start"))
            keyboard.adjust(1)
            
            await callback.message.edit_text(
                text=text,
                reply_markup=keyboard.as_markup(),
                parse_mode="HTML"
            )
        else:
            await callback.message.edit_text(
                text=f"❌ Ошибка отмены автопродления:\n{result.get('Message')}\n\nПопробуйте позже.",
                reply_markup=keyboard_subscription_active_with_recurring()
            )
            
    except Exception as e:
        await callback.message.edit_text(
            text=f"❌ Техническая ошибка: {str(e)}\n\nПопробуйте позже.",
            reply_markup=keyboard_subscription_active_with_recurring()
        )
    
    await callback.answer()
    
