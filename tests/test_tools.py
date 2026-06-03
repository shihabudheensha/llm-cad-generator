import pytest
import cadquery as cq
from tools import (
    create_box,
    create_cylinder,
    create_hollow_cylinder,
    create_plate_with_holes,
)


# ── create_box ────────────────────────────────────────────────────────────────

def test_create_box_returns_workplane() -> None:
    result = create_box(50.0, 30.0, 10.0)
    assert isinstance(result, cq.Workplane)


def test_create_box_has_volume() -> None:
    result = create_box(50.0, 30.0, 10.0)
    assert result.val().Volume() > 0


def test_create_box_small_dimensions() -> None:
    result = create_box(1.0, 1.0, 1.0)
    assert result.val().Volume() > 0


# ── create_cylinder ───────────────────────────────────────────────────────────

def test_create_cylinder_returns_workplane() -> None:
    result = create_cylinder(25.0, 50.0)
    assert isinstance(result, cq.Workplane)


def test_create_cylinder_has_volume() -> None:
    result = create_cylinder(25.0, 50.0)
    assert result.val().Volume() > 0


# ── create_hollow_cylinder ────────────────────────────────────────────────────

def test_create_hollow_cylinder_returns_workplane() -> None:
    result = create_hollow_cylinder(20.0, 10.0, 15.0)
    assert isinstance(result, cq.Workplane)


def test_create_hollow_cylinder_smaller_than_solid() -> None:
    solid = create_cylinder(20.0, 15.0)
    hollow = create_hollow_cylinder(20.0, 10.0, 15.0)
    assert hollow.val().Volume() < solid.val().Volume()


def test_create_hollow_cylinder_invalid_radii() -> None:
    with pytest.raises(ValueError):
        create_hollow_cylinder(10.0, 20.0, 15.0)


def test_create_hollow_cylinder_equal_radii() -> None:
    with pytest.raises(ValueError):
        create_hollow_cylinder(10.0, 10.0, 15.0)


# ── create_plate_with_holes ───────────────────────────────────────────────────

def test_create_plate_with_holes_returns_workplane() -> None:
    result = create_plate_with_holes(80.0, 40.0, 8.0, 5.0, 4)
    assert isinstance(result, cq.Workplane)


def test_create_plate_with_holes_smaller_than_solid_plate() -> None:
    solid = create_box(80.0, 40.0, 8.0)
    plate = create_plate_with_holes(80.0, 40.0, 8.0, 5.0, 4)
    assert plate.val().Volume() < solid.val().Volume()


def test_create_plate_with_two_holes() -> None:
    result = create_plate_with_holes(80.0, 40.0, 8.0, 5.0, 2)
    assert isinstance(result, cq.Workplane)


def test_create_plate_invalid_num_holes() -> None:
    with pytest.raises(ValueError):
        create_plate_with_holes(80.0, 40.0, 8.0, 5.0, 3)
