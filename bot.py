import os
import re
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)
BOT_TOKEN = os.environ.get("BOT_TOKEN")

def calculate(expression: str):
    """
    Expression ကို စစ်ဆေးပြီး တွက်ပေးမယ်
    ဥပမာ: 3529000+2699600+956800
    """
    # ဂဏန်း၊ +, -, *, /, ., space သာ ခွင့်ပြု
    cleaned = expression.replace(' ', '').replace('，', ',')
    
    # Validate - အန္တရာယ်ရှိတဲ့ character တွေ မပါဘူးဆိုတာ သေချာစစ်
    if not re.match(r'^[\d+\-*/().]+$', cleaned):
        return None, "❌ ဂဏန်းနဲ့ +  -  *  / သာ သုံးနိုင်သည်"
    
    try:
        result = eval(cleaned)
        # Result ကို format လုပ်
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return result, None
    except ZeroDivisionError:
        return None, "❌ သုညနဲ့ စားလို့မရပါ"
    except:
        return None, "❌ Expression မှားနေသည်"

def format_result(expression: str, result) -> str:
    """
    ရလဒ်ကို လှပစွာ ပြသမယ်
    3529000+2699600 = 6228600
    """
    # Expression ထဲက ဂဏန်းတွေ comma format လုပ်
    parts = re.split(r'([+\-*/])', expression.replace(' ', ''))
    
    formatted_parts = []
    for part in parts:
        if re.match(r'^\d+(\.\d+)?$', part):
            try:
                num = int(part) if '.' not in part else float(part)
                formatted_parts.append(f"{num:,}")
            except:
                formatted_parts.append(part)
        else:
            formatted_parts.append(part)
    
    formatted_expr = ''.join(formatted_parts)
    
    if isinstance(result, int):
        formatted_result = f"{result:,}"
    else:
        formatted_result = f"{result:,.2f}"
    
    return f"{formatted_expr} = {formatted_result}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🧮 *Calculator Bot*\n\n"
        "ဂဏန်းတွက်ချက်မှုများ ပို့လိုက်ပါ:\n\n"
        "*ဥပမာများ:*\n"
        "`3529000+2699600+956800`\n"
        "`10000-2500`\n"
        "`500*12`\n"
        "`9000/3`\n\n"
        "*Operations:*\n"
        "➕ `+` ပေါင်း\n"
        "➖ `-` နုတ်\n"
        "✖️ `*` မြှောက်\n"
        "➗ `/` စား\n\n"
        "တွက်ချင်တဲ့ expression ရိုက်ပေးလိုက်ပါ!",
        parse_mode='Markdown'
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *အသုံးပြုနည်း*\n\n"
        "Expression တစ်ခုတည်းဖြင့် message ပို့ပါ\n\n"
        "`100000+200000+300000`\n"
        "➡️ `100,000+200,000+300,000 = 600,000`\n\n"
        "`(100+200)*3`\n"
        "➡️ `(100+200)*3 = 900`",
        parse_mode='Markdown'
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    
    # Expression pattern ပါမပါ စစ်
    if not re.search(r'[\d]', text):
        await update.message.reply_text(
            "🔢 ဂဏန်း expression ပို့ပေးပါ\n"
            "ဥပမာ: `3529000+2699600+956800`",
            parse_mode='Markdown'
        )
        return
    
    # Expression ထဲမှာ operator ပါသလားစစ်
    if not re.search(r'[+\-*/]', text):
        # Operator မပါဘူး - ဂဏန်းတစ်ခုတည်း
        try:
            num = float(text.replace(',', ''))
            await update.message.reply_text(f"🔢 `{int(num):,}`", parse_mode='Markdown')
        except:
            await update.message.reply_text("❓ Expression မမှန်ပါ")
        return
    
    # တွက်ချက်
    result, error = calculate(text.replace(',', ''))
    
    if error:
        await update.message.reply_text(error)
        return
    
    response = format_result(text.replace(',', ''), result)
    await update.message.reply_text(f"`{response}`", parse_mode='Markdown')

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Bot started!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
