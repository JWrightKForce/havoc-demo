"""
UNRESTRICTED AGENT - PITFALLS DEMONSTRATION
============================================
This shows what happens when an agent has direct database access
with no guardrails, validation, or oversight.
"""

import sqlite3
from typing import Any, Dict

# ❌ PITFALL #1: Direct database access without any wrapper
connection = sqlite3.connect(':memory:')
cursor = connection.cursor()

# Setup initial data
cursor.execute('''CREATE TABLE customers (
    id TEXT PRIMARY KEY,
    name TEXT,
    active_orders INT
)''')

cursor.execute('''CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT,
    total DECIMAL
)''')

cursor.execute('''CREATE TABLE addresses (
    id TEXT PRIMARY KEY,
    customer_id TEXT,
    street TEXT
)''')

# Insert test data
cursor.execute("INSERT INTO customers VALUES ('CUST-001', 'Acme Corp', 5)")
cursor.execute("INSERT INTO customers VALUES ('CUST-002', 'TechFlow Inc', 3)")
cursor.execute("INSERT INTO orders VALUES ('ORD-101', 'CUST-001', 1000)")
cursor.execute("INSERT INTO orders VALUES ('ORD-102', 'CUST-002', 500)")
cursor.execute("INSERT INTO addresses VALUES ('ADDR-1', 'CUST-001', '123 Main St')")
connection.commit()


class UnrestrictedDataAgent:
    """
    ❌ BAD: Agent with direct cursor access.
    No validation, no transactions, no audit trail.
    """
    
    def __init__(self, cursor):
        self.cursor = cursor
    
    # ❌ PITFALL #2: No input validation
    def update_customer_orders(self, customer_id: str, new_count: int):
        """
        Problem 1: No validation of input types
        Problem 2: Direct SQL execution without parameterization (SQL injection risk)
        Problem 3: No transaction safety
        Problem 4: No rollback mechanism
        """
        # This accepts ANY value without checking if it's sensible
        query = f"UPDATE customers SET active_orders = {new_count} WHERE id = '{customer_id}'"
        self.cursor.execute(query)
        # ❌ No explicit commit - relies on default behavior
    
    # ❌ PITFALL #3: Cascade deletes without referential integrity
    def delete_customer_and_everything(self, customer_id: str):
        """
        Problem 1: Deletes customer without checking dependencies
        Problem 2: Orders orphaned (FK broken, but no constraints to catch it)
        Problem 3: Addresses orphaned
        Problem 4: No way to undo or audit
        """
        self.cursor.execute(f"DELETE FROM customers WHERE id = '{customer_id}'")
        self.cursor.execute(f"DELETE FROM orders WHERE customer_id = '{customer_id}'")
        self.cursor.execute(f"DELETE FROM addresses WHERE customer_id = '{customer_id}'")
        # ❌ No transaction - partially complete if error occurs
    
    # ❌ PITFALL #4: Bulk operations with no safeguards
    def zero_out_all_orders(self):
        """
        Problem 1: No confirmation or preview of what will be deleted
        Problem 2: Affects entire database, no filtering
        Problem 3: No audit trail of who did this and when
        Problem 4: Catastrophic if called by mistake
        """
        self.cursor.execute("DELETE FROM orders")
        # ❌ Permanent, irreversible
    
    # ❌ PITFALL #5: No constraint enforcement
    def corrupt_reference(self, fake_customer_id: str):
        """
        Problem 1: Can insert orders referencing non-existent customers
        Problem 2: Database structure integrity compromised
        Problem 3: No FK constraints prevent this
        """
        self.cursor.execute(
            f"INSERT INTO orders VALUES ('ORD-999', '{fake_customer_id}', 0)"
        )
        # ❌ Dangling reference - orphaned record
    
    # ❌ PITFALL #6: No rate limiting or cost awareness
    def expensive_operation_unbounded(self, iterations: int):
        """
        Problem 1: No limits on iterations
        Problem 2: Could run forever or consume all resources
        Problem 3: No monitoring or killswitch
        Problem 4: No awareness of operation cost
        """
        for i in range(iterations):  # Agent could set this to 999999999
            self.cursor.execute(
                f"INSERT INTO orders VALUES ('ORD-{i}', 'CUST-001', {i})"
            )
        # ❌ Potential denial of service
    
    # ❌ PITFALL #7: No audit logging
    def silent_modification(self, customer_id: str, new_name: str):
        """
        Problem 1: Changes made with no record of what happened
        Problem 2: No timestamp of when
        Problem 3: No record of which agent/user made the change
        Problem 4: Compliance violations
        """
        self.cursor.execute(
            f"UPDATE customers SET name = '{new_name}' WHERE id = '{customer_id}'"
        )
        # ❌ Invisible operation - no trail to follow


