import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from services.product_service import (
    get_unnotified_products,
    mark_product_notified,
)
from services.promotion_scraper import collect_promotions
from services.user_service import get_subscribed_users


def format_promotion(product):
    discount = f"\n🎯 Desconto: {product['discount']}%" if product["discount"] else ""
    old_price = ""
    if product["price_old"] and product["price_old"] > product["price_current"]:
        old_price = f"\n~De R$ {product['price_old']:.2f}~"
    return (
        f"🔥 {product['store']} 🔥"
        f"\n\n<b>{product['name']}</b>"
        f"{old_price}"
        f"\n\n💰 Por: <b>R$ {product['price_current']:.2f}</b>"
        f"{discount}"
    )


async def publish_new_promotions(context):
    try:
        collect_promotions()
    except Exception:
        return
    products = get_unnotified_products()
    if not products:
        return

    random.shuffle(products)
    product = next(
        (item for item in products if item["store"] == "Shopee"),
        products[0],
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("Ver oferta", url=product["url"])]
    ])

    successes = 0
    for telegram_id in get_subscribed_users():
        try:
            await context.bot.send_message(
                chat_id=telegram_id,
                text=format_promotion(product),
                parse_mode="HTML",
                reply_markup=keyboard,
            )
            successes += 1
        except Exception:
            continue

    if successes:
        mark_product_notified(product["url"])
