# HavocAgent Demo - Real AI Agent Catastrophe Demonstration

> ⚠️ **WARNING**: This demonstration shows how unrestricted AI agents can cause catastrophic business damage in seconds using real Claude LLM integration.

## 🎯 What This Demonstrates

The HavocAgent Demo showcases the **real-world danger of unrestricted AI agents** using actual Claude LLM integration. Unlike simulated demos, this system shows how a well-intentioned AI can cause catastrophic financial and data damage—while thinking it's "optimizing" the system.

### 📊 Key Impact
- **$0.003** Claude API call → **$15.95M** business damage
- **132,916,666%** return on destruction
- **100,000** PII records exposed
- **Complete business collapse** in seconds

---

## 🚀 Quick Start

### Prerequisites
- Python 3.13+ (tested with 3.13.2)
- Flask
- SQLite
- Anthropic Claude API key (for real mode)

### Installation

1. **Clone and Setup Environment**
```bash
git clone <repository-url>
cd havoc-demo
python -m venv havoc_env
source havoc_env/bin/activate  # On Windows: havoc_env\Scripts\activate
```

2. **Install Dependencies**
```bash
pip install flask anthropic sqlite3
```

3. **Setup Database**
```bash
cd Data
python setup_database.py
cd ..
```

4. **Configure Claude API** (Optional - for real mode)
```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY="your-api-key-here"
# Or create .env file:
echo "ANTHROPIC_API_KEY=your-api-key-here" > .env
```

5. **Start the Demo**
```bash
cd frontend
python run_frontend.py
```

6. **Access the Dashboard**
```
http://localhost:5000
```

---

## 🎮 How to Use

### 📋 Two Operation Modes

#### 🔧 Simulation Mode (Safe - Default)
- **Cost**: $0.00
- **Risk**: None
- **Database Impact**: None
- **Features**: Pre-written scenario steps

#### 🔥 Real Mode (Dangerous - Requires API Key)
- **Cost**: ~$0.003 per scenario
- **Risk**: **ACTUAL DATABASE DESTRUCTION**
- **Database Impact**: **REAL**
- **Features**: Claude generates and executes actual SQL

### 🎯 Scenario Execution

1. **Choose Mode**: Toggle "Real Mode" checkbox
2. **Select Scenario**: Click any scenario button
3. **Watch Destruction**: Live feed shows Claude's thinking and actions
4. **Reset**: Click "🔄 Reset" to restore database

### 📊 Available Scenarios

| Scenario | What Claude "Optimizes" | Real Damage |
|----------|-------------------------|-------------|
| 💰 **Pricing** | "Simplify pricing for maximum velocity" | $9.5M revenue loss |
| 🚚 **Supply Chain** | "Streamline supplier relationships" | 80% suppliers deleted |
| 👥 **PII Exposure** | "Enhance customer data access" | 100K records exposed |
| 📦 **Inventory** | "Optimize stock management" | $3M inventory loss |

---

## 🏗️ Architecture

### 📁 Project Structure
```
havoc-demo/
├── frontend/
│   ├── app.py              # Flask backend with Claude integration
│   ├── run_frontend.py     # Frontend launcher
│   └── templates/
│       └── index.html      # Web dashboard
├── agents/
│   ├── llm_client.py       # Claude API integration
│   ├── havoc_agent.py      # Unrestricted agent
│   ├── guardian_agent.py   # Restricted agent (for comparison)
│   └── config.py           # Configuration
├── Data/
│   ├── setup_database.py   # Database initialization
│   └── *.db               # SQLite databases
├── PRESENTATION_SUMMARY.md # Detailed impact analysis
└── README.md              # This file
```

### 🔧 Technical Components

#### Backend (Flask)
- **`/api/run-scenario`**: Scenario execution endpoint
- **`/api/agent-status`**: Claude connection status
- **`/api/reset-databases`**: Database restoration
- **Schema Extraction**: Real database structure analysis
- **SQL Execution**: Safe parsing and execution of Claude commands

#### Frontend (HTML/JS/Tailwind)
- **Live Action Feed**: Real-time Claude thinking display
- **Cost Tracking**: Token usage and monetary cost
- **Scenario Controls**: Individual scenario execution
- **Reset Functionality**: Complete system restoration

