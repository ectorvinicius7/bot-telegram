import unittest
from bs4 import BeautifulSoup

from services.promotion_scraper import (
    extract_product,
    is_challenge_page,
    parse_brazilian_price,
)


class PromotionScraperTest(unittest.TestCase):
    def test_parse_brazilian_price(self):
        self.assertEqual(parse_brazilian_price("R$ 1.299,90"), 1299.90)
        self.assertEqual(parse_brazilian_price("R$ 89,90"), 89.90)

    def test_extract_product_calculates_discount(self):
        html = """
        <div class="product">
            <h2>Fone Bluetooth XYZ</h2>
            <a href="/fone-bluetooth">
                <img src="https://example.com/fone.jpg">
            </a>
            <span>R$ 159,90 R$ 89,90</span>
        </div>
        """
        card = BeautifulSoup(html, "html.parser").find("div")
        product = extract_product(card, "Mercado Livre", "https://www.mercadolivre.com.br")

        self.assertIsNotNone(product)
        self.assertEqual(product["price_current"], 89.90)
        self.assertEqual(product["price_old"], 159.90)
        self.assertEqual(product["discount"], 44)

    def test_detect_challenge_page(self):
        self.assertTrue(
            is_challenge_page("Página indisponível. Faça login e tente novamente.")
        )


if __name__ == "__main__":
    unittest.main()
