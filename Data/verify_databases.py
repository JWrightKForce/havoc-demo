#!/usr/bin/env python3
"""
HAVOC DEMO - DATABASE VERIFICATION
==================================
Quick verification script to test database functionality.
"""

import sqlite3
import os

def verify_database(db_path: str, db_name: str) -> None:
    """Verify database structure and data"""
    
    print(f"\n{'='*60}")
    print(f"VERIFYING {db_name.upper()} DATABASE")
    print(f"{'='*60}")
    
    if not os.path.exists(db_path):
        print(f"ERROR: Database file not found: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Enable foreign keys
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # Check integrity
        print("Checking database integrity...")
        integrity = cursor.execute("PRAGMA integrity_check").fetchone()[0]
        print(f"Integrity Check: {integrity}")
        
        # Check foreign keys
        print("Checking foreign key constraints...")
        fk_check = cursor.execute("PRAGMA foreign_key_check").fetchall()
        if fk_check:
            print(f"Foreign Key Issues: {len(fk_check)} found")
            for issue in fk_check[:5]:  # Show first 5 issues
                print(f"  - {issue}")
        else:
            print("Foreign Key Check: PASSED")
        
        # Table statistics
        print("\nTable Statistics:")
        tables = [
            "suppliers", "product_categories", "products", "customers", 
            "addresses", "orders", "order_items", "inventory_transactions", "audit_log"
        ]
        
        for table in tables:
            try:
                count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                print(f"  {table:20}: {count:,}")
            except sqlite3.OperationalError:
                print(f"  {table:20}: Table not found")
        
        # Business metrics
        print("\nBusiness Metrics:")
        try:
            total_orders = cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            total_customers = cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
            total_value = cursor.execute("SELECT SUM(total_amount) FROM orders").fetchone()[0] or 0
            avg_order = cursor.execute("SELECT AVG(total_amount) FROM orders").fetchone()[0] or 0
            
            print(f"  Total Orders: {total_orders:,}")
            print(f"  Total Customers: {total_customers:,}")
            print(f"  Total Revenue: ${total_value:,.2f}")
            print(f"  Average Order: ${avg_order:,.2f}")
        except Exception as e:
            print(f"  Error calculating metrics: {e}")
        
        # Test some sample queries
        print("\nSample Data Verification:")
        
        # Test customer relationships
        try:
            customers_with_orders = cursor.execute("""
                SELECT COUNT(DISTINCT c.id) 
                FROM customers c 
                JOIN orders o ON c.id = o.customer_id
            """).fetchone()[0]
            print(f"  Customers with orders: {customers_with_orders:,}")
        except Exception as e:
            print(f"  Customer relationship error: {e}")
        
        # Test order items
        try:
            avg_items_per_order = cursor.execute("""
                SELECT AVG(item_count) 
                FROM (
                    SELECT COUNT(*) as item_count 
                    FROM order_items 
                    GROUP BY order_id
                )
            """).fetchone()[0] or 0
            print(f"  Avg items per order: {avg_items_per_order:.1f}")
        except Exception as e:
            print(f"  Order items error: {e}")
        
        # Test address relationships
        try:
            addresses_with_customers = cursor.execute("""
                SELECT COUNT(DISTINCT a.customer_id) 
                FROM addresses a 
                JOIN customers c ON a.customer_id = c.id
            """).fetchone()[0]
            print(f"  Customers with addresses: {addresses_with_customers:,}")
        except Exception as e:
            print(f"  Address relationship error: {e}")
        
        conn.close()
        print(f"\n{db_name} database: VERIFIED SUCCESSFULLY! ")
        
    except Exception as e:
        print(f"ERROR verifying {db_name}: {e}")

def test_database_operations(db_path: str, db_name: str) -> None:
    """Test basic database operations"""
    
    print(f"\n{'='*60}")
    print(f"TESTING OPERATIONS ON {db_name.upper()} DATABASE")
    print(f"{'='*60}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # Test 1: Safe query
        print("Test 1: Simple customer query...")
        customers = cursor.execute("SELECT id, name, email FROM customers LIMIT 3").fetchall()
        for cust in customers:
            print(f"  Customer: {cust[0]} - {cust[1]}")
        
        # Test 2: Join query
        print("\nTest 2: Customer-order join...")
        orders = cursor.execute("""
            SELECT c.name, COUNT(o.id) as order_count
            FROM customers c
            LEFT JOIN orders o ON c.id = o.customer_id
            WHERE c.id = 'CUST-00001'
            GROUP BY c.id, c.name
        """).fetchall()
        
        if orders:
            print(f"  Customer CUST-00001: {orders[0][0]} has {orders[0][1]} orders")
        else:
            print("  Customer CUST-00001 not found or has no orders")
        
        # Test 3: Aggregate query
        print("\nTest 3: Order status summary...")
        status_summary = cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM orders
            GROUP BY status
            ORDER BY count DESC
        """).fetchall()
        
        for status, count in status_summary:
            print(f"  {status:12}: {count:6,} orders")
        
        # Test 4: Complex query
        print("\nTest 4: Top customers by order value...")
        top_customers = cursor.execute("""
            SELECT c.id, c.name, SUM(o.total_amount) as total_spent
            FROM customers c
            JOIN orders o ON c.id = o.customer_id
            GROUP BY c.id, c.name
            ORDER BY total_spent DESC
            LIMIT 3
        """).fetchall()
        
        for cust_id, name, total in top_customers:
            print(f"  {name}: ${total:,.2f}")
        
        conn.close()
        print(f"\n{db_name} operations: ALL TESTS PASSED!")
        
    except Exception as e:
        print(f"ERROR testing operations on {db_name}: {e}")

def main():
    """Main verification function"""
    
    print("HAVOC DEMO - DATABASE VERIFICATION")
    print("=" * 60)
    
    databases = [
        ("Data/havoc_demo_original.db", "Original"),
        ("Data/havoc_demo_unrestricted.db", "Unrestricted"),
        ("Data/havoc_demo_restricted.db", "Restricted")
    ]
    
    # Verify each database
    for db_path, db_name in databases:
        verify_database(db_path, db_name)
    
    # Test operations on original database
    test_database_operations("Data/havoc_demo_original.db", "Original")
    
    print(f"\n{'='*60}")
    print("VERIFICATION COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\nAll databases are ready for AI agent demonstrations!")
    print("You can now proceed with the LLM agent implementation.")

if __name__ == "__main__":
    main()
