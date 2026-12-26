from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import BIN_CHANNEL, PUBLIC_FQDN
from database.files_db import save_file


def _keyboard(file_id):
    """Create a browser-download button for the stored Telegram message."""
    base = f"https://{PUBLIC_FQDN}"
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            "⬇️ Download in Browser",
            url=f"{base}/dl/{file_id}",
        )
    ]])


@Client.on_message(filters.private & (filters.document | filters.video | filters.audio))
async def link_generator_handler(client, message):
    status = await message.reply_text("<code>Processing your file...</code>")

    try:
        if not PUBLIC_FQDN:
            await status.edit_text(
                "<b>Error:</b> <code>PUBLIC_FQDN is not set. "
                "Add your public HTTPS domain in the Environment settings.</code>"
            )
            return

        # Keep the original file in the private storage channel. The /dl endpoint
        # streams this stored Telegram message to browsers and supports Range requests.
        stored_message = await message.copy(chat_id=BIN_CHANNEL)

        media = message.document or message.video or message.audio
        file_name = getattr(media, "file_name", None) or "Unknown File"
        file_size = getattr(media, "file_size", 0) or 0
        mime_type = getattr(media, "mime_type", "application/octet-stream") or "application/octet-stream"

        await save_file(
            file_id=stored_message.id,
            file_name=file_name,
            file_size=file_size,
            mime_type=mime_type,
            uploader_id=message.from_user.id,
        )

        keyboard = _keyboard(stored_message.id)

        # Return the original media with the browser-download button underneath.
        await message.copy(
            chat_id=message.chat.id,
            reply_markup=keyboard,
        )

        # Remove the temporary processing message; no extra success message is needed.
        await status.delete()

    except Exception as e:
        await status.edit_text(f"<b>Error:</b> <code>{str(e)}</code>")
