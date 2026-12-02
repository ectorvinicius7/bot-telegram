from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
MERCADO_LIVRE_OFFERS_URL = os.getenv(
    "MERCADO_LIVRE_OFFERS_URL",
    "https://www.mercadolivre.com.br/ofertas",
)
SHOPEE_SEARCH_URL = os.getenv(
    "SHOPEE_SEARCH_URL",
    "https://shopee.com.br/search?keyword=casa",
)
PROMOTION_INTERVAL_MINUTES = int(
    os.getenv("PROMOTION_INTERVAL_MINUTES", "30")
)