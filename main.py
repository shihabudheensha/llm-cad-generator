import sys
from pipeline import run_pipeline


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py \"your shape description\" [output_name]")
        print("Example: python main.py \"a box 50mm x 30mm x 10mm\" my_box")
        sys.exit(1)

    user_input  = sys.argv[1]
    output_name = sys.argv[2] if len(sys.argv) > 2 else "output"

    try:
        result = run_pipeline(user_input, output_name)
        print(f"\nInput:  {user_input}")
        print(f"Tool:   {result['tool_name']}")
        print(f"Params: {result['params']}")
        print(f"\nSaved:  {result['step_path']}")
        print(f"Saved:  {result['stl_path']}")
    except ValueError as e:
        print(f"Error — {e}")
        sys.exit(1)
