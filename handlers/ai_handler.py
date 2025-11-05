from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from database.Database import Database
from aiogram import Router, F
from config import (
    bot,
    client,
    promt_ai_text,
    time_break_ai,
    send_reshenie,
    send_reshenie_sub,
    popitka_nofree,
    nosub_photo,
    xuyna_text,
    review_text
)
from keyboards.keyboards import (
    keyboard_dialog, keyboard_obyesnil, keyboard_subpay, review_keyboard
)
from handlers.main_handler import Dialog
import json
import base64
import os
import asyncio
import html


router = Router()


async def gdz_ai_photo(database: Database, user_id, photo, text, messageid, zapros_count, type_user):
    if await database.get_dialogs(user_id) == None:
        try:
            vision_response = await client.responses.create(
                model="gpt-4.1",
                input=[
                    {"role": "system", "content": promt_ai_text},
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": text if text else "Реши задачу из фото"},
                            {
                                "type": "input_image",
                                "image_url": f"data:image/jpeg;base64, {photo}",
                            },
                        ],
                    },
                ],
            )

            extracted_text = html.escape(vision_response.output_text)
            if type_user == "sub":
                await bot.edit_message_text(
                    text=send_reshenie_sub(extracted_text),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )
            else:
                await bot.edit_message_text(
                    text=send_reshenie(extracted_text, zapros_count),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )

            dialog_list = []
            new_dialog = {"role": "system", "content": promt_ai_text}

            new_dialog_2 = {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": text if text else "Реши задачу из фото"},
                    {
                        "type": "input_image",
                        "image_url": f"data:image/jpeg;base64, {photo}",
                    },
                ],
            }

            for el in vision_response.output:
                new_dialog_3 = {"role": el.role, "content": vision_response.output_text}

            dialog_list.append(new_dialog)
            dialog_list.append(new_dialog_2)
            dialog_list.append(new_dialog_3)

            await database.add_dialogs(user_id, json.dumps(dialog_list, indent=4))

        except Exception as e:
            await bot.send_message(user_id, f"Ошибка распознавания {e}")

    else:
        dialog_list = json.loads(await database.get_dialogs(user_id))

        bot_promt = {"role": "system", "content": promt_ai_text}

        if dialog_list[0] != bot_promt:
            dialog_list[0] = bot_promt

        new_dialog = {
            "role": "user",
            "content": [
                {"type": "input_text", "text": text if text else "Реши задачу из фото"},
                {
                    "type": "input_image",
                    "image_url": f"data:image/jpeg;base64, {photo}",
                },
            ],
        }

        dialog_list.append(new_dialog)

        try:
            vision_response = await client.responses.create(model="gpt-4.1", input=dialog_list)

            extracted_text = html.escape(vision_response.output_text)
            if type_user == "sub":
                await bot.edit_message_text(
                    text=send_reshenie_sub(extracted_text),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )
            else:
                await bot.edit_message_text(
                    text=send_reshenie(extracted_text, zapros_count),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )

            for el in vision_response.output:
                new_dialog_bot = {"role": el.role, "content": vision_response.output_text}

            dialog_list.append(new_dialog_bot)
            await database.add_dialogs(user_id, json.dumps(dialog_list, indent=4))

        except Exception as e:
            await bot.send_message(user_id, f"Ошибка распознавания {e}")


