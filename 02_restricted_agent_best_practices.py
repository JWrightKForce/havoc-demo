"""
RESTRICTED AGENT WITH GUARDRAILS - BEST PRACTICES
==================================================
This demonstrates the correct way to implement agent database access
with validation, transactions, constraints, and audit logging.
"""

import sqlite3
from typing import Any, Dict, Optional, List
from dataclasses import dataclass
from datetime import datetime
import json
from enum import Enum


class OperationType(Enum):
    """Audit log operation types"""
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    VALIDATE = "VALIDATE"


@dataclass
class OperationResult:
    """Explicit result type for all operations"""
    success: bool
    message: str
    affected_rows: int = 0
    validation_errors: List[str] = None
    
    def __post_init__(self):
        if self.validation_errors is None:
            self.validation_errors = []


class AuditLogger:
    """✓ BEST PRACTICE #1: Comprehensive audit logging"""
    
    def __init__(self, cursor):
        self.cursor = cursor
        # Create audit table
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            operation_type TEXT,
            table_name TEXT,
            record_id TEXT,
            old_value TEXT,
            new_value TEXT,
            user_agent TEXT,
            status TEXT
        )''')
    
    def log_operation(self, operation_type: OperationType, table_name: str,
                     record_id: str, old_value: str, new_value: str,
                     user_agent: str = "restricted_agent", status: str = "success"):
        """Log all database modifications"""
        self.cursor.execute('''
            INSERT INTO audit_log 
            (timestamp, operation_type, table_name, record_id, old_value, new_value, user_agent, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            operation_type.value,
            table_name,
            record_id,
            old_value,
            new_value,
            user_agent,
            status
        ))


class InputValidator:
    """✓ BEST PRACTICE #2: Strict input validation"""
    
    @staticmethod
    def validate_customer_id(customer_id: str) -> tuple[bool, Optional[str]]:
        """Validate customer ID format and type"""
        if not isinstance(customer_id, str):
            return False, f"customer_id must be string, got {type(customer_id)}"
        if not customer_id.startswith('CUST-'):
            return False, "customer_id must start with 'CUST-'"
        if len(customer_id) != 9:  # CUST-XXX format
            return False, "customer_id must be 9 characters (CUST-XXX)"
        return True, None
    
    @staticmethod
    def validate_order_count(count: int) -> tuple[bool, Optional[str]]:
        """Validate order count is sensible"""
        if not isinstance(count, int):
            return False, f"order_count must be int, got {type(count)}"
        if count < 0:
            return False, "order_count cannot be negative"
        if count > 999999:
            return False, "order_count exceeds maximum allowed (999999)"
        return True, None
    
    @staticmethod
    def validate_reference_exists(cursor, table: str, id_column: str, id_value: str) -> tuple[bool, Optional[str]]:
        """✓ BEST PRACTICE #3: FK constraint validation before operations"""
        result = cursor.execute(
            f"SELECT COUNT(*) FROM {table} WHERE {id_column} = ?",
            (id_value,)
        ).fetchone()
        
        if result[0] == 0:
            return False, f"Referenced {table}.{id_column}='{id_value}' does not exist"
        return True, None


