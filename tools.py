import cadquery as cq


def create_box(length: float, width: float, height: float) -> cq.Workplane:
    """Creates a solid rectangular box."""
    return cq.Workplane("XY").box(length, width, height)


def create_cylinder(radius: float, height: float) -> cq.Workplane:
    """Creates a solid cylinder."""
    return cq.Workplane("XY").cylinder(height, radius)


def create_hollow_cylinder(
    outer_radius: float, inner_radius: float, height: float
) -> cq.Workplane:
    """Creates a hollow cylinder (tube) by cutting inner from outer."""
    if inner_radius >= outer_radius:
        raise ValueError(
            f"inner_radius ({inner_radius}) must be less than outer_radius ({outer_radius})"
        )
    outer = cq.Workplane("XY").cylinder(height, outer_radius)
    inner = cq.Workplane("XY").cylinder(height, inner_radius)
    return outer.cut(inner)

def create_plate_with_holes(
    length: float,
    width: float,
    thickness: float,
    hole_diameter: float,
    num_holes: int,
) -> cq.Workplane:
    """Creates a rectangular plate with evenly spaced corner holes."""
    if num_holes not in (2, 4):
        raise ValueError("num_holes must be 2 or 4")

    x_off = (length / 2) - hole_diameter * 1.5
    y_off = (width / 2) - hole_diameter * 1.5

    if num_holes == 4:
        positions = [
            (x_off,  y_off),
            (-x_off,  y_off),
            (x_off, -y_off),
            (-x_off, -y_off),
        ]
    else:
        positions = [(x_off, 0), (-x_off, 0)]

    plate = (
        cq.Workplane("XY")
        .box(length, width, thickness)
        .faces(">Z")
        .workplane()
        .pushPoints(positions)
        .hole(hole_diameter)
    )

    return plate