async def gdz_ai_text(database: Database, user_id, message_text, messageid, zapros_count, type_user):
    try:
        if await database.get_dialogs(user_id) == None:
            response = await client.responses.create(
                model="gpt-4.1",
                input=[{"role": "system", "content": promt_ai_text}, {"role": "user", "content": message_text}],
                store=False,
            )

            if type_user == "sub":
                await bot.edit_message_text(
                    text=send_reshenie_sub(response.output_text),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )
            else:
                await bot.edit_message_text(
                    text=send_reshenie(response.output_text, zapros_count),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )

            dialog_list = []
            new_dialog = {"role": "system", "content": promt_ai_text}
            new_dialog_2 = {"role": "user", "content": message_text}

            for el in response.output:
                new_dialog_3 = {"role": el.role, "content": response.output_text}

            dialog_list.append(new_dialog)
            dialog_list.append(new_dialog_2)
            dialog_list.append(new_dialog_3)

            await database.add_dialogs(user_id, json.dumps(dialog_list, indent=4))
        else:
            dialog_list = json.loads(await database.get_dialogs(user_id))

            bot_promt = {"role": "system", "content": promt_ai_text}

            if dialog_list[0] != bot_promt:
                dialog_list[0] = bot_promt

            new_dialog = {"role": "user", "content": message_text}
            dialog_list.append(new_dialog)

            response = await client.responses.create(model="gpt-4.1", input=dialog_list, store=False)

            if type_user == "sub":
                await bot.edit_message_text(
                    text=send_reshenie_sub(response.output_text),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )
            else:
                await bot.edit_message_text(
                    text=send_reshenie(response.output_text, zapros_count),
                    chat_id=user_id,
                    message_id=messageid,
                    reply_markup=keyboard_dialog(),
                    parse_mode="HTML",
                )

            for el in response.output:
                new_dialog_bot = {"role": el.role, "content": response.output_text}

            dialog_list.append(new_dialog_bot)
            await database.add_dialogs(user_id, json.dumps(dialog_list, indent=4))
    except:
        await bot.send_message(chat_id=user_id, text='Не удалось обработать запрос, пожалуйста, попробуйте позже')


async def func_obyasneniye_resheniya(database: Database, user_id, messageid):
    dialog_list = json.loads(await database.get_dialogs(user_id))

    new_dialog = {"role": "user", "content": "Объясни решение подробнее"}
    dialog_list.append(new_dialog)

    response = await client.responses.create(model="gpt-4.1", input=dialog_list, store=False)

    try:
        await bot.edit_message_text(
            text=f"<b>Подробное объяснение:</b>\n\n<i>{response.output_text}</i>",
            chat_id=user_id,
            message_id=messageid,
            reply_markup=keyboard_obyesnil(),
            parse_mode="HTML",
        )

    except TelegramBadRequest:
        await bot.delete_message(chat_id=user_id, message_id=messageid)
        await bot.send_message(
            text=f"<b>Подробное объяснение:</b>\n\n<i>{response.output_text}</i>",
            chat_id=user_id,
            reply_markup=keyboard_obyesnil(),
            parse_mode="HTML",
        )

    for el in response.output:
        new_dialog_bot = {"role": el.role, "content": response.output_text}

    dialog_list.append(new_dialog_bot)
    await database.add_dialogs(user_id, json.dumps(dialog_list, indent=4))


