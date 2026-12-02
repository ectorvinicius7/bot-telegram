from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
)

from config import BOT_TOKEN
from handlers.start import start
from handlers.promotions import subscribe_promotions
from database.init_db import init_database
from config import PROMOTION_INTERVAL_MINUTES
from services.promotion_service import publish_new_promotions


def main():

    # Inicializa o banco de dados
    init_database()

    # Cria a aplicação do bot
    app = Application.builder().token(BOT_TOKEN).build()

    # Comando /start
    app.add_handler(
        CommandHandler("start", start)
    )

    # Botão inline "🔔 Receber Promoções"
    app.add_handler(
        CallbackQueryHandler(
            subscribe_promotions,
            pattern="^subscribe$"
        )
    )

    app.job_queue.run_repeating(
        publish_new_promotions,
        interval=PROMOTION_INTERVAL_MINUTES * 60,
        first=10,
    )

    print("🤖 Bot iniciado!")

    # Inicia o bot
    app.run_polling()


if __name__ == "__main__":
    main()