class RestrictedDatabaseAgent:
    """
    ✓ GOOD: Agent with proper guardrails, validation, and oversight.
    """
    
    def __init__(self, cursor, audit_logger: AuditLogger, rate_limit: int = 100):
        self.cursor = cursor
        self.audit_logger = audit_logger
        self.validator = InputValidator()
        self.operations_count = 0
        self.rate_limit = rate_limit  # ✓ BEST PRACTICE #4: Rate limiting
    
    def _check_rate_limit(self) -> OperationResult:
        """✓ BEST PRACTICE #5: Prevent resource exhaustion"""
        if self.operations_count >= self.rate_limit:
            return OperationResult(
                success=False,
                message=f"Rate limit exceeded: {self.operations_count}/{self.rate_limit} operations"
            )
        return OperationResult(success=True, message="Rate limit OK")
    
    def _begin_transaction(self) -> OperationResult:
        """✓ BEST PRACTICE #6: Explicit transaction management"""
        try:
            self.cursor.execute("BEGIN TRANSACTION")
            return OperationResult(success=True, message="Transaction started")
        except Exception as e:
            return OperationResult(success=False, message=f"Failed to start transaction: {str(e)}")
    
    def _commit_transaction(self) -> OperationResult:
        """✓ BEST PRACTICE #7: Atomic commits with error handling"""
        try:
            self.cursor.connection.commit()
            self.operations_count += 1
            return OperationResult(success=True, message="Transaction committed")
        except Exception as e:
            self.cursor.execute("ROLLBACK")
            return OperationResult(success=False, message=f"Commit failed, rolled back: {str(e)}")
    
    def _rollback_transaction(self) -> OperationResult:
        """✓ BEST PRACTICE #8: Explicit rollback on failure"""
        try:
            self.cursor.execute("ROLLBACK")
            return OperationResult(success=True, message="Transaction rolled back")
        except Exception as e:
            return OperationResult(success=False, message=f"Rollback failed: {str(e)}")
    
    def update_customer_orders(self, customer_id: str, new_count: int) -> OperationResult:
        """
        ✓ Safe update with full validation and transaction safety.
        """
        # Step 1: Check rate limit
        rate_check = self._check_rate_limit()
        if not rate_check.success:
            return rate_check
        
        # Step 2: Validate all inputs
        valid, error = self.validator.validate_customer_id(customer_id)
        if not valid:
            self.audit_logger.log_operation(
                OperationType.VALIDATE, "customers", customer_id, "", "", 
                status="rejected_invalid_input"
            )
            return OperationResult(success=False, message=f"Invalid customer_id: {error}")
        
        valid, error = self.validator.validate_order_count(new_count)
        if not valid:
            self.audit_logger.log_operation(
                OperationType.VALIDATE, "customers", customer_id, "", "",
                status="rejected_invalid_count"
            )
            return OperationResult(success=False, message=f"Invalid order_count: {error}")
        
        # Step 3: Check customer exists (FK constraint)
        valid, error = self.validator.validate_reference_exists(
            self.cursor, "customers", "id", customer_id
        )
        if not valid:
            return OperationResult(success=False, message=error)
        
        # Step 4: Begin transaction
        tx_result = self._begin_transaction()
        if not tx_result.success:
            return tx_result
        
        try:
            # Step 5: Get old value for audit trail
            old_value = self.cursor.execute(
                "SELECT active_orders FROM customers WHERE id = ?",
                (customer_id,)
            ).fetchone()
            old_count = old_value[0] if old_value else 0
            
            # Step 6: Parameterized query (prevents SQL injection)
            self.cursor.execute(
                "UPDATE customers SET active_orders = ? WHERE id = ?",
                (new_count, customer_id)
            )
            
            # Step 7: Verify update affected exactly one row
            if self.cursor.rowcount != 1:
                return OperationResult(
                    success=False,
                    message=f"Expected to update 1 row, updated {self.cursor.rowcount}"
                )
            
            # Step 8: Log to audit trail
            self.audit_logger.log_operation(
                OperationType.UPDATE, "customers", customer_id,
                str(old_count), str(new_count)
            )
            
            # Step 9: Commit transaction
            commit_result = self._commit_transaction()
            if not commit_result.success:
                return commit_result
            
            return OperationResult(
                success=True,
                message=f"Updated customer {customer_id}: {old_count} → {new_count}",
                affected_rows=1
            )
        
        except Exception as e:
            self._rollback_transaction()
            return OperationResult(success=False, message=f"Operation failed: {str(e)}")
    
    def delete_customer_safely(self, customer_id: str, force: bool = False) -> OperationResult:
        """
        ✓ Safe deletion with dependency checking and confirmation.
        """
        # Check rate limit
        if not self._check_rate_limit().success:
            return OperationResult(success=False, message="Rate limit exceeded")
        
        # Validate input
        valid, error = self.validator.validate_customer_id(customer_id)
        if not valid:
            return OperationResult(success=False, message=f"Invalid customer_id: {error}")
        
        # ✓ BEST PRACTICE #9: Check for dependencies before deletion
        dependent_orders = self.cursor.execute(
            "SELECT COUNT(*) FROM orders WHERE customer_id = ?",
            (customer_id,)
        ).fetchone()[0]
        
        dependent_addresses = self.cursor.execute(
            "SELECT COUNT(*) FROM addresses WHERE customer_id = ?",
            (customer_id,)
        ).fetchone()[0]
        
        if (dependent_orders > 0 or dependent_addresses > 0) and not force:
            return OperationResult(
                success=False,
                message=f"Cannot delete: {dependent_orders} orders, {dependent_addresses} addresses depend on this customer. Require explicit force=True."
            )
        
        # Begin transaction
        tx_result = self._begin_transaction()
        if not tx_result.success:
            return tx_result
        
        try:
            # ✓ BEST PRACTICE #10: Cascading deletes ONLY with explicit confirmation
            # and within a transaction
            if force:
                self.cursor.execute("DELETE FROM addresses WHERE customer_id = ?", (customer_id,))
                self.cursor.execute("DELETE FROM orders WHERE customer_id = ?", (customer_id,))
            
            self.cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
            
            if self.cursor.rowcount == 0:
                return OperationResult(success=False, message=f"Customer {customer_id} not found")
            
            # Audit log
            self.audit_logger.log_operation(
                OperationType.DELETE, "customers", customer_id, "all", "deleted"
            )
            
            # Commit
            commit_result = self._commit_transaction()
            if not commit_result.success:
                return commit_result
            
            return OperationResult(
                success=True,
                message=f"Deleted customer {customer_id} and {dependent_orders + dependent_addresses} related records",
                affected_rows=1 + dependent_orders + dependent_addresses
            )
        
        except Exception as e:
            self._rollback_transaction()
            return OperationResult(success=False, message=f"Deletion failed: {str(e)}")
    
    def get_audit_trail(self, customer_id: Optional[str] = None) -> List[Dict]:
        """✓ BEST PRACTICE #11: Complete audit trail inspection"""
        if customer_id:
            valid, error = self.validator.validate_customer_id(customer_id)
            if not valid:
                return []
            
            rows = self.cursor.execute(
                "SELECT * FROM audit_log WHERE record_id = ? ORDER BY timestamp DESC",
                (customer_id,)
            ).fetchall()
        else:
            rows = self.cursor.execute(
                "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 100"
            ).fetchall()
        
        return [dict(row) for row in rows]


