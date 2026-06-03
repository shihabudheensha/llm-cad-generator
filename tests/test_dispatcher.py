import pytest
from dispatcher import dispatch


def test_dispatch_create_box() -> None:
    result = dispatch({"tool": "create_box", "params": {"length": 50.0, "width": 30.0, "height": 10.0}})
    assert result is not None
    assert result.val().Volume() > 0


def test_dispatch_create_cylinder() -> None:
    result = dispatch({"tool": "create_cylinder", "params": {"radius": 25.0, "height": 50.0}})
    assert result is not None


def test_dispatch_create_hollow_cylinder() -> None:
    result = dispatch({"tool": "create_hollow_cylinder", "params": {"outer_radius": 20.0, "inner_radius": 10.0, "height": 15.0}})
    assert result is not None


def test_dispatch_create_plate_with_holes() -> None:
    result = dispatch({"tool": "create_plate_with_holes", "params": {"length": 80.0, "width": 40.0, "thickness": 8.0, "hole_diameter": 5.0, "num_holes": 4}})
    assert result is not None


def test_dispatch_unknown_tool_raises_error() -> None:
    with pytest.raises(ValueError):
        dispatch({"tool": "unknown", "params": {}})


def test_dispatch_hallucinated_tool_raises_error() -> None:
    with pytest.raises(ValueError):
        dispatch({"tool": "create_sphere", "params": {"radius": 10.0}})


def test_dispatch_wrong_params_raises_error() -> None:
    with pytest.raises(ValueError):
        dispatch({"tool": "create_box", "params": {"x": 50.0, "y": 30.0, "z": 10.0}})


def test_dispatch_empty_tool_call_raises_error() -> None:
    with pytest.raises(ValueError):
        dispatch({})


def test_dispatch_missing_params_raises_error() -> None:
    with pytest.raises(ValueError):
        dispatch({"tool": "create_box", "params": {}})

