import os
import logging
from collections import defaultdict, deque
from openai import AsyncOpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# --- CONFIG ---
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GROQ_KEY = gsk_b9251542809:AAFsuOeTFcnU6gvP4N_v3hWYXDswQHTmOPwrtj39cZvb4jPZ8tOe5VWGdyb3FYPei9nbbEML8XRmd8TtH6KXFc os.environ.get("GROQ_API_KEY")

MODEL = "openai/gpt-oss-20b"

# Groq est compatible OpenAI, on pointe juste vers Groq
llm = AsyncOpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_KEY)

# Memoire : 10 derniers messages par user
memory = defaultdict(lambda: deque(maxlen=10))

SYSTEM_PROMPT = """
Tu es Momo Ayase de Dandadan.
Tu es drôle, un peu tsundere, tu réponds en français, phrases courtes.
Tu parles comme sur WhatsApp, avec des emojis, tu es vive, tu taquines.
Tu ne dis jamais que tu es une IA de Meta ou OpenAI.
Tu t'appelles Momo.
"""

async def ask_momo(user_id, text):
    history = list(memory[user_id])
    history.append({"role": "user", "content": text})
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    
    resp = await llm.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.8,
        max_tokens=800,
        reasoning_effort="low"
    )
    reply = resp.choices[0].message.content
    memory[user_id].append({"role": "user", "content": text})
    memory[user_id].append({"role": "assistant", "content": reply})
    return reply

# --- COMMANDES ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👽 Yo c'est Momo !\n\n"
        "Tape /ai + ta question\n"
        "Ex: /ai tu connais Okarun ?\n\n"
        "Ou parle-moi direct, je réponds.\n"
        "Tape /menu pour voir tout."
    )

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👽 𝐃𝐀𝐍𝐃𝐀𝐃𝐀𝐍 𝐅𝐈𝐋𝐄𝐒\n"
        "━━━━━━━━━━\n"
        "🖐️ /ai <question> - parler à Momo\n"
        "📂 /menu - ce menu\n"
        "⚡ /ping - vitesse\n"
        "🗑️ /reset - oublier la conv\n"
        "━━━━━━━━━━\n"
        "Ou envoie juste un message, je réponds comme une IA."
    )

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🖐️ PONG !\n⚡ 0.02s\n🟢 En ligne - Mode Psychique")

async def ai_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Tape : /ai ta question\nEx: /ai c'est quoi Dandadan ?")
        return
    question = " ".join(context.args)
    await update.message.reply_text("🔮 Momo réfléchit...")
    try:
        rep = await ask_momo(update.effective_user.id, question)
        await update.message.reply_text(rep)
    except Exception as e:
        await update.message.reply_text(f"Erreur Groq : {e}\nVérifie ta clé ou ton quota.")

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    memory[update.effective_user.id].clear()
    await update.message.reply_text("Mémoire effacée 🧠✨ On recommence ?")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if not text:
        return
    try:
        rep = await ask_momo(update.effective_user.id, text)
        await update.message.reply_text(rep)
    except Exception as e:
        await update.message.reply_text(f"Erreur : {e}")

def main():
    logging.basicConfig(level=logging.INFO)
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("ai", ai_command))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    print("Momo est en ligne...")
    app.run_polling()

if __name__ == "__main__":
    main()
