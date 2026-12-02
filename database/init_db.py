from database.database import get_connection
def init_database():

    conn = get_connection()
    cursor = conn.cursor()

    # Tabela de usuários
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE,
            username TEXT,
            first_name TEXT,
            is_subscribed INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabela de produtos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price_current REAL,
            price_old REAL,
            discount INTEGER,
            url TEXT UNIQUE,
            store TEXT,
            image_url TEXT,
            notified_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("PRAGMA table_info(products)")
    product_columns = {row["name"] for row in cursor.fetchall()}

    if "image_url" not in product_columns:
        cursor.execute("ALTER TABLE products ADD COLUMN image_url TEXT")
    if "notified_at" not in product_columns:
        cursor.execute("ALTER TABLE products ADD COLUMN notified_at TIMESTAMP")
    cursor.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_products_url ON products(url)"
    )

    conn.commit()
    conn.close()