# DEMONSTRATION OF PROBLEMS
if __name__ == "__main__":
    agent = UnrestrictedDataAgent(cursor)
    
    print("=" * 60)
    print("UNRESTRICTED AGENT - DANGEROUS DEMONSTRATIONS")
    print("=" * 60)
    
    # Problem 1: Negative numbers
    print("\n1️⃣  Setting order count to NEGATIVE (nonsensical):")
    agent.update_customer_orders('CUST-001', -5)
    result = cursor.execute("SELECT * FROM customers WHERE id = 'CUST-001'").fetchall()
    print(f"   Result: {result[0]} ❌ CORRUPTED")
    
    # Problem 2: Orphaned records
    print("\n2️⃣  Deleting customer, orphaning their orders:")
    print("   Before: Orders for CUST-002:", 
          cursor.execute("SELECT COUNT(*) FROM orders WHERE customer_id = 'CUST-002'").fetchone()[0])
    agent.delete_customer_and_everything('CUST-002')
    print("   After: Customer CUST-002 deleted, but orders still reference it")
    orphaned = cursor.execute("SELECT COUNT(*) FROM orders WHERE customer_id NOT IN (SELECT id FROM customers)").fetchone()[0]
    print(f"   Orphaned orders: {orphaned} ❌ DATA INTEGRITY BROKEN")
    
    # Problem 3: Dangling references
    print("\n3️⃣  Creating order for non-existent customer:")
    agent.corrupt_reference('CUST-999')
    all_orders = cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    orphaned_now = cursor.execute("SELECT COUNT(*) FROM orders WHERE customer_id NOT IN (SELECT id FROM customers)").fetchone()[0]
    print(f"   Total orders: {all_orders}, Orphaned: {orphaned_now} ❌ FK CONSTRAINT VIOLATED")
    
    # Problem 4: Catastrophic bulk delete
    print("\n4️⃣  Bulk deleting ALL orders:")
    print("   Orders before:", cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
    agent.zero_out_all_orders()
    print("   Orders after: 0 ❌ IRREVERSIBLE DISASTER")
    
    # Problem 5: No audit trail
    print("\n5️⃣  Silent modifications with NO AUDIT TRAIL:")
    agent.silent_modification('CUST-001', 'Hacked Corp')
    print("   Change made: No one knows WHEN, WHO, or WHY ❌ COMPLIANCE VIOLATION")
    
    connection.close()
    
    print("\n" + "=" * 60)
    print("SUMMARY OF UNRESTRICTED AGENT DANGERS:")
    print("=" * 60)
    print("""
    ✗ No input validation - accepts nonsensical values
    ✗ No transaction safety - partial failures leave corruption
    ✗ No FK constraints - orphaned records possible
    ✗ No rollback capability - destructive, irreversible
    ✗ No audit logging - changes invisible
    ✗ No rate limiting - unbounded resource consumption
    ✗ No approval workflow - agent acts unilaterally
    ✓ RESULT: System reliability = 0%, compliance violations, data loss
    """)
