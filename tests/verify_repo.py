#!/usr/bin/env python3
"""Repository integrity, STL manifold topology, and OpenFOAM dictionary validator."""

from __future__ import annotations

import math
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SOLIDS = ["nose", "box", "slant", "rear_base", "stilts"]
EXPECTED_AREF = 0.389 * 0.288  # 0.112032 m^2


def verify_stl(stl_path: Path) -> None:
    assert stl_path.is_file(), f"Missing canonical STL: {stl_path}"
    edges: Counter[tuple[tuple[str, str, str], tuple[str, str, str]]] = Counter()
    solids: list[str] = []
    endsolids: list[str] = []
    proj_x: dict[str, list[float]] = {}
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    signed_vol = 0.0
    tri_count = 0
    cur_solid: str | None = None

    with stl_path.open("r", encoding="utf-8") as f:
        cur_normal: tuple[float, float, float] | None = None
        verts: list[tuple[str, str, str]] = []
        for line in f:
            ls = line.strip()
            if ls.startswith("solid "):
                cur_solid = ls.split(None, 1)[1]
                solids.append(cur_solid)
                proj_x[cur_solid] = [0.0, 0.0]
            elif ls.startswith("endsolid"):
                endsolids.append(ls.split(None, 1)[1] if " " in ls else "")
            elif ls.startswith("facet normal "):
                parts = ls.split()
                cur_normal = (float(parts[2]), float(parts[3]), float(parts[4]))
                verts = []
            elif ls.startswith("vertex "):
                _, x, y, z = ls.split()
                verts.append((x, y, z))
                xs.append(float(x))
                ys.append(float(y))
                zs.append(float(z))
            elif ls.startswith("endfacet"):
                assert cur_solid is not None and cur_normal is not None
                assert len(verts) == 3, f"Expected 3 vertices in {stl_path}"
                tri_count += 1
                for i in range(3):
                    edge = tuple(sorted((verts[i], verts[(i + 1) % 3])))
                    edges[edge] += 1  # type: ignore[index]

                (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = [
                    (float(a), float(b), float(c)) for a, b, c in verts
                ]
                ux, uy, uz = x1 - x0, y1 - y0, z1 - z0
                vx, vy, vz = x2 - x0, y2 - y0, z2 - z0
                cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
                norm = math.sqrt(cx * cx + cy * cy + cz * cz)
                assert norm > 1e-12, f"Degenerate zero-area triangle in {stl_path}"

                gn = (cx / norm, cy / norm, cz / norm)
                fn_len = math.sqrt(sum(c * c for c in cur_normal))
                assert fn_len > 0.9, f"Invalid facet normal {cur_normal} in {stl_path}"
                assert math.dist(gn, (cur_normal[0] / fn_len, cur_normal[1] / fn_len, cur_normal[2] / fn_len)) < 1e-3, (
                    f"Facet normal mismatch in {stl_path}"
                )

                signed_vol += (
                    x0 * (y1 * z2 - y2 * z1)
                    - y0 * (x1 * z2 - x2 * z1)
                    + z0 * (x1 * y2 - x2 * y1)
                ) / 6.0
                nx_area = 0.5 * cx
                if nx_area < 0.0:
                    proj_x[cur_solid][0] += -nx_area
                else:
                    proj_x[cur_solid][1] += nx_area

    bad_edges = [e for e, c in edges.items() if c != 2]
    assert not bad_edges, f"{stl_path.name} has {len(bad_edges)} open/non-manifold edges"
    assert solids == EXPECTED_SOLIDS, f"{stl_path.name} solids {solids} != {EXPECTED_SOLIDS}"
    assert solids == endsolids, f"{stl_path.name} mismatched endsolid tags {endsolids}"
    assert signed_vol > 0.10, f"{stl_path.name} invalid/inverted volume {signed_vol}"

    # Verify ERCOFTAC coordinate frame bounds
    assert abs(min(xs) - (-1.044)) < 1e-4 and abs(max(xs) - 0.0) < 1e-4, f"Bad X bounds in {stl_path.name}"
    assert abs(min(ys) - (-0.1945)) < 1e-4 and abs(max(ys) - 0.1945) < 1e-4, f"Bad Y bounds in {stl_path.name}"
    assert abs(min(zs) - 0.0) < 1e-4 and abs(max(zs) - 0.338) < 1e-4, f"Bad Z bounds in {stl_path.name}"

    # Verify exact projected frontal area conservation (W * H = 0.112032 m^2)
    assert abs(proj_x["nose"][0] - EXPECTED_AREF) < 1e-5, f"Nose area {proj_x['nose'][0]} != {EXPECTED_AREF}"
    assert abs((proj_x["slant"][1] + proj_x["rear_base"][1]) - EXPECTED_AREF) < 1e-5, (
        "Slant + rear_base projected area mismatch"
    )
    assert proj_x["box"][0] < 1e-6 and proj_x["box"][1] < 1e-6, "Box should have zero X-projected area"
    print(f"[OK] {stl_path.name}: {tri_count} watertight triangles, vol={signed_vol:.6f} m^3, ERCOFTAC bounds & Aref verified")


def _strip_comments(text: str) -> str:
    clean = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//.*", "", clean)


def _check_dict_syntax(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    assert "Version:  7" not in text and "openfoam.org" not in text, (
        f"Stale OpenFOAM v7 / openfoam.org header in {path}"
    )
    assert '"proc.*"' not in text, f"Legacy broken 'proc.*' entry found in {path}"
    clean = _strip_comments(text)
    assert clean.count("{") == clean.count("}"), f"Unbalanced '{{}}' in {path}"
    assert clean.count("(") == clean.count(")"), f"Unbalanced '()' in {path}"
    for inc_etc in re.findall(r'#includeEtc\s+"([^"]+)"', clean):
        assert inc_etc == "caseDicts/setConstraintTypes", (
            f"Unexpected #includeEtc '{inc_etc}' in {path}"
        )
    return clean


def verify_openfoam_cases() -> None:
    common_dir = REPO_ROOT / "openfoam_common"
    assert common_dir.is_dir(), "Missing openfoam_common directory"
    for script_name in ("Allrun", "Allclean"):
        sp = common_dir / script_name
        assert sp.is_file() and os.access(sp, os.X_OK), f"{sp} missing or not executable (+x)"

    common_files: dict[Path, Path] = {}
    for path in sorted(common_dir.rglob("*")):
        if path.is_dir() or path.name in ("Allrun", "Allclean"):
            continue
        _check_dict_syntax(path)
        rel = path.relative_to(common_dir)
        common_files[rel] = path
        chk = subprocess.run(
            ["git", "check-ignore", "--no-index", "-q", f"openfoam_case_probe/{rel}"],
            cwd=REPO_ROOT,
        )
        assert chk.returncode == 0, f"Staged path 'openfoam_*/{rel}' missing from .gitignore"
    print(f"[OK] openfoam_common: {len(common_files)} shared dictionaries, scripts & .gitignore rules verified")

    required_merged = (
        Path("0/U"),
        Path("0/p"),
        Path("0/nut"),
        Path("0/include/initialConditions"),
        Path("constant/transportProperties"),
        Path("constant/turbulenceProperties"),
        Path("system/blockMeshDict"),
        Path("system/controlDict"),
        Path("system/decomposeParDict"),
        Path("system/fvSchemes"),
        Path("system/fvSolution"),
        Path("system/snappyHexMeshDict"),
    )

    for case_name in ("openfoam_rans", "openfoam_les"):
        case_dir = REPO_ROOT / case_name
        for script_name in ("Allrun", "Allclean"):
            sp = case_dir / script_name
            assert sp.is_file() and os.access(sp, os.X_OK), f"{sp} missing or not executable (+x)"

        merged: dict[Path, Path] = dict(common_files)
        for path in sorted(case_dir.rglob("*")):
            if path.is_dir() or path.name in ("Allrun", "Allclean"):
                continue
            rel = path.relative_to(case_dir)
            if rel in common_files:
                assert path.read_bytes() != common_files[rel].read_bytes(), (
                    f"Redundant duplicate of openfoam_common/{rel} found in {case_name}/{rel}"
                )
            _check_dict_syntax(path)
            merged[rel] = path

        for req in required_merged:
            assert req in merged, f"Missing required dictionary '{req}' in merged {case_name}"

        for rel, src_path in merged.items():
            clean = _strip_comments(src_path.read_text(encoding="utf-8"))
            for inc in re.findall(r'#include\s+"([^"]+)"', clean):
                inc_rel = Path(os.path.normpath(rel.parent / inc))
                assert inc_rel in merged, (
                    f"Broken #include '{inc}' in {src_path} (resolved '{inc_rel}' missing in {case_name})"
                )
        print(f"[OK] {case_name}: all case overrides, merged #includes, and scripts verified")


def main() -> None:
    for stl_name in ("ahmed_25deg_m.stl", "ahmed_35deg_m.stl"):
        verify_stl(REPO_ROOT / "geometry" / stl_name)
    assert os.access(REPO_ROOT / "geometry" / "generate_geometry.py", os.X_OK), (
        "geometry/generate_geometry.py must be executable"
    )
    verify_openfoam_cases()
    print("All repository verification checks passed.")


if __name__ == "__main__":
    main()
