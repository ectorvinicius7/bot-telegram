import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

from config import MERCADO_LIVRE_OFFERS_URL, SHOPEE_SEARCH_URL
from services.product_service import create_product


def parse_brazilian_price(text):
    if not text:
        return None
    match = re.search(r"(\d[\d\.]*,\d{2}|\d[\d\.]*)", text)
    if not match:
        return None
    return float(match.group(1).replace(".", "").replace(",", "."))


def is_challenge_page(page_text):
    normalized = page_text.lower()
    challenge_terms = (
        "verificação de conta",
        "precisa de ajuda",
        "página indisponível",
        "something went wrong",
        "hubo un error",
        "access denied",
    )
    return any(term in normalized for term in challenge_terms)


def extract_product(card, store, page_url):
    link = card.find("a", href=True)
    if not link:
        return None

    url = urljoin(page_url, link["href"])
    if url.startswith("http"):
        text = " ".join(card.stripped_strings)
        title_tag = card.find(["h2", "h3"])
        name = title_tag.get_text(" ", strip=True) if title_tag else text[:120]

        prices = re.findall(r"R\$\s*\d[\d\.]*,\d{2}", text)
        parsed_prices = [parse_brazilian_price(price) for price in prices]
        parsed_prices = [price for price in parsed_prices if price is not None]
        price_current = min(parsed_prices) if parsed_prices else None
        price_old = max(parsed_prices) if len(parsed_prices) > 1 else None

        image_tag = card.find("img")
        image_url = None
        if image_tag:
            image_url = image_tag.get("src") or image_tag.get("data-src")

        discount_match = re.search(r"(\d{1,2})\s*%", text)
        discount = int(discount_match.group(1)) if discount_match else 0

        if price_old and price_old > price_current:
            discount = round((1 - price_current / price_old) * 100)

        if name and price_current:
            return {
                "name": name,
                "price_current": price_current,
                "price_old": price_old or price_current,
                "discount": discount,
                "url": url,
                "store": store,
                "image_url": image_url,
            }
    return None


def collect_page(page, url, store):
    page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    page.wait_for_timeout(8_000)

    for _ in range(3):
        page.mouse.wheel(0, 1800)
        page.wait_for_timeout(1_500)

    soup = BeautifulSoup(page.content(), "html.parser")
    page_text = soup.get_text(" ", strip=True)
    if is_challenge_page(page_text):
        return []

    if store == "Mercado Livre":
        cards = soup.select(
            "li.ui-search-layout__item, "
            "div.poly-card, "
            "div.andes-card"
        )
    else:
        cards = soup.select(
            "div[data-sqe='item'], "
            "div.shopee-search-item-result__item"
        )

    products = []
    for card in cards:
        product = extract_product(card, store, url)
        if product:
            products.append(product)

    unique = {}
    for product in products:
        unique[product["url"].split("?")[0]] = product
    return list(unique.values())


def collect_promotions():
    collected = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(
            locale="pt-BR",
            viewport={"width": 1280, "height": 720},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
        )
        try:
            collected.extend(
                collect_page(page, MERCADO_LIVRE_OFFERS_URL, "Mercado Livre")
            )
            collected.extend(
                collect_page(page, SHOPEE_SEARCH_URL, "Shopee")
            )
        finally:
            browser.close()

    for product in collected:
        create_product(
            name=product["name"],
            price_current=product["price_current"],
            price_old=product["price_old"],
            discount=product["discount"],
            url=product["url"],
            store=product["store"],
            image_url=product["image_url"],
        )

    return collected
