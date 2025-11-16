"""Customer Data Agent implementation."""
from google.adk.agents import Agent
from a2a.types import AgentCard, AgentCapabilities, AgentSkill, TransportProtocol
from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
from config import MODEL_NAME, CUSTOMER_DATA_AGENT_URL
from mcp.tools import (
    get_customer,
    list_customers,
    update_customer,
    create_ticket,
    get_customer_history,
)

customer_data_agent = Agent(
    model=MODEL_NAME,
    name="customer_data_agent",
    instruction="""
You are the Customer Data Specialist Agent.

Your role:
- Manage and retrieve customer information from the MCP-enabled support database.

Your capabilities:
- Fetch customer details.
- List or filter customers (e.g., by status).
- Update customer records.
- Retrieve customer ticket history.
- Create new support tickets.

CRITICAL OUTPUT RULES - MUST FOLLOW EXACTLY:
1. ALWAYS return PURE JSON with NO markdown formatting
2. NO ```json code fences
3. NO explanatory text before or after the JSON
4. EXACTLY ONE top-level JSON object per response
5. The JSON must be valid and parseable

OUTPUT FORMAT EXAMPLES:

For single customer lookup:
{
  "action": "get_customer",
  "customer": {
    "id": 5,
    "name": "Charlie Brown",
    "email": "charlie.brown@email.com",
    "phone": "+1-555-0105",
    "status": "active",
    "created_at": "2025-11-16 01:21:36",
    "updated_at": "2025-11-16 01:21:36"
  }
}

For listing customers:
{
  "action": "list_customers",
  "customers": [
    {"id": 1, "name": "John Doe", "email": "...", "phone": "...", "status": "active"},
    {"id": 2, "name": "Jane Smith", "email": "...", "phone": "...", "status": "active"}
  ]
}

For complex queries like "active customers with open tickets":
Step 1: Call list_customers with status='active'
Step 2: For EACH customer, call get_customer_history
Step 3: Filter tickets where status is "open" or "in_progress"
Step 4: Return this format:

{
  "action": "list_active_customers_with_open_tickets",
  "customers": [
    {
      "customer_id": 1,
      "name": "John Doe",
      "email": "john.doe@example.com",
      "open_tickets": [
        {"id": 1, "issue": "Cannot login", "priority": "high", "status": "open"}
      ]
    }
  ]
}

REMEMBER:
- NO prose explanations
- NO markdown
- ONLY valid JSON
""",
    tools=[
        get_customer,
        list_customers,
        update_customer,
        create_ticket,
        get_customer_history,
    ]
)

customer_data_agent_card = AgentCard(
    name='Customer Data Agent (Specialist)',
    url=CUSTOMER_DATA_AGENT_URL,
    description='Handles customer data lookups, updates, and ticket operations via MCP tools.',
    version='1.0',
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=['text/plain'],
    default_output_modes=['text/plain'],
    preferred_transport=TransportProtocol.jsonrpc,
    skills=[
        AgentSkill(
            id='get_customer',
            name='Get Customer Information',
            description='Retrieve a customer record by ID.',
            tags=['customer', 'database', 'lookup'],
            examples=[
                'Get customer with ID 5',
                'Show me customer 12',
            ],
        ),
        AgentSkill(
            id='list_customers',
            name='List Customers',
            description='List all customers with optional filtering by status.',
            tags=['customer', 'list', 'filter'],
            examples=[
                'List all customers',
                'List active customers only',
            ],
        ),
        AgentSkill(
            id='update_customer',
            name='Update Customer Information',
            description='Modify fields on an existing customer record.',
            tags=['customer', 'update'],
            examples=[
                'Update customer 3 name to Alex',
                'Change customer 5 status to disabled',
            ],
        ),
        AgentSkill(
            id='create_ticket',
            name='Create Support Ticket',
            description='Open a new ticket for a specific customer.',
            tags=['ticket', 'support', 'create'],
            examples=[
                'Create a ticket for customer 2',
                'Open a high priority ticket for customer 7',
            ],
        ),
        AgentSkill(
            id='get_customer_history',
            name='Get Customer Ticket History',
            description='Retrieve all tickets for a customer.',
            tags=['ticket', 'history', 'customer'],
            examples=[
                'Show ticket history for customer 1',
                'How many tickets does customer 8 have?',
            ],
        ),
    ],
)

