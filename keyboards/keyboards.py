from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.Database import Database
from config import bot

def admin_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="🔁 Обновить", callback_data="admin_statistic"))
    return keyboard.as_markup()

def menu_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="💵 Подписка", callback_data="sub_pay"))
    return keyboard.as_markup()

def otmena_pay():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="🚫 Отмена", callback_data="menu_start"))
    return keyboard.as_markup()

def keyboard_dialog():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="✏️ Новое задание", callback_data="new_zadanie"))
    keyboard.add(InlineKeyboardButton(text="📘 Объясни решение", callback_data="reshenie_obyasnenie"))
    keyboard.adjust(2)
    return keyboard.as_markup()

def keyboard_obyesnil():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="✏️ Новое задание", callback_data="new_zadanie"))
    return keyboard.as_markup()

def keyboard_subpay():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="🔐 Оформить подписку", callback_data="sub_pay"))
    # keyboard.add(InlineKeyboardButton(text="⏳ Подождать до завтра", callback_data="timetomorrow"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def keyboard_timetomorrow():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="🔐 Оформить подписку сейчас", callback_data="sub_pay"))
    keyboard.add(InlineKeyboardButton(text="✏️ Отправить новое задание", callback_data="new_zadanie"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def keyboard_successpay():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="✏️ Отправить задание", callback_data="new_zadanie"))
    return keyboard.as_markup()

def review_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="✍️ Оставить отзыв", callback_data="review"))
    return keyboard.as_markup()

def payment_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="Оплатить", pay=True)
    return builder.as_markup()

def keyboard_email_required():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="🚫 Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def url_payment_keyboard(url: str):
    keyboard = InlineKeyboardBuilder()
    if "demo.cloudpayments.ru" in url:
        keyboard.add(InlineKeyboardButton(text="Оплатить", callback_data="demo_payment_success"))
    else:
        keyboard.add(InlineKeyboardButton(text="Оплатить", url=url))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def demo_payment_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="Оплатить", callback_data="demo_request_email"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def keyboard_subscription_active_with_recurring():
    """Клавиатура для активной подписки с автопродлением"""
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="❌ Отменить автопродление", callback_data="cancel_recurring"))
    keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def keyboard_subscription_active_no_recurring():
    """Клавиатура для активной подписки без автопродления"""
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="💳 Продлить подписку", callback_data="sub_pay"))
    keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()

def keyboard_subscription_settings():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="🔄 Управление подпиской", callback_data="manage_subscription"))
    keyboard.add(InlineKeyboardButton(text="✏️ Отправить задание", callback_data="new_zadanie"))
    keyboard.adjust(1)
    return keyboard.as_markup()