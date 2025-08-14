from aiogram import F, Router, types
from aiogram.enums import ChatType
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from loguru import logger

from config import settings
from links_repo import save_link

user_router = Router()
user_router.message.filter(F.chat.type == ChatType.PRIVATE)


async def _relay_to_support(message: types.Message, bot):
    user = message.from_user
    user_tag = f"@{user.username}" if user and user.username else "(без username)"
    header = (
        f"🆕 Новый тикет от {user.full_name if user else 'пользователь'} {user_tag}\n"
        f"🆔 user_id: {message.chat.id}\n"
        f"↩️ Ответьте реплаем на СООБЩЕНИЕ НИЖЕ, чтобы отправить ответ пользователю."
    )
    header_msg = await bot.send_message(settings.CHAT_ID, header)
    forwarded = await message.copy_to(chat_id=settings.CHAT_ID, reply_to_message_id=header_msg.message_id)

    # Кнопка закрытия
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="✅ Закрыть тикет", callback_data=f"close:{forwarded.message_id}")]]
    )
    await bot.edit_message_reply_markup(chat_id=settings.CHAT_ID, message_id=header_msg.message_id, reply_markup=kb)

    await save_link(
        support_msg_id=forwarded.message_id,
        user_chat_id=message.chat.id,
        user_message_id=message.message_id,
        header_message_id=header_msg.message_id,
    )
    logger.info("Связка сохранена в Redis")


@user_router.message(F.text)
async def handle_text_message(message: types.Message, bot):
    await _relay_to_support(message, bot)


@user_router.message(F.photo)
async def handle_photo(message: types.Message, bot):
    await _relay_to_support(message, bot)


@user_router.message(F.document)
async def handle_document(message: types.Message, bot):
    await _relay_to_support(message, bot)
