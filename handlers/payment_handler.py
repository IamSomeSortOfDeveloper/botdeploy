from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InputMediaDocument
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.Database import Database
from aiogram import Router, F
from config import (
    email_request_text,
    subscription_payment_text,
    subscription_intro_text, subscription_payment_link_text, price_sub
)
from keyboards.keyboards import keyboard_email_required, url_payment_keyboard, otmena_pay
from utils.payment_service import create_subscription_payment_link
import re

router = Router()


class PaymentStates(StatesGroup):
    waiting_email = State()


def subscription_intro_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="199 RUB 30 дней", callback_data="show_subscription_card"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()


def subscription_payment_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="Оплатить", callback_data="skip_email"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()


@router.callback_query(F.data == "sub_pay")
async def sub_pay_direct(callback: CallbackQuery, database: Database, state: FSMContext):
    await database.update_state_user(callback.from_user.id, "sub_pay")
    await state.clear()

    await callback.message.delete()

    await callback.message.answer(
        text=subscription_intro_text,
        reply_markup=subscription_intro_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "show_subscription_card")
async def show_subscription_card(callback: CallbackQuery):
    await callback.answer()

    # Удаляем текущее сообщение
    await callback.message.delete()

    # Отправляем документы группой
    documents = [
        InputMediaDocument(
            media="BQACAgIAAxkBAAIHTmiPh0IfyNZRu7HvF_ORsvBI7rRlAAKZdgACUQABeEhCL5_Y_WOKLTYE",
        ),
        InputMediaDocument(
            media="BQACAgIAAxkBAAIHUGiPh02NyM9JMy9jXHsp5-iQlc1EAAKbdgACUQABeEiH62kmFMeOnjYE",
        )
    ]

    await callback.message.answer_media_group(media=documents)

    # Отправляем новое сообщение с текстом и кнопками
    await callback.message.answer(
        text=subscription_payment_text,
        reply_markup=subscription_payment_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "request_email_for_payment")
async def request_email_for_payment(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        text=email_request_text,
        reply_markup=keyboard_email_required(),
        parse_mode="HTML"
    )
    await state.set_state(PaymentStates.waiting_email)
    await callback.answer()


@router.callback_query(F.data == "skip_email")
async def skip_email(callback: CallbackQuery, state: FSMContext):
    try:
        payment_url = await create_subscription_payment_link(
            user_id=str(callback.from_user.id),
            amount=price_sub,
            description="Подписка с автопродлением",
            months=1
        )

        await callback.message.edit_text(
            text=subscription_payment_link_text,
            reply_markup=url_payment_keyboard(payment_url),
            parse_mode="HTML"
        )

    except Exception as e:
        await callback.message.edit_text(
            text=f"❌ Ошибка создания ссылки на оплату: {str(e)}",
            reply_markup=otmena_pay()
        )

    await state.clear()
    await callback.answer()


@router.message(PaymentStates.waiting_email)
async def process_email(message: Message, state: FSMContext, database: Database):
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(email_pattern, message.text):
        await message.reply("❌ Некорректный email. Попробуйте еще раз.")
        return

    await database.update_user_email(message.from_user.id, message.text)

    try:
        payment_url = await create_subscription_payment_link(
            user_id=str(message.from_user.id),
            amount=price_sub,
            description="Подписка с автопродлением",
            months=1
        )

        await message.answer(
            text=subscription_payment_link_text,
            reply_markup=url_payment_keyboard(payment_url),
            parse_mode="HTML"
        )

    except Exception as e:
        await message.answer(
            text=f"❌ Ошибка создания ссылки на оплату: {str(e)}",
            reply_markup=otmena_pay()
        )

    await state.clear()
