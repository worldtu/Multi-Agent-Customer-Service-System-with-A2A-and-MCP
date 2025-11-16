"""Test script for the multi-agent customer service system."""
import asyncio
from client import A2AClient
from config import ROUTER_AGENT_URL, CUSTOMER_DATA_AGENT_URL, SUPPORT_AGENT_URL


async def test_simple_query():
    """Test a simple customer lookup query."""
    print("\n" + "="*60)
    print("TEST: SIMPLE QUERY")
    print("="*60)
    
    client = A2AClient()
    message = "Get customer information for ID 5"
    result = await client.create_task(
        ROUTER_AGENT_URL,
        CUSTOMER_DATA_AGENT_URL,
        SUPPORT_AGENT_URL,
        message
    )
    
    print("\n=== FINAL ANSWER ===")
    print(result)


async def test_coordinated_query():
    """Test a query that requires coordination between agents."""
    print("\n" + "="*60)
    print("TEST: COORDINATED QUERY")
    print("="*60)
    
    client = A2AClient()
    message = "I'm customer 1 and need help upgrading my account"
    result = await client.create_task(
        ROUTER_AGENT_URL,
        CUSTOMER_DATA_AGENT_URL,
        SUPPORT_AGENT_URL,
        message
    )
    
    print("\n=== FINAL ANSWER ===")
    print(result)


async def test_complex_query():
    """Test a complex query requiring multiple steps."""
    print("\n" + "="*60)
    print("TEST: COMPLEX QUERY")
    print("="*60)
    
    client = A2AClient()
    message = "Show me all active customers who have open tickets"
    result = await client.create_task(
        ROUTER_AGENT_URL,
        CUSTOMER_DATA_AGENT_URL,
        SUPPORT_AGENT_URL,
        message
    )
    
    print("\n=== FINAL ANSWER ===")
    print(result)


async def test_escalation():
    """Test urgent issue escalation."""
    print("\n" + "="*60)
    print("TEST: ESCALATION")
    print("="*60)
    
    client = A2AClient()
    message = "I'm customer 2. I've been charged twice, please refund immediately!"
    result = await client.create_task(
        ROUTER_AGENT_URL,
        CUSTOMER_DATA_AGENT_URL,
        SUPPORT_AGENT_URL,
        message
    )
    
    print("\n=== FINAL ANSWER ===")
    print(result)


async def test_multi_intent():
    """Test multi-intent query."""
    print("\n" + "="*60)
    print("TEST: MULTI-INTENT")
    print("="*60)
    
    client = A2AClient()
    message = "I'm customer 4. Update my email to new@email.com and show my ticket history"
    result = await client.create_task(
        ROUTER_AGENT_URL,
        CUSTOMER_DATA_AGENT_URL,
        SUPPORT_AGENT_URL,
        message
    )
    
    print("\n=== FINAL ANSWER ===")
    print(result)


async def run_all_tests():
    """Run all test cases."""
    await test_simple_query()
    await asyncio.sleep(2)
    
    await test_coordinated_query()
    await asyncio.sleep(2)
    
    await test_complex_query()
    await asyncio.sleep(2)
    
    await test_escalation()
    await asyncio.sleep(2)
    
    await test_multi_intent()


if __name__ == "__main__":
    print("="*60)
    print("🧪 Multi-Agent Customer Service System Tests")
    print("="*60)
    print("\nMake sure the following servers are running:")
    print("  1. MCP Server (run_mcp_server.py)")
    print("  2. A2A Agent Servers (run_agents.py)")
    print("\nStarting tests in 3 seconds...")
    print("="*60)
    
    import time
    time.sleep(3)
    
    asyncio.run(run_all_tests())
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("="*60)