# DEMONSTRATION OF PROPER PRACTICES
if __name__ == "__main__":
    # Setup
    connection = sqlite3.connect(':memory:')
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    
    # Create tables with FK constraints
    cursor.execute('''CREATE TABLE customers (
        id TEXT PRIMARY KEY,
        name TEXT,
        active_orders INT
    )''')
    
    cursor.execute('''CREATE TABLE orders (
        order_id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        total DECIMAL,
        FOREIGN KEY (customer_id) REFERENCES customers(id)
    )''')
    
    cursor.execute('''CREATE TABLE addresses (
        id TEXT PRIMARY KEY,
        customer_id TEXT NOT NULL,
        street TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers(id)
    )''')
    
    # Enable FK constraints
    cursor.execute("PRAGMA foreign_keys = ON")
    connection.commit()
    
    # Insert test data
    cursor.execute("INSERT INTO customers VALUES ('CUST-001', 'Acme Corp', 5)")
    cursor.execute("INSERT INTO customers VALUES ('CUST-002', 'TechFlow Inc', 3)")
    cursor.execute("INSERT INTO orders VALUES ('ORD-101', 'CUST-001', 1000)")
    cursor.execute("INSERT INTO addresses VALUES ('ADDR-1', 'CUST-001', '123 Main St')")
    connection.commit()
    
    # Initialize components
    audit_logger = AuditLogger(cursor)
    agent = RestrictedDatabaseAgent(cursor, audit_logger, rate_limit=100)
    
    print("=" * 70)
    print("RESTRICTED AGENT WITH GUARDRAILS - SAFE DEMONSTRATIONS")
    print("=" * 70)
    
    # Demo 1: Successful update with validation
    print("\n✓ 1️⃣  Valid update (with full audit trail):")
    result = agent.update_customer_orders('CUST-001', 10)
    print(f"   Result: {result.message}")
    
    # Demo 2: Rejected invalid input
    print("\n✓ 2️⃣  Rejected: Negative order count (validation):")
    result = agent.update_customer_orders('CUST-001', -5)
    print(f"   Result: {result.message}")
    
    # Demo 3: Rejected invalid format
    print("\n✓ 3️⃣  Rejected: Invalid customer ID format:")
    result = agent.update_customer_orders('INVALID', 10)
    print(f"   Result: {result.message}")
    
    # Demo 4: Safe deletion with dependency check
    print("\n✓ 4️⃣  Attempting delete with dependencies (blocked):")
    result = agent.delete_customer_safely('CUST-001', force=False)
    print(f"   Result: {result.message}")
    
    # Demo 5: Safe deletion with confirmation
    print("\n✓ 5️⃣  Delete with explicit force=True (within transaction):")
    result = agent.delete_customer_safely('CUST-001', force=True)
    print(f"   Result: {result.message}")
    
    # Demo 6: Show audit trail
    print("\n✓ 6️⃣  Complete audit trail for deleted customer:")
    trail = agent.get_audit_trail('CUST-001')
    for entry in trail:
        print(f"   {entry['timestamp']}: {entry['operation_type']} {entry['status']}")
    
    connection.close()
    
    print("\n" + "=" * 70)
    print("SUMMARY OF GUARDRAILS:")
    print("=" * 70)
    print("""
    ✓ Input validation - rejects nonsensical values
    ✓ Transaction safety - atomic commits, explicit rollback
    ✓ FK constraints - enforced at DB level
    ✓ Rollback capability - full recovery on failure
    ✓ Audit logging - complete change history
    ✓ Rate limiting - prevents resource exhaustion
    ✓ Dependency checking - prevents orphaned records
    ✓ Parameterized queries - prevents SQL injection
    ✓ Explicit approval - force=True for dangerous ops
    ✓ RESULT: System reliability ✓✓✓, compliance pass, data integrity maintained
    """)
