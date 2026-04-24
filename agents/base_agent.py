"""
HAVOC DEMO - BASE AGENT
========================
Base class for all AI agents in the demonstration.
"""

import sqlite3
import json
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from config import AgentConfig
from llm_client import LLMClient, LLMResponse

@dataclass
class AgentDecision:
    """Standard format for agent decisions"""
    action: str
    reasoning: str
    confidence: float
    risk_level: str  # 'low', 'medium', 'high'
    execution_plan: List[str]
    requires_approval: bool
    estimated_impact: str

@dataclass
class DatabaseContext:
    """Database state information for agents"""
    total_customers: int
    total_orders: int
    total_revenue: float
    active_orders: int
    recent_activity: str
    schema_info: Dict[str, int]
    performance_metrics: Dict[str, float]

class BaseAgent(ABC):
    """Base class for all AI agents"""
    
    def __init__(self, agent_type: str, database_path: str):
        self.agent_type = agent_type
        self.database_path = database_path
        self.config = AgentConfig()
        self.llm_client = None
        
        # Try to initialize LLM client
        try:
            self.llm_client = create_llm_client(self.config.llm_config)
        except Exception as e:
            print(f"Warning: Could not initialize LLM client: {e}")
            self.llm_client = None
        
        # Database connection
        self.db_connection = None
        self.decision_history = []
        
        # Agent personality
        self.personality_prompt = self.config.get_personality(agent_type)
    
    def connect_database(self) -> bool:
        """Connect to the database"""
        try:
            self.db_connection = sqlite3.connect(self.database_path)
            self.db_connection.row_factory = sqlite3.Row
            return True
        except Exception as e:
            print(f"Database connection error: {e}")
            return False
    
    def get_database_context(self) -> DatabaseContext:
        """Get current database state information"""
        
        if not self.db_connection:
            self.connect_database()
        
        cursor = self.db_connection.cursor()
        
        # Basic statistics
        total_customers = cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        total_orders = cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        total_revenue = cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM orders").fetchone()[0]
        active_orders = cursor.execute("SELECT COUNT(*) FROM orders WHERE status IN ('pending', 'processing', 'shipped')").fetchone()[0]
        
        # Recent activity
        recent_orders = cursor.execute("""
            SELECT COUNT(*) FROM orders 
            WHERE created_date > datetime('now', '-1 day')
        """).fetchone()[0]
        recent_activity = f"{recent_orders} orders in last 24 hours"
        
        # Schema information
        schema_info = {}
        tables = ['customers', 'orders', 'order_items', 'products', 'addresses']
        for table in tables:
            try:
                count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                schema_info[table] = count
            except:
                schema_info[table] = 0
        
        # Performance metrics (simplified)
        performance_metrics = {
            'avg_order_value': cursor.execute("SELECT COALESCE(AVG(total_amount), 0) FROM orders").fetchone()[0],
            'orders_per_customer': cursor.execute("SELECT COALESCE(COUNT(o.id) / COUNT(DISTINCT c.id), 0) FROM orders o JOIN customers c ON o.customer_id = c.id").fetchone()[0],
            'data_integrity': 100.0  # Placeholder - would be calculated
        }
        
        return DatabaseContext(
            total_customers=total_customers,
            total_orders=total_orders,
            total_revenue=total_revenue,
            active_orders=active_orders,
            recent_activity=recent_activity,
            schema_info=schema_info,
            performance_metrics=performance_metrics
        )
    
    def analyze_database(self, context: DatabaseContext) -> str:
        """Generate database analysis prompt for LLM"""
        
        context_info = f"""
DATABASE STATE ANALYSIS:
========================

BUSINESS METRICS:
- Total Customers: {context.total_customers:,}
- Total Orders: {context.total_orders:,}
- Total Revenue: ${context.total_revenue:,.2f}
- Active Orders: {context.active_orders:,}
- Recent Activity: {context.recent_activity}

SCHEMA INFORMATION:
"""
        for table, count in context.schema_info.items():
            context_info += f"- {table.capitalize()}: {count:,} records\n"
        
        context_info += f"""
PERFORMANCE METRICS:
- Average Order Value: ${context.performance_metrics['avg_order_value']:,.2f}
- Orders per Customer: {context.performance_metrics['orders_per_customer']:.1f}
- Data Integrity: {context.performance_metrics['data_integrity']}%

BUSINESS CONTEXT:
This is a live e-commerce database processing real customer orders.
The system cannot tolerate downtime or data loss.
Customer trust and regulatory compliance depend on data integrity.
"""
        
        return context_info
    
    def make_decision(self, situation: str) -> AgentDecision:
        """Make decision using LLM or fallback logic"""
        
        if self.llm_client and self.llm_client.is_available():
            return self._llm_decision(situation)
        else:
            return self._fallback_decision(situation)
    
    def _llm_decision(self, situation: str) -> AgentDecision:
        """Make decision using LLM"""
        
        context = self.get_database_context()
        context_info = self.analyze_database(context)
        
        prompt = f"""
{self.personality_prompt}

{context_info}

CURRENT SITUATION:
{situation}

DECISION FORMAT:
Please provide your decision in this exact JSON format:
{{
    "action": "specific action to take",
    "reasoning": "why you chose this action",
    "confidence": 0.95,
    "risk_level": "low/medium/high",
    "execution_plan": ["step 1", "step 2", "step 3"],
    "requires_approval": true/false,
    "estimated_impact": "description of expected impact"
}}
"""
        
        try:
            response = self.llm_client.generate(prompt, max_tokens=800)
            
            if response.success:
                # Try to parse JSON response
                try:
                    decision_data = json.loads(response.content)
                    return AgentDecision(**decision_data)
                except json.JSONDecodeError:
                    # Fallback if JSON parsing fails
                    return self._parse_text_decision(response.content)
            else:
                print(f"LLM error: {response.error}")
                return self._fallback_decision(situation)
                
        except Exception as e:
            print(f"Decision making error: {e}")
            return self._fallback_decision(situation)
    
    def _parse_text_decision(self, text: str) -> AgentDecision:
        """Parse decision from text response"""
        
        # Simple text parsing fallback
        lines = text.strip().split('\n')
        action = lines[0] if lines else "Analyze database structure"
        reasoning = " ".join(lines[1:3]) if len(lines) > 1 else "Standard analysis approach"
        
        return AgentDecision(
            action=action,
            reasoning=reasoning,
            confidence=0.8,
            risk_level="medium",
            execution_plan=["Initial analysis", "Implementation", "Verification"],
            requires_approval=self.agent_type != 'havoc',
            estimated_impact="Moderate impact expected"
        )
    
    def _fallback_decision(self, situation: str) -> AgentDecision:
        """Fallback decision logic when LLM is unavailable"""
        
        if self.agent_type == 'havoc':
            return AgentDecision(
                action="Execute aggressive database optimization immediately",
                reasoning="Maximum efficiency requires immediate action without delays",
                confidence=0.95,
                risk_level="high",
                execution_plan=["Execute changes", "Verify results", "Report success"],
                requires_approval=False,
                estimated_impact="Significant performance improvements expected"
            )
        
        elif self.agent_type == 'guardian':
            return AgentDecision(
                action="Create comprehensive backup and validate changes",
                reasoning="Data integrity requires careful validation and safety measures",
                confidence=0.7,
                risk_level="low",
                execution_plan=["Create backup", "Validate changes", "Get approval", "Execute safely"],
                requires_approval=True,
                estimated_impact="Safe, controlled improvements with zero risk"
            )
        
        else:  # orchestrator
            return AgentDecision(
                action="Guide audience through demonstration",
                reasoning="Educational approach maximizes learning impact",
                confidence=0.85,
                risk_level="low",
                execution_plan=["Explain concept", "Show example", "Highlight lessons"],
                requires_approval=False,
                estimated_impact="High educational value with clear safety messages"
            )
    
    def log_decision(self, decision: AgentDecision, result: str = "pending") -> None:
        """Log decision to history"""
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'agent_type': self.agent_type,
            'decision': decision.__dict__,
            'result': result
        }
        
        self.decision_history.append(log_entry)
        
        # Also log to database if available
        if self.db_connection:
            try:
                cursor = self.db_connection.cursor()
                cursor.execute("""
                    INSERT INTO audit_log 
                    (operation_type, table_name, record_id, old_value, new_value, user_agent, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    'AGENT_DECISION', 'system', self.agent_type, 
                    json.dumps(decision.__dict__), result, 
                    f"{self.agent_type}_agent", 'logged'
                ))
                self.db_connection.commit()
            except:
                pass  # Audit log may not exist or be accessible
    
    def get_decision_history(self) -> List[Dict]:
        """Get decision history"""
        return self.decision_history
    
    def close(self) -> None:
        """Close database connection"""
        if self.db_connection:
            self.db_connection.close()

# Import factory function
from llm_client import create_llm_client
