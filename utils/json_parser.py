"""JSON parsing utilities for handling agent responses."""
import json
import re


def extract_and_clean_json(text: str) -> str:
    """
    Robustly extract JSON from agent responses.
    Handles markdown fences, extra whitespace, and nested braces.
    """
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    text = re.sub(r'^(Here is|Here\'s|The output is|Output:)\s*', '', text, flags=re.IGNORECASE)

    start = text.find('{')
    if start == -1:
        return text.strip()

    brace_count = 0
    for i in range(start, len(text)):
        if text[i] == '{':
            brace_count += 1
        elif text[i] == '}':
            brace_count -= 1
            if brace_count == 0:
                json_str = text[start:i+1]
                try:
                    json.loads(json_str)
                    return json_str
                except:
                    pass

    return text[start:].strip()


def safe_parse_agent_response(raw_text: str) -> dict:
    """
    Parse agent response with robust error handling.
    Returns a dict even if parsing fails.
    """
    try:
        return json.loads(raw_text)
    except:
        pass

    try:
        cleaned = extract_and_clean_json(raw_text)
        return json.loads(cleaned)
    except:
        pass

    return {
        "error": "Failed to parse JSON",
        "raw_response": raw_text[:200],
        "route_to": "support_agent",
        "input": {
            "query": "There was an error processing your request. Please try rephrasing.",
            "error": True
        }
    }

