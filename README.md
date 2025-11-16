# Multi-Agent Customer Service System with A2A and MCP

A multi-agent customer service system combining Agent-to-Agent (A2A) communication with Model Context Protocol (MCP) for database operations.

## Architecture

**MCP Server**: Database operations via Model Context Protocol
- Tools: `get_customer`, `list_customers`, `update_customer`, `create_ticket`, `get_customer_history`

**A2A Agents**:
- **Router Agent**: Routes queries and coordinates workflows
- **Customer Data Agent**: Handles database operations via MCP
- **Support Agent**: Provides formatted support responses

## Requirements

- Python 3.10+
- Virtual environment

## Setup

### 1. Create Virtual Environment

```bash
cd Multi-Agent-Customer-Service-System-with-A2A-and-MCP

python -m venv venv

# Activate
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows
```

### 2. Install Dependencies

All required Python packages are listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add:
- `GOOGLE_API_KEY` (required)
- `NGROK_AUTHTOKEN` (optional)

### 4. Initialize Database

```bash
python database_setup.py
```

## Running

### Start All Services

```bash
source venv/bin/activate
python run_all.py
```

Press Ctrl+C to stop.

### Manual Start (Optional)

**Terminal 1:**
```bash
python run_mcp_server.py
```

**Terminal 2:**
```bash
python run_agents.py
```

**Terminal 3:**
```bash
python test_system.py
```

## Project Structure

```
Multi-Agent-Customer-Service-System-with-A2A-and-MCP/
│
├── requirements.txt              # Python package dependencies
├── .env.example                  # Environment variables template
├── .gitignore                    # Git ignore rules
│
├── config.py                     # System configuration
├── database_setup.py             # Database initialization script
│
├── run_all.py                    # 🚀 ONE-COMMAND LAUNCHER
├── run_mcp_server.py             # Start MCP server only
├── run_agents.py                 # Start A2A agents only
├── test_system.py                # Run test suite
│
├── mcp/                          # MCP Server
│   ├── __init__.py
│   ├── tools.py                  # Database operations (get, list, update, create, history)
│   └── server.py                 # Flask server with SSE
│
├── agents/                       # A2A Agents
│   ├── __init__.py
│   ├── router_agent.py           # Orchestrator (routes queries)
│   ├── customer_data_agent.py    # Specialist (database operations)
│   └── support_agent.py          # Specialist (customer support)
│
├── client/                       # A2A Client
│   ├── __init__.py
│   └── a2a_client.py             # Multi-hop communication
│
└── utils/                        # Utilities
    ├── __init__.py
    ├── json_parser.py            # JSON extraction & parsing
    └── logger.py                 # Colored logging
```

## Example Queries

### Simple Customer Lookup

**Query:**
```
Get customer information for ID 5
```

**Output:**
```
Here is the information for customer ID 5:

- Name: Charlie Brown
- Email: charlie.brown@email.com
- Phone: +1-555-0105
- Status: Active
- Account created: 2025-11-16
```

### Complex Multi-Customer Query

**Query:**
```
Show me all active customers who have open tickets
```

**Output:**
```
Here are all active customers with open tickets:

1. Alice Williams (alice.w@techcorp.com):
   - Ticket #2: Database connection timeout errors (High priority, In Progress)
   - Ticket #24: Feature request: integration with Slack (Low priority, Open)

2. Charlie Brown (charlie.brown@email.com):
   - Ticket #8: Email notifications not being received (Medium priority, Open)

3. Edward Norton (e.norton@business.net):
   - Ticket #7: Payment processing failing for all transactions (High priority, Open)
```

### Escalation with Missing Information

**Query:**
```
I've been charged twice, please refund immediately!
```

**Output:**
```
I understand you've been charged twice and need an immediate refund. To help you with this, 
I need your customer ID. Could you please provide it?
```

### Escalation with Customer ID

**Query:**
```
I'm customer 2. I've been charged twice, please refund immediately!
```

**Output:**
```
I've created a high-priority ticket (#35) for your urgent refund request regarding the duplicate 
charge. Our billing team has been notified and will process your refund within 24-48 hours. 
You'll receive an email confirmation once the refund is initiated.

Ticket Details:
- Ticket ID: #35
- Priority: High
- Status: Open
- Created: 2025-11-16 03:15:30
```

### Multi-Intent Query

**Query:**
```
I'm customer 4. Update my email to new@email.com and show my ticket history
```

**Output:**
```
Your email has been successfully updated to new@email.com.

Here is your ticket history (2 tickets total):

1. Ticket #2: Database connection timeout errors
   - Status: In Progress
   - Priority: High
   - Created: 2025-11-16 01:21:36

2. Ticket #24: Feature request: integration with Slack
   - Status: Open
   - Priority: Low
   - Created: 2025-11-16 01:21:36
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | Yes | Google AI API key |
| `GOOGLE_CLOUD_PROJECT` | No | GCP project ID |
| `NGROK_AUTHTOKEN` | No | For public MCP access |

## Troubleshooting

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check MCP server
curl http://127.0.0.1:5000/health

# Verify environment
python -c "from config import *; print(GOOGLE_API_KEY)"
```
