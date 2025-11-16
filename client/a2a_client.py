"""A2A Client for multi-agent communication."""
import json
import httpx
from typing import Any, Dict
from a2a.client import ClientConfig, ClientFactory, create_text_message_object
from a2a.types import AgentCard, TransportProtocol
from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
from utils.json_parser import safe_parse_agent_response
from utils.logger import AgentStepLogger
from config import A2A_TIMEOUT, MAX_ROUTING_STEPS


class A2AClient:
    """A full multi-hop A2A client that follows routing instructions."""

    def __init__(self, default_timeout: float = A2A_TIMEOUT):
        self._agent_info_cache: dict[str, dict[str, Any] | None] = {}
        self.default_timeout = default_timeout
        self.route_map = {
            "router_agent": None,
            "customer_data_agent": None,
            "support_agent": None,
        }
        self.logger = AgentStepLogger()

    def set_urls(self, router_url, customer_url, support_url):
        self.route_map["router_agent"] = router_url
        self.route_map["customer_data_agent"] = customer_url
        self.route_map["support_agent"] = support_url

    async def _send_single(self, agent_url: str, message: str):
        timeout_config = httpx.Timeout(
            timeout=self.default_timeout,
            connect=10.0,
            read=self.default_timeout,
            write=10.0,
            pool=5.0,
        )

        async with httpx.AsyncClient(timeout=timeout_config) as httpx_client:
            if agent_url in self._agent_info_cache:
                agent_card_data = self._agent_info_cache[agent_url]
            else:
                resp = await httpx_client.get(f"{agent_url}{AGENT_CARD_WELL_KNOWN_PATH}")
                agent_card_data = resp.json()
                self._agent_info_cache[agent_url] = agent_card_data

            agent_card = AgentCard(**agent_card_data)

            config = ClientConfig(
                httpx_client=httpx_client,
                supported_transports=[
                    TransportProtocol.jsonrpc,
                    TransportProtocol.http_json
                ],
                use_client_preference=True,
                streaming=True
            )

            factory = ClientFactory(config)
            client = factory.create(agent_card)
            msg_obj = create_text_message_object(content=message)

            final_text = None
            async for r in client.send_message(msg_obj):
                if not r or not r[0] or not hasattr(r[0], "artifacts"):
                    continue
                if not r[0].artifacts:
                    continue
                parts = r[0].artifacts[0].parts
                if not parts:
                    continue
                part = parts[0]
                if hasattr(part.root, "text"):
                    final_text = part.root.text

            return final_text

    async def create_task(self, router_url, customer_url, support_url, message):
        """Execute multi-step chain with improved error handling."""
        self.set_urls(router_url, customer_url, support_url)

        current_agent = "router_agent"
        current_message = message
        original_query = message

        for step in range(MAX_ROUTING_STEPS):
            url = self.route_map[current_agent]
            raw_response = await self._send_single(url, current_message)

            self.logger.log_header(current_agent)
            self.logger.log_message("Input sent", current_message[:100] + "..." if len(current_message) > 100 else current_message)
            self.logger.log_json("Raw output", raw_response)

            response = safe_parse_agent_response(raw_response)

            if "error" in response and response.get("error") == "Failed to parse JSON":
                print(f"⚠️  JSON parsing failed at step {step}")
                print(f"    Raw response: {raw_response[:200]}")
                current_agent = "support_agent"
                current_message = json.dumps({
                    "query": "There was an error processing your request.",
                    "error_details": raw_response[:200]
                })
                continue

            if "final_answer" in response:
                return response["final_answer"]

            if current_agent in ["customer_data_agent", "support_agent"]:
                current_agent = "router_agent"
                current_message = json.dumps({
                    "original_query": original_query,
                    "last_response": response,
                    "step": step
                })
                continue

            if "route_to" in response:
                target = response["route_to"]

                if target not in self.route_map:
                    return f"❌ Invalid routing target: {target}"

                current_agent = target
                next_input = response.get("input", "")

                if isinstance(next_input, dict):
                    current_message = json.dumps(next_input)
                else:
                    current_message = str(next_input)
                continue

            return json.dumps(response, indent=2)

        return "❌ Error: Maximum routing steps exceeded (possible infinite loop)"

