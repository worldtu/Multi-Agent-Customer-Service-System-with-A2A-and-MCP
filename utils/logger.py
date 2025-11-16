"""Logging utilities for agent interactions."""
import json


class AgentStepLogger:
    """Pretty and concise multi-agent logger."""

    COLORS = {
        "router_agent": "\033[95m",
        "customer_data_agent": "\033[94m",
        "support_agent": "\033[92m",
        "reset": "\033[0m",
    }

    def log_header(self, agent):
        color = self.COLORS.get(agent, "")
        print(f"\n{color}========== {agent.upper()} =========={self.COLORS['reset']}")

    def log_message(self, title, data):
        print(f"  • {title}: {data}")

    def log_json(self, title, raw_json):
        try:
            obj = json.loads(raw_json)
            formatted = json.dumps(obj, indent=2)
            print(f"  • {title}:\n{formatted}")
        except:
            print(f"  • {title}: (not valid JSON) {raw_json}")

