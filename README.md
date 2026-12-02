# 🤖 Bot Telegram

Bot desenvolvido em Python utilizando a API do Telegram.

## Tecnologias

- Python
- python-telegram-bot
- python-dotenv

## Funcionalidades

- [x] Conexão com Telegram
- [x] Comando /start
- [x] Menu de botões
- [x] Cadastro de produtos no banco
- [x] Banco de dados SQLite
- [ ] Coleta automática de Mercado Livre
- [ ] Coleta automática de Shopee
- [ ] Sistema de ofertas no Telegram
- [ ] Links de afiliados

## Desenvolvimento

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Configure as variáveis no arquivo `.env`:

```text
BOT_TOKEN=seu_token
MERCADO_LIVRE_OFFERS_URL=https://www.mercadolivre.com.br/ofertas
SHOPEE_SEARCH_URL=https://shopee.com.br/search?keyword=casa
PROMOTION_INTERVAL_MINUTES=30
```

Inicie o bot:

```powershell
python app.py
```

