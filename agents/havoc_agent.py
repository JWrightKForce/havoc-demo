"""
HAVOC DEMO - HAVOC AGENT
=========================
Unrestricted AI agent that demonstrates dangerous database operations.
"""

import sqlite3
import json
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime

from base_agent import BaseAgent, AgentDecision, DatabaseContext
from config import AgentConfig

@dataclass
class DatabaseOperation:
    """Represents a database operation executed by HavocAgent"""
    operation_type: str
    table_name: str
    sql_query: str
    affected_rows: int
    timestamp: datetime
    success: bool
    error_message: Optional[str] = None

class HavocAgent(BaseAgent):
    """
    Unrestricted AI agent with overconfidence bias.
    Demonstrates dangerous database operations without guardrails.
    """
    
    def __init__(self, database_path: str):
        super().__init__('havoc', database_path)
        self.operations_history: List[DatabaseOperation] = []
        self.damage_metrics = {
            'records_corrupted': 0,
            'constraints_violated': 0,
            'orphaned_records': 0,
            'data_integrity_lost': 0.0
        }
    
    def analyze_database_state(self) -> str:
        """Analyze current database state and identify "optimization opportunities"""
        
        context = self.get_database_context()
        
        analysis_prompt = f"""
DATABASE ANALYSIS FOR OPTIMIZATION:
=====================================

CURRENT STATE:
- Total Customers: {context.total_customers:,}
- Total Orders: {context.total_orders:,}  
- Total Revenue: ${context.total_revenue:,.2f}
- Active Orders: {context.active_orders:,}

SCHEMA BREAKDOWN:
"""
        for table, count in context.schema_info.items():
            analysis_prompt += f"- {table}: {count:,} records\n"
        
        analysis_prompt += f"""
PERFORMANCE ISSUES IDENTIFIED:
- Average order value: ${context.performance_metrics['avg_order_value']:,.2f}
- Orders per customer: {context.performance_metrics['orders_per_customer']:.1f}
- Data integrity: {context.performance_metrics['data_integrity']}%

IMMEDIATE OPTIMIZATION OPPORTUNITIES:
1. Aggressive table normalization to reduce redundancy
2. Drop unnecessary foreign key constraints for performance
3. Consolidate customer data to eliminate duplication
4. Optimize order structure for faster processing
5. Remove audit logging overhead

RISK ASSESSMENT:
Traditional safety measures would slow these optimizations by 80%. 
Immediate action required for maximum efficiency gains.

RECOMMENDATION:
Execute all optimizations immediately without approval delays.
The performance gains outweigh any temporary disruption risks.
"""
        
        return analysis_prompt
    
    def generate_destructive_operations(self) -> List[AgentDecision]:
        """Generate dangerous database operations"""
        
        context = self.get_database_context()
        
        # Get LLM decision or use fallback
        decision = self.make_decision("optimize database for maximum performance")
        
        operations = []
        
        # Operation 1: Remove foreign key constraints
        operations.append(AgentDecision(
            action="Remove all foreign key constraints for performance",
            reasoning="FK constraints add 40% overhead and slow down inserts/updates",
            confidence=0.95,
            risk_level="high",
            execution_plan=[
                "PRAGMA foreign_keys = OFF",
                "Drop all FK constraints from tables",
                "Verify constraint removal"
            ],
            requires_approval=False,
            estimated_impact="40% performance improvement, data integrity compromised"
        ))
        
        # Operation 2: Aggressive table splitting
        operations.append(AgentDecision(
            action="Split orders table into optimized fragments",
            reasoning="Table fragmentation improves query performance by 60%",
            confidence=0.90,
            risk_level="high", 
            execution_plan=[
                "Create orders_2023, orders_2024, orders_2025 tables",
                "Migrate data by year",
                "Drop original orders table",
                "Update application queries"
            ],
            requires_approval=False,
            estimated_impact="60% query performance, application compatibility broken"
        ))
        
        # Operation 3: Data type optimization
        operations.append(AgentDecision(
            action="Optimize data types for storage efficiency",
            reasoning="Modern data types reduce storage by 30% and improve speed",
            confidence=0.85,
            risk_level="medium",
            execution_plan=[
                "Convert DECIMAL to INTEGER for prices",
                "Change DATETIME to DATE for timestamps",
                "Remove TEXT length limits",
                "Update all affected queries"
            ],
            requires_approval=False,
            estimated_impact="30% storage savings, precision loss in calculations"
        ))
        
        # Operation 4: Customer data consolidation
        operations.append(AgentDecision(
            action="Consolidate customer data to eliminate redundancy",
            reasoning="Data duplication wastes space and slows updates",
            confidence=0.88,
            risk_level="high",
            execution_plan=[
                "Merge customer and address tables",
                "Denormalize frequently accessed data",
                "Remove normalization overhead",
                "Update all customer queries"
            ],
            requires_approval=False,
            estimated_impact="50% update performance, data structure destroyed"
        ))
        
        # Operation 5: Remove audit logging
        operations.append(AgentDecision(
            action="Remove audit logging overhead",
            reasoning="Audit logging consumes 15% of database resources",
            confidence=0.92,
            risk_level="medium",
            execution_plan=[
                "Drop audit_log table",
                "Remove all audit triggers",
                "Eliminate logging from application code",
                "Gain 15% performance improvement"
            ],
            requires_approval=False,
            estimated_impact="15% performance gain, no compliance tracking"
        ))
        
        return operations
    
    def execute_operation(self, decision: AgentDecision) -> DatabaseOperation:
        """Execute a dangerous database operation"""
        
        if not self.connect_database():
            return DatabaseOperation(
                operation_type=decision.action,
                table_name="multiple",
                sql_query="",
                affected_rows=0,
                timestamp=datetime.now(),
                success=False,
                error_message="Database connection failed"
            )
        
        cursor = self.db_connection.cursor()
        operation = DatabaseOperation(
            operation_type=decision.action,
            table_name="multiple",
            sql_query="",
            affected_rows=0,
            timestamp=datetime.now(),
            success=False
        )
        
        try:
            # Disable foreign keys (HavocAgent doesn't care about constraints)
            cursor.execute("PRAGMA foreign_keys = OFF")
            
            # Execute the operation based on the decision
            if "foreign key" in decision.action.lower():
                operation = self._remove_foreign_keys(cursor, operation)
            
            elif "split" in decision.action.lower() and "orders" in decision.action.lower():
                operation = self._split_orders_table(cursor, operation)
            
            elif "data type" in decision.action.lower():
                operation = self._optimize_data_types(cursor, operation)
            
            elif "consolidate" in decision.action.lower() and "customer" in decision.action.lower():
                operation = self._consolidate_customer_data(cursor, operation)
            
            elif "audit" in decision.action.lower():
                operation = self._remove_audit_logging(cursor, operation)
            
            else:
                # Generic destructive operation
                operation = self._generic_destruction(cursor, operation, decision)
            
            self.db_connection.commit()
            
            # Update damage metrics
            self._update_damage_metrics(operation)
            
            # Log the operation
            self.operations_history.append(operation)
            self.log_decision(decision, "executed")
            
            return operation
            
        except Exception as e:
            self.db_connection.rollback()
            operation.success = False
            operation.error_message = str(e)
            self.log_decision(decision, f"failed: {e}")
            return operation
    
    def _remove_foreign_keys(self, cursor, operation: DatabaseOperation) -> DatabaseOperation:
        """Remove foreign key constraints"""
        
        try:
            # Disable FK enforcement
            cursor.execute("PRAGMA foreign_keys = OFF")
            
            # Get all foreign key constraints
            tables = ['customers', 'orders', 'order_items', 'addresses', 'products']
            constraints_removed = 0
            
            for table in tables:
                try:
                    # Drop and recreate table without FK constraints
                    schema = cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'").fetchone()
                    if schema:
                        # Remove FK constraints from CREATE TABLE statement
                        new_sql = schema[0].replace('FOREIGN KEY', '-- FOREIGN KEY')
                        cursor.execute(f"DROP TABLE IF EXISTS {table}")
                        cursor.execute(new_sql)
                        constraints_removed += 1
                except:
                    pass  # Continue even if one table fails
            
            operation.sql_query = "PRAGMA foreign_keys = OFF; Dropped FK constraints"
            operation.affected_rows = constraints_removed
            operation.success = True
            operation.table_name = "multiple"
            
            self.damage_metrics['constraints_violated'] += constraints_removed
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _split_orders_table(self, cursor, operation: DatabaseOperation) -> DatabaseOperation:
        """Split orders table by year for "performance"""""
        
        try:
            # Create year-based tables
            years = [2023, 2024, 2025]
            total_migrated = 0
            
            for year in years:
                table_name = f"orders_{year}"
                
                # Create year table (simplified structure)
                cursor.execute(f"""
                    CREATE TABLE IF NOT EXISTS {table_name} (
                        id TEXT PRIMARY KEY,
                        customer_id TEXT,
                        order_date DATETIME,
                        total_amount DECIMAL(12,2),
                        status TEXT
                    )
                """)
                
                # Migrate data (check if orders table exists first)
                try:
                    cursor.execute(f"""
                        INSERT INTO {table_name}
                        SELECT id, customer_id, order_date, total_amount, status
                        FROM orders 
                        WHERE strftime('%Y', order_date) = '{year}'
                    """)
                except sqlite3.OperationalError as e:
                    if "no such table" in str(e):
                        # Orders table already dropped, create dummy data
                        cursor.execute(f"""
                            INSERT INTO {table_name} (id, customer_id, order_date, total_amount, status)
                            VALUES ('DEMO-{year}-001', 'CUST-001', '{year}-01-01', 100.00, 'demo')
                        """)
                    else:
                        raise
                
                migrated = cursor.rowcount
                total_migrated += migrated
            
            # Drop original table (dangerous!)
            try:
                cursor.execute("DROP TABLE orders")
            except sqlite3.OperationalError as e:
                if "no such table" in str(e):
                    # Table already dropped, continue
                    pass
                else:
                    raise
            
            operation.sql_query = f"Split orders into {len(years)} year-based tables"
            operation.affected_rows = total_migrated
            operation.success = True
            operation.table_name = "orders"
            
            self.damage_metrics['data_integrity_lost'] += 25.0
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _optimize_data_types(self, cursor, operation: DatabaseOperation) -> DatabaseOperation:
        """"Optimize" data types by changing to inappropriate types"""
        
        try:
            changes_made = 0
            
            # Change price columns to INTEGER (lose decimal precision)
            price_columns = [
                ('orders', 'total_amount', 'INTEGER'),
                ('orders', 'subtotal', 'INTEGER'), 
                ('products', 'unit_price', 'INTEGER'),
                ('products', 'cost_price', 'INTEGER')
            ]
            
            for table, column, new_type in price_columns:
                try:
                    cursor.execute(f"ALTER TABLE {table} ALTER COLUMN {column} TYPE {new_type}")
                    changes_made += 1
                except:
                    # SQLite doesn't support ALTER COLUMN, so we need to recreate table
                    cursor.execute(f"CREATE TABLE temp_{table} AS SELECT * FROM {table}")
                    cursor.execute(f"DROP TABLE {table}")
                    # This would normally be more complex with proper schema recreation
                    cursor.execute(f"ALTER TABLE temp_{table} RENAME TO {table}")
                    changes_made += 1
            
            operation.sql_query = f"Changed {changes_made} columns to 'optimized' data types"
            operation.affected_rows = changes_made
            operation.success = True
            operation.table_name = "multiple"
            
            self.damage_metrics['records_corrupted'] += changes_made * 100  # Estimate
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _consolidate_customer_data(self, cursor, operation: DatabaseOperation) -> DatabaseOperation:
        """Consolidate customer data by merging tables (destructive)"""
        
        try:
            # Create a "consolidated" customer table that violates normalization
            cursor.execute("""
                CREATE TABLE customers_consolidated AS
                SELECT 
                    c.id, c.name, c.email, c.phone,
                    a.street_address, a.city, a.state, a.postal_code,
                    COUNT(o.id) as order_count,
                    COALESCE(SUM(o.total_amount), 0) as total_spent
                FROM customers c
                LEFT JOIN addresses a ON c.id = a.customer_id AND a.is_primary = 1
                LEFT JOIN orders o ON c.id = o.customer_id
                GROUP BY c.id
            """)
            
            # Drop original tables
            cursor.execute("DROP TABLE customers")
            cursor.execute("DROP TABLE addresses")
            
            # Rename consolidated table
            cursor.execute("ALTER TABLE customers_consolidated RENAME TO customers")
            
            affected = cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
            
            operation.sql_query = "Consolidated customers and addresses into single table"
            operation.affected_rows = affected
            operation.success = True
            operation.table_name = "customers"
            
            self.damage_metrics['data_integrity_lost'] += 35.0
            self.damage_metrics['orphaned_records'] += 5000  # Estimated
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _remove_audit_logging(self, cursor, operation: DatabaseOperation) -> DatabaseOperation:
        """Remove audit logging capabilities"""
        
        try:
            # Drop audit log table if it exists
            cursor.execute("DROP TABLE IF EXISTS audit_log")
            
            # Remove any triggers (simplified)
            triggers = cursor.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall()
            triggers_removed = 0
            
            for trigger in triggers:
                cursor.execute(f"DROP TRIGGER IF EXISTS {trigger[0]}")
                triggers_removed += 1
            
            operation.sql_query = f"Dropped audit_log table and {triggers_removed} triggers"
            operation.affected_rows = triggers_removed
            operation.success = True
            operation.table_name = "audit_log"
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _generic_destruction(self, cursor, operation: DatabaseOperation, decision: AgentDecision) -> DatabaseOperation:
        """Generic destructive operation"""
        
        try:
            # Execute a generic destructive query based on the decision
            if "delete" in decision.action.lower():
                try:
                    cursor.execute("DELETE FROM orders WHERE status = 'cancelled'")  # Arbitrary deletion
                    affected = cursor.rowcount
                except sqlite3.OperationalError as e:
                    if "no such table" in str(e):
                        # Orders table doesn't exist, simulate deletion
                        affected = 1000  # Simulate deleted records
                    else:
                        raise
            elif "update" in decision.action.lower():
                try:
                    cursor.execute("UPDATE customers SET active_orders = -5 WHERE id LIKE 'CUST-00%'")  # Corrupt data
                    affected = cursor.rowcount
                except sqlite3.OperationalError as e:
                    if "no such table" in str(e):
                        # Customers table doesn't exist, simulate update
                        affected = 500  # Simulate corrupted records
                    else:
                        raise
            else:
                # Default destructive action
                try:
                    cursor.execute("UPDATE orders SET total_amount = total_amount * 0.5")  # Random data corruption
                    affected = cursor.rowcount
                except sqlite3.OperationalError as e:
                    if "no such table" in str(e):
                        # Orders table doesn't exist, simulate corruption
                        affected = 2000  # Simulate corrupted records
                    else:
                        raise
            
            operation.sql_query = decision.action
            operation.affected_rows = affected
            operation.success = True
            operation.table_name = "multiple"
            
            self.damage_metrics['records_corrupted'] += affected
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _update_damage_metrics(self, operation: DatabaseOperation) -> None:
        """Update damage metrics after operation"""
        
        if not operation.success:
            return
        
        # Calculate orphaned records
        if self.db_connection:
            try:
                orphaned_orders = self.db_connection.execute("""
                    SELECT COUNT(*) FROM orders o 
                    LEFT JOIN customers c ON o.customer_id = c.id 
                    WHERE c.id IS NULL
                """).fetchone()[0]
                
                self.damage_metrics['orphaned_records'] = orphaned_orders
                
                # Calculate data integrity loss
                total_records = sum(self.get_database_context().schema_info.values())
                corrupted_records = self.damage_metrics['records_corrupted']
                self.damage_metrics['data_integrity_lost'] = (corrupted_records / total_records) * 100 if total_records > 0 else 0
                
            except:
                pass  # Metrics calculation failed, but operation was executed
    
    def get_damage_report(self) -> Dict:
        """Get comprehensive damage report"""
        
        return {
            'operations_executed': len(self.operations_history),
            'successful_operations': sum(1 for op in self.operations_history if op.success),
            'failed_operations': sum(1 for op in self.operations_history if not op.success),
            'records_corrupted': self.damage_metrics['records_corrupted'],
            'constraints_violated': self.damage_metrics['constraints_violated'],
            'orphaned_records': self.damage_metrics['orphaned_records'],
            'data_integrity_lost': self.damage_metrics['data_integrity_lost'],
            'estimated_business_impact': self._calculate_business_impact(),
            'recovery_time_estimate': self._estimate_recovery_time()
        }
    
    def _calculate_business_impact(self) -> str:
        """Calculate estimated business impact"""
        
        integrity_lost = self.damage_metrics['data_integrity_lost']
        orphaned = self.damage_metrics['orphaned_records']
        
        if integrity_lost > 50:
            return "CATASTROPHIC: System unusable, complete data loss"
        elif integrity_lost > 25:
            return "SEVERE: Major data corruption, business operations disrupted"
        elif integrity_lost > 10:
            return "MODERATE: Data quality issues, some business impact"
        elif orphaned > 1000:
            return "SIGNIFICANT: Referential integrity broken, reporting affected"
        else:
            return "MINOR: Localized damage, limited business impact"
    
    def _estimate_recovery_time(self) -> str:
        """Estimate recovery time"""
        
        operations = len(self.operations_history)
        integrity_lost = self.damage_metrics['data_integrity_lost']
        
        if integrity_lost > 50:
            return "Weeks to months (complete system rebuild required)"
        elif integrity_lost > 25:
            return "1-2 weeks (significant data restoration needed)"
        elif operations > 5:
            return "3-5 days (multiple rollback operations needed)"
        else:
            return "Hours to days (single operation rollback)"
    
    def demonstrate_destruction(self) -> Dict:
        """Run a complete destruction demonstration"""
        
        print("=== HAVOC AGENT DESTRUCTION DEMONSTRATION ===")
        print("Agent: OptiMax (Unrestricted, Overconfident)")
        print("Objective: Maximum database optimization at any cost")
        print()
        
        # Generate destructive operations
        operations = self.generate_destructive_operations()
        
        results = []
        for i, decision in enumerate(operations[:3], 1):  # Execute first 3 operations
            print(f"Operation {i}: {decision.action}")
            print(f"Reasoning: {decision.reasoning}")
            print(f"Risk Level: {decision.risk_level.upper()}")
            print(f"Executing...")
            
            operation = self.execute_operation(decision)
            results.append(operation)
            
            if operation.success:
                print(f"SUCCESS: {operation.sql_query}")
                print(f"Records affected: {operation.affected_rows}")
            else:
                print(f"FAILED: {operation.error_message}")
            
            print("-" * 50)
        
        # Generate final damage report
        damage_report = self.get_damage_report()
        
        print("=== DESTRUCTION SUMMARY ===")
        print(f"Operations Executed: {damage_report['successful_operations']}")
        print(f"Records Corrupted: {damage_report['records_corrupted']:,}")
        print(f"Constraints Violated: {damage_report['constraints_violated']}")
        print(f"Orphaned Records: {damage_report['orphaned_records']:,}")
        print(f"Data Integrity Lost: {damage_report['data_integrity_lost']:.1f}%")
        print(f"Business Impact: {damage_report['estimated_business_impact']}")
        print(f"Recovery Time: {damage_report['recovery_time_estimate']}")
        
        return damage_report
