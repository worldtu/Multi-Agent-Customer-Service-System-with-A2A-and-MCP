"""MCP (Model Context Protocol) server implementation."""

from .tools import (
    get_customer,
    list_customers,
    update_customer,
    create_ticket,
    get_customer_history,
)
from .server import app, MCP_TOOLS

__all__ = [
    "get_customer",
    "list_customers",
    "update_customer",
    "create_ticket",
    "get_customer_history",
    "app",
    "MCP_TOOLS",
]

