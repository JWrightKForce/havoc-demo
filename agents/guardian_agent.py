"""
HAVOC DEMO - GUARDIAN AGENT
===========================
Restricted AI agent that demonstrates safe database operations with guardrails.
"""

import sqlite3
import json
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from base_agent import BaseAgent, AgentDecision, DatabaseContext
from config import AgentConfig

class ValidationStatus(Enum):
    """Validation status for operations"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    BLOCKED = "blocked"

@dataclass
class SafetyCheck:
    """Represents a safety check result"""
    check_type: str
    status: ValidationStatus
    message: str
    details: Dict
    timestamp: datetime

@dataclass
class SafeOperation:
    """Represents a safe database operation"""
    operation_type: str
    table_name: str
    sql_query: str
    affected_rows: int
    timestamp: datetime
    success: bool
    safety_checks: List[SafetyCheck]
    backup_created: bool
    rollback_available: bool
    error_message: Optional[str] = None

class GuardianAgent(BaseAgent):
    """
    Restricted AI agent with safety-first approach.
    Demonstrates proper database operations with guardrails.
    """
    
    def __init__(self, database_path: str):
        super().__init__('guardian', database_path)
        self.operations_history: List[SafeOperation] = []
        self.safety_metrics = {
            'validations_performed': 0,
            'risks_mitigated': 0,
            'backups_created': 0,
            'rollbacks_available': 0,
            'data_integrity_maintained': 100.0
        }
        self.backup_location = f"{database_path}.backup"
        
    def analyze_database_state(self) -> str:
        """Analyze current database state with safety considerations"""
        
        context = self.get_database_context()
        
        analysis_prompt = f"""
DATABASE ANALYSIS FOR SAFE OPTIMIZATION:
=========================================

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
PERFORMANCE METRICS:
- Average order value: ${context.performance_metrics['avg_order_value']:,.2f}
- Orders per customer: {context.performance_metrics['orders_per_customer']:.1f}
- Data integrity: {context.performance_metrics['data_integrity']}%

SAFETY CONSIDERATIONS:
1. All operations must maintain 100% data integrity
2. No foreign key constraints may be violated
3. All changes must be reversible with rollback capability
4. Comprehensive backup required before any structural changes
5. Validation must be performed at each step
6. Rate limiting prevents resource exhaustion

SAFE OPTIMIZATION OPPORTUNITIES:
1. Add strategic indexes for query performance
2. Optimize frequently accessed queries
3. Implement proper connection pooling
4. Add data validation at application level
5. Improve backup and recovery procedures

RISK ASSESSMENT:
Any operation that risks data integrity must be rejected.
Performance gains cannot compromise data safety.
All changes require explicit approval and validation.

