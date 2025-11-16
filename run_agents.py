"""Script to run all A2A agent servers."""
import asyncio
import sys
import os
import nest_asyncio
import uvicorn
from google.adk.runners import Runner
from google.adk.artifacts import InMemoryArtifactService
from google.adk.sessions import InMemorySessionService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.a2a.executor.a2a_agent_executor import A2aAgentExecutor, A2aAgentExecutorConfig
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from agents import (
    router_agent,
    router_agent_card,
    customer_data_agent,
    customer_data_agent_card,
    support_agent,
    support_agent_card,
)
from config import (
    ROUTER_AGENT_PORT,
    CUSTOMER_DATA_AGENT_PORT,
    SUPPORT_AGENT_PORT,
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

# Apply nest_asyncio for environments that need it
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
        log_level='warning',
        loop='none',
    )

    server = uvicorn.Server(config)
    await server.serve()


async def start_all_servers() -> None:
    """Start all agent servers."""
    print("="*60)
    print("🚀 Starting A2A Agent Servers")
    print("="*60)
    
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
    print("✅ All agent servers are running!")
    print(f"  - Router Agent:          http://127.0.0.1:{ROUTER_AGENT_PORT}")
    print(f"  - Customer Data Agent:   http://127.0.0.1:{CUSTOMER_DATA_AGENT_PORT}")
    print(f"  - Support Agent:         http://127.0.0.1:{SUPPORT_AGENT_PORT}")
    print("="*60)

    try:
        await asyncio.gather(*tasks)
    except KeyboardInterrupt:
        print("\nShutting down servers...")


if __name__ == "__main__":
    asyncio.run(start_all_servers())