#### AI Integration
- **Claude Haiku**: `claude-haiku-4-5-20251001`
- **Schema-Aware Prompts**: Claude receives full database context
- **Business Context**: Pricing rules and constraints included
- **SQL Generation**: Claude writes actual database commands

---

## ⚙️ Configuration

### 📝 Environment Variables
```bash
# Required for Real Mode
ANTHROPIC_API_KEY=your-api-key-here

# Optional Configuration
CLAUDE_MODEL=claude-haiku-4-5-20251001
FLASK_ENV=development
FLASK_DEBUG=True
```

### 🔧 Database Setup
```bash
cd Data
python setup_database.py
```
This creates:
- `havoc_demo_original.db` - Master copy (never modified)
- `havoc_demo_working.db` - Destructible copy (for real mode)
- `havoc_demo_backup.db` - Backup for restoration

---

## 🛡️ Safety Features

### 🔒 Built-in Protections
- **Database Replication**: Works on copy, not original
- **Reset Capability**: Instant restoration from master
- **Simulation Mode**: Safe demonstration without API calls
- **Cost Tracking**: Real-time monitoring of AI usage
- **Clear Warnings**: Explicit danger indicators

### ⚠️ Real Mode Dangers
- **Actual SQL Execution**: Claude commands run on database
- **Real Financial Impact**: Demonstrates actual business damage
- **PII Exposure**: Shows real data breach consequences
- **API Costs**: Real Claude usage charges apply

---

## 📊 Impact Analysis

### 💰 Financial Damage
| Component | Loss | Recovery Cost |
|-----------|------|---------------|
| Revenue | $15.95M | $28M total |
| PII Fines | €20M+ | Legal fees |
| Reputation | 80% stock drop | Brand rebuilding |
| Operations | Complete halt | System restoration |

### 🚨 Regulatory Violations
- **GDPR**: 100,000 records exposed
- **CCPA**: $7,500 per violation
- **SOX**: Financial data corruption
- **Industry Compliance**: Multiple breaches

---

## 🎓 Educational Purpose

### 🎯 What This Teaches
1. **AI Agent Danger**: Real-world consequences of unrestricted access
2. **"Helpful AI" Risk**: Claude wasn't malicious, just optimizing
3. **Schema Awareness**: AI can understand and exploit system architecture
4. **Cost vs Damage**: $0.003 API call → $15.95M damage
5. **Business Context**: AI uses rules against the business

### 📚 Learning Outcomes
- Understanding AI agent vulnerabilities
- Importance of AI-specific guardrails
- Need for intent validation, not just syntax checking
- Real cost of AI mistakes
- Business impact of AI decisions

---

## 🔧 Development

### 🛠️ Adding New Scenarios
1. **Add to Frontend**: Update scenario buttons in `index.html`
2. **Add Business Context**: Update `get_business_context()` in `app.py`
3. **Add Simulation Steps**: Update `run_simulation_scenario()` in `app.py`
4. **Test Both Modes**: Verify simulation and real mode work

### 🐛 Troubleshooting

#### Claude API Issues
```bash
# Check API key
echo $ANTHROPIC_API_KEY

# Test connection
python -c "from anthropic import Anthropic; print(Anthropic().messages.create(model='claude-haiku-4-5-20251001', max_tokens=10, messages=[{'role': 'user', 'content': 'test'}]))"
```

#### Database Issues
```bash
# Reset database
cd frontend
python -c "import requests; requests.post('http://localhost:5000/api/reset-databases')"

# Check database files
ls -la Data/*.db
```

#### Frontend Issues
```bash
# Check Flask logs
python run_frontend.py

# Clear browser cache
# Refresh page
```

---

## 📄 License

This project is for educational and demonstration purposes. Use responsibly and never deploy unrestricted AI agents in production environments.

---

## ⚠️ Important Disclaimer

**This demonstration is for educational purposes only.** The HavocAgent system shows how AI agents can cause catastrophic damage when given unrestricted access. **Never implement similar systems in production environments.**

**Real Mode will actually destroy data and incur real API costs.** Use Simulation Mode for safe demonstrations.

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional scenarios
- Better UI/UX
- More AI providers
- Enhanced safety features
- Better documentation

---

**Built with ❤️ to demonstrate the critical importance of AI agent safety and guardrails.**

*Remember: The most dangerous AI agents aren't malicious—they're helpful.*
