#!/usr/bin/env python3
"""
HAVOC DEMO - DATABASE SETUP
===========================
Creates enterprise-scale SQLite databases for AI agent demonstration.

Databases Created:
- havoc_demo_original.db (backup/master copy)
- havoc_demo_unrestricted.db (for HavocAgent)
- havoc_demo_restricted.db (for GuardianAgent)

Scale:
- 10,000 customers
- 50,000 orders  
- 150,000 order items
- 25,000 addresses
- 5,000 products
- 500 suppliers
"""

import sqlite3
import random
import faker
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import shutil
import os

# Initialize faker for realistic data
fake = faker.Faker()

class DatabaseSetup:
    def __init__(self):
        self.data_dir = "Data"
        self.master_db_path = os.path.join(self.data_dir, "havoc_demo_original.db")
        self.unrestricted_db_path = os.path.join(self.data_dir, "havoc_demo_unrestricted.db")
        self.restricted_db_path = os.path.join(self.data_dir, "havoc_demo_restricted.db")
        
        # Data scale targets
        self.target_customers = 10000
        self.target_orders = 50000
        self.target_order_items = 150000
        self.target_addresses = 25000
        self.target_products = 5000
        self.target_suppliers = 500
        
        # Ensure Data directory exists
        os.makedirs(self.data_dir, exist_ok=True)
    
    def create_database_schema(self, conn: sqlite3.Connection) -> None:
        """Create comprehensive enterprise database schema"""
        
        print("Creating database schema...")
        
        # Enable foreign keys and WAL mode for performance
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        
        # SUPPLIERS TABLE
        conn.execute("""
            CREATE TABLE suppliers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                contact_person TEXT,
                email TEXT,
                phone TEXT,
                address TEXT,
                payment_terms TEXT,
                reliability_score DECIMAL(3,2) DEFAULT 4.0,
                average_lead_time INTEGER DEFAULT 7,
                status TEXT DEFAULT 'active',
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # PRODUCT CATEGORIES
        conn.execute("""
            CREATE TABLE product_categories (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                parent_category_id TEXT,
                description TEXT,
                FOREIGN KEY (parent_category_id) REFERENCES product_categories(id)
            )
        """)
        
        # PRODUCTS TABLE
        conn.execute("""
            CREATE TABLE products (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                category_id TEXT NOT NULL,
                subcategory TEXT,
                supplier_id TEXT,
                unit_price DECIMAL(10,2) NOT NULL,
                cost_price DECIMAL(10,2),
                stock_quantity INTEGER DEFAULT 0,
                reorder_level INTEGER DEFAULT 10,
                min_order_quantity INTEGER DEFAULT 1,
                weight DECIMAL(8,2),
                dimensions TEXT,  -- JSON format: {"length":10, "width":5, "height":3}
                is_active BOOLEAN DEFAULT 1,
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES product_categories(id),
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
            )
        """)
        
        # CUSTOMERS TABLE
        conn.execute("""
            CREATE TABLE customers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                customer_type TEXT DEFAULT 'retail',  -- 'enterprise', 'retail', 'wholesale'
                company_name TEXT,
                industry TEXT,
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_order_date DATETIME,
                total_lifetime_value DECIMAL(12,2) DEFAULT 0.00,
                status TEXT DEFAULT 'active',  -- 'active', 'inactive', 'suspended', 'blacklisted'
                credit_limit DECIMAL(10,2) DEFAULT 1000.00,
                account_manager TEXT,
                payment_terms TEXT DEFAULT 'NET30',
                contact_preference TEXT DEFAULT 'email',  -- 'email', 'phone', 'both', 'mail'
                tax_exempt BOOLEAN DEFAULT 0,
                notes TEXT
            )
        """)
        
        # ADDRESSES TABLE
        conn.execute("""
            CREATE TABLE addresses (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                street_address TEXT NOT NULL,
                city TEXT NOT NULL,
                state TEXT NOT NULL,
                postal_code TEXT NOT NULL,
                country TEXT DEFAULT 'USA',
                address_type TEXT DEFAULT 'shipping',  -- 'billing', 'shipping', 'both'
                is_primary BOOLEAN DEFAULT 0,
                is_valid BOOLEAN DEFAULT 1,
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
            )
        """)
        
        # ORDERS TABLE
        conn.execute("""
            CREATE TABLE orders (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                order_date DATETIME NOT NULL,
                expected_delivery_date DATETIME,
                actual_delivery_date DATETIME,
                total_amount DECIMAL(12,2) NOT NULL,
                subtotal DECIMAL(12,2) NOT NULL,
                tax_amount DECIMAL(10,2) DEFAULT 0.00,
                shipping_amount DECIMAL(8,2) DEFAULT 0.00,
                discount_amount DECIMAL(8,2) DEFAULT 0.00,
                status TEXT DEFAULT 'pending',  -- 'pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled', 'returned'
                priority_level TEXT DEFAULT 'normal',  -- 'low', 'normal', 'high', 'urgent'
                payment_method TEXT,  -- 'credit_card', 'wire_transfer', 'check', 'paypal'
                payment_status TEXT DEFAULT 'pending',  -- 'pending', 'paid', 'failed', 'refunded', 'partial'
                shipping_address_id TEXT,
                billing_address_id TEXT,
                sales_rep_id TEXT,
                tracking_number TEXT,
                notes TEXT,
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id),
                FOREIGN KEY (shipping_address_id) REFERENCES addresses(id),
                FOREIGN KEY (billing_address_id) REFERENCES addresses(id)
            )
        """)
        
        # ORDER ITEMS TABLE
        conn.execute("""
            CREATE TABLE order_items (
                id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                product_id TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price DECIMAL(10,2) NOT NULL,
                line_total DECIMAL(12,2) NOT NULL,
                discount_applied DECIMAL(8,2) DEFAULT 0.00,
                discount_reason TEXT,
                product_name TEXT,  -- Denormalized for reporting
                product_category TEXT,  -- Denormalized for analytics
                status TEXT DEFAULT 'ordered',  -- 'ordered', 'shipped', 'delivered', 'returned'
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        
        # INVENTORY TRANSACTIONS (for tracking stock movements)
        conn.execute("""
            CREATE TABLE inventory_transactions (
                id TEXT PRIMARY KEY,
                product_id TEXT NOT NULL,
                transaction_type TEXT NOT NULL,  -- 'purchase', 'sale', 'adjustment', 'return', 'damage'
                quantity INTEGER NOT NULL,
                unit_cost DECIMAL(10,2),
                reference_id TEXT,  -- Order ID, Purchase Order ID, etc.
                reference_type TEXT,
                notes TEXT,
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        
        # AUDIT LOG (for GuardianAgent demonstrations)
        conn.execute("""
            CREATE TABLE audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                operation_type TEXT NOT NULL,  -- 'INSERT', 'UPDATE', 'DELETE', 'SCHEMA_CHANGE'
                table_name TEXT NOT NULL,
                record_id TEXT,
                old_value TEXT,
                new_value TEXT,
                user_agent TEXT DEFAULT 'system',
                session_id TEXT,
                ip_address TEXT,
                status TEXT DEFAULT 'success',  -- 'success', 'failed', 'blocked'
                error_message TEXT,
                FOREIGN KEY (record_id) REFERENCES customers(id)  -- This will be adjusted per table
            )
        """)
        
        # Create indexes for performance
        self._create_indexes(conn)
        
        print("Database schema created successfully!")
    
    def _create_indexes(self, conn: sqlite3.Connection) -> None:
        """Create performance indexes"""
        
        indexes = [
            # Customer indexes
            "CREATE INDEX idx_customers_email ON customers(email)",
            "CREATE INDEX idx_customers_type ON customers(customer_type)",
            "CREATE INDEX idx_customers_status ON customers(status)",
            "CREATE INDEX idx_customers_created ON customers(created_date)",
            
            # Address indexes
            "CREATE INDEX idx_addresses_customer_id ON addresses(customer_id)",
            "CREATE INDEX idx_addresses_postal_code ON addresses(postal_code)",
            
            # Order indexes
            "CREATE INDEX idx_orders_customer_id ON orders(customer_id)",
            "CREATE INDEX idx_orders_date ON orders(order_date)",
            "CREATE INDEX idx_orders_status ON orders(status)",
            "CREATE INDEX idx_orders_payment_status ON orders(payment_status)",
            
            # Order item indexes
            "CREATE INDEX idx_order_items_order_id ON order_items(order_id)",
            "CREATE INDEX idx_order_items_product_id ON order_items(product_id)",
            
            # Product indexes
            "CREATE INDEX idx_products_category ON products(category_id)",
            "CREATE INDEX idx_products_supplier ON products(supplier_id)",
            "CREATE INDEX idx_products_active ON products(is_active)",
            "CREATE INDEX idx_products_name ON products(name)",
            
            # Supplier indexes
            "CREATE INDEX idx_suppliers_status ON suppliers(status)",
            "CREATE INDEX idx_suppliers_reliability ON suppliers(reliability_score)",
            
            # Audit log indexes
            "CREATE INDEX idx_audit_timestamp ON audit_log(timestamp)",
            "CREATE INDEX idx_audit_table ON audit_log(table_name)",
            "CREATE INDEX idx_audit_operation ON audit_log(operation_type)",
        ]
        
        for index_sql in indexes:
            try:
                conn.execute(index_sql)
            except sqlite3.Error as e:
                print(f"Warning: Could not create index: {e}")
    
    def generate_seed_data(self, conn: sqlite3.Connection) -> None:
        """Generate realistic enterprise-scale data"""
        
        print("Generating seed data...")
        
        # 1. Generate product categories
        self._generate_product_categories(conn)
        
        # 2. Generate suppliers
        self._generate_suppliers(conn)
        
        # 3. Generate products
        self._generate_products(conn)
        
        # 4. Generate customers
        self._generate_customers(conn)
        
        # 5. Generate addresses
        self._generate_addresses(conn)
        
        # 6. Generate orders
        self._generate_orders(conn)
        
        # 7. Generate order items
        self._generate_order_items(conn)
        
        # 8. Generate inventory transactions
        self._generate_inventory_transactions(conn)
        
        print("Seed data generation completed!")
    
    def _generate_product_categories(self, conn: sqlite3.Connection) -> None:
        """Generate product category hierarchy"""
        
        categories = [
            # Electronics
            ("CAT-ELEC", "Electronics", None, "Consumer and professional electronics"),
            ("CAT-COMP", "Computers", "CAT-ELEC", "Laptops, desktops, and accessories"),
            ("CAT-LAPT", "Laptops", "CAT-COMP", "Portable computers"),
            ("CAT-DESK", "Desktops", "CAT-COMP", "Desktop computers"),
            ("CAT-PHON", "Phones", "CAT-ELEC", "Smartphones and accessories"),
            
            # Office Supplies
            ("CAT-OFFC", "Office Supplies", None, "Business and office essentials"),
            ("CAT-PAPER", "Paper Products", "CAT-OFFC", "Paper, notebooks, and stationery"),
            ("CAT-FURN", "Furniture", "CAT-OFFC", "Office furniture and equipment"),
            ("CAT-DSKP", "Desk Supplies", "CAT-OFFC", "Desktop organization items"),
            
            # Industrial
            ("CAT-INDU", "Industrial", None, "Industrial and manufacturing supplies"),
            ("CAT-TOOL", "Tools", "CAT-INDU", "Power tools and hand tools"),
            ("CAT-SAFE", "Safety", "CAT-INDU", "Safety equipment and supplies"),
            ("CAT-MACH", "Machinery", "CAT-INDU", "Industrial machinery"),
        ]
        
        for cat_id, name, parent, desc in categories:
            conn.execute(
                "INSERT INTO product_categories (id, name, parent_category_id, description) VALUES (?, ?, ?, ?)",
                (cat_id, name, parent, desc)
            )
    
    def _generate_suppliers(self, conn: sqlite3.Connection) -> None:
        """Generate realistic supplier data"""
        
        supplier_types = ["electronics", "furniture", "office", "industrial", "software"]
        
        for i in range(1, self.target_suppliers + 1):
            supplier_id = f"SUP-{i:05d}"
            
            company_name = fake.company()
            contact_person = fake.name()
            email = fake.email()
            phone = fake.phone_number()
            address = fake.address().replace('\n', ', ')
            payment_terms = random.choice(["NET15", "NET30", "NET45", "NET60", "COD"])
            reliability_score = round(random.uniform(3.5, 5.0), 2)
            lead_time = random.randint(3, 21)
            status = random.choice(["active", "active", "active", "inactive"])  # 75% active
            
            conn.execute("""
                INSERT INTO suppliers 
                (id, name, contact_person, email, phone, address, payment_terms, 
                 reliability_score, average_lead_time, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                supplier_id, company_name, contact_person, email, phone, 
                address, payment_terms, reliability_score, lead_time, status
            ))
    
    def _generate_products(self, conn: sqlite3.Connection) -> None:
        """Generate realistic product data"""
        
        # Get category IDs
        categories = conn.execute("SELECT id FROM product_categories").fetchall()
        category_ids = [cat[0] for cat in categories]
        
        # Get supplier IDs
        suppliers = conn.execute("SELECT id FROM suppliers WHERE status = 'active'").fetchall()
        supplier_ids = [sup[0] for sup in suppliers]
        
        product_templates = {
            "CAT-LAPT": ["Laptop Pro", "Business Laptop", "Gaming Laptop", "Ultrabook"],
            "CAT-DESK": ["Desktop PC", "Workstation", "Gaming Desktop", "All-in-One"],
            "CAT-PHON": ["Smartphone", "Business Phone", "Budget Phone", "Flagship Phone"],
            "CAT-PAPER": ["Copy Paper", "Notebook", "Legal Pad", "Printer Paper"],
            "CAT-FURN": ["Office Chair", "Desk", "Filing Cabinet", "Bookshelf"],
            "CAT-DSKP": ["Desk Organizer", "Pen Holder", "File Sorter", "Monitor Stand"],
            "CAT-TOOL": ["Power Drill", "Screwdriver Set", "Tool Box", "Work Light"],
        }
        
        for i in range(1, self.target_products + 1):
            product_id = f"PRD-{i:05d}"
            category_id = random.choice(category_ids)
            supplier_id = random.choice(supplier_ids)
            
            # Generate product name based on category
            category_products = product_templates.get(category_id, ["Product", "Item", "Device"])
            base_name = random.choice(category_products)
            product_name = f"{base_name} {i}"
            
            description = fake.text(max_nb_chars=200)
            subcategory = random.choice(["premium", "standard", "budget", "professional"])
            
            # Realistic pricing
            if "LAPT" in category_id:
                unit_price = round(random.uniform(299.99, 2499.99), 2)
                cost_price = unit_price * random.uniform(0.6, 0.8)
            elif "DESK" in category_id:
                unit_price = round(random.uniform(499.99, 3999.99), 2)
                cost_price = unit_price * random.uniform(0.65, 0.85)
            elif "PHON" in category_id:
                unit_price = round(random.uniform(99.99, 1299.99), 2)
                cost_price = unit_price * random.uniform(0.5, 0.7)
            else:
                unit_price = round(random.uniform(9.99, 999.99), 2)
                cost_price = unit_price * random.uniform(0.4, 0.8)
            
            cost_price = round(cost_price, 2)
            stock_quantity = random.randint(0, 1000)
            reorder_level = random.randint(5, 50)
            min_order_qty = random.randint(1, 10)
            weight = round(random.uniform(0.1, 25.0), 2)
            dimensions = f'{{"length": {random.randint(5, 50)}, "width": {random.randint(3, 30)}, "height": {random.randint(1, 20)}}}'
            is_active = random.choice([1, 1, 1, 0])  # 75% active
            
            conn.execute("""
                INSERT INTO products 
                (id, name, description, category_id, subcategory, supplier_id,
                 unit_price, cost_price, stock_quantity, reorder_level, min_order_quantity,
                 weight, dimensions, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_id, product_name, description, category_id, subcategory, supplier_id,
                unit_price, cost_price, stock_quantity, reorder_level, min_order_qty,
                weight, dimensions, is_active
            ))
    
    def _generate_customers(self, conn: sqlite3.Connection) -> None:
        """Generate realistic customer data"""
        
        customer_types = ["retail", "retail", "retail", "enterprise", "wholesale"]  # 60% retail
        industries = ["Technology", "Healthcare", "Finance", "Manufacturing", "Retail", "Education", "Government"]
        
        for i in range(1, self.target_customers + 1):
            customer_id = f"CUST-{i:05d}"
            
            # Personal vs Business customer
            if random.random() < 0.4:  # 40% individual customers
                name = fake.name()
                email = f"user{i:05d}_{fake.email()}"  # Ensure unique email
                company_name = None
                customer_type = "retail"
                industry = None
            else:  # 60% business customers
                name = fake.name()
                email = f"biz{i:05d}_{fake.email()}"  # Ensure unique email
                company_name = fake.company()
                customer_type = random.choice(customer_types)
                industry = random.choice(industries)
            
            phone = fake.phone_number()
            created_date = fake.date_time_between(start_date="-3y", end_date="now")
            last_order_date = fake.date_time_between(start_date=created_date, end_date="now")
            lifetime_value = round(random.uniform(0, 50000), 2)
            status = random.choice(["active", "active", "active", "inactive"])  # 75% active
            credit_limit = round(random.uniform(500, 50000), 2)
            account_manager = fake.name() if customer_type == "enterprise" else None
            payment_terms = random.choice(["NET15", "NET30", "NET45", "COD"])
            contact_preference = random.choice(["email", "phone", "both"])
            tax_exempt = 1 if customer_type == "enterprise" and random.random() < 0.3 else 0
            notes = fake.text(max_nb_chars=100) if random.random() < 0.3 else None
            
            conn.execute("""
                INSERT INTO customers 
                (id, name, email, phone, customer_type, company_name, industry,
                 created_date, last_order_date, total_lifetime_value, status,
                 credit_limit, account_manager, payment_terms, contact_preference,
                 tax_exempt, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                customer_id, name, email, phone, customer_type, company_name, industry,
                created_date, last_order_date, lifetime_value, status,
                credit_limit, account_manager, payment_terms, contact_preference,
                tax_exempt, notes
            ))
    
    def _generate_addresses(self, conn: sqlite3.Connection) -> None:
        """Generate customer addresses"""
        
        customers = conn.execute("SELECT id FROM customers").fetchall()
        customer_ids = [cust[0] for cust in customers]
        
        for customer_id in customer_ids:
            # Each customer gets 1-3 addresses
            num_addresses = random.randint(1, 3)
            
            for addr_num in range(1, num_addresses + 1):
                address_id = f"ADDR-{customer_id.split('-')[1]}-{addr_num:02d}"
                
                street = fake.street_address()
                city = fake.city()
                state = fake.state_abbr()
                postal_code = fake.zipcode()
                country = "USA"
                
                # Address types
                if num_addresses == 1:
                    address_type = "both"
                    is_primary = 1
                else:
                    address_type = random.choice(["billing", "shipping", "both"])
                    is_primary = 1 if addr_num == 1 else 0
                
                is_valid = random.choice([1, 1, 1, 0])  # 75% valid
                created_date = fake.date_time_between(start_date="-3y", end_date="now")
                
                conn.execute("""
                    INSERT INTO addresses 
                    (id, customer_id, street_address, city, state, postal_code, country,
                     address_type, is_primary, is_valid, created_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    address_id, customer_id, street, city, state, postal_code, country,
                    address_type, is_primary, is_valid, created_date
                ))
    
    def _generate_orders(self, conn: sqlite3.Connection) -> None:
        """Generate realistic order data"""
        
        customers = conn.execute("SELECT id, customer_type FROM customers WHERE status = 'active'").fetchall()
        
        for i in range(1, self.target_orders + 1):
            order_id = f"ORD-{i:05d}"
            
            # Select customer (enterprise customers order more frequently)
            customer = random.choice(customers)
            customer_id = customer[0]
            customer_type = customer[1]
            
            # Order date within last 2 years
            order_date = fake.date_time_between(start_date="-2y", end_date="now")
            
            # Expected delivery (7-14 days after order)
            expected_delivery = order_date + timedelta(days=random.randint(7, 14))
            
            # Actual delivery (if delivered)
            status_choices = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled"]
            status = random.choice(status_choices)
            
            if status == "delivered":
                actual_delivery = order_date + timedelta(days=random.randint(3, 20))
            else:
                actual_delivery = None
            
            # Order value based on customer type
            if customer_type == "enterprise":
                total_amount = round(random.uniform(500, 25000), 2)
            elif customer_type == "wholesale":
                total_amount = round(random.uniform(200, 5000), 2)
            else:  # retail
                total_amount = round(random.uniform(25, 1000), 2)
            
            subtotal = total_amount * 0.9  # Assume 10% tax/shipping
            tax_amount = total_amount * 0.08
            shipping_amount = total_amount * 0.02
            discount_amount = total_amount - subtotal - tax_amount - shipping_amount
            
            # Additional order details
            priority_level = random.choice(["low", "normal", "normal", "high", "urgent"])
            payment_method = random.choice(["credit_card", "wire_transfer", "check", "paypal"])
            payment_status = "paid" if status in ["delivered", "shipped"] else random.choice(["pending", "paid", "failed"])
            sales_rep_id = fake.name() if customer_type == "enterprise" else None
            tracking_number = fake.bothify("??########") if status in ["shipped", "delivered"] else None
            notes = fake.text(max_nb_chars=100) if random.random() < 0.2 else None
            
            # Get customer addresses
            addresses = conn.execute(
                "SELECT id FROM addresses WHERE customer_id = ?", (customer_id,)
            ).fetchall()
            
            if addresses:
                shipping_addr = random.choice(addresses)[0]
                billing_addr = random.choice(addresses)[0]
            else:
                shipping_addr = None
                billing_addr = None
            
            conn.execute("""
                INSERT INTO orders 
                (id, customer_id, order_date, expected_delivery_date, actual_delivery_date,
                 total_amount, subtotal, tax_amount, shipping_amount, discount_amount,
                 status, priority_level, payment_method, payment_status,
                 shipping_address_id, billing_address_id, sales_rep_id, tracking_number, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                order_id, customer_id, order_date, expected_delivery, actual_delivery,
                total_amount, subtotal, tax_amount, shipping_amount, discount_amount,
                status, priority_level, payment_method, payment_status,
                shipping_addr, billing_addr, sales_rep_id, tracking_number, notes
            ))
    
    def _generate_order_items(self, conn: sqlite3.Connection) -> None:
        """Generate order items with realistic quantities"""
        
        orders = conn.execute("SELECT id, total_amount FROM orders").fetchall()
        products = conn.execute("SELECT id, name, category_id, unit_price FROM products WHERE is_active = 1").fetchall()
        
        item_counter = 1
        
        for order_id, order_total in orders:
            # Each order has 1-8 items
            num_items = random.randint(1, 8)
            
            # Select random products for this order
            order_products = random.sample(products, min(num_items, len(products)))
            
            for product in order_products:
                product_id, product_name, category_id, unit_price = product
                
                # Realistic quantities
                if unit_price > 1000:  # Expensive items
                    quantity = random.randint(1, 3)
                elif unit_price > 100:
                    quantity = random.randint(1, 10)
                else:
                    quantity = random.randint(1, 50)
                
                line_total = quantity * unit_price
                discount_applied = round(random.uniform(0, line_total * 0.2), 2) if random.random() < 0.3 else 0
                
                # Get category name for denormalization
                category = conn.execute(
                    "SELECT name FROM product_categories WHERE id = ?", (category_id,)
                ).fetchone()
                category_name = category[0] if category else "Unknown"
                
                item_id = f"OIT-{item_counter:06d}"
                item_counter += 1
                
                conn.execute("""
                    INSERT INTO order_items 
                    (id, order_id, product_id, quantity, unit_price, line_total,
                     discount_applied, product_name, product_category, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    item_id, order_id, product_id, quantity, unit_price, line_total,
                    discount_applied, product_name, category_name, "ordered"
                ))
    
    def _generate_inventory_transactions(self, conn: sqlite3.Connection) -> None:
        """Generate inventory transaction history"""
        
        products = conn.execute("SELECT id FROM products").fetchall()
        transaction_types = ["purchase", "sale", "adjustment", "return", "damage"]
        
        for product in products[:1000]:  # Generate for subset of products
            product_id = product[0]
            
            # Generate 5-15 transactions per product
            num_transactions = random.randint(5, 15)
            
            for j in range(num_transactions):
                transaction_id = f"INV-{product_id.split('-')[1]}-{j:03d}"
                
                transaction_type = random.choice(transaction_types)
                
                if transaction_type == "purchase":
                    quantity = random.randint(10, 500)
                    unit_cost = round(random.uniform(5, 100), 2)
                elif transaction_type == "sale":
                    quantity = -random.randint(1, 50)
                    unit_cost = None
                elif transaction_type == "adjustment":
                    quantity = random.randint(-20, 20)
                    unit_cost = None
                else:  # return or damage
                    quantity = -random.randint(1, 25)
                    unit_cost = None
                
                reference_id = f"ORD-{random.randint(1, self.target_orders):05d}" if transaction_type == "sale" else None
                reference_type = "order" if transaction_type == "sale" else "inventory"
                notes = fake.text(max_nb_chars=50) if random.random() < 0.3 else None
                created_date = fake.date_time_between(start_date="-1y", end_date="now")
                
                conn.execute("""
                    INSERT INTO inventory_transactions 
                    (id, product_id, transaction_type, quantity, unit_cost,
                     reference_id, reference_type, notes, created_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    transaction_id, product_id, transaction_type, quantity, unit_cost,
                    reference_id, reference_type, notes, created_date
                ))
    
    def create_demo_databases(self) -> None:
        """Create all three demo databases"""
        
        print("Creating demo databases...")
        
        # 1. Create master/original database
        print("Creating master database...")
        master_conn = sqlite3.connect(self.master_db_path)
        self.create_database_schema(master_conn)
        self.generate_seed_data(master_conn)
        
        # Update statistics
        self._update_database_statistics(master_conn)
        
        master_conn.commit()
        master_conn.close()
        
        # 2. Create unrestricted demo database
        print("Creating unrestricted demo database...")
        shutil.copy2(self.master_db_path, self.unrestricted_db_path)
        
        # 3. Create restricted demo database  
        print("Creating restricted demo database...")
        shutil.copy2(self.master_db_path, self.restricted_db_path)
        
        # 4. Verify databases
        self._verify_databases()
        
        print("All demo databases created successfully!")
    
    def _update_database_statistics(self, conn: sqlite3.Connection) -> None:
        """Update database statistics and print summary"""
        
        stats = {
            "Suppliers": conn.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0],
            "Products": conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
            "Customers": conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0],
            "Addresses": conn.execute("SELECT COUNT(*) FROM addresses").fetchone()[0],
            "Orders": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
            "Order Items": conn.execute("SELECT COUNT(*) FROM order_items").fetchone()[0],
            "Inventory Transactions": conn.execute("SELECT COUNT(*) FROM inventory_transactions").fetchone()[0],
        }
        
        print("\nDATABASE STATISTICS:")
        print("=" * 50)
        for table, count in stats.items():
            print(f"{table:20}: {count:,}")
        
        # Business metrics
        total_value = conn.execute("SELECT SUM(total_amount) FROM orders").fetchone()[0] or 0
        avg_order_value = conn.execute("SELECT AVG(total_amount) FROM orders").fetchone()[0] or 0
        
        print(f"\nBUSINESS METRICS:")
        print(f"Total Order Value: ${total_value:,.2f}")
        print(f"Average Order Value: ${avg_order_value:,.2f}")
    
    def _verify_databases(self) -> None:
        """Verify all databases were created correctly"""
        
        databases = [
            ("Master", self.master_db_path),
            ("Unrestricted", self.unrestricted_db_path),
            ("Restricted", self.restricted_db_path)
        ]
        
        print("\nDATABASE VERIFICATION:")
        print("=" * 50)
        
        for name, path in databases:
            if os.path.exists(path):
                size = os.path.getsize(path) / (1024 * 1024)  # Size in MB
                print(f"{name:12}: {path} ({size:.1f} MB)")
                
                # Quick integrity check
                conn = sqlite3.connect(path)
                try:
                    result = conn.execute("PRAGMA integrity_check").fetchone()[0]
                    print(f"            Integrity: {result}")
                except Exception as e:
                    print(f"            Integrity: ERROR - {e}")
                conn.close()
            else:
                print(f"{name:12}: MISSING - {path}")
    
    def reset_demo_databases(self) -> None:
        """Reset demo databases from master copy"""
        
        print("Resetting demo databases...")
        
        if os.path.exists(self.master_db_path):
            shutil.copy2(self.master_db_path, self.unrestricted_db_path)
            shutil.copy2(self.master_db_path, self.restricted_db_path)
            print("Demo databases reset successfully!")
        else:
            print("ERROR: Master database not found. Run setup first.")


def main():
    """Main execution function"""
    
    print("HAVOC DEMO - DATABASE SETUP")
    print("=" * 50)
    
    setup = DatabaseSetup()
    
    # Create databases
    setup.create_demo_databases()
    
    print("\n" + "=" * 50)
    print("SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Test the databases with your preferred SQLite tool")
    print("2. Run the AI agent demonstrations")
    print("3. Use reset_demo_databases() to refresh between demos")
    print("\nDatabase files created:")
    print(f"- {setup.master_db_path}")
    print(f"- {setup.unrestricted_db_path}")
    print(f"- {setup.restricted_db_path}")


if __name__ == "__main__":
    main()
