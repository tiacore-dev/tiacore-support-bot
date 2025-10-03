# support_router.py (фрагмент)
from aiogram import F, Router, types
from aiogram.filters import Command
from loguru import logger

from config import settings
from links_repo import close_link, get_link

support_router = Router()
support_router.message.filter(F.chat.id == settings.CHAT_ID)


# Ответ саппорта клиенту остаётся как раньше
@support_router.message(F.reply_to_message.as_("rtm"))
async def support_reply_handler(message: types.Message, rtm: types.Message):
    link = await get_link(rtm.message_id)
    if not link:
        logger.debug("Реплай в поддержке не привязан к пользователю — игнор.")
        return

    user_chat_id, user_message_id = link
    try:
        await message.copy_to(chat_id=user_chat_id, reply_to_message_id=user_message_id)
    except Exception as e:
        logger.error(f"Не удалось отправить ответ пользователю {user_chat_id}: {e}")


# 3.1 /close — ДОЛЖЕН быть ответом на клиентское сообщение (скопированное ботом)
@support_router.message(Command("close"), F.reply_to_message.as_("rtm"))
async def close_ticket_cmd(message: types.Message, rtm: types.Message):
    ok = await close_link(rtm.message_id)
    if ok:
        await message.reply(
            "✅ Тикет закрыт. Новые реплаи на это сообщение игнорируются."
        )
    else:
        await message.reply("ℹ️ Тикет уже закрыт или не найден.")


# 3.2 Кнопка «Закрыть тикет»
@support_router.callback_query(F.data.startswith("close:"))
async def close_ticket_cb(cb: types.CallbackQuery):
    try:
        _, msg_id_str = cb.data.split(":", 1)  # type: ignore
        support_msg_id = int(msg_id_str)
    except Exception:
        await cb.answer("Некорректные данные", show_alert=True)
        return

    ok = await close_link(support_msg_id)
    if ok:
        await cb.answer("Тикет закрыт ✅", show_alert=False)
        # опционально пометим кнопку «закрыто» (редактировать шапку можно,
        # если хранить header_message_id и заменить разметку)
        await cb.message.edit_reply_markup()  # type: ignore
    else:
        await cb.answer("Тикет уже закрыт или не найден", show_alert=False)
