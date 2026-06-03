import os
import cadquery as cq
from config import OUTPUT_DIR
from dispatcher import dispatch
from llm_client import get_tool_call


def run_pipeline(user_input: str, output_name: str = "output") -> dict:
    """Runs the full pipeline: LLM → CadQuery → file export. Raises ValueError on failure."""
    # Input validation
    if not user_input or not user_input.strip():
        raise ValueError("Input cannot be empty.")

    if len(user_input.strip()) < 5:
        raise ValueError("Input is too short. Please describe a shape in more detail.")

    if len(user_input.strip()) > 500:
        raise ValueError("Input is too long. Please keep your description under 500 characters.")

    # Sanitise output name
    safe_name = "".join(c for c in output_name if c.isalnum() or c in "-_")
    if not safe_name:
        safe_name = "output"

    # Step 1 — LLM tool call
    tool_call = get_tool_call(user_input)

    if tool_call.get("tool") == "unknown":
        raise ValueError(
            "Input did not match any known tool. "
            "Try describing a box, cylinder, hollow cylinder, or plate with holes."
        )

    # Step 2 — execute geometry
    result = dispatch(tool_call)
    
    # Geometry validation
    if not result.val().isValid():
        raise ValueError(
            "Generated geometry is invalid. "
            "This may be caused by conflicting dimensions "
            "(e.g. inner radius larger than outer radius)."
        )
    
    # Step 3 — save files
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    step_path = os.path.join(OUTPUT_DIR, f"{safe_name}.step")
    stl_path  = os.path.join(OUTPUT_DIR, f"{safe_name}.stl")
    svg_path  = os.path.join(OUTPUT_DIR, f"{safe_name}.svg")

    cq.exporters.export(result, step_path)
    cq.exporters.export(result, stl_path)
    cq.exporters.export(result, svg_path)

    # Step 4 — multiview
    view_paths = export_multiview(result, os.path.join(OUTPUT_DIR, safe_name))

    return {
        "tool_name": tool_call["tool"],
        "params":    tool_call["params"],
        "step_path": step_path,
        "stl_path":  stl_path,
        "svg_path":  svg_path,
        "view_paths": view_paths
    }


def export_multiview(result: cq.Workplane, base_path: str) -> dict[str, str]:
    """Exports front, top and side SVG projections."""
    views = {
        "front": {"width": 400, "height": 300, "projectionDir": (0, -1, 0)},
        "top":   {"width": 400, "height": 300, "projectionDir": (0, 0, 1)},
        "side":  {"width": 400, "height": 300, "projectionDir": (1, 0, 0)},
    }
    paths: dict[str, str] = {}
    for view_name, opts in views.items():
        path = f"{base_path}_{view_name}.svg"
        cq.exporters.export(
            result,
            path,
            opt=opts,
        )
        paths[view_name] = path
    return paths
