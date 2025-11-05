from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, PreCheckoutQuery, InputMediaDocument
from aiogram.fsm.context import FSMContext
from database.Database import Database
from aiogram.filters import Command
from aiogram import Router, F
from config import (
    bot,
    admin_id,
    start_message,
    popitka_nofree,
    success_pay_text,
    nosub_photo,
    success_pay_photo,
    start_photo,
    subscription_payment_text,
    success_recurring_pay_text,
    subscription_payment_link_text,
    price_sub
)
from keyboards.keyboards import (
    admin_keyboard, keyboard_subpay, keyboard_successpay,
    url_payment_keyboard,
    demo_payment_keyboard
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from datetime import datetime
import subscribe as sub

router = Router()


class Dialog(StatesGroup):
    dialog_start = State()
    dialog_xuyna = State()
    review_state = State()
    demo_email_wait = State()


def subscription_intro_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="199 RUB 30 дней", callback_data="show_subscription_card"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()


@router.message(Command("start"))
async def start(message: Message, database: Database, state: FSMContext):
    await state.clear()
    if message.from_user.id == admin_id:
        await bot.send_message(
            message.from_user.id,
            "<b>📊 Статистика</b>\n\n"
            "<b>🦶 Поэтапные шаги пользователя</b>\n\n"
            f"📍 <b>Старт</b> - <i>{await database.get_count_in_state_user('start')} чел.</i>\n"
            f"📍 <b>Диалог с ботом</b> - <i>{await database.get_count_in_state_user('dialog')} чел.</i>\n"
            f"📍 <b>Объяснение решения</b> - <i>{await database.get_count_in_state_user('obyasneniye')} чел.</i>\n"
            f"📍 <b>Новое задание</b> - <i>{await database.get_count_in_state_user('new_zadanie')} чел.</i>\n"
            f"📍 <b>Нет подписки</b> - <i>{await database.get_count_in_state_user('nosub')} чел.</i>\n"
            f"📍 <b>Ссылка на оплату</b> - <i>{await database.get_count_in_state_user('sub_pay')} чел.</i>\n\n"
            "<b>🎯 Общая статистика</b>\n\n"
            f"👤 <b>Всего пользователей</b>: <i>{await database.get_all_user()} чел.</i>\n"
            f"💵 <b>Всего подписок</b>: <i>{await database.get_all_subscribe()} шт.</i>\n\n"
            f'<i>Актуальные данные на <b>{datetime.now().strftime("%H:%M %d.%m.%Y")}</b></i>',
            reply_markup=admin_keyboard(),
            parse_mode="HTML",
        )
    else:
        if await database.user_exists(message.from_user.id) == False:
            if message.text[7:] != "":
                await database.add_user(message.from_user.id, message.text[7:], datetime.now().day)
            else:
                await database.add_user(message.from_user.id, None, datetime.now().day)

            await database.update_state_user(message.from_user.id, "start")
            await bot.send_photo(message.from_user.id, photo=start_photo, caption=start_message)
            await state.set_state(Dialog.dialog_start)
        else:
            if await database.user_exists_subscribe(message.from_user.id) == True:
                if await database.get_sub_status(message.from_user.id) == False:
                    await database.update_state_user(message.from_user.id, "nosub")
                    await bot.send_photo(
                        message.from_user.id,
                        photo=nosub_photo,
                        caption=popitka_nofree,
                        reply_markup=keyboard_subpay(),
                        parse_mode="HTML",
                    )
                else:
                    await database.update_state_user(message.from_user.id, "start")
                    await bot.send_photo(message.from_user.id, photo=start_photo, caption=start_message)
                    await state.set_state(Dialog.dialog_start)
            else:
                zapros_count = await database.get_zapros_count(message.from_user.id)

                if zapros_count != 0:
                    await database.update_state_user(message.from_user.id, "start")
                    await bot.send_photo(message.from_user.id, photo=start_photo, caption=start_message)
                    await state.set_state(Dialog.dialog_start)
                else:
                    await database.update_state_user(message.from_user.id, "nosub")
                    await bot.send_photo(
                        message.from_user.id,
                        photo=nosub_photo,
                        caption=popitka_nofree,
                        reply_markup=keyboard_subpay(),
                        parse_mode="HTML",
                    )


@router.callback_query(F.data == "timetomorrow")
async def timetomorrow(callback: CallbackQuery):
    from config import timetomorrow_text
    from keyboards.keyboards import keyboard_timetomorrow

    await callback.message.delete()
    await bot.send_message(callback.from_user.id, timetomorrow_text, reply_markup=keyboard_timetomorrow())
    await callback.answer()


@router.callback_query(F.data == "menu_start")
async def menu_start(callback: CallbackQuery, database: Database, state: FSMContext):
    if await database.user_exists_subscribe(callback.from_user.id) == True:
        if await database.get_sub_status(callback.from_user.id) == False:
            await database.update_state_user(callback.from_user.id, "nosub")
            await callback.message.delete()
            await bot.send_photo(
                callback.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            await state.clear()
        else:
            await database.update_state_user(callback.from_user.id, "dialog")
            await callback.message.edit_text("Отправьте фото или текст задания")
            await state.set_state(Dialog.dialog_start)
    else:
        zapros_count = await database.get_zapros_count(callback.from_user.id)
        if zapros_count != 0:
            await database.update_state_user(callback.from_user.id, "dialog")
            await callback.message.edit_text("Отправьте фото или текст задания")
            await state.set_state(Dialog.dialog_start)
        else:
            await database.update_state_user(callback.from_user.id, "nosub")
            await callback.message.delete()
            await bot.send_photo(
                callback.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            await state.clear()

    await callback.answer()


@router.callback_query(F.data == "review")
async def review(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(text="✍️ Напиши все что хотел сказать и отправляй!")
    await state.set_state(Dialog.review_state)
    await callback.answer()


@router.message(Dialog.review_state)
async def review_state(message: Message, state: FSMContext, database: Database):
    await bot.send_message(
        admin_id,
        f"✍️ Отзыв от пользователя @{message.from_user.username}\n\n" f"<i>{message.text}</i>",
        parse_mode="HTML",
    )

    await bot.send_message(message.from_user.id, "✅ Спасибо! Мы обязательно изучим!")

    if await database.user_exists_subscribe(message.from_user.id) == True:
        if await database.get_sub_status(message.from_user.id) == False:
            await bot.send_photo(
                message.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
        else:
            await bot.send_photo(message.from_user.id, photo=start_photo, caption=start_message)
            await state.set_state(Dialog.dialog_start)
    else:
        zapros_count = await database.get_zapros_count(message.from_user.id)

        if zapros_count != 0:
            await bot.send_photo(message.from_user.id, photo=start_photo, caption=start_message)
            await state.set_state(Dialog.dialog_start)
        else:
            await bot.send_photo(
                message.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )

    await state.clear()


@router.pre_checkout_query()
async def pre_checkout_handler(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def successful_payment(message: Message, database: Database):
    await sub.func_pay_sub(database, int(message.successful_payment.invoice_payload), 33)
    await bot.send_photo(
        message.from_user.id, photo=success_pay_photo, caption=success_pay_text, reply_markup=keyboard_successpay()
    )


def demo_subscription_intro_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="199 RUB 30 дней", callback_data="demo_show_subscription_card"))
    keyboard.add(InlineKeyboardButton(text="Отмена", callback_data="menu_start"))
    keyboard.adjust(1)
    return keyboard.as_markup()


@router.message(Command("pay"))
async def smart_pay_command(message: Message, database: Database, state: FSMContext):
    """Умная команда оплаты с проверкой статуса подписки"""
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from aiogram.types import InlineKeyboardButton
    import time

    await state.clear()

    # Проверяем есть ли подписка у пользователя
    subscription = await database.get_user_subscription(message.from_user.id)

    if not subscription:
        # Нет подписки - предлагаем оформить
        await database.update_state_user(message.from_user.id, "sub_pay")
        await message.answer(
            text="❌ У вас нет активной подписки\n\nОформите подписку для неограниченного доступа к решениям.",
            reply_markup=subscription_intro_keyboard(),
            parse_mode="HTML"
        )
        return

    # Проверяем активность подписки
    current_time = int(time.time())
    is_active = subscription.time_sub > current_time

    if not is_active:
        # Подписка истекла - предлагаем продлить
        await database.update_state_user(message.from_user.id, "sub_pay")
        await message.answer(
            text="⏰ Ваша подписка истекла\n\nПродлите подписку для продолжения использования бота.",
            reply_markup=subscription_intro_keyboard(),
            parse_mode="HTML"
        )
        return

    # Подписка активна - показываем статус
    end_date = datetime.fromtimestamp(subscription.time_sub).strftime("%d.%m.%Y в %H:%M")

    if subscription.is_recurring:
        # С автопродлением
        text = f"""✅ Подписка активна

Действует до: {end_date}
Автопродление: включено
Сумма: {price_sub}₽

Подписка будет продлеваться автоматически."""

        keyboard = InlineKeyboardBuilder()
        keyboard.add(InlineKeyboardButton(text="❌ Отменить автопродление", callback_data="cancel_recurring"))
        keyboard.add(InlineKeyboardButton(text="✏️ Отправить задание", callback_data="new_zadanie"))
        keyboard.adjust(1)

    else:
        # Без автопродления
        text = f"""✅ Подписка активна

Действует до: {end_date}
Автопродление: отключено
Сумма: {price_sub}₽

После окончания подписка не продлится автоматически."""

        keyboard = InlineKeyboardBuilder()
        keyboard.add(InlineKeyboardButton(text="💳 Продлить подписку", callback_data="extend_subscription"))
        keyboard.add(InlineKeyboardButton(text="✏️ Отправить задание", callback_data="new_zadanie"))
        keyboard.adjust(1)

    await message.answer(
        text=text,
        reply_markup=keyboard.as_markup(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "demo_show_subscription_card")
async def demo_show_subscription_card(callback: CallbackQuery):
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
        reply_markup=demo_payment_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "demo_request_email")
async def demo_request_email(callback: CallbackQuery, state: FSMContext):
    demo_payment_url = "https://demo.cloudpayments.ru"

    await callback.message.edit_text(
        text=subscription_payment_link_text,
        reply_markup=url_payment_keyboard(demo_payment_url),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Command("my_sub"))
async def my_subscription(message: Message, database: Database):
    """Показать информацию о подписке пользователя"""
    from keyboards.keyboards import keyboard_subpay
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from aiogram.types import InlineKeyboardButton
    import time

    subscription = await database.get_user_subscription(message.from_user.id)

    if not subscription:
        await message.answer(
            text="❌ У вас нет активной подписки\n\nОформите подписку для неограниченного доступа к решениям!",
            reply_markup=keyboard_subpay()
        )
        return

    # Проверяем активность подписки
    current_time = int(time.time())
    is_active = subscription.time_sub > current_time

    if not is_active:
        await message.answer(
            text="⏰ Ваша подписка истекла\n\nОбновите подписку для продолжения использования бота!",
            reply_markup=keyboard_subpay()
        )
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

    await message.answer(
        text=text,
        reply_markup=keyboard.as_markup(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "demo_payment_success")
async def demo_payment_success(callback: CallbackQuery):
    await callback.message.edit_text(
        text=success_recurring_pay_text,
        reply_markup=keyboard_successpay(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Dialog.demo_email_wait)
async def demo_email_received(message: Message, state: FSMContext):
    import re
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

    if not re.match(email_pattern, message.text):
        await message.reply("❌ Некорректный email. Попробуйте еще раз.")
        return

    demo_payment_url = "https://demo.cloudpayments.ru"

    await message.answer(
        text=subscription_payment_link_text,
        reply_markup=url_payment_keyboard(demo_payment_url),
        parse_mode="HTML"
    )
    await state.clear()


@router.callback_query(F.data == "extend_subscription")
async def extend_subscription(callback: CallbackQuery, database: Database, state: FSMContext):
    """Продление активной подписки"""
    await database.update_state_user(callback.from_user.id, "sub_pay")
    await state.clear()

    await callback.message.edit_text(
        text="💳 Продление подписки\n\nОформите новую подписку на 30 дней за 199₽.",
        reply_markup=subscription_intro_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()
