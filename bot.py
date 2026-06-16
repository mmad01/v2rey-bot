import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

# ─── تنظیمات ───────────────────────────────────────────────
BOT_TOKEN = "8606539515:AAH3liwEyLDLtFjHm4TU6iLKDVtK5l0VexQ"
ADMIN_ID = 8975922220

CARD_NUMBER = "6063-7311-9043-7484"

PACKAGES = {
    "pkg_1": {"name": "۱ ماهه نامحدود", "price": "۲۵۰,۰۰۰ تومان", "duration": "۱ ماه"},
    "pkg_2": {"name": "۲ ماهه نامحدود", "price": "۴۰۰,۰۰۰ تومان", "duration": "۲ ماه"},
    "pkg_3": {"name": "۳ ماهه نامحدود", "price": "۵۵۰,۰۰۰ تومان", "duration": "۳ ماه"},
}

# ─── State ها ───────────────────────────────────────────────
WAITING_FOR_RECEIPT = 1

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ─── /start ─────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = (
        f"سلام {user.first_name} عزیز 👋\n\n"
        "به ربات فروش کانفیگ V2Ray خوش اومدی 🚀\n\n"
        "لطفاً یکی از پکیج‌های زیر رو انتخاب کن:"
    )

    keyboard = [
        [InlineKeyboardButton("📦 ۱ ماهه نامحدود — ۲۵۰,۰۰۰ تومان", callback_data="pkg_1")],
        [InlineKeyboardButton("📦 ۲ ماهه نامحدود — ۴۰۰,۰۰۰ تومان", callback_data="pkg_2")],
        [InlineKeyboardButton("📦 ۳ ماهه نامحدود — ۵۵۰,۰۰۰ تومان", callback_data="pkg_3")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(text, reply_markup=reply_markup)
    return ConversationHandler.END


# ─── انتخاب پکیج ────────────────────────────────────────────
async def package_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    pkg_key = query.data
    pkg = PACKAGES[pkg_key]

    context.user_data["selected_package"] = pkg

    text = (
        f"✅ پکیج انتخاب‌شده: {pkg['name']}\n"
        f"💰 مبلغ: {pkg['price']}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"لطفاً مبلغ رو به شماره کارت زیر واریز کن:\n\n"
        f"💳 <code>{CARD_NUMBER}</code>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"بعد از واریز، تصویر رسید رو اینجا ارسال کن 📸\n\n"
        f"⏳ بعد از تأیید رسید، کانفیگ برات ارسال میشه."
    )

    await query.edit_message_text(text, parse_mode="HTML")
    return WAITING_FOR_RECEIPT


# ─── دریافت رسید ────────────────────────────────────────────
async def receive_receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    pkg = context.user_data.get("selected_package", {"name": "نامشخص", "price": "نامشخص", "duration": "نامشخص"})

    # پیام تأیید به کاربر
    await update.message.reply_text(
        "✅ رسید دریافت شد!\n\n"
        "رسیدت برای بررسی ارسال شد. بعد از تأیید، کانفیگت رو بهت میفرستیم 🙏\n\n"
        "معمولاً ظرف چند دقیقه تا ۳۰ دقیقه کانفیگ آماده‌ست."
    )

    # اطلاعات کاربر برای ادمین
    user_info = (
        f"🔔 <b>سفارش جدید!</b>\n\n"
        f"👤 نام: {user.full_name}\n"
        f"🆔 یوزرنیم: @{user.username if user.username else 'ندارد'}\n"
        f"🔢 آیدی: <code>{user.id}</code>\n\n"
        f"📦 پکیج: {pkg['name']}\n"
        f"💰 مبلغ: {pkg['price']}\n"
        f"⏳ مدت: {pkg['duration']}\n\n"
        f"📎 رسید پرداخت در پیام بعدی ارسال میشه 👇"
    )

    # ارسال اطلاعات به ادمین
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=user_info,
        parse_mode="HTML"
    )

    # ارسال رسید (عکس یا فایل یا متن) به ادمین
    if update.message.photo:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=update.message.photo[-1].file_id,
            caption=f"رسید پرداخت از کاربر {user.full_name} (آیدی: {user.id})"
        )
    elif update.message.document:
        await context.bot.send_document(
            chat_id=ADMIN_ID,
            document=update.message.document.file_id,
            caption=f"رسید پرداخت از کاربر {user.full_name} (آیدی: {user.id})"
        )
    elif update.message.text:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📝 رسید متنی از {user.full_name} (آیدی: {user.id}):\n\n{update.message.text}"
        )

    # دکمه بازگشت به منو
    keyboard = [[InlineKeyboardButton("🏠 بازگشت به منوی اصلی", callback_data="back_to_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("برای خرید مجدد از دکمه زیر استفاده کن 👇", reply_markup=reply_markup)

    return ConversationHandler.END


# ─── بازگشت به منو ───────────────────────────────────────────
async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    keyboard = [
        [InlineKeyboardButton("📦 ۱ ماهه نامحدود — ۲۵۰,۰۰۰ تومان", callback_data="pkg_1")],
        [InlineKeyboardButton("📦 ۲ ماهه نامحدود — ۴۰۰,۰۰۰ تومان", callback_data="pkg_2")],
        [InlineKeyboardButton("📦 ۳ ماهه نامحدود — ۵۵۰,۰۰۰ تومان", callback_data="pkg_3")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(
        "لطفاً یکی از پکیج‌های زیر رو انتخاب کن:",
        reply_markup=reply_markup
    )
    return ConversationHandler.END


# ─── لغو ────────────────────────────────────────────────────
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ عملیات لغو شد. برای شروع مجدد /start بزن.")
    return ConversationHandler.END


# ─── main ────────────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(package_selected, pattern="^pkg_"),
        ],
        states={
            WAITING_FOR_RECEIPT: [
                MessageHandler(filters.PHOTO | filters.Document.ALL | filters.TEXT & ~filters.COMMAND, receive_receipt),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back_to_menu$"))

    logger.info("ربات شروع به کار کرد ✅")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