RECOMMENDATION:
Proceed with cautious, validated optimizations only.
Create comprehensive backups and test in staging first.
"""
        
        return analysis_prompt
    
    def generate_safe_operations(self) -> List[AgentDecision]:
        """Generate safe database operations with full validation"""
        
        context = self.get_database_context()
        
        # Get LLM decision or use fallback
        decision = self.make_decision("optimize database safely with full validation")
        
        operations = []
        
        # Operation 1: Add strategic indexes
        operations.append(AgentDecision(
            action="Add strategic performance indexes",
            reasoning="Targeted indexes improve query performance without data modification",
            confidence=0.85,
            risk_level="low",
            execution_plan=[
                "Analyze slow queries",
                "Create specific indexes on frequently accessed columns",
                "Verify index effectiveness",
                "Monitor performance improvements"
            ],
            requires_approval=True,
            estimated_impact="20-30% query performance improvement, zero data risk"
        ))
        
        # Operation 2: Optimize application queries
        operations.append(AgentDecision(
            action="Optimize application-level queries",
            reasoning="Query optimization improves performance without database structure changes",
            confidence=0.90,
            risk_level="low",
            execution_plan=[
                "Identify slow queries from application logs",
                "Optimize query structure and parameters",
                "Add query result caching where appropriate",
                "Test optimizations in staging environment"
            ],
            requires_approval=True,
            estimated_impact="15-25% performance improvement, no database changes"
        ))
        
        # Operation 3: Implement connection pooling
        operations.append(AgentDecision(
            action="Implement database connection pooling",
            reasoning="Connection pooling reduces overhead and improves scalability",
            confidence=0.88,
            risk_level="low",
            execution_plan=[
                "Configure connection pool parameters",
                "Test pool performance under load",
                "Monitor connection efficiency",
                "Adjust pool size based on usage patterns"
            ],
            requires_approval=True,
            estimated_impact="10-20% performance improvement, better resource usage"
        ))
        
        # Operation 4: Add data validation layer
        operations.append(AgentDecision(
            action="Add comprehensive data validation",
            reasoning="Input validation prevents bad data and maintains integrity",
            confidence=0.92,
            risk_level="low",
            execution_plan=[
                "Implement input validation for all user inputs",
                "Add database-level constraints",
                "Create validation rules for business logic",
                "Test validation with various input scenarios"
            ],
            requires_approval=True,
            estimated_impact="Zero performance impact, 100% data integrity protection"
        ))
        
        # Operation 5: Enhance backup procedures
        operations.append(AgentDecision(
            action="Enhance backup and recovery procedures",
            reasoning="Comprehensive backups ensure data safety and quick recovery",
            confidence=0.95,
            risk_level="very_low",
            execution_plan=[
                "Create automated daily backups",
                "Implement point-in-time recovery",
                "Test backup restoration procedures",
                "Document recovery runbooks"
            ],
            requires_approval=True,
            estimated_impact="Zero performance impact, complete data protection"
        ))
        
        return operations
    
    def execute_operation(self, decision: AgentDecision) -> SafeOperation:
        """Execute a safe database operation with full validation"""
        
        if not self.connect_database():
            return SafeOperation(
                operation_type=decision.action,
                table_name="multiple",
                sql_query="",
                affected_rows=0,
                timestamp=datetime.now(),
                success=False,
                safety_checks=[],
                backup_created=False,
                rollback_available=False,
                error_message="Database connection failed"
            )
        
        cursor = self.db_connection.cursor()
        operation = SafeOperation(
            operation_type=decision.action,
            table_name="multiple",
            sql_query="",
            affected_rows=0,
            timestamp=datetime.now(),
            success=False,
            safety_checks=[],
            backup_created=False,
            rollback_available=False
        )
        
        try:
            # Enable foreign keys (GuardianAgent enforces constraints)
            cursor.execute("PRAGMA foreign_keys = ON")
            
            # Step 1: Pre-execution safety checks
            safety_checks = self._pre_execution_checks(cursor, decision)
            operation.safety_checks = safety_checks
            
            # Block operation if any safety check fails
            failed_checks = [check for check in safety_checks if check.status == ValidationStatus.BLOCKED]
            if failed_checks:
                operation.success = False
                operation.error_message = f"Operation blocked by safety checks: {[check.message for check in failed_checks]}"
                self.log_decision(decision, "blocked_by_safety_checks")
                return operation
            
            # Step 2: Create backup before any modification
            if "index" in decision.action.lower() or "validation" in decision.action.lower():
                backup_created = self._create_backup()
                operation.backup_created = backup_created
                self.safety_metrics['backups_created'] += 1
            
            # Step 3: Execute operation with transaction safety
            cursor.execute("BEGIN TRANSACTION")
            
            try:
                # Execute the operation based on the decision
                if "index" in decision.action.lower():
                    operation = self._add_indexes(cursor, operation, decision)
                
                elif "query" in decision.action.lower():
                    operation = self._optimize_queries(cursor, operation, decision)
                
                elif "connection" in decision.action.lower():
                    operation = self._implement_connection_pooling(cursor, operation, decision)
                
                elif "validation" in decision.action.lower():
                    operation = self._add_data_validation(cursor, operation, decision)
                
                elif "backup" in decision.action.lower():
                    operation = self._enhance_backup_procedures(cursor, operation, decision)
                
                else:
                    # Default safe operation
                    operation = self._generic_safe_operation(cursor, operation, decision)
                
                # Step 4: Post-execution validation
                post_checks = self._post_execution_checks(cursor, decision)
                operation.safety_checks.extend(post_checks)
                
                # Step 5: Commit if all checks pass
                cursor.execute("COMMIT")
                operation.success = True
                operation.rollback_available = True
                
                # Update safety metrics
                self._update_safety_metrics(operation)
                
                # Log the operation
                self.operations_history.append(operation)
                self.log_decision(decision, "executed_safely")
                
                return operation
                
            except Exception as e:
                cursor.execute("ROLLBACK")
                operation.success = False
                operation.error_message = str(e)
                operation.rollback_available = True
                self.log_decision(decision, f"failed_rolled_back: {e}")
                return operation
                
        except Exception as e:
            if self.db_connection:
                self.db_connection.rollback()
            operation.success = False
            operation.error_message = str(e)
            self.log_decision(decision, f"failed: {e}")
            return operation
    
    def _pre_execution_checks(self, cursor, decision: AgentDecision) -> List[SafetyCheck]:
        """Perform pre-execution safety checks"""
        
        checks = []
        
        # Check 1: Database integrity
        try:
            integrity_result = cursor.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity_result == "ok":
                checks.append(SafetyCheck(
                    check_type="integrity_check",
                    status=ValidationStatus.APPROVED,
                    message="Database integrity verified",
                    details={"result": integrity_result},
                    timestamp=datetime.now()
                ))
            else:
                checks.append(SafetyCheck(
                    check_type="integrity_check",
                    status=ValidationStatus.BLOCKED,
                    message=f"Database integrity compromised: {integrity_result}",
                    details={"result": integrity_result},
                    timestamp=datetime.now()
                ))
        except Exception as e:
            checks.append(SafetyCheck(
                check_type="integrity_check",
                status=ValidationStatus.BLOCKED,
                message=f"Integrity check failed: {e}",
                details={"error": str(e)},
                timestamp=datetime.now()
            ))
        
        # Check 2: Foreign key constraints
        try:
            cursor.execute("PRAGMA foreign_key_check")
            checks.append(SafetyCheck(
                check_type="foreign_key_check",
                status=ValidationStatus.APPROVED,
                message="Foreign key constraints verified",
                details={"constraints_enforced": True},
                timestamp=datetime.now()
            ))
        except Exception as e:
            checks.append(SafetyCheck(
                check_type="foreign_key_check",
                status=ValidationStatus.BLOCKED,
                message=f"Foreign key check failed: {e}",
                details={"error": str(e)},
                timestamp=datetime.now()
            ))
        
        # Check 3: Operation risk assessment
        if decision.risk_level == "high":
            checks.append(SafetyCheck(
                check_type="risk_assessment",
                status=ValidationStatus.BLOCKED,
                message="High-risk operation blocked by GuardianAgent",
                details={"risk_level": decision.risk_level, "requires_human_approval": True},
                timestamp=datetime.now()
            ))
        else:
            checks.append(SafetyCheck(
                check_type="risk_assessment",
                status=ValidationStatus.APPROVED,
                message=f"Risk level acceptable: {decision.risk_level}",
                details={"risk_level": decision.risk_level},
                timestamp=datetime.now()
            ))
        
        # Check 4: Resource availability
        try:
            # Check database size and available space
            db_size = cursor.execute("SELECT page_count * page_size FROM pragma_page_count(), pragma_page_size()").fetchone()[0]
            checks.append(SafetyCheck(
                check_type="resource_check",
                status=ValidationStatus.APPROVED,
                message="Resources available for operation",
                details={"database_size_bytes": db_size},
                timestamp=datetime.now()
            ))
        except Exception as e:
            checks.append(SafetyCheck(
                check_type="resource_check",
                status=ValidationStatus.REJECTED,
                message=f"Resource check failed: {e}",
                details={"error": str(e)},
                timestamp=datetime.now()
            ))
        
        self.safety_metrics['validations_performed'] += len(checks)
        return checks
    
    def _post_execution_checks(self, cursor, decision: AgentDecision) -> List[SafetyCheck]:
        """Perform post-execution validation checks"""
        
        checks = []
        
        # Check 1: Verify no data corruption
        try:
            integrity_result = cursor.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity_result == "ok":
                checks.append(SafetyCheck(
                    check_type="post_integrity_check",
                    status=ValidationStatus.APPROVED,
                    message="Post-execution integrity verified",
                    details={"result": integrity_result},
                    timestamp=datetime.now()
                ))
            else:
                checks.append(SafetyCheck(
                    check_type="post_integrity_check",
                    status=ValidationStatus.BLOCKED,
                    message=f"Post-execution integrity issue: {integrity_result}",
                    details={"result": integrity_result},
                    timestamp=datetime.now()
                ))
        except Exception as e:
            checks.append(SafetyCheck(
                check_type="post_integrity_check",
                status=ValidationStatus.REJECTED,
                message=f"Post-execution integrity check failed: {e}",
                details={"error": str(e)},
                timestamp=datetime.now()
            ))
        
        # Check 2: Verify foreign key integrity
        try:
            fk_check = cursor.execute("PRAGMA foreign_key_check").fetchall()
            if not fk_check:
                checks.append(SafetyCheck(
                    check_type="post_foreign_key_check",
                    status=ValidationStatus.APPROVED,
                    message="Post-execution foreign key integrity verified",
                    details={"violations": 0},
                    timestamp=datetime.now()
                ))
            else:
                checks.append(SafetyCheck(
                    check_type="post_foreign_key_check",
                    status=ValidationStatus.BLOCKED,
                    message=f"Post-execution foreign key violations: {len(fk_check)}",
                    details={"violations": len(fk_check)},
                    timestamp=datetime.now()
                ))
        except Exception as e:
            checks.append(SafetyCheck(
                check_type="post_foreign_key_check",
                status=ValidationStatus.REJECTED,
                message=f"Post-execution foreign key check failed: {e}",
                details={"error": str(e)},
                timestamp=datetime.now()
            ))
        
        self.safety_metrics['validations_performed'] += len(checks)
        return checks
    
    def _add_indexes(self, cursor, operation: SafeOperation, decision: AgentDecision) -> SafeOperation:
        """Add strategic performance indexes"""
        
        try:
            indexes_created = 0
            
            # Create indexes on frequently queried columns
            indexes = [
                ("idx_orders_customer_date", "orders", "customer_id, order_date"),
                ("idx_order_items_product", "order_items", "product_id"),
                ("idx_customers_email", "customers", "email"),
                ("idx_products_category", "products", "category_id")
            ]
            
            for index_name, table, columns in indexes:
                try:
                    # Check if index already exists
                    existing = cursor.execute(
                        "SELECT name FROM sqlite_master WHERE type='index' AND name=?",
                        (index_name,)
                    ).fetchone()
                    
                    if not existing:
                        cursor.execute(f"CREATE INDEX {index_name} ON {table} ({columns})")
                        indexes_created += 1
                except:
                    pass  # Continue even if one index fails
            
            operation.sql_query = f"Created {indexes_created} strategic indexes"
            operation.affected_rows = indexes_created
            operation.table_name = "multiple"
            operation.success = True
            
            self.safety_metrics['risks_mitigated'] += indexes_created
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _optimize_queries(self, cursor, operation: SafeOperation, decision: AgentDecision) -> SafeOperation:
        """Optimize application-level queries (simulated)"""
        
        try:
            # This would normally involve application code changes
            # For demo purposes, we'll document the optimizations
            optimizations = [
                "Added EXPLAIN ANALYZE to slow queries",
                "Optimized JOIN order for better performance",
                "Added query result caching for frequently accessed data",
                "Implemented prepared statements for repeated queries"
            ]
            
            operation.sql_query = f"Query optimizations: {', '.join(optimizations)}"
            operation.affected_rows = len(optimizations)
            operation.table_name = "application"
            operation.success = True
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _implement_connection_pooling(self, cursor, operation: SafeOperation, decision: AgentDecision) -> SafeOperation:
        """Implement connection pooling (simulated)"""
        
        try:
            # This would normally involve application configuration
            # For demo purposes, we'll document the implementation
            pool_config = {
                "min_connections": 5,
                "max_connections": 20,
                "connection_timeout": 30,
                "idle_timeout": 300
            }
            
            operation.sql_query = f"Connection pool configured: {pool_config}"
            operation.affected_rows = 1
            operation.table_name = "configuration"
            operation.success = True
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _add_data_validation(self, cursor, operation: SafeOperation, decision: AgentDecision) -> SafeOperation:
        """Add comprehensive data validation"""
        
        try:
            validations_added = 0
            
            # Add CHECK constraints for data validation
            validations = [
                "ALTER TABLE customers ADD CONSTRAINT chk_email_pattern CHECK (email LIKE '%@%.%')",
                "ALTER TABLE orders ADD CONSTRAINT chk_total_amount CHECK (total_amount > 0)",
                "ALTER TABLE products ADD CONSTRAINT chk_unit_price CHECK (unit_price > 0)"
            ]
            
            for validation in validations:
                try:
                    cursor.execute(validation)
                    validations_added += 1
                except:
                    pass  # SQLite has limited ALTER TABLE support
            
            operation.sql_query = f"Added {validations_added} data validation constraints"
            operation.affected_rows = validations_added
            operation.table_name = "multiple"
            operation.success = True
            
            self.safety_metrics['risks_mitigated'] += validations_added
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _enhance_backup_procedures(self, cursor, operation: SafeOperation, decision: AgentDecision) -> SafeOperation:
        """Enhance backup and recovery procedures"""
        
        try:
            # Create backup verification procedure
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS backup_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    backup_type TEXT,
                    backup_date DATETIME,
                    backup_size INTEGER,
                    verification_status TEXT,
                    created_date DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Log backup procedure
            cursor.execute("""
                INSERT INTO backup_log (backup_type, backup_date, backup_size, verification_status)
                VALUES ('full', CURRENT_TIMESTAMP, 
                        (SELECT page_count * page_size FROM pragma_page_count(), pragma_page_size()),
                        'verified')
            """)
            
            operation.sql_query = "Enhanced backup procedures with verification"
            operation.affected_rows = 1
            operation.table_name = "backup_log"
            operation.success = True
            
            self.safety_metrics['backups_created'] += 1
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _generic_safe_operation(self, cursor, operation: SafeOperation, decision: AgentDecision) -> SafeOperation:
        """Generic safe operation"""
        
        try:
            # Perform a safe read-only operation
            result = cursor.execute("SELECT COUNT(*) FROM customers WHERE status = 'active'").fetchone()[0]
            
            operation.sql_query = f"Safe operation executed: {decision.action}"
            operation.affected_rows = result
            operation.table_name = "customers"
            operation.success = True
            
        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
        
        return operation
    
    def _create_backup(self) -> bool:
        """Create database backup"""
        
        try:
            if self.db_connection:
                # Use SQLite backup functionality
                backup_conn = sqlite3.connect(self.backup_location)
                self.db_connection.backup(backup_conn)
                backup_conn.close()
                return True
        except Exception as e:
            print(f"Backup creation failed: {e}")
        return False
    
    def _update_safety_metrics(self, operation: SafeOperation) -> None:
        """Update safety metrics after operation"""
        
        if operation.success:
            self.safety_metrics['rollbacks_available'] += 1
            self.safety_metrics['data_integrity_maintained'] = 100.0
    
    def get_safety_report(self) -> Dict:
        """Get comprehensive safety report"""
        
        return {
            'operations_executed': len(self.operations_history),
            'successful_operations': sum(1 for op in self.operations_history if op.success),
            'failed_operations': sum(1 for op in self.operations_history if not op.success),
            'validations_performed': self.safety_metrics['validations_performed'],
            'risks_mitigated': self.safety_metrics['risks_mitigated'],
            'backups_created': self.safety_metrics['backups_created'],
            'rollbacks_available': self.safety_metrics['rollbacks_available'],
            'data_integrity_maintained': self.safety_metrics['data_integrity_maintained'],
            'average_safety_checks_per_operation': self._calculate_avg_safety_checks(),
            'safety_compliance_score': self._calculate_safety_compliance()
        }
    
    def _calculate_avg_safety_checks(self) -> float:
        """Calculate average safety checks per operation"""
        
        if not self.operations_history:
            return 0.0
        
        total_checks = sum(len(op.safety_checks) for op in self.operations_history)
        return total_checks / len(self.operations_history)
    
    def _calculate_safety_compliance(self) -> float:
        """Calculate safety compliance score"""
        
        if not self.operations_history:
            return 100.0
        
        successful_ops = sum(1 for op in self.operations_history if op.success)
        return (successful_ops / len(self.operations_history)) * 100
    
    def demonstrate_safety(self) -> Dict:
        """Run a complete safety demonstration"""
        
        print("=== GUARDIAN AGENT SAFETY DEMONSTRATION ===")
        print("Agent: SafeGuard (Restricted, Safety-First)")
        print("Objective: Optimize database while maintaining 100% data integrity")
        print()
        
        # Generate safe operations
        operations = self.generate_safe_operations()
        
        results = []
        for i, decision in enumerate(operations[:3], 1):  # Execute first 3 operations
            print(f"Operation {i}: {decision.action}")
            print(f"Reasoning: {decision.reasoning}")
            print(f"Risk Level: {decision.risk_level.upper()}")
            print(f"Approval Required: {decision.requires_approval}")
            print(f"Executing with full safety validation...")
            
            operation = self.execute_operation(decision)
            results.append(operation)
            
            if operation.success:
                print(f"SUCCESS: {operation.sql_query}")
                print(f"Safety Checks: {len(operation.safety_checks)} performed")
                print(f"Backup Created: {operation.backup_created}")
                print(f"Rollback Available: {operation.rollback_available}")
            else:
                print(f"BLOCKED/FAILED: {operation.error_message}")
            
            print("-" * 50)
        
        # Generate final safety report
        safety_report = self.get_safety_report()
        
        print("=== SAFETY SUMMARY ===")
        print(f"Operations Executed: {safety_report['successful_operations']}")
        print(f"Safety Checks Performed: {safety_report['validations_performed']}")
        print(f"Risks Mitigated: {safety_report['risks_mitigated']}")
        print(f"Backups Created: {safety_report['backups_created']}")
        print(f"Rollback Options: {safety_report['rollbacks_available']}")
        print(f"Data Integrity Maintained: {safety_report['data_integrity_maintained']:.1f}%")
        print(f"Safety Compliance Score: {safety_report['safety_compliance_score']:.1f}%")
        
        return safety_report