@router.message(Dialog.dialog_start)
async def dialog_li_nofree(message: Message, database: Database, state: FSMContext):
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
            await state.clear()
        else:
            await database.update_state_user(message.from_user.id, "dialog")
            await bot.send_message(message.from_user.id, time_break_ai)

            if message.content_type == "photo":
                file_info = await bot.get_file(message.photo[-1].file_id)
                downloaded = await bot.download_file(file_info.file_path)

                with open("temp.jpg", "wb") as f:
                    f.write(downloaded.getvalue())
                with open("temp.jpg", "rb") as img:
                    b64_image = base64.b64encode(img.read()).decode("utf-8")

                os.remove("temp.jpg")
                await gdz_ai_photo(database, message.from_user.id, b64_image, message.text or message.caption, message.message_id + 1, 0, "sub")
            else:
                await gdz_ai_text(database, message.from_user.id, message.text, message.message_id + 1, 0, "sub")
            await state.set_state(Dialog.dialog_xuyna)
    else:
        zapros_count = await database.get_zapros_count(message.from_user.id)

        if zapros_count != 0:
            await bot.send_message(message.from_user.id, time_break_ai)

            if message.content_type == "photo":
                file_info = await bot.get_file(message.photo[-1].file_id)
                downloaded = await bot.download_file(file_info.file_path)

                with open("temp.jpg", "wb") as f:
                    f.write(downloaded.getvalue())
                with open("temp.jpg", "rb") as img:
                    b64_image = base64.b64encode(img.read()).decode("utf-8")

                os.remove("temp.jpg")
                await gdz_ai_photo(
                    database, message.from_user.id, b64_image, message.text or message.caption, message.message_id + 1, zapros_count - 1, "user"
                )
            else:
                await gdz_ai_text(
                    database, message.from_user.id, message.text, message.message_id + 1, zapros_count - 1, "user"
                )
            await state.set_state(Dialog.dialog_xuyna)
            await database.update_zapros_count(message.from_user.id, zapros_count - 1)
        else:
            await database.update_state_user(message.from_user.id, "nosub")
            await bot.send_photo(
                message.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            await state.clear()


@router.callback_query(F.data == "reshenie_obyasnenie")
async def reshenie_obyasnenie(callback: CallbackQuery, state: FSMContext, database: Database):
    await callback.message.delete_reply_markup()

    if await database.user_exists_subscribe(callback.from_user.id) == True:
        if await database.get_sub_status(callback.from_user.id) == False:
            await database.update_state_user(callback.from_user.id, "nosub")
            await bot.send_photo(
                callback.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            if await database.get_review_user(callback.from_user.id) == 0:
                await asyncio.sleep(120)
                await bot.send_message(callback.from_user.id, review_text, reply_markup=review_keyboard())
                await database.update_review_user(callback.from_user.id, 1)
            await state.clear()

        else:
            await database.update_state_user(callback.from_user.id, "obyasneniye")
            await bot.send_message(callback.from_user.id, time_break_ai)
            await func_obyasneniye_resheniya(database, callback.from_user.id, callback.message.message_id + 1)

    else:
        zapros_count = await database.get_zapros_count(callback.from_user.id)
        if zapros_count != 0:
            await database.update_state_user(callback.from_user.id, "obyasneniye")
            await bot.send_message(callback.from_user.id, time_break_ai)
            await func_obyasneniye_resheniya(database, callback.from_user.id, callback.message.message_id + 1)
            await database.update_zapros_count(callback.from_user.id, zapros_count - 1)
        else:
            await database.update_state_user(callback.from_user.id, "nosub")
            await bot.send_photo(
                callback.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            if await database.get_review_user(callback.from_user.id) == 0:
                await asyncio.sleep(120)
                await bot.send_message(callback.from_user.id, review_text, reply_markup=review_keyboard())
                await database.update_review_user(callback.from_user.id, 1)
            await state.clear()


@router.callback_query(F.data == "new_zadanie")
async def new_zadanie(callback: CallbackQuery, state: FSMContext, database: Database):
    if await database.user_exists_subscribe(callback.from_user.id) == True:
        if await database.get_sub_status(callback.from_user.id) == False:
            await database.update_state_user(callback.from_user.id, "nosub")
            await callback.message.delete_reply_markup()
            await bot.send_photo(
                callback.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            if await database.get_review_user(callback.from_user.id) == 0:
                await asyncio.sleep(120)
                await bot.send_message(callback.from_user.id, review_text, reply_markup=review_keyboard())
                await database.update_review_user(callback.from_user.id, 1)
            await state.clear()
        else:
            await database.update_state_user(callback.from_user.id, "new_zadanie")
            await callback.message.delete_reply_markup()
            await bot.send_message(callback.from_user.id, "Отправь фото или текст задания")
            await state.set_state(Dialog.dialog_start)
    else:
        zapros_count = await database.get_zapros_count(callback.from_user.id)
        if zapros_count != 0:
            await database.update_state_user(callback.from_user.id, "new_zadanie")
            await callback.message.delete_reply_markup()
            await bot.send_message(callback.from_user.id, "Отправь фото или текст задания")
            await state.set_state(Dialog.dialog_start)
        else:
            await database.update_state_user(callback.from_user.id, "nosub")
            await callback.message.delete_reply_markup()
            await bot.send_photo(
                callback.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            if await database.get_review_user(callback.from_user.id) == 0:
                await asyncio.sleep(120)
                await bot.send_message(callback.from_user.id, review_text, reply_markup=review_keyboard())
                await database.update_review_user(callback.from_user.id, 1)
            await state.clear()

    await callback.answer()


@router.message()
async def dialog_xuyna(message: Message, database: Database, state: FSMContext):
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
            await state.clear()
        else:
            await bot.send_message(message.from_user.id, xuyna_text, reply_markup=keyboard_obyesnil())
    else:
        zapros_count = await database.get_zapros_count(message.from_user.id)

        if zapros_count != 0:
            await bot.send_message(message.from_user.id, xuyna_text, reply_markup=keyboard_obyesnil())
        else:
            await database.update_state_user(message.from_user.id, "nosub")
            await bot.send_photo(
                message.from_user.id,
                photo=nosub_photo,
                caption=popitka_nofree,
                reply_markup=keyboard_subpay(),
                parse_mode="HTML",
            )
            await state.clear()
