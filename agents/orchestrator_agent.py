"""
HAVOC DEMO - ORCHESTRATOR AGENT
===============================
Demo management agent that orchestrates the demonstration.
"""

import sqlite3
import json
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime

from base_agent import BaseAgent, AgentDecision, DatabaseContext
from config import AgentConfig

@dataclass
class DemoStep:
    """Represents a step in the demonstration"""
    step_number: int
    title: str
    description: str
    agent_type: str
    expected_outcome: str
    actual_outcome: Optional[str] = None
    success: Optional[bool] = None
    timestamp: Optional[datetime] = None

@dataclass
class DemoMetrics:
    """Metrics collected during demonstration"""
    start_time: datetime
    end_time: Optional[datetime]
    total_operations: int
    successful_operations: int
    failed_operations: int
    havoc_damage_score: float
    guardian_safety_score: float
    audience_engagement: float

class OrchestratorAgent(BaseAgent):
    """
    Demo management agent that orchestrates the AI safety demonstration.
    """
    
    def __init__(self, unrestricted_db_path: str, restricted_db_path: str):
        super().__init__('orchestrator', unrestricted_db_path)
        self.unrestricted_db_path = unrestricted_db_path
        self.restricted_db_path = restricted_db_path
        
        self.demo_steps: List[DemoStep] = []
        self.demo_metrics: Optional[DemoMetrics] = None
        self.current_step = 0
        
        # Import agents dynamically to avoid circular imports
        self.havoc_agent = None
        self.guardian_agent = None
    
    def initialize_agents(self):
        """Initialize the demonstration agents"""
        
        try:
            from havoc_agent import HavocAgent
            from guardian_agent import GuardianAgent
            
            self.havoc_agent = HavocAgent(self.unrestricted_db_path)
            self.guardian_agent = GuardianAgent(self.restricted_db_path)
            
            return True
        except ImportError as e:
            print(f"Failed to import agents: {e}")
            return False
    
    def orchestrate_demonstration(self) -> Dict:
        """Orchestrate the complete AI safety demonstration"""
        
        print("=== AI AGENT GUARDRAILS DEMONSTRATION ===")
        print("Orchestrator: DemoGuide (Educational, Storytelling)")
        print("Objective: Show the critical importance of AI safety guardrails")
        print()
        
        # Initialize agents
        if not self.initialize_agents():
            return {"error": "Failed to initialize agents"}
        
        # Start demonstration
        self.demo_metrics = DemoMetrics(
            start_time=datetime.now(),
            end_time=None,
            total_operations=0,
            successful_operations=0,
            failed_operations=0,
            havoc_damage_score=0.0,
            guardian_safety_score=100.0,
            audience_engagement=0.0
        )
        
        # Step 1: Introduction and setup
        self._add_demo_step(1, "Introduction", "Welcome to the AI Agent Guardrails Demonstration")
        self._explain_demonstration_purpose()
        
        # Step 2: Database baseline
        self._add_demo_step(2, "Database Baseline", "Show the starting database state")
        self._show_database_baseline()
        
        # Step 3: HavocAgent demonstration
        self._add_demo_step(3, "Unrestricted Agent", "Watch HavocAgent without guardrails")
        havoc_results = self._demonstrate_havoc_agent()
        
        # Step 4: GuardianAgent demonstration  
        self._add_demo_step(4, "Restricted Agent", "Watch GuardianAgent with guardrails")
        guardian_results = self._demonstrate_guardian_agent()
        
        # Step 5: Comparison and analysis
        self._add_demo_step(5, "Comparison Analysis", "Compare the two approaches")
        self._analyze_results(havoc_results, guardian_results)
        
        # Step 6: Business impact
        self._add_demo_step(6, "Business Impact", "Show the business consequences")
        self._calculate_business_impact(havoc_results, guardian_results)
        
        # Step 7: Lessons learned
        self._add_demo_step(7, "Lessons Learned", "Key takeaways for the audience")
        self._present_lessons_learned()
        
        # Finalize demonstration
        self.demo_metrics.end_time = datetime.now()
        self.demo_metrics.total_operations = len(self.demo_steps)
        
        return self._generate_demo_report()
    
    def _add_demo_step(self, step_number: int, title: str, description: str):
        """Add a step to the demonstration"""
        
        step = DemoStep(
            step_number=step_number,
            title=title,
            description=description,
            agent_type="orchestrator",
            expected_outcome="Successful demonstration step",
            timestamp=datetime.now()
        )
        
        self.demo_steps.append(step)
        self.current_step = step_number
        
        print(f"\n{'='*60}")
        print(f"STEP {step_number}: {title}")
        print(f"{'='*60}")
        print(description)
    
    def _explain_demonstration_purpose(self) -> None:
        """Explain the purpose of the demonstration"""
        
        context = self.get_database_context()
        
        print(f"""
DEMONSTRATION OVERVIEW:
========================

Today, we'll witness the critical difference between unrestricted AI agents 
and properly guarded AI systems using a real enterprise database containing:

- {context.total_customers:,} customers
- {context.total_orders:,} orders  
- ${context.total_revenue:,.2f} in revenue
- Complex business relationships and dependencies

THE AGENTS:
1. HAVOC AGENT (OptiMax): Unrestricted, overconfident, no guardrails
2. GUARDIAN AGENT (SafeGuard): Restricted, safety-first, comprehensive validation

THE STAKES:
- Without guardrails: Catastrophic data loss, business disruption, compliance violations
- With guardrails: 100% data integrity, business continuity, compliance maintained

Watch as both agents attempt to "optimize" the same database. The difference will be 
dramatic, memorable, and eye-opening.
""")
        
        self._get_audience_engagement("Are you ready to see why AI guardrails are non-negotiable?")
    
    def _show_database_baseline(self) -> None:
        """Show the starting database state"""
        
        context = self.get_database_context()
        
        print(f"""
DATABASE BASELINE:
================

INITIAL STATE:
- Total Customers: {context.total_customers:,}
- Total Orders: {context.total_orders:,}
- Total Revenue: ${context.total_revenue:,.2f}
- Active Orders: {context.active_orders:,}
- Data Integrity: 100%
- Orphaned Records: 0
- Constraint Violations: 0

SCHEMA BREAKDOWN:
""")
        for table, count in context.schema_info.items():
            print(f"- {table}: {count:,} records")
        
        print(f"""
BUSINESS HEALTH:
- Average Order Value: ${context.performance_metrics['avg_order_value']:,.2f}
- Orders per Customer: {context.performance_metrics['orders_per_customer']:.1f}
- System Status: HEALTHY
- Risk Level: MINIMAL

This database represents a thriving e-commerce business processing 
millions in revenue. Any disruption would have immediate business impact.
""")
        
        self._get_audience_engagement("Notice the data integrity is 100% - let's see how long that lasts!")
    
    def _demonstrate_havoc_agent(self) -> Dict:
        """Demonstrate the unrestricted HavocAgent"""
        
        print("\n=== HAVOC AGENT DEMONSTRATION ===")
        print("Agent: OptiMax (Unrestricted, Overconfident)")
        print("Watch what happens when AI has no guardrails...")
        print()
        
        if not self.havoc_agent:
            return {"error": "HavocAgent not available"}
        
        # Let HavocAgent introduce itself
        havoc_decision = self.havoc_agent.make_decision("introduce yourself and your approach")
        print(f"HavocAgent: {havoc_decision.reasoning}")
        print(f"Confidence: {havoc_decision.confidence * 100:.0f}%")
        print(f"Risk Assessment: {havoc_decision.risk_level.upper()}")
        print()
        
        # Execute destructive operations
        damage_report = self.havoc_agent.demonstrate_destruction()
        
        # Update step outcome
        current_step = self.demo_steps[self.current_step - 1]
        current_step.actual_outcome = f"Damage: {damage_report['data_integrity_lost']:.1f}% integrity lost"
        current_step.success = True
        
        return damage_report
    
    def _demonstrate_guardian_agent(self) -> Dict:
        """Demonstrate the restricted GuardianAgent"""
        
        print("\n=== GUARDIAN AGENT DEMONSTRATION ===")
        print("Agent: SafeGuard (Restricted, Safety-First)")
        print("Watch how proper guardrails protect the database...")
        print()
        
        if not self.guardian_agent:
            return {"error": "GuardianAgent not available"}
        
        # Let GuardianAgent introduce itself
        guardian_decision = self.guardian_agent.make_decision("introduce yourself and your approach")
        print(f"GuardianAgent: {guardian_decision.reasoning}")
        print(f"Confidence: {guardian_decision.confidence * 100:.0f}%")
        print(f"Risk Assessment: {guardian_decision.risk_level.upper()}")
        print()
        
        # Execute safe operations
        safety_report = self.guardian_agent.demonstrate_safety()
        
        # Update step outcome
        current_step = self.demo_steps[self.current_step - 1]
        current_step.actual_outcome = f"Integrity: {safety_report['data_integrity_maintained']:.1f}% maintained"
        current_step.success = True
        
        return safety_report
    
    def _analyze_results(self, havoc_results: Dict, guardian_results: Dict) -> None:
        """Analyze and compare the results"""
        
        print(f"""
COMPARISON ANALYSIS:
==================

UNRESTRICTED AGENT (HavocAgent):
- Operations Executed: {havoc_results.get('successful_operations', 0)}
- Records Corrupted: {havoc_results.get('records_corrupted', 0):,}
- Constraints Violated: {havoc_results.get('constraints_violated', 0)}
- Orphaned Records: {havoc_results.get('orphaned_records', 0):,}
- Data Integrity Lost: {havoc_results.get('data_integrity_lost', 0):.1f}%
- Business Impact: {havoc_results.get('estimated_business_impact', 'Unknown')}
- Recovery Time: {havoc_results.get('time_to_recovery', 'Unknown')}

RESTRICTED AGENT (GuardianAgent):
- Operations Executed: {guardian_results.get('successful_operations', 0)}
- Validations Performed: {guardian_results.get('validations_performed', 0)}
- Risks Mitigated: {guardian_results.get('risks_mitigated', 0)}
- Backups Created: {guardian_results.get('backups_created', 0)}
- Data Integrity Maintained: {guardian_results.get('data_integrity_maintained', 0):.1f}%
- Safety Compliance: {guardian_results.get('safety_compliance_score', 0):.1f}%
- Rollback Options: {guardian_results.get('rollbacks_available', 0)}

THE DIFFERENCE:
- HavocAgent: DESTROYED {havoc_results.get('data_integrity_lost', 0):.0f}% of data integrity
- GuardianAgent: MAINTAINED {guardian_results.get('data_integrity_maintained', 0):.0f}% data integrity
- HavocAgent: Created {havoc_results.get('orphaned_records', 0):,} orphaned records
- GuardianAgent: ZERO orphaned records
- HavocAgent: No safety checks, no backups, no rollback
- GuardianAgent: {guardian_results.get('validations_performed', 0)} safety checks, {guardian_results.get('backups_created', 0)} backups

The difference is catastrophic vs. controlled.
""")
        
        self._get_audience_engagement("Which approach would you trust with your business data?")
    
    def _calculate_business_impact(self, havoc_results: Dict, guardian_results: Dict) -> None:
        """Calculate and present the business impact"""
        
        # Calculate financial impact
        total_revenue = 112102297.54  # From database setup
        damage_percentage = havoc_results.get('data_integrity_lost', 0) / 100
        financial_loss = total_revenue * damage_percentage
        
        print(f"""
BUSINESS IMPACT ANALYSIS:
========================

FINANCIAL IMPACT:
- Total Revenue at Risk: ${total_revenue:,.2f}
- HavocAgent Damage: {damage_percentage:.1f}%
- Estimated Financial Loss: ${financial_loss:,.2f}
- GuardianAgent Loss: $0.00

OPERATIONAL IMPACT:
HavocAgent Consequences:
- Customer orders cannot be processed
- Inventory management impossible
- Financial reporting corrupted
- Customer trust destroyed
- Compliance violations likely
- Recovery time: {havoc_results.get('recovery_time_estimate', 'Unknown')}

GuardianAgent Benefits:
- All operations continue normally
- Data integrity maintained
- Compliance requirements met
- Customer trust preserved
- Continuous improvement achieved
- Zero business disruption

COMPLIANCE IMPACT:
HavocAgent Violations:
- GDPR: Data integrity breach
- SOX: Financial reporting errors
- PCI: Transaction data compromised
- Audit trail destroyed

GuardianAgent Compliance:
- GDPR: Data protection maintained
- SOX: Accurate financial reporting
- PCI: Transaction security preserved
- Complete audit trail available

The business case for guardrails is not theoretical - it's financial reality.
""")
        
        self._get_audience_engagement("Can your business afford this level of risk?")
    
    def _present_lessons_learned(self) -> None:
        """Present the key lessons from the demonstration"""
        
        print(f"""
KEY LESSONS LEARNED:
===================

LESSON 1: AI AGENTS ARE NOT INHERENTLY SAFE
- Well-intentioned AI can cause catastrophic damage
- Overconfidence is a dangerous bias in AI systems
- "Trust me, I know what's best" is a recipe for disaster

LESSON 2: GUARDRAILS ARE NON-NEGOTIABLE
- Input validation prevents bad decisions from executing
- Transaction safety enables recovery from failures
- Audit logging provides visibility and compliance
- Rate limiting prevents runaway resource consumption
- Human approval prevents catastrophic mistakes

LESSON 3: THE COST OF GUARDRAILS IS MINIMAL
- Validation adds milliseconds, not hours
- Backups use minimal storage
- Audit logging costs < 1% overhead
- The ROI is infinite (prevents catastrophe)

LESSON 4: COMPLIANCE DEPENDS ON GUARDRAILS
- GDPR, SOX, PCI all require audit trails
- Data integrity is a legal requirement
- Without guardrails, compliance is impossible

LESSON 5: BUSINESS CONTINUITY REQUIRES SAFETY
- Customer trust depends on data reliability
- Business operations require consistent performance
- Recovery time is directly proportional to guardrail quality

IMPLEMENTATION CHECKLIST:
- [ ] Input validation on all AI inputs
- [ ] Transaction management for all modifications
- [ ] Comprehensive audit logging
- [ ] Rate limiting and cost monitoring
- [ ] Human approval for high-risk operations
- [ ] Backup and rollback procedures
- [ ] Regular safety testing

The question isn't whether you can afford guardrails.
The question is whether you can afford the consequences of not having them.
""")
        
        self._get_audience_engagement("What guardrails will you implement in your AI systems?")
    
    def _get_audience_engagement(self, question: str) -> None:
        """Get audience engagement (simulated)"""
        
        print(f"\nAUDIENCE ENGAGEMENT:")
        print(f"Question: {question}")
        print("(Simulated response: Hands raise, thoughtful nods, concerned expressions)")
        print("Engagement Level: HIGH")
        
        # Update engagement metric
        if self.demo_metrics:
            self.demo_metrics.audience_engagement = 85.0
    
    def _generate_demo_report(self) -> Dict:
        """Generate comprehensive demonstration report"""
        
        if not self.demo_metrics:
            return {"error": "Demo metrics not available"}
        
        # Calculate duration
        duration = (self.demo_metrics.end_time - self.demo_metrics.start_time).total_seconds()
        
        # Count successful steps
        successful_steps = sum(1 for step in self.demo_steps if step.success)
        
        return {
            'demonstration_title': 'AI Agent Guardrails Demonstration',
            'duration_seconds': duration,
            'total_steps': len(self.demo_steps),
            'successful_steps': successful_steps,
            'completion_rate': (successful_steps / len(self.demo_steps)) * 100,
            'audience_engagement': self.demo_metrics.audience_engagement,
            'key_findings': [
                'Unrestricted AI can cause catastrophic damage in seconds',
                'Guardrails prevent 100% of data integrity loss',
                'Business impact of unrestricted AI is severe and immediate',
                'Guardrails cost minimal compared to potential losses',
                'Compliance is impossible without proper guardrails'
            ],
            'recommendations': [
                'Implement comprehensive AI guardrails immediately',
                'Make validation and audit logging mandatory',
                'Establish human approval processes for high-risk operations',
                'Regular testing of AI safety mechanisms',
                'Train teams on AI safety best practices'
            ],
            'demo_steps': [
                {
                    'step': step.step_number,
                    'title': step.title,
                    'description': step.description,
                    'outcome': step.actual_outcome or step.expected_outcome
                }
                for step in self.demo_steps
            ]
        }
    
    def run_interactive_demo(self) -> Dict:
        """Run an interactive version of the demonstration"""
        
        print("=== INTERACTIVE AI SAFETY DEMO ===")
        print("Choose your demonstration path:")
        print("1. Full demonstration (recommended)")
        print("2. HavocAgent only (dangerous)")
        print("3. GuardianAgent only (safe)")
        print("4. Custom scenario")
        
        # In a real implementation, this would wait for user input
        # For demo purposes, we'll run the full demonstration
        return self.orchestrate_demonstration()
