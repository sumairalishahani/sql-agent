"""
Creates a sample e-commerce database for testing the SQL agent.

WHY: We need realistic data to test SQL generation. This creates:
- Customers table
- Products table  
- Orders table
- Order items table

This mimics a real business database!
"""

import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

def create_sample_database(db_path: str = "data/sample.db"):
    """
    Create a sample e-commerce database with realistic data.
    
    WHY THIS STRUCTURE:
    - 4 related tables (tests JOIN queries)
    - Date ranges (tests time-based queries)
    - Various data types (tests different SQL operations)
    """
    
    # Ensure data directory exists
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    
    # Connect to database (creates it if doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Drop existing tables (fresh start)
    cursor.execute("DROP TABLE IF EXISTS order_items")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS customers")
    
    print(" Creating database schema...")
    
    # ==================== CUSTOMERS TABLE ====================
    cursor.execute("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            country TEXT NOT NULL,
            registration_date DATE NOT NULL,
            total_spent REAL DEFAULT 0
        )
    """)
    
    # ==================== PRODUCTS TABLE ====================
    cursor.execute("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock_quantity INTEGER NOT NULL,
            supplier TEXT
        )
    """)
    
    # ==================== ORDERS TABLE ====================
    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            order_date DATE NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)
    
    # ==================== ORDER_ITEMS TABLE ====================
    cursor.execute("""
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price_per_unit REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)
    
    print(" Schema created successfully!")
    print("\n Inserting sample data...")
    
    # ==================== INSERT SAMPLE DATA ====================
    
    # Sample customers (100 customers)
    countries = ["Pakistan", "Dubai", "Germany", "France", "India", "Australia", "Saudi Arab", "India"]
    first_names = ["Sumair", "Ubaid", "Fida", "saeed", "Virat", "Travis", "Naveed", "Salman"]
    last_names = ["Ali", "Ali", "hussain", "Ahmed", "Kohli", "Head", "Gadhi", "Khan"]
    
    customers_data = []
    for i in range(100):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"{name.lower().replace(' ', '.')}_{i}@example.com"
        country = random.choice(countries)
        # Registration dates over past 2 years
        days_ago = random.randint(1, 730)
        reg_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        customers_data.append((name, email, country, reg_date, 0))
    
    cursor.executemany(
        "INSERT INTO customers (name, email, country, registration_date, total_spent) VALUES (?, ?, ?, ?, ?)",
        customers_data
    )
    
    # Sample products (50 products)
    products_data = [
        # Electronics
        ("Laptop Pro 15", "Electronics", 1299.99, 50, "TechCorp"),
        ("Wireless Mouse", "Electronics", 29.99, 200, "TechCorp"),
        ("USB-C Cable", "Electronics", 12.99, 500, "TechCorp"),
        ("Mechanical Keyboard", "Electronics", 149.99, 80, "TechCorp"),
        ("4K Monitor", "Electronics", 499.99, 30, "DisplayCo"),
        ("Webcam HD", "Electronics", 79.99, 100, "TechCorp"),
        ("Headphones Noise-Cancel", "Electronics", 299.99, 60, "AudioMax"),
        ("Smartphone X", "Electronics", 899.99, 40, "PhoneCorp"),
        ("Tablet 10inch", "Electronics", 399.99, 70, "TabletInc"),
        ("Smart Watch", "Electronics", 249.99, 90, "WearableTech"),
        
        # Clothing
        ("T-Shirt Cotton", "Clothing", 19.99, 500, "FashionHub"),
        ("Jeans Slim Fit", "Clothing", 59.99, 300, "DenimCo"),
        ("Hoodie Warm", "Clothing", 49.99, 200, "ComfortWear"),
        ("Sneakers Sport", "Clothing", 89.99, 150, "FootGear"),
        ("Winter Jacket", "Clothing", 129.99, 100, "OutdoorGear"),
        ("Dress Casual", "Clothing", 69.99, 120, "FashionHub"),
        ("Socks Pack", "Clothing", 12.99, 800, "BasicWear"),
        ("Cap Baseball", "Clothing", 24.99, 250, "HeadGear"),
        
        # Home & Garden
        ("Coffee Maker", "Home", 79.99, 80, "HomeTech"),
        ("Blender Pro", "Home", 99.99, 60, "KitchenPro"),
        ("Vacuum Cleaner", "Home", 199.99, 40, "CleanHome"),
        ("Bed Sheets Queen", "Home", 39.99, 200, "LinenCo"),
        ("Towel Set", "Home", 29.99, 300, "BathEssentials"),
        ("Garden Hose", "Garden", 34.99, 100, "GardenTools"),
        ("Plant Pot Large", "Garden", 24.99, 150, "GreenThumb"),
        
        # Books
        ("Python Programming Book", "Books", 44.99, 120, "TechBooks"),
        ("Mystery Novel", "Books", 14.99, 200, "ReadMore"),
        ("Cookbook Italian", "Books", 29.99, 80, "CulinaryPress"),
        ("Self-Help Guide", "Books", 19.99, 150, "LifeBooks"),
        
        # Sports
        ("Yoga Mat Premium", "Sports", 39.99, 180, "FitGear"),
        ("Dumbbell Set", "Sports", 89.99, 70, "StrengthCo"),
        ("Running Shoes", "Sports", 119.99, 100, "RunFast"),
        ("Tennis Racket", "Sports", 149.99, 50, "SportsPro"),
        ("Basketball", "Sports", 29.99, 120, "BallGames"),
    ]
    
    cursor.executemany(
        "INSERT INTO products (product_name, category, price, stock_quantity, supplier) VALUES (?, ?, ?, ?, ?)",
        products_data
    )
    
    # Sample orders (500 orders)
    print("   Generating 500 orders...")
    orders_data = []
    order_items_data = []
    
    for i in range(500):
        customer_id = random.randint(1, 100)
        # Orders over past year
        days_ago = random.randint(1, 365)
        order_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        status = random.choice(["Completed", "Completed", "Completed", "Pending", "Shipped"])
        
        # Each order has 1-5 items
        num_items = random.randint(1, 5)
        total_amount = 0
        
        order_id = i + 1
        
        for _ in range(num_items):
            product_id = random.randint(1, len(products_data))
            quantity = random.randint(1, 3)
            
            # Get product price (from products_data list)
            price = products_data[product_id - 1][2]
            total_amount += price * quantity
            
            order_items_data.append((order_id, product_id, quantity, price))
        
        orders_data.append((customer_id, order_date, round(total_amount, 2), status))
    
    cursor.executemany(
        "INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES (?, ?, ?, ?)",
        orders_data
    )
    
    cursor.executemany(
        "INSERT INTO order_items (order_id, product_id, quantity, price_per_unit) VALUES (?, ?, ?, ?)",
        order_items_data
    )
    
    # Update customer total_spent
    print("   Calculating customer totals...")
    cursor.execute("""
        UPDATE customers
        SET total_spent = (
            SELECT COALESCE(SUM(total_amount), 0)
            FROM orders
            WHERE orders.customer_id = customers.customer_id
        )
    """)
    
    conn.commit()
    
    # Print statistics
    print("\n Database created successfully!")
    print(f"\n Database Statistics:")
    print(f"   📍 Location: {db_path}")
    
    cursor.execute("SELECT COUNT(*) FROM customers")
    print(f"    Customers: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM products")
    print(f"    Products: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM orders")
    print(f"    Orders: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM order_items")
    print(f"    Order Items: {cursor.fetchone()[0]}")
    
    cursor.execute("SELECT SUM(total_amount) FROM orders WHERE status = 'Completed'")
    total_revenue = cursor.fetchone()[0]
    print(f"    Total Revenue: ${total_revenue:,.2f}")
    
    conn.close()
    
    return db_path


def get_database_schema(db_path: str = "data/sample.db") -> dict:
    """
    Get the schema of the database for the SQL agent.
    
    WHY: The agent needs to know what tables and columns exist
    to generate accurate SQL queries.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    schema = {}
    
    for table in tables:
        # Get columns for each table
        cursor.execute(f"PRAGMA table_info({table})")
        columns = cursor.fetchall()
        
        schema[table] = {
            "columns": [
                {
                    "name": col[1],
                    "type": col[2],
                    "nullable": not col[3],
                    "primary_key": bool(col[5])
                }
                for col in columns
            ]
        }
        
        # Get sample row
        cursor.execute(f"SELECT * FROM {table} LIMIT 1")
        sample = cursor.fetchone()
        if sample:
            schema[table]["sample_row"] = sample
    
    conn.close()
    
    return schema


if __name__ == "__main__":
    # Create the database
    db_path = create_sample_database()
    
    # Show schema
    print("\n" + "="*60)
    print(" DATABASE SCHEMA")
    print("="*60)
    
    schema = get_database_schema(db_path)
    
    for table_name, table_info in schema.items():
        print(f"\n {table_name.upper()}")
        print("   Columns:")
        for col in table_info["columns"]:
            pk = " (PRIMARY KEY)" if col["primary_key"] else ""
            print(f"      • {col['name']}: {col['type']}{pk}")