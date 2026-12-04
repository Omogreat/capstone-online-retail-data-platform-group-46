from sqlalchemy import text
from database import get_source_engine

engine = get_source_engine()

# All six relationships we want to validate
checks = [
    {
        "name": "Orders without a matching customer",
        "sql": """
            SELECT COUNT(*)
            FROM shop.orders AS o
            LEFT JOIN shop.customers AS c
                ON o.customer_id = c.customer_id
            WHERE c.customer_id IS NULL;
        """
    },
    {
        "name": "Products without a matching category",
        "sql": """
            SELECT COUNT(*)
            FROM shop.products AS p
            LEFT JOIN shop.categories AS c
                ON p.category_id = c.category_id
            WHERE c.category_id IS NULL;
        """
    },
    {
        "name": "Order items without a matching order",
        "sql": """
            SELECT COUNT(*)
            FROM shop.order_items AS oi
            LEFT JOIN shop.orders AS o
                ON oi.order_id = o.order_id
            WHERE o.order_id IS NULL;
        """
    },
    {
        "name": "Order items without a matching product",
        "sql": """
            SELECT COUNT(*)
            FROM shop.order_items AS oi
            LEFT JOIN shop.products AS p
                ON oi.product_id = p.product_id
            WHERE p.product_id IS NULL;
        """
    },
    {
        "name": "Addresses without a matching customer",
        "sql": """
            SELECT COUNT(*)
            FROM shop.addresses AS a
            LEFT JOIN shop.customers AS c
                ON a.customer_id = c.customer_id
            WHERE c.customer_id IS NULL;
        """
    },
    {
        "name": "Payments without a matching order",
        "sql": """
            SELECT COUNT(*)
            FROM shop.payments AS p
            LEFT JOIN shop.orders AS o
                ON p.order_id = o.order_id
            WHERE o.order_id IS NULL;
        """
    }
]

try:
    with engine.connect() as connection:

        print("DATA INTEGRITY CHECK REPORT")
        print("=" * 60)

        passed = 0
        failed = 0

        for check in checks:

            result = connection.execute(
                text(check["sql"])
            )

            orphan_count = result.scalar()

            print(f"\n{check['name']}: {orphan_count}")

            if orphan_count == 0:
                print("PASS")
                passed += 1
            else:
                print("FAIL")
                failed += 1

        print("\n" + "=" * 60)
        print("FINAL SUMMARY")
        print("=" * 60)
        print(f"Total checks: {len(checks)}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")

except Exception as error:
    print("Inspection failed!")
    print(error)

finally:
    engine.dispose()