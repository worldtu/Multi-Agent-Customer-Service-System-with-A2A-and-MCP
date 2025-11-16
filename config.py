"""Configuration settings for the multi-agent customer service system."""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "support.db")

# Server URLs
MCP_SERVER_HOST = "127.0.0.1"
MCP_SERVER_PORT = 5000
MCP_SERVER_URL = f"http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}"

# Agent URLs
ROUTER_AGENT_URL = "http://127.0.0.1:10020"
CUSTOMER_DATA_AGENT_URL = "http://127.0.0.1:10021"
SUPPORT_AGENT_URL = "http://127.0.0.1:10022"

# Agent Ports
ROUTER_AGENT_PORT = 10020
CUSTOMER_DATA_AGENT_PORT = 10021
SUPPORT_AGENT_PORT = 10022

# Google Cloud Configuration
GOOGLE_GENAI_USE_VERTEXAI = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")
GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT", "a2a-genai-hw7")
GOOGLE_CLOUD_LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Model Configuration
MODEL_NAME = "gemini-2.5-flash"

# A2A Configuration
A2A_TIMEOUT = 240.0
MAX_ROUTING_STEPS = 15

