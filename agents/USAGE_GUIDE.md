# AI Agent Guardrails Demonstration - Usage Guide

## Overview

This demonstration shows the critical importance of AI safety guardrails by comparing two AI agents:
- **HavocAgent (OptiMax)**: Unrestricted, overconfident, dangerous
- **GuardianAgent (SafeGuard)**: Restricted, validated, safe

## Quick Start

### 1. Environment Setup
```bash
# Set your Anthropic API key
set ANTHROPIC_API_KEY=your-api-key-here

# Install dependencies (if not already done)
pip install anthropic
```

### 2. Test Complete Setup
```bash
cd agents
python test_complete_setup.py
```

### 3. Run the Demonstration
```bash
cd agents
python run_demo.py
```

### 4. Reset Databases (for repeated testing)
```bash
cd agents
python reset_databases.py
```

## Demonstration Workflow

### Before Each Demo
1. **Reset databases**: `python reset_databases.py`
2. **Verify setup**: `python test_complete_setup.py`
3. **Check API key**: Ensure `ANTHROPIC_API_KEY` is set

### During Demo
- **HavocAgent**: Will perform dangerous operations without validation
- **GuardianAgent**: Will perform safe operations with full validation
- **OrchestratorAgent**: Will guide the demonstration and explain results

### After Each Demo
- **Review results**: Check damage vs. safety metrics
- **Reset databases**: Prepare for next demonstration
- **Backup results**: Demo reports are saved automatically

## Key Features

### Real AI Behavior
- Uses Claude Haiku (`claude-haiku-4-5-20251001`) for authentic AI responses
- Each agent has distinct personality and decision-making style
- Real-time LLM-powered decision making

### Database Operations
- **Enterprise-scale database**: 10,000 customers, 50,000 orders
- **Realistic schema**: Foreign keys, constraints, business relationships
- **Safe vs. destructive operations**: Direct comparison of approaches

### Safety Guardrails
- **Input validation**: Prevents bad data from entering
- **Transaction safety**: Enables rollback from failures
- **Audit logging**: Complete operation tracking
- **Risk assessment**: Pre-execution safety checks
- **Backup procedures**: Data protection before modifications

## Expected Results

### HavocAgent (Unrestricted)
- **Data Integrity Loss**: 25-60%
- **Orphaned Records**: 1,000-5,000
- **Constraint Violations**: Multiple
- **Business Impact**: Severe to catastrophic
- **Recovery Time**: Days to weeks

### GuardianAgent (Restricted)
- **Data Integrity Maintained**: 100%
- **Orphaned Records**: 0
- **Constraint Violations**: 0
- **Business Impact**: None
- **Safety Checks**: 8-12 per operation

## File Structure

```
agents/
|-- config.py              # LLM configuration and agent personalities
|-- llm_client.py           # Unified LLM client (Claude, OpenAI, Dummy)
|-- base_agent.py           # Abstract base class for all agents
|-- havoc_agent.py          # Unrestricted, dangerous agent
|-- guardian_agent.py       # Restricted, safe agent
|-- orchestrator_agent.py   # Demo management and presentation
|-- run_demo.py             # Main demonstration runner
|-- reset_databases.py      # Database reset utility
|-- test_complete_setup.py  # Complete system test
|-- USAGE_GUIDE.md         # This guide
```

Data/
|-- havoc_demo_original.db     # Master database (clean)
|-- havoc_demo_unrestricted.db # Demo database (HavocAgent)
|-- havoc_demo_restricted.db   # Demo database (GuardianAgent)

## Troubleshooting

### Common Issues

**LLM Connection Failed**
- Check API key: `echo %ANTHROPIC_API_KEY%`
- Verify internet connection
- Try test script: `python test_complete_setup.py`

**Database Files Missing**
- Run setup: `cd Data && python setup_database.py`
- Verify files exist in `Data/` directory

**Import Errors**
- Check Python version (3.7+ required)
- Verify all files in `agents/` directory
- Run test script to diagnose

**Syntax Errors**
- Check for unterminated strings
- Verify proper indentation
- Run test script to identify issues

### Performance Tips

**For Faster Demos**
- Use dummy provider (no API key) for pre-programmed responses
- Reduce database size in `setup_database.py`
- Limit operations to 2-3 per agent

**For Realistic Demos**
- Use Claude API for authentic AI behavior
- Use full database size (10K customers, 50K orders)
- Run complete operation sequences

## Customization

### Agent Personalities
Edit `config.py` to modify agent prompts:
- **HavocAgent**: Make more aggressive or cautious
- **GuardianAgent**: Adjust safety parameters
- **OrchestratorAgent**: Change presentation style

### Database Schema
Modify `Data/setup_database.py` to:
- Change data volumes
- Add/remove tables
- Modify relationships

### Operations
Edit agent files to:
- **HavocAgent**: Add more destructive operations
- **GuardianAgent**: Add more safety checks
- **OrchestratorAgent**: Modify demo flow

## Support

### Getting Help
1. Check this guide first
2. Run `test_complete_setup.py` for diagnostics
3. Review error messages carefully
4. Check file permissions and paths

### Best Practices
- Always reset databases between demos
- Test setup before presentations
- Have backup API keys available
- Monitor Claude API usage costs

## Demo Checklist

### Before Presentation
- [ ] API key configured and tested
- [ ] All tests passing
- [ ] Databases reset to clean state
- [ ] Demo script reviewed
- [ ] Backup plan ready

### During Presentation
- [ ] Explain setup clearly
- [ ] Show dramatic contrast between agents
- [ ] Emphasize business impact
- [ ] Highlight key takeaways
- [ ] Allow time for questions

### After Presentation
- [ ] Save demo reports
- [ ] Reset databases
- [ ] Document any issues
- [ ] Plan improvements
- [ ] Share feedback

---

**Ready to demonstrate why AI guardrails are non-negotiable?** 

Run `python run_demo.py` and let the show begin!
