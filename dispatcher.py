import cadquery as cq

from tools import (
    create_box,
    create_cylinder,
    create_hollow_cylinder,
    create_plate_with_holes,
)

TOOL_MAP: dict = {
    "create_box": create_box,
    "create_cylinder": create_cylinder,
    "create_hollow_cylinder": create_hollow_cylinder,
    "create_plate_with_holes": create_plate_with_holes,
}


def dispatch(tool_call: dict) -> cq.Workplane:
    """Executes the CadQuery tool specified in the tool call dict."""
    tool_name: str = tool_call.get("tool", "")
    params: dict = tool_call.get("params", {})

    if tool_name == "unknown":
        raise ValueError(
            "Input did not match any known tool. "
            "Try describing a box, cylinder, hollow cylinder, or plate with holes."
        )

    if tool_name not in TOOL_MAP:
        raise ValueError(
            f"Unsupported tool: '{tool_name}'. "
            f"Available tools: {list(TOOL_MAP.keys())}"
        )

    try:
        return TOOL_MAP[tool_name](**params)
    except TypeError as e:
        raise ValueError(
            f"Wrong parameters for tool '{tool_name}': {e}"
        ) from e

