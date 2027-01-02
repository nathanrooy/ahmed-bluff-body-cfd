# Ahmed Bluff Body CFD Validation

[![CI](https://github.com/nathanrooy/ahmed-bluff-body-cfd/actions/workflows/ci.yml/badge.svg)](https://github.com/nathanrooy/ahmed-bluff-body-cfd/actions/workflows/ci.yml)
[![OpenFOAM v2412](https://img.shields.io/badge/OpenFOAM-v2412%20(ESI)-007acc)](https://www.openfoam.com/news/main-news/openfoam-v2412)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

The purpose of this repo is to serve as a starting point for further automotive/motorsport CFD or as a resource for CFD code validation. The Ahmed bluff body geometry is included so anyone can use it in their simulations. If you would like to add a validation case, please open a pull request and I'll add it! Thanks!
<p align="center"><img src="docs/ahmed.gif" alt="Ahmed bluff body CFD streamlines"></p>

### Geometry, Coordinate System & Normalization Conventions

All geometries in `geometry/` follow the **ERCOFTAC Classic Benchmark (Case 9.4 / Lienhart et al.)** Cartesian coordinate frame so experimental wake and slant profiles map directly onto the CFD domain with zero coordinate translation:

- **Coordinate Origin $(0, 0, 0)$:** Bottom-center of the vertical rear base projected onto the wind-tunnel floor ($x = 0$ at the rear base, $y = 0$ on the symmetry plane, $z = 0$ on the ground plane; $+x$ downstream, $+z$ up).
- **Multi-Region STL Patches:** Each STL is partitioned into five named solids (`nose`, `box`, `slant`, `rear_base`, and `stilts`), allowing OpenFOAM to retain the physical 3D mounting stilts in the flow while excluding stilt forces from the tared body coefficients and logging per-component drag breakdown (Ahmed et al., 1984).

| Parameter | Symbol | Value | Notes |
| :--- | :---: | :--- | :--- |
| Overall body length | $L$ | $1.044\text{ m}$ | $x \in [-1.044,\; 0.000]\text{ m}$ (nose fillet radius $R = 0.100\text{ m}$) |
| Body width | $W$ | $0.389\text{ m}$ | $y \in [-0.1945,\; +0.1945]\text{ m}$ |
| Body height | $H$ | $0.288\text{ m}$ | $z \in [0.050,\; 0.338]\text{ m}$ |
| Ground clearance (stilt height) | $c$ | $0.050\text{ m}$ | 4 cylindrical stilts, diameter $d_s = 0.030\text{ m}$, centers at $x = -0.842, -0.372\text{ m}$, $y = \pm 0.1635\text{ m}$ |
| Rear slant length | $l_s$ | $0.222\text{ m}$ | Constant across slant angles ($\varphi = 25^\circ, 35^\circ$) |
| Virtual wind-tunnel domain | — | $[-6, 14] \times [-4, 4] \times [0, 8]\text{ m}$ | $64\text{ m}^2$ cross-section ($0.175\%$ body frontal blockage) |
| Domain boundary conditions | — | `noSlip` floor; `symmetryPlane` sides/roof | Stationary wind-tunnel floor (`lowerWall`), matching Ahmed (1984) & ERCOFTAC |
| Freestream velocity | $U_\infty$ | $40\text{ m/s}$ | Kinematic viscosity $\nu = 1.5 \times 10^{-5}\text{ m}^2/\text{s}$ |
| Reynolds number | $Re_L$ / $Re_H$ | $2.784 \times 10^6$ / $7.68 \times 10^5$ | Length-based ($U_\infty L / \nu$) and height-based ($U_\infty H / \nu$) |
| **Reference frontal area** | $A_{\text{ref}}$ | **$0.112032\text{ m}^2$** | Body cross-section $W \times H$ (**stilts excluded**; see note below) |
| Reference length & moment center | $l_{\text{ref}}$ / $\text{CofR}$ | $1.044\text{ m}$ / $(-0.522, 0, 0)\text{ m}$ | Mid-body length on floor centerline (pitching moment $C_m$ only) |

> **Note on $A_{\text{ref}}$ & Stilt Taring (The 2.7% Normalization Trap):**
> Following **Ahmed et al. (1984)**, **ERCOFTAC**, and **AhmedML**, primary aerodynamic coefficients (`forceCoeffs1`) integrate pressure and viscous forces over the **four vehicle body patches only** (`nose`, `box`, `slant`, `rear_base` — excluding `stilts`, matching a tared wind-tunnel balance) and normalize by the body cross-section $A_{\text{ref}} = W \times H = 0.112032\text{ m}^2$. Component-level coefficients (`forceCoeffs_nose`, `forceCoeffs_box`, `forceCoeffs_slant`, `forceCoeffs_base`, and `forceCoeffs_stilts`) are also written automatically to `postProcessing/`.
>
> When comparing against external CFD studies that include untared stilt forces and/or normalize by the combined body + front-stilt optical silhouette ($0.112032 + 2 \times 0.030 \times 0.050 = 0.115032\text{ m}^2$), note that the denominator alone shifts $C_d$ and $C_l$ by **$2.68\%$** ($0.115032 / 0.112032 = 1.02678$), while physical stilt drag accounts for $\Delta C_d \approx 0.015\text{–}0.020$.

#### Running a Case
Each OpenFOAM case stages shared dictionaries from `openfoam_common/` and the requested slant-angle STL from `geometry/` automatically (default `ANGLE=25`, `6` MPI subdomains):
```bash
cd openfoam_rans
./Allrun                              # runs 25-degree slant angle (default 6 MPI ranks)
NPROCS=16 ANGLE=35 ./Allrun           # runs 35-degree slant angle on 16 cores
NPROCS=64 RECONSTRUCT=false ./Allrun  # skips single-core reconstructPar on HPC/cloud nodes
./Allclean                            # removes generated meshes, logs, and outputs
```

#### Parametric CAD & Geometry Generation (`STL` or `STEP`)
All STLs in `geometry/` are derived deterministically from [geometry/generate_geometry.py](geometry/generate_geometry.py) via [Gmsh](https://gmsh.info/) (`pip install gmsh`). Every parameter is explicitly required (no defaults):

| Argument | Type / Allowed Values | Required | Description |
| :--- | :--- | :---: | :--- |
| `--slant-angle` | `float` (`0.0` to `85.0`) | Yes | Rear decklid slant angle $\varphi$ in degrees (e.g., `25`, `35`, `0`). |
| `--stilts` | `bool` (`true` \| `false`) | Yes | Boolean toggle to include (`true`) or omit (`false`) the four cylindrical mounting stilts. |
| `--format` | `str` (`stl` \| `step`) | Yes | `stl` for a curvature-adapted 5-region surface mesh (`nose`, `box`, `slant`, `rear_base`, `stilts`), or `step` for an analytical NURBS B-Rep CAD solid. |
| `--mesh-size-min` | `float` ($> 0$, meters) | For `stl` only | Minimum surface triangle edge length on curved nose fillets and stilts (omit when `--format step`). |
| `--mesh-size-max` | `float` ($\ge \text{min}$, meters) | For `stl` only | Maximum surface triangle edge length on flat planar walls (omit when `--format step`). |
| `--curvature-elements` | `int` ($\ge 12$) | For `stl` only | Target surface elements per $2\pi$ radians ($360^\circ$) of curvature, e.g. `144` $= 2.5^\circ$ resolution (omit when `--format step`). |
| `--output` | `path` | Yes | Destination output file path. |

```bash
# Generate a 5-region watertight STL surface mesh:
python3 geometry/generate_geometry.py \
    --slant-angle 25 \
    --stilts true \
    --format stl \
    --mesh-size-min 0.0015 \
    --mesh-size-max 0.015 \
    --curvature-elements 144 \
    --output geometry/ahmed_25deg_m.stl

# Generate a STEP file:
python3 geometry/generate_geometry.py \
    --slant-angle 25 \
    --stilts true \
    --format step \
    --output geometry/ahmed_25deg.step
```

### Current results

| case_id | case directory | decklid angle | solver | turbulence model | c<sub>d</sub> | c<sub>d</sub> error | c<sub>l</sub> | c<sub>l</sub> error |
| --- | :--- | --- | --- | --- | --- | --- | --- | --- |
| 1-A | openfoam_rans | 25 | simpleFoam | RAS - kOmegaSST | 0.299 | 0.000 | 0.339 | -0.006 |
| 1-B | openfoam_rans | 35 | simpleFoam | RAS - kOmegaSST | | | | |
| 2-A | openfoam_les | 25 | pisoFoam | LES - SpalartAllmarasDDES | | | | | 
| 2-B | openfoam_les | 35 | pisoFoam | LES - SpalartAllmarasDDES | | | | |
* c_d and c_l values are calculated by averaging the last 50 time steps for rans case

#### Mesh properties by case

| case_id | cell count | y+ min | y+ max | y+ mean |  snappyHexMeshDict |
| --- | --- | --- | --- | --- | --- |
| 1-A | 8,250,693 | 0.313 | 340.130 | 13.244 | snappyHexMeshDict_1A |
| 1-B | | | | | snappyHexMeshDict_1B |
| 2-A | | | | | snappyHexMeshDict_2A |
| 2-B | | | | | snappyHexMeshDict_2B |
* y+ values are for ahmed-body only


### Existing results
<table style="width:100%">
  <tr>
    <td>type</td>
    <td>decklid angle</td>
    <td>c<sub>d</sub></td>
    <td>c<sub>l</sub></td>
    <td>solver</td>
    <td>source</td>
  </tr>
  <tr>
    <td>exp</td>
    <th rowspan="7">25</th>
    <td>0.299</td>
    <td>0.345</td>
    <td>---</td>
    <th rowspan="11"><a href="https://online.tugraz.at/tug_online/voe_main2.getVollText?pDocumentNr=81599">link</a></th>
  </tr>
  <tr>
    <th rowspan="6">cfd</th>
    <td>0.300</td>
    <td>0.316</td>
    <th rowspan="6">simpleFoam</th>
  </tr>
  <tr>
    <td>0.266</td>
    <td>0.325</td>
  </tr>
  <tr>
    <td>0.274</td>
    <td>0.330</td>
  </tr>
  <tr>
    <td>0.250</td>
    <td>0.306</td>
  </tr>
  <tr>
    <td>0.260</td>
    <td>0.305</td>
  </tr>
  <tr>
    <td>0.301</td>
    <td>0.307</td>
  </tr>
  <tr>
    <td>exp</td>
    <th rowspan="4">35</th>
    <td>0.279</td>
    <td>0.004</td>
    <td>---</td>
  </tr>
  <tr>
    <th rowspan="3">cfd</th>
    <td>0.313</td>
    <td>0.212</td>
    <th rowspan="3">simpleFoam</th>
  </tr>
  <tr>
    <td>0.292</td>
    <td>0.156</td>
  </tr>
  <tr>
    <td>0.247</td>
    <td>0.159</td>
  </tr>
  <tr>
    <th rowspan="4">cfd</th>
    <td align="center">20</td>
    <td>0.262</td>
    <td>0.284</td>
    <th rowspan="4">Ansys Fluent</th>
    <th rowspan="4"><a href="http://www.iosrjournals.org/iosr-jmce/papers/vol12-issue4/Version-3/M012438794.pdf">link</a></th>
  </tr>
  <tr>
    <td align="center">30</td>
    <td>0.298</td>
    <td>0.348</td>
  </tr>
  <tr>
    <td align="center">35</td>
    <td>0.295</td>
    <td>0.206</td>
  </tr>
  <tr>
    <td align="center">40</td>
    <td>0.250</td>
    <td>0.008</td>
  </tr>
</table>
