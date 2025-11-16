"""Script to run the MCP server."""
import os
from mcp.server import app
from config import MCP_SERVER_HOST, MCP_SERVER_PORT

if __name__ == "__main__":
    print("="*60)
    print("🚀 Starting MCP Server")
    print("="*60)
    print(f"Host: {MCP_SERVER_HOST}")
    print(f"Port: {MCP_SERVER_PORT}")
    print(f"Endpoints:")
    print(f"  - MCP: http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}/mcp")
    print(f"  - Health: http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}/health")
    print("="*60)
    
    app.run(
        host=MCP_SERVER_HOST,
        port=MCP_SERVER_PORT,
        debug=False
    )

