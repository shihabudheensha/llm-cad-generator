import base64
import os

import streamlit as st

from pipeline import run_pipeline

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="LLM CAD Generator",
    page_icon="🔩",
    layout="centered",
)

# ── Header ────────────────────────────────────────────────────────────────────

st.title("LLM-Driven CAD Generator")
st.caption("Describe a shape in plain English — get a parametric CAD file.")

st.markdown("""
**Supported shapes:**
- Box / rectangular block
- Solid cylinder
- Hollow cylinder / tube
- Rectangular plate with corner holes
""")

st.divider()

# ── Example inputs ────────────────────────────────────────────────────────────

st.subheader("Try an example")

examples = [
    "a hollow cylindrical spacer with outer diameter 40mm inner diameter 20mm and height 15mm",
    "a rectangular base plate 80mm x 40mm x 8mm with four corner holes of diameter 5mm",
    "a solid cylinder with radius 25mm and height 50mm",
    "a box 60mm long 40mm wide and 15mm tall",
]

selected_example = st.selectbox(
    "Select an example or type your own below:",
    options=[""] + examples,
    format_func=lambda x: "— choose an example —" if x == "" else x,
)

# ── Input ─────────────────────────────────────────────────────────────────────

st.subheader("Your input")

user_input: str = st.text_input(
    label="Describe the shape:",
    value=selected_example,
    placeholder="e.g. a hollow cylinder outer diameter 40mm inner diameter 20mm height 15mm",
)

output_name: str = st.text_input(
    label="Output file name (no extension):",
    value="my_shape",
)

generate = st.button("Generate CAD", type="primary", use_container_width=True)

# ── Pipeline ──────────────────────────────────────────────────────────────────

if generate:
    if not user_input.strip():
        st.error("Please enter a shape description.")
    elif len(user_input.strip()) < 5:
        st.error("Description is too short. Please provide more detail.")
    else:
        with st.spinner("Sending to LLM and generating geometry..."):
            try:
                result = run_pipeline(user_input.strip(), output_name.strip() or "output")
                st.success("CAD file generated successfully.")

                # ── Results ───────────────────────────────────────────────────

                st.divider()
                st.subheader("Result")

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Tool identified:**")
                    st.code(result["tool_name"])
                with col2:
                    st.markdown("**Parameters:**")
                    st.json(result["params"])

                
                # ── 3D Viewer ─────────────────────────────────────────────────────────────────

                st.subheader("3D Preview")
                if os.path.exists(result["stl_path"]):
                    from streamlit_stl import stl_from_file
                    stl_from_file(
                        file_path=result["stl_path"],
                        color="#0096FF",
                        material="material",
                        auto_rotate=False,
                        height=400,
                        key=output_name,
                    )
                
                # ── Multiview preview ───────────────────────────────────────────────

                st.subheader("Multi-View Drawing")
                views = result.get("view_paths", {})
                if views:
                    col_f, col_t, col_s = st.columns(3)
                    for col, (label, path) in zip(
                        [col_f, col_t, col_s],
                        [("Front", views.get("front")),
                        ("Top",   views.get("top")),
                        ("Side",  views.get("side"))]
                    ):
                        with col:
                            st.caption(label)
                            if path and os.path.exists(path):
                                with open(path, "r") as f:
                                    svg = f.read()
                                b64 = base64.b64encode(svg.encode()).decode()
                                st.markdown(
                                    f'<img src="data:image/svg+xml;base64,{b64}" '
                                    f'style="width:100%; background:white; '
                                    f'padding:8px; border-radius:6px;"/>',
                                    unsafe_allow_html=True,
                                )

                # ── SVG preview ───────────────────────────────────────────────

                st.subheader("2D Preview")
                if os.path.exists(result["svg_path"]):
                    with open(result["svg_path"], "r") as f:
                        svg_content = f.read()
                    b64 = base64.b64encode(svg_content.encode()).decode()
                    st.markdown(
                        f'<img src="data:image/svg+xml;base64,{b64}" '
                        f'style="width:100%; background:white; padding:10px; border-radius:8px;"/>',
                        unsafe_allow_html=True,
                    )

                # ── Download buttons ──────────────────────────────────────────

                st.subheader("Download")
                col3, col4 = st.columns(2)

                with col3:
                    with open(result["step_path"], "rb") as f:
                        st.download_button(
                            label="Download STEP",
                            data=f.read(),
                            file_name=f"{output_name}.step",
                            mime="application/octet-stream",
                            use_container_width=True,
                        )

                with col4:
                    with open(result["stl_path"], "rb") as f:
                        st.download_button(
                            label="Download STL",
                            data=f.read(),
                            file_name=f"{output_name}.stl",
                            mime="application/octet-stream",
                            use_container_width=True,
                        )

            except ValueError as e:
                st.error(f"Could not generate CAD: {e}")
            except Exception as e:
                st.error(f"Unexpected error: {e}")

# ── Footer ────────────────────────────────────────────────────────────────────

st.divider()
st.caption("Runs fully offline using Ollama + qwen3:4b. No internet connection required at inference time.")
