#!/usr/bin/env python3
"""Parametric OpenCASCADE / Gmsh geometry generator for the Ahmed bluff body.

Ground-truth CAD definition in the ERCOFTAC Case 9.4 / Lienhart coordinate frame:
  - Origin (0, 0, 0): bottom-center of the vertical rear base on the ground plane
  - Body bounds     : x in [-1.044, 0.000] m, y in [-0.1945, +0.1945] m, z in [0.050, 0.338] m
  - Nose fillet     : R = 0.100 m on all four leading edges
  - Rear slant      : length l_s = 0.222 m at angle phi (degrees)
  - Mounting stilts : 4 cylinders, diameter d_s = 0.030 m, height c = 0.050 m

Every CLI argument is explicitly required (no implicit defaults).

Examples:
  # Multi-region STL surface mesh (144 elements per 360 deg = 2.5 deg curvature resolution):
  python3 geometry/generate_geometry.py \
      --slant-angle 25 \
      --stilts true \
      --format stl \
      --mesh-size-min 0.0015 \
      --mesh-size-max 0.015 \
      --curvature-elements 144 \
      --output geometry/ahmed_25deg_m.stl

  # Analytical NURBS STEP CAD solid (no mesh flags):
  python3 geometry/generate_geometry.py \
      --slant-angle 25 \
      --stilts true \
      --format step \
      --output geometry/ahmed_25deg.step
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

# Support Homebrew Gmsh Python bindings on macOS out-of-the-box if not in site-packages
try:
    import gmsh
except ModuleNotFoundError:
    for _brew_lib in ("/opt/homebrew/opt/gmsh/lib", "/usr/local/opt/gmsh/lib"):
        if Path(_brew_lib, "gmsh.py").is_file():
            sys.path.insert(0, _brew_lib)
            break
    try:
        import gmsh
    except ModuleNotFoundError as exc:
        raise SystemExit(
            "Error: Python 'gmsh' module not found. Install via 'pip install gmsh'."
        ) from exc


# Canonical Ahmed (1984) / ERCOFTAC geometric constants [meters]
BODY_LENGTH = 1.044
BODY_WIDTH = 0.389
BODY_HEIGHT = 0.288
GROUND_CLEARANCE = 0.050
NOSE_RADIUS = 0.100
SLANT_LENGTH = 0.222
STILT_DIAMETER = 0.030
STILT_X_CENTERS = (-BODY_LENGTH + 0.202, -BODY_LENGTH + 0.202 + 0.470)  # -0.842, -0.372
STILT_Y_CENTERS = (-0.1635, 0.1635)


def parse_strict_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized == "true":
        return True
    if normalized == "false":
        return False
    raise argparse.ArgumentTypeError(
        f"Expected explicit boolean 'true' or 'false', got '{value}'."
    )


def generate_ahmed_geometry(
    *,
    slant_angle_deg: float,
    include_stilts: bool,
    output_format: str,
    mesh_size_min: float | None,
    mesh_size_max: float | None,
    curvature_elements: int | None,
    output_path: Path,
) -> None:
    if not (0.0 <= slant_angle_deg <= 85.0):
        raise ValueError(
            f"--slant-angle must be in [0.0, 85.0] degrees, got {slant_angle_deg}."
        )
    if output_format not in ("stl", "step"):
        raise ValueError(f"--format must be 'stl' or 'step', got '{output_format}'.")

    suffix = output_path.suffix.lower()
    if output_format == "stl" and suffix != ".stl":
        raise ValueError(
            f"--output path '{output_path}' must end with '.stl' when --format is 'stl'."
        )
    if output_format == "step" and suffix not in (".step", ".stp"):
        raise ValueError(
            f"--output path '{output_path}' must end with '.step' or '.stp' when --format is 'step'."
        )

    if output_format == "stl":
        if mesh_size_min is None or mesh_size_max is None or curvature_elements is None:
            raise ValueError(
                "--mesh-size-min, --mesh-size-max, and --curvature-elements are required when --format is 'stl'."
            )
        if mesh_size_min <= 0.0 or mesh_size_max <= 0.0:
            raise ValueError(
                "--mesh-size-min and --mesh-size-max must be strictly positive."
            )
        if mesh_size_min > mesh_size_max:
            raise ValueError(
                f"--mesh-size-min ({mesh_size_min}) cannot exceed --mesh-size-max ({mesh_size_max})."
            )
        if curvature_elements < 12:
            raise ValueError(
                f"--curvature-elements must be >= 12 (elements per 360 deg), got {curvature_elements}."
            )
    elif (
        mesh_size_min is not None
        or mesh_size_max is not None
        or curvature_elements is not None
    ):
        raise ValueError(
            "--mesh-size-min, --mesh-size-max, and --curvature-elements apply only to '--format stl' (omit for '--format step')."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.NumThreads", 1)
        gmsh.model.add("ahmed_body")
        occ = gmsh.model.occ

        z_top = GROUND_CLEARANCE + BODY_HEIGHT

        # 1. Base rectangular cabin in ERCOFTAC frame: x in [-1.044, 0.000]
        box_tag = occ.addBox(
            -BODY_LENGTH,
            -BODY_WIDTH / 2.0,
            GROUND_CLEARANCE,
            BODY_LENGTH,
            BODY_WIDTH,
            BODY_HEIGHT,
        )
        occ.synchronize()

        # 2. Fillet all four leading edges at x = -BODY_LENGTH with R = 0.100 m
        front_edges: set[int] = set()
        for f_dim, f_tag in gmsh.model.getBoundary([(3, box_tag)], oriented=False):
            for _, e_tag in gmsh.model.getBoundary([(f_dim, f_tag)], oriented=False):
                _, _, _, xmax, _, _ = occ.getBoundingBox(1, e_tag)
                if xmax < -BODY_LENGTH + 1e-6:
                    front_edges.add(e_tag)

        if len(front_edges) != 4:
            raise RuntimeError(f"Expected 4 leading edges, found {len(front_edges)}.")

        filleted = occ.fillet([box_tag], sorted(front_edges), [NOSE_RADIUS])
        body_tag = filleted[0][1] if isinstance(filleted[0], tuple) else filleted[0]

        # 3. Cut rear decklid slant of constant length l_s = 0.222 m (if phi > 0)
        phi = math.radians(slant_angle_deg)
        dx_slant = SLANT_LENGTH * math.cos(phi)
        dz_slant = SLANT_LENGTH * math.sin(phi)

        if slant_angle_deg > 1e-9:
            x_over = 0.10
            p1 = occ.addPoint(-dx_slant, -BODY_WIDTH, z_top)
            p2 = occ.addPoint(x_over, -BODY_WIDTH, z_top)
            p3 = occ.addPoint(x_over, -BODY_WIDTH, z_top - dz_slant - x_over * math.tan(phi))
            l1 = occ.addLine(p1, p2)
            l2 = occ.addLine(p2, p3)
            l3 = occ.addLine(p3, p1)
            loop = occ.addCurveLoop([l1, l2, l3])
            plane = occ.addPlaneSurface([loop])
            extruded = occ.extrude([(2, plane)], 0.0, 2.0 * BODY_WIDTH, 0.0)
            wedge_tag = next(tag for dim, tag in extruded if dim == 3)
            cut_entities, _ = occ.cut([(3, body_tag)], [(3, wedge_tag)])
            body_tag = cut_entities[0][1]

        # 4. Boolean-fuse the four cylindrical mounting stilts (if requested)
        if include_stilts:
            stilt_vols = []
            for sx in STILT_X_CENTERS:
                for sy in STILT_Y_CENTERS:
                    cyl = occ.addCylinder(
                        sx,
                        sy,
                        0.0,
                        0.0,
                        0.0,
                        GROUND_CLEARANCE + 0.005,
                        STILT_DIAMETER / 2.0,
                    )
                    stilt_vols.append((3, cyl))
            fused_entities, _ = occ.fuse([(3, body_tag)], stilt_vols)
            body_tag = fused_entities[0][1]

        occ.synchronize()

        volumes = gmsh.model.getEntities(3)
        if len(volumes) != 1:
            raise RuntimeError(f"Expected 1 closed B-Rep volume, got {len(volumes)}.")

        if output_format == "step":
            gmsh.write(str(output_path))
            return

        # 5. Classify exact B-Rep boundary faces into canonical CFD patch solids
        groups: dict[str, list[int]] = {
            "nose": [],
            "box": [],
            "slant": [],
            "rear_base": [],
            "stilts": [],
        }
        for _, f_tag in gmsh.model.getBoundary([(3, body_tag)], oriented=False):
            cx, _, cz = occ.getCenterOfMass(2, f_tag)
            uv_min, uv_max = gmsh.model.getParametrizationBounds(2, f_tag)
            uv_mid = [0.5 * (uv_min[0] + uv_max[0]), 0.5 * (uv_min[1] + uv_max[1])]
            nx, _, nz = gmsh.model.getNormal(f_tag, uv_mid)
            if cz < GROUND_CLEARANCE - 1e-5:
                groups["stilts"].append(f_tag)
            elif cx < -BODY_LENGTH + NOSE_RADIUS - 1e-5:
                groups["nose"].append(f_tag)
            elif abs(cx) < 1e-5:
                groups["rear_base"].append(f_tag)
            elif (
                slant_angle_deg > 1e-9
                and gmsh.model.getType(2, f_tag) == "Plane"
                and abs(nx) > 1e-7
                and abs(nz) > 1e-7
            ):
                groups["slant"].append(f_tag)
            else:
                groups["box"].append(f_tag)

        expected_counts = {
            "nose": 5,
            "box": 4,
            "slant": 1 if slant_angle_deg > 1e-9 else 0,
            "rear_base": 1,
            "stilts": 8 if include_stilts else 0,
        }
        actual_counts = {k: len(v) for k, v in groups.items()}
        if actual_counts != expected_counts:
            raise RuntimeError(
                f"Unexpected B-Rep face classification counts: got {actual_counts}, expected {expected_counts}."
            )

        for name, face_tags in groups.items():
            if face_tags:
                gmsh.model.addPhysicalGroup(2, face_tags, name=name)

        # 6. Generate curvature-adapted 2D Frontal-Delaunay surface mesh & write multi-solid STL
        assert (
            mesh_size_min is not None
            and mesh_size_max is not None
            and curvature_elements is not None
        )
        gmsh.option.setNumber("Mesh.MeshSizeMin", mesh_size_min)
        gmsh.option.setNumber("Mesh.MeshSizeMax", mesh_size_max)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curvature_elements)
        gmsh.option.setNumber("Mesh.Algorithm", 6)  # Frontal-Delaunay 2D
        gmsh.option.setNumber("Mesh.StlOneSolidPerSurface", 2)  # 1 solid per Physical Group
        gmsh.option.setNumber("Mesh.Binary", 0)  # ASCII STL required for named multi-solid blocks

        gmsh.model.mesh.generate(2)
        gmsh.write(str(output_path))
    finally:
        gmsh.finalize()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate exact Ahmed bluff body STEP or multi-region STL geometry (all parameters required)."
    )
    parser.add_argument(
        "--slant-angle",
        type=float,
        required=True,
        help="Rear decklid slant angle in degrees (e.g., 25 or 35).",
    )
    parser.add_argument(
        "--stilts",
        type=parse_strict_bool,
        required=True,
        metavar="{true,false}",
        help="Include the four cylindrical wind-tunnel mounting stilts ('true' or 'false').",
    )
    parser.add_argument(
        "--format",
        choices=("stl", "step"),
        required=True,
        metavar="{stl,step}",
        help="Output geometry format: 'stl' (multi-solid surface mesh) or 'step' (analytical NURBS B-Rep CAD).",
    )
    parser.add_argument(
        "--mesh-size-min",
        type=float,
        required=False,
        default=None,
        help="Required for '--format stl' (omit for 'step'): minimum triangle edge length in meters on curved fillets/stilts.",
    )
    parser.add_argument(
        "--mesh-size-max",
        type=float,
        required=False,
        default=None,
        help="Required for '--format stl' (omit for 'step'): maximum triangle edge length in meters on planar walls.",
    )
    parser.add_argument(
        "--curvature-elements",
        type=int,
        required=False,
        default=None,
        help="Required for '--format stl' (omit for 'step'): target elements per 2*pi radians (360 deg) of curvature (e.g., 144 = 2.5 deg).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Destination file path (e.g., geometry/ahmed_25deg_m.stl or geometry/ahmed_25deg.step).",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.format == "stl" and (
        args.mesh_size_min is None
        or args.mesh_size_max is None
        or args.curvature_elements is None
    ):
        parser.error(
            "--mesh-size-min, --mesh-size-max, and --curvature-elements are required when --format is 'stl'."
        )
    if args.format == "step" and (
        args.mesh_size_min is not None
        or args.mesh_size_max is not None
        or args.curvature_elements is not None
    ):
        parser.error(
            "--mesh-size-min, --mesh-size-max, and --curvature-elements are not used with '--format step'; omit them."
        )
    suffix = args.output.suffix.lower()
    if args.format == "stl" and suffix != ".stl":
        parser.error(f"--output '{args.output}' must end with '.stl' when --format is 'stl'.")
    if args.format == "step" and suffix not in (".step", ".stp"):
        parser.error(
            f"--output '{args.output}' must end with '.step' or '.stp' when --format is 'step'."
        )

    generate_ahmed_geometry(
        slant_angle_deg=args.slant_angle,
        include_stilts=args.stilts,
        output_format=args.format,
        mesh_size_min=args.mesh_size_min,
        mesh_size_max=args.mesh_size_max,
        curvature_elements=args.curvature_elements,
        output_path=args.output,
    )
    mesh_info = (
        f", mesh_size=[{args.mesh_size_min}, {args.mesh_size_max}] m, curvature_elements={args.curvature_elements}"
        if args.format == "stl"
        else ""
    )
    print(
        f"Generated {args.format.upper()}: {args.output} "
        f"(slant_angle={args.slant_angle} deg, stilts={args.stilts}{mesh_info})"
    )


if __name__ == "__main__":
    main()
