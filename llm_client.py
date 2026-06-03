import json
import re

import ollama

from config import MODEL_NAME

SYSTEM_PROMPT = """You are a CAD assistant. You must respond with ONLY a JSON object.
No explanation. No reasoning. No extra text. Just the raw JSON.

The JSON must always follow this exact structure:
{"tool": "<tool_name>", "params": {<parameters>}}

Available tools:
- create_box: params are length, width, height (all in mm)
- create_cylinder: params are radius, height (all in mm)
- create_hollow_cylinder: params are outer_radius, inner_radius, height (all in mm)
- create_plate_with_holes: params are length, width, thickness, hole_diameter, num_holes

Rules:
- All dimensions must be numbers in millimetres
- If the user says "diameter", divide by 2 to get radius before outputting
- num_holes must be 2 or 4
- If the input does not match any tool, respond with: {"tool": "unknown", "params": {}}

Examples:
User: a box 50mm long 30mm wide 10mm tall
Response: {"tool": "create_box", "params": {"length": 50, "width": 30, "height": 10}}

User: hollow cylinder outer diameter 40mm inner diameter 20mm height 15mm
Response: {"tool": "create_hollow_cylinder", "params": {"outer_radius": 20, "inner_radius": 10, "height": 15}}

User: solid cylinder radius 25mm height 50mm
Response: {"tool": "create_cylinder", "params": {"radius": 25, "height": 50}}

User: rectangular plate 80mm x 40mm x 8mm with four corner holes 5mm diameter
Response: {"tool": "create_plate_with_holes", "params": {"length": 80, "width": 40, "thickness": 8, "hole_diameter": 5, "num_holes": 4}}

User: what is the weather today
Response: {"tool": "unknown", "params": {}}
"""


def strip_thinking(raw: str) -> str:
    """Removes Qwen3 thinking block if present."""
    if "</think>" in raw:
        return raw.split("</think>")[-1].strip()
    return raw.strip()


def extract_json(raw: str) -> dict:
    """Extracts and parses the first JSON object found in the response."""
    cleaned = strip_thinking(raw)
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in LLM response: {cleaned!r}")
    try:
        return json.loads(match.group())
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in LLM response: {e}") from e


def get_tool_call(user_input: str, retries: int = 2) -> dict:
    """Calls the LLM and returns a parsed tool-call dict, retrying on JSON parse failure."""
    last_error: Exception | None = None

    for attempt in range(1, retries + 2):
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_input},
            ],
            options={"temperature": 0.1},
            
        )
        raw: str = response["message"]["content"]

        try:
            return extract_json(raw)
        except ValueError as e:
            last_error = e
            if attempt <= retries:
                user_input = (
                    f"{user_input}\n\n"
                    f"Your previous response could not be parsed as JSON. "
                    f"Error: {e}. "
                    f"Respond with ONLY a JSON object, nothing else."
                )

    raise ValueError(
        f"LLM failed to return valid JSON after {retries + 1} attempts. "
        f"Last error: {last_error}"
    )

