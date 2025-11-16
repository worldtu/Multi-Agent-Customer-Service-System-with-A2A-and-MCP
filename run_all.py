"""Unified launcher for the entire multi-agent customer service system.

This script starts all services in the correct order:
1. MCP Server
2. A2A Agent Servers (Router, Customer Data, Support)

Usage:
    python run_all.py
"""
import asyncio
import sys
import os
import time
import threading
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import nest_asyncio
import uvicorn
from flask import Flask
from termcolor import colored

from google.adk.runners import Runner
from google.adk.artifacts import InMemoryArtifactService
from google.adk.sessions import InMemorySessionService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.a2a.executor.a2a_agent_executor import A2aAgentExecutor, A2aAgentExecutorConfig
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

from mcp.server import app as mcp_app
from agents import (
    router_agent,
    router_agent_card,
    customer_data_agent,
    customer_data_agent_card,
    support_agent,
    support_agent_card,
)
from config import (
    MCP_SERVER_HOST,
    MCP_SERVER_PORT,
    ROUTER_AGENT_PORT,
    CUSTOMER_DATA_AGENT_PORT,
    SUPPORT_AGENT_PORT,
    ROUTER_AGENT_URL,
    CUSTOMER_DATA_AGENT_URL,
    SUPPORT_AGENT_URL,
    GOOGLE_GENAI_USE_VERTEXAI,
    GOOGLE_CLOUD_PROJECT,
    GOOGLE_CLOUD_LOCATION,
    GOOGLE_API_KEY,
)

# Configure environment
os.environ['GOOGLE_GENAI_USE_VERTEXAI'] = GOOGLE_GENAI_USE_VERTEXAI
os.environ['GOOGLE_CLOUD_PROJECT'] = GOOGLE_CLOUD_PROJECT
os.environ['GOOGLE_CLOUD_LOCATION'] = GOOGLE_CLOUD_LOCATION
if GOOGLE_API_KEY:
    os.environ['GOOGLE_API_KEY'] = GOOGLE_API_KEY

# Apply nest_asyncio
nest_asyncio.apply()

# Compatibility patch for google-adk==1.9.0 with a2a-sdk==0.3.0
from a2a.client import client as real_client_module
from a2a.client.card_resolver import A2ACardResolver

class PatchedClientModule:
    def __init__(self, real_module) -> None:
        for attr in dir(real_module):
            if not attr.startswith('_'):
                setattr(self, attr, getattr(real_module, attr))
        self.A2ACardResolver = A2ACardResolver

patched_module = PatchedClientModule(real_client_module)
sys.modules['a2a.client.client'] = patched_module


# =============================================================================
# MCP SERVER
# =============================================================================

def run_mcp_server():
    """Run MCP server in background thread."""
    mcp_app.run(
        host=MCP_SERVER_HOST,
        port=MCP_SERVER_PORT,
        debug=False,
        use_reloader=False
    )


# =============================================================================
# A2A AGENTS
# =============================================================================

def create_agent_a2a_server(agent, agent_card):
    """Create an A2A server for any ADK agent."""
    runner = Runner(
        app_name=agent.name,
        agent=agent,
        artifact_service=InMemoryArtifactService(),
        session_service=InMemorySessionService(),
        memory_service=InMemoryMemoryService(),
    )

    config = A2aAgentExecutorConfig()
    executor = A2aAgentExecutor(runner=runner, config=config)

    request_handler = DefaultRequestHandler(
        agent_executor=executor,
        task_store=InMemoryTaskStore(),
    )

    return A2AStarletteApplication(
        agent_card=agent_card, http_handler=request_handler
    )


async def run_agent_server(agent, agent_card, port) -> None:
    """Run a single agent server."""
    app = create_agent_a2a_server(agent, agent_card)

    config = uvicorn.Config(
        app.build(),
        host='127.0.0.1',
        port=port,
        log_level='error',
        loop='none',
    )

    server = uvicorn.Server(config)
    await server.serve()


async def start_all_agents():
    """Start all agent servers."""
    tasks = [
        asyncio.create_task(
            run_agent_server(router_agent, router_agent_card, ROUTER_AGENT_PORT)
        ),
        asyncio.create_task(
            run_agent_server(customer_data_agent, customer_data_agent_card, CUSTOMER_DATA_AGENT_PORT)
        ),
        asyncio.create_task(
            run_agent_server(support_agent, support_agent_card, SUPPORT_AGENT_PORT)
        ),
    ]

    await asyncio.sleep(3)

    try:
        await asyncio.gather(*tasks)
    except KeyboardInterrupt:
        pass


def run_agents_background():
    """Run agents in a background thread."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(start_all_agents())


# =============================================================================
# HEALTH CHECKS
# =============================================================================

def check_mcp_server():
    """Check if MCP server is healthy."""
    import requests
    try:
        response = requests.get(f"http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def check_agent_server(url):
    """Check if an agent server is healthy."""
    import httpx
    from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
    try:
        with httpx.Client(timeout=2) as client:
            response = client.get(f"{url}{AGENT_CARD_WELL_KNOWN_PATH}")
            return response.status_code == 200
    except:
        return False


def wait_for_services(max_wait=30):
    """Wait for all services to be ready."""
    start_time = time.time()
    services = {
        "MCP Server": lambda: check_mcp_server(),
        "Router Agent": lambda: check_agent_server(ROUTER_AGENT_URL),
        "Customer Data Agent": lambda: check_agent_server(CUSTOMER_DATA_AGENT_URL),
        "Support Agent": lambda: check_agent_server(SUPPORT_AGENT_URL),
    }
    
    ready = {name: False for name in services}
    
    while time.time() - start_time < max_wait:
        all_ready = True
        for name, check_func in services.items():
            if not ready[name]:
                if check_func():
                    ready[name] = True
                else:
                    all_ready = False
        
        if all_ready:
            print(colored("✅ All services ready", "green"))
            return True
        
        time.sleep(1)
    
    print(colored("⚠️  Timeout waiting for services:", "yellow"))
    for name, status in ready.items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {name}")
    
    return False


# =============================================================================
# MAIN
# =============================================================================

def print_service_info():
    """Print service information."""
    print(colored("\n📍 Services:", "cyan"))
    print(f"  MCP Server:    http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}")
    print(f"  Router Agent:  {ROUTER_AGENT_URL}")
    print(f"  Customer Data: {CUSTOMER_DATA_AGENT_URL}")
    print(f"  Support Agent: {SUPPORT_AGENT_URL}")


def main():
    """Main entry point."""
    print(colored("🚀 Starting services...", "cyan"))
    
    # Start MCP server in background
    mcp_thread = threading.Thread(target=run_mcp_server, daemon=True)
    mcp_thread.start()
    time.sleep(3)
    
    # Start agent servers in background
    agents_thread = threading.Thread(target=run_agents_background, daemon=True)
    agents_thread.start()
    time.sleep(3)
    
    # Wait for all services to be ready
    if not wait_for_services():
        print(colored("❌ Failed to start services", "red"))
        sys.exit(1)
    
    print_service_info()
    print(colored("\n✅ System running. Press Ctrl+C to stop.\n", "green"))
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(colored("\n🛑 Shutting down...", "yellow"))


if __name__ == "__main__":
    main()

