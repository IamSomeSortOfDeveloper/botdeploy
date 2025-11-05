from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def keyboard_payment_method():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="💳 Разовый платеж", callback_data="one_time_payment"))
    keyboard.add(InlineKeyboardButton(text="🔄 С автопродлением", callback_data="recurring_payment"))
    keyboard.add(InlineKeyboardButton(text="🚫 Отмена", callback_data="menu_start"))
    keyboard.adjust(2, 1)
    return keyboard.as_markup()

def keyboard_email_request():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="⏭️ Пропустить", callback_data="skip_email"))
    keyboard.add(InlineKeyboardButton(text="🚫 Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def url_payment_keyboard(url: str):
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="💳 Оплатить", url=url))
    keyboard.add(InlineKeyboardButton(text="🚫 Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def keyboard_manage_subscription(has_recurring: bool = False):
    keyboard = InlineKeyboardBuilder()
    
    if has_recurring:
        keyboard.add(InlineKeyboardButton(text="❌ Отменить автопродление", callback_data="cancel_recurring"))
    else:
        keyboard.add(InlineKeyboardButton(text="🔄 Включить автопродление", callback_data="enable_recurring"))
    
    keyboard.add(InlineKeyboardButton(text="📊 История платежей", callback_data="payment_history"))
    keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def keyboard_subscription_settings():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="🔄 Управление подпиской", callback_data="manage_subscription"))
    keyboard.add(InlineKeyboardButton(text="✏️ Отправить задание", callback_data="new_zadanie"))
    keyboard.adjust(1)
    return keyboard.as_markup()