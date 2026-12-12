qns1 = "There are 10 active products currently in stock."

qns2 = (
    "Ceylon Cinnamon Sticks - 50 g has 72 units, Ceylon Instant Coffee has "
    "65 units, and TF 222 -Hybrid Maize seeds has 64 units."
)

qns3 = (
    "There are 12 delivered, 2 shipped, 1 processing, and 1 confirmed order "
    "with completed payments. Five pending orders have pending payments. "
    "One cancelled order had a failed payment and one was refunded."
)

qns4 = (
    "Cinnamon sticks 50g (ID 52) has 3 reviews averaging 4.67. "
    "Cinnamon sticks 50g (ID 46) has 2 reviews averaging 4.50."
)

qns5 = (
    "Paid, delivered revenue ranks GreenEcho Pvt Ltd first at 4,630.00, "
    "followed by Coffemart at 525.00, Greenery at 270.00, and "
    "chathricompany at 170.00."
)

few_shots = [
    {
        "Question": "How many active products are currently in stock?",
        "SQLQuery": """
            SELECT COUNT(*) AS in_stock_products
            FROM products
            WHERE status = 'active' AND stock > 0;
        """,
        "SQLResult": "[(10,)]",
        "Answer": qns1,
    },
    {
        "Question": "Which three active products have the most units in stock?",
        "SQLQuery": """
            SELECT TRIM(product_name) AS product_name, stock
            FROM products
            WHERE status = 'active' AND stock > 0
            ORDER BY stock DESC, id ASC
            LIMIT 3;
        """,
        "SQLResult": (
            "[('Ceylon Cinnamon Sticks - 50 g', 72), "
            "('Ceylon Instant Coffee', 65), "
            "('TF 222 -Hybrid Maize seeds', 64)]"
        ),
        "Answer": qns2,
    },
    {
        "Question": "How many orders are there for each order and payment status combination?",
        "SQLQuery": """
            SELECT order_status, payment_status, COUNT(*) AS order_count
            FROM orders
            GROUP BY order_status, payment_status
            ORDER BY CAST(order_status AS CHAR), CAST(payment_status AS CHAR);
        """,
        "SQLResult": (
            "[('cancelled', 'failed', 1), ('cancelled', 'refunded', 1), "
            "('confirmed', 'completed', 1), ('delivered', 'completed', 12), "
            "('pending', 'pending', 5), ('processing', 'completed', 1), "
            "('shipped', 'completed', 2)]"
        ),
        "Answer": qns3,
    },
    {
        "Question": (
            "Which listings have at least two reviews? Show the product ID, "
            "name, review count, and average rating, highest rating first."
        ),
        "SQLQuery": """
            SELECT p.id, TRIM(p.product_name) AS product_name,
                   COUNT(*) AS review_count,
                   ROUND(AVG(r.rating), 2) AS average_rating
            FROM products AS p
            JOIN reviews AS r ON r.product_id = p.id
            GROUP BY p.id, p.product_name
            HAVING COUNT(*) >= 2
            ORDER BY average_rating DESC, p.id ASC;
        """,
        "SQLResult": (
            "[(52, 'Cinnamon sticks 50g', 3, 4.67), "
            "(46, 'Cinnamon sticks 50g', 2, 4.50)]"
        ),
        "Answer": qns4,
    },
    {
        "Question": (
            "Rank sellers by revenue from paid, delivered orders. "
            "Use stored order totals and include sellers with zero stock."
        ),
        "SQLQuery": """
            SELECT s.business_name, SUM(o.total_amount) AS revenue
            FROM orders AS o
            JOIN sellers AS s ON s.id = o.seller_id
            WHERE o.order_status = 'delivered'
              AND o.payment_status = 'completed'
            GROUP BY s.id, s.business_name
            ORDER BY revenue DESC, s.id ASC;
        """,
        "SQLResult": (
            "[('GreenEcho Pvt Ltd', 4630.00), ('Coffemart', 525.00), "
            "('Greenery', 270.00), ('chathricompany', 170.00)]"
        ),
        "Answer": qns5,
    },
]

# Each tuple contains Question, SQLQuery, SQLResult, and Answer.
more_examples = [
    (
        "How many units are in stock across all active products in the Seeds category?",
        """
        SELECT COALESCE(SUM(stock), 0)
        FROM products
        WHERE status = 'active' AND category = 'Seeds';
        """,
        "[(64,)]",
        "Active products in the Seeds category have 64 units in stock.",
    ),
    (
        "Which active in-stock product has the highest inventory value at its listed price?",
        """
        SELECT TRIM(product_name), price, stock, price * stock AS inventory_value
        FROM products
        WHERE status = 'active' AND stock > 0
        ORDER BY inventory_value DESC, id ASC
        LIMIT 1;
        """,
        "[('Ceylon Cinnamon Sticks - 50 g', 520.00, 72, 37440.00)]",
        "Ceylon Cinnamon Sticks - 50 g has the highest value, at 520.00 × 72 = 37,440.00.",
    ),
    (
        "How many units are in stock across all active products?",
        "SELECT COALESCE(SUM(stock), 0) FROM products WHERE status = 'active';",
        "[(421,)]",
        "There are 421 units in stock across active products.",
    ),
    (
        "How many active listings are out of stock in each category with a stockout?",
        """
        SELECT category, COUNT(*) AS listing_count
        FROM products
        WHERE status = 'active' AND stock = 0
        GROUP BY category
        ORDER BY listing_count DESC, category ASC;
        """,
        "[('Products', 5), ('Offers', 3), ('Fertilizer', 2), ('Seeds', 1)]",
        "There are 5 stockouts in Products, 3 in Offers, 2 in Fertilizer, and 1 in Seeds.",
    ),
    (
        "What is the total value of all active in-stock inventory at listed prices?",
        """
        SELECT COALESCE(SUM(price * stock), 0)
        FROM products
        WHERE status = 'active' AND stock > 0;
        """,
        "[(134100.00,)]",
        "The total inventory value at listed prices is 134,100.00.",
    ),
    (
        "How many product listings have cinnamon in their name?",
        "SELECT COUNT(*) FROM products WHERE LOWER(product_name) LIKE '%cinnamon%';",
        "[(4,)]",
        "Four product listings have cinnamon in their name.",
    ),
    (
        "Which active products are in stock and cost less than 100 per unit?",
        """
        SELECT TRIM(product_name), price, stock
        FROM products
        WHERE status = 'active' AND stock > 0 AND price < 100
        ORDER BY price ASC, id ASC;
        """,
        (
            "[('Cinnamon sticks 50g', 20.00, 32), "
            "('TF 222 -Hybrid Maize seeds', 25.00, 64), "
            "('Agri Silica', 50.00, 28), ('Ceylon Nutmeg Oil', 80.00, 12)]"
        ),
        "Cinnamon sticks 50g, TF 222 maize seeds, Agri Silica, and Ceylon Nutmeg Oil qualify.",
    ),
    (
        "Show the three cheapest active listings priced from 25 to 50 inclusive. Break price ties by product ID.",
        """
        SELECT TRIM(product_name), price
        FROM products
        WHERE status = 'active' AND price BETWEEN 25 AND 50
        ORDER BY price ASC, id ASC
        LIMIT 3;
        """,
        "[('Ranawara Tea', 25.00), ('TF 222 -Hybrid Maize seeds', 25.00), ('Ceylon Garcinia', 25.00)]",
        "Ranawara Tea, TF 222 maize seeds, and Ceylon Garcinia are each listed at 25.00.",
    ),
    (
        "How many active product listings are there in each category, regardless of stock?",
        """
        SELECT category, COUNT(*) AS listing_count
        FROM products
        WHERE status = 'active'
        GROUP BY category
        ORDER BY listing_count DESC, category ASC;
        """,
        "[('Products', 12), ('Offers', 4), ('Fertilizer', 3), ('Seeds', 2)]",
        "Products has 12 active listings, Offers has 4, Fertilizer has 3, and Seeds has 2.",
    ),
    (
        "Which category has the most units in stock across active listings?",
        """
        SELECT category, SUM(stock) AS stock_units
        FROM products
        WHERE status = 'active'
        GROUP BY category
        ORDER BY stock_units DESC, category ASC
        LIMIT 1;
        """,
        "[('Products', 264)]",
        "The Products category has the most stock, with 264 units.",
    ),
    (
        "Show active, in-stock listings with coffee in the name, cheapest first.",
        """
        SELECT TRIM(product_name), price
        FROM products
        WHERE status = 'active' AND stock > 0 AND LOWER(product_name) LIKE '%coffee%'
        ORDER BY price ASC, id ASC;
        """,
        "[('Ceylon Instant Coffee', 100.00), ('Ceylon Instant Coffee - 100 g', 120.00)]",
        "Ceylon Instant Coffee is listed at 100.00, followed by Ceylon Instant Coffee - 100 g at 120.00.",
    ),
    (
        "How many active listings in the Offers category are currently in stock?",
        """
        SELECT COUNT(*)
        FROM products
        WHERE status = 'active' AND category = 'Offers' AND stock > 0;
        """,
        "[(1,)]",
        "One active listing in the Offers category is in stock.",
    ),
    (
        "How many active listings have no special offer text?",
        """
        SELECT COUNT(*)
        FROM products
        WHERE status = 'active'
          AND (special_offer IS NULL OR TRIM(special_offer) = '');
        """,
        "[(6,)]",
        "Six active listings have no special offer text.",
    ),
    (
        "How many active listings have low stock, defined as 1 to 25 units inclusive?",
        "SELECT COUNT(*) FROM products WHERE status = 'active' AND stock BETWEEN 1 AND 25;",
        "[(2,)]",
        "Two active listings have between 1 and 25 units in stock.",
    ),
    (
        "What are the lowest and highest listed prices for active products in the Seeds category?",
        """
        SELECT MIN(price), MAX(price)
        FROM products
        WHERE status = 'active' AND category = 'Seeds';
        """,
        "[(10.00, 25.00)]",
        "Active Seeds listings range in price from 10.00 to 25.00.",
    ),
    (
        "What is the average listed price of active listings in the Products category, rounded to two decimals?",
        """
        SELECT ROUND(AVG(price), 2)
        FROM products
        WHERE status = 'active' AND category = 'Products';
        """,
        "[(247.42,)]",
        "The average listed price in the Products category is 247.42.",
    ),
    (
        "Which active listing in the Fertilizer category has the most units in stock?",
        """
        SELECT TRIM(product_name), stock
        FROM products
        WHERE status = 'active' AND category = 'Fertilizer'
        ORDER BY stock DESC, id ASC
        LIMIT 1;
        """,
        "[('Agri Silica', 28)]",
        "Agri Silica has the most stock in Fertilizer, with 28 units.",
    ),
    (
        "Which active out-of-stock listings have tea in their name? Show their IDs and names.",
        """
        SELECT id, TRIM(product_name)
        FROM products
        WHERE status = 'active' AND stock = 0 AND LOWER(product_name) LIKE '%tea%'
        ORDER BY id ASC;
        """,
        "[(41, 'Ranawara Tea'), (42, 'Green Curl(Green Tea)'), (58, 'Ceylon Loose-Leaf Green Tea - 100 g')]",
        "Three listings qualify: Ranawara Tea (41), Green Curl(Green Tea) (42), and Ceylon Loose-Leaf Green Tea - 100 g (58).",
    ),
    (
        "How many distinct sellers have at least one active product in stock?",
        """
        SELECT COUNT(DISTINCT seller_id)
        FROM products
        WHERE status = 'active' AND stock > 0;
        """,
        "[(3,)]",
        "Three distinct sellers have at least one active product in stock.",
    ),
    (
        "Which active listing was added most recently? If timestamps tie, use the highest ID.",
        """
        SELECT id, TRIM(product_name)
        FROM products
        WHERE status = 'active'
        ORDER BY created_at DESC, id DESC
        LIMIT 1;
        """,
        "[(58, 'Ceylon Loose-Leaf Green Tea - 100 g')]",
        "The newest active listing is Ceylon Loose-Leaf Green Tea - 100 g, ID 58.",
    ),
    (
        "How many active products cost more than the average listed price across all active products?",
        """
        SELECT COUNT(*)
        FROM products
        WHERE status = 'active'
          AND price > (SELECT AVG(price) FROM products WHERE status = 'active');
        """,
        "[(4,)]",
        "Four active products are priced above the average for active listings.",
    ),
    (
        "What percentage of active listings are currently in stock? Round to two decimals.",
        """
        SELECT ROUND(
            100.0 * SUM(CASE WHEN stock > 0 THEN 1 ELSE 0 END)
            / NULLIF(COUNT(*), 0), 2
        )
        FROM products
        WHERE status = 'active';
        """,
        "[(47.62,)]",
        "47.62% of active listings are currently in stock.",
    ),
    (
        "Which active listings in the Offers category have a Buy X Get Y promotion?",
        """
        SELECT TRIM(product_name), special_offer
        FROM products
        WHERE status = 'active' AND category = 'Offers'
          AND special_offer LIKE 'Buy%Get%'
        ORDER BY id ASC;
        """,
        "[('HP 4311 Seeds', 'Buy 1 Get 1 Free'), ('AMRO Cinnamon Sparking Drink', 'Buy 2 Get 1 Free')]",
        "HP 4311 Seeds has Buy 1 Get 1 Free, and AMRO Cinnamon Sparking Drink has Buy 2 Get 1 Free.",
    ),
    (
        "Which positive stock quantities are shared by two or more active listings?",
        """
        SELECT stock, COUNT(*) AS listing_count
        FROM products
        WHERE status = 'active' AND stock > 0
        GROUP BY stock
        HAVING COUNT(*) > 1
        ORDER BY stock ASC;
        """,
        "[]",
        "No two active, in-stock listings have the same stock quantity.",
    ),
    (
        "What is the special offer for product ID 57? Say 'No offer' if the field is blank.",
        """
        SELECT TRIM(product_name), COALESCE(NULLIF(TRIM(special_offer), ''), 'No offer')
        FROM products
        WHERE id = 57;
        """,
        "[('Ceylon Instant Coffee - 100 g', 'No offer')]",
        "Ceylon Instant Coffee - 100 g (ID 57) has no special offer.",
    ),
]

few_shots = few_shots[:5] + [
    {
        "Question": question,
        "SQLQuery": sql.strip(),
        "SQLResult": sql_result,
        "Answer": answer,
    }
    for question, sql, sql_result, answer in more_examples
]

print(f"Total few-shot examples: {len(few_shots)}")