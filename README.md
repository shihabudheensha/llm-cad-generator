# LLM-Driven Parametric CAD Generator

A fully offline prototype that converts natural language descriptions into
parametric CAD files using a local LLM (Ollama + qwen3:4b) and CadQuery.
Built for the UST Automotive Data Science Internship — Problem 2.

---

## What I Built

**Option A: Natural language → CadQuery geometry via LLM tool calling.**

The user describes a shape in plain English through a Streamlit web UI or
the command line. The system sends that description to a locally running LLM
which selects the correct parametric tool and extracts dimensions. CadQuery
executes the tool and produces a validated 3D geometry exported as STEP and
STL files. The result is shown in an interactive 3D viewer with multi-view
2D projections and direct download buttons.

The entire pipeline runs **fully offline** — no internet connection, no API
keys required at inference time.

---

## Architecture

```
User input (text)
      │
      ▼
llm_client.py ── Ollama (qwen3:4b) ── JSON tool call extraction
      │
      ▼
dispatcher.py ── maps tool name → CadQuery function
      │
      ▼
tools.py ── executes CadQuery geometry
      │
      ▼
pipeline.py ── geometry validation → saves STEP + STL + SVG views
      │
      ▼
app.py ── Streamlit UI
         ├── interactive 3D viewer
         ├── multi-view 2D projections (front / top / side)
         └── STEP + STL download buttons
```

**MCP simulation note:** Full MCP protocol is not implemented. Tool calling
is simulated by injecting tool signatures into the LLM system prompt and
parsing the JSON response. This demonstrates the core concept with
significantly less infrastructure than a real MCP server.

---

## Supported Shapes

| Tool | Parameters |
|---|---|
| `create_box` | `length`, `width`, `height` (mm) |
| `create_cylinder` | `radius`, `height` (mm) |
| `create_hollow_cylinder` | `outer_radius`, `inner_radius`, `height` (mm) |
| `create_plate_with_holes` | `length`, `width`, `thickness`, `hole_diameter`, `num_holes` |

---

## Assumptions

1. LLM is `qwen3:4b` via Ollama — fully offline, no API key required
2. All dimensions are in millimetres unless the user specifies otherwise
3. If the user says "diameter", the system converts to radius by dividing by 2
4. Object set is limited to 4 primitive shapes — sufficient to demonstrate
   the full pipeline end-to-end
5. `num_holes` is limited to 2 or 4 — corner hole logic assumes even
   distribution
6. MCP is simulated via JSON tool dispatch, not a real MCP server
7. Geometry is validated using CadQuery's built-in `.isValid()` check before
   saving
8. Inference takes approximately 15–20 seconds on a CPU-only machine
   (Intel i5-1035G1, 8GB RAM)

---

## Requirements

- [Miniconda](https://docs.conda.io/en/latest/miniconda.html)
- [Ollama](https://ollama.com/download)
- ~8 GB RAM
- ~3 GB disk space for the model

---

## How to Run

### Step 1 — Pull the LLM model

```bash
ollama pull qwen3:4b
```

### Step 2 — Create the conda environment

```bash
conda env create -f environment.yml
conda activate cad-gen
```

### Step 3 — Install pip dependencies

```bash
pip install -r requirements.txt
```

### Step 4a — Launch the Streamlit UI (recommended)

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

### Step 4b — Run via command line

```bash
python main.py "describe your shape here" output_name
```

**Example:**

```bash
python main.py "a hollow cylinder outer diameter 40mm inner diameter 20mm height 15mm" my_part
```

Output files saved to:

```
outputs/my_part.step
outputs/my_part.stl
```

---

## Example Runs

### Example 1 — Hollow cylindrical spacer

**Input:**

```
a hollow cylindrical spacer with outer diameter 40mm inner diameter 20mm and height 15mm
```

**Tool called:** `create_hollow_cylinder`
**Parameters:** `outer_radius: 20, inner_radius: 10, height: 15`
**Output files:** `examples/example1.step`, `examples/example1.stl`

![Example 1](examples/example1_screenshot.png)

---

### Example 2 — Rectangular base plate with corner holes

**Input:**

```
a rectangular base plate of length 80mm width 40mm and thickness 8mm with four corner holes of diameter 5mm
```

**Tool called:** `create_plate_with_holes`
**Parameters:** `length: 80, width: 40, thickness: 8, hole_diameter: 5, num_holes: 4`
**Output files:** `examples/example2.step`, `examples/example2.stl`

![Example 2](examples/example2_screenshot.png)

---

### Example 3 — Solid cylinder

**Input:**

```
a solid cylinder with radius 25mm and height 50mm
```

**Tool called:** `create_cylinder`
**Parameters:** `radius: 25, height: 50`
**Output files:** `examples/example3.step`, `examples/example3.stl`

![Example 3](examples/example3_screenshot.png)

---

### Out-of-scope rejection

**Input:**

```
navigate to the nearest petrol station
```

**Result:** Rejected — system responds with:
`"Input did not match any known tool. Try describing a box, cylinder, hollow cylinder, or plate with holes."`

![OOS Example](examples/example_oos_screenshot.png)

---

## What Works

- All 4 parametric tools produce correct geometry from natural language input
- Diameter-to-radius conversion handled automatically by the LLM prompt
- Out-of-scope inputs rejected with a clear, user-friendly message
- LLM retries up to 2 times if JSON parsing fails, with error context fed back
- Geometry validated with CadQuery `.isValid()` before saving — invalid shapes
  raise a clear error instead of saving a broken file
- Interactive 3D viewer in the browser (Three.js via streamlit-stl)
- Multi-view 2D projections — front, top, side exported as SVG
- STEP and STL download buttons that work without page reload
- Full CLI support alongside the Streamlit UI
- Fully offline — no internet connection required at inference time
- Automated tests covering tools, JSON parsing, and dispatcher

---

## What Does Not Work

- **Compound shapes** — e.g. a cylinder on top of a box requires multi-step
  tool chaining which is not implemented; only single primitives are supported
- **Imperial units** — no conversion logic for inches, feet, or centimetres;
  all input must be in millimetres
- **Freeform shapes** — only the 4 supported primitives can be generated;
  spheres, cones, extrusions, and swept profiles are not supported
- **num_holes other than 2 or 4** — corner hole placement logic only handles
  even distributions

---

## What I Would Do Next

1. **Multi-step tool chaining** — allow the LLM to call multiple tools in
   sequence to construct compound shapes (e.g. a base plate with a cylindrical
   boss)
2. **Unit conversion** — detect and convert cm, inches, and feet to mm
   automatically before passing to tools
3. **Quantitative evaluation** — build a labelled test set of 100+
   descriptions and measure tool classification accuracy automatically
4. **Synthetic data generation** — script to auto-generate diverse shape
   descriptions with known correct tool calls for evaluation and fine-tuning
5. **Faster local model** — test `qwen3:1.7b` for lower-latency inference on
   constrained hardware without significant accuracy loss

---

## Bonus Features Implemented

| Feature | Implementation |
|---|---|
| **Retries** | `get_tool_call()` retries up to 2 times with error feedback if JSON parsing fails |
| **Geometry validation** | CadQuery `.isValid()` check in `pipeline.py` before saving any output file |
| **Multi-view rendering** | Front, top, and side SVG projections exported and displayed in the Streamlit UI |

---

## Bonus Features Not Implemented

| Feature | Reason |
|---|---|
| Synthetic data generation | Requires significant labelling effort — estimated 2 additional days |
| Quantitative evaluation | Requires a labelled test set — estimated 2 additional days |

---

## Running the Tests

```bash
pytest tests/ -v
```

Expected: all tests pass across 3 test files:

```
tests/test_tools.py         — tools.py geometry functions
tests/test_llm_client.py    — JSON extraction and think-block stripping
tests/test_dispatcher.py    — tool dispatch and error handling
```

---

## Project Structure

```
llm-cad-generator/
├── app.py               ← Streamlit UI
├── pipeline.py          ← core logic, geometry validation, file export
├── main.py              ← CLI entry point
├── tools.py             ← CadQuery parametric tool functions
├── llm_client.py        ← Ollama call, system prompt, JSON extraction
├── dispatcher.py        ← tool name → function mapping
├── config.py            ← model name, output directory settings
├── requirements.txt     ← pip dependencies
├── environment.yml      ← conda environment (includes CadQuery)
├── .env.example         ← configuration template
├── .gitignore
├── examples/            ← sample inputs, outputs, screenshots
│   ├── example1_input.txt
│   ├── example1.step
│   ├── example1.stl
│   ├── example1_screenshot.png
│   ├── example2_input.txt
│   ├── example2.step
│   ├── example2.stl
│   ├── example2_screenshot.png
│   ├── example3_input.txt
│   ├── example3.step
│   ├── example3.stl
│   ├── example3_screenshot.png
│   ├── example_oos_input.txt
│   └── example_oos_screenshot.png
├── outputs/             ← generated files at runtime (gitignored)
└── tests/
    ├── __init__.py
    ├── test_tools.py
    ├── test_llm_client.py
    └── test_dispatcher.py
```

---

## Hardware Tested On

| Component | Spec |
|---|---|
| CPU | Intel i5-1035G1 @ 1.19GHz |
| RAM | 8 GB |
| GPU | NVIDIA MX230 2GB (not used — CPU inference only) |
| OS | Windows 10 64-bit |
| Model | Ollama qwen3:4b |
| Inference time | ~15–20 seconds per query |

---

## Known Limitations Summary

- Single primitive shapes only — no compound geometry
- Millimetres only — no unit conversion
- MCP is simulated, not a real protocol implementation
- Inference is slow (~15–20s) on low-spec hardware without GPU acceleration
