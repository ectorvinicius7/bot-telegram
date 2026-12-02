from database.database import get_connection


def create_product(
    name,
    price_current,
    price_old,
    discount,
    url,
    store,
    image_url=None,
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO products (
            name,
            price_current,
            price_old,
            discount,
            url,
            store,
            image_url
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(url) DO UPDATE SET
            name = excluded.name,
            price_current = excluded.price_current,
            price_old = excluded.price_old,
            discount = excluded.discount,
            store = excluded.store,
            image_url = excluded.image_url
    """, (
        name,
        price_current,
        price_old,
        discount,
        url,
        store,
        image_url,
    ))

    conn.commit()
    conn.close()


def get_unnotified_products(limit=None):
    conn = get_connection()
    cursor = conn.cursor()
    sql = """
        SELECT *
        FROM products
        WHERE notified_at IS NULL
        ORDER BY created_at DESC
    """
    if limit:
        rows = cursor.execute(sql + " LIMIT ?", (limit,)).fetchall()
    else:
        rows = cursor.execute(sql).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def mark_product_notified(url):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE products SET notified_at = CURRENT_TIMESTAMP WHERE url = ?",
        (url,),
    )
    conn.commit()
    conn.close()