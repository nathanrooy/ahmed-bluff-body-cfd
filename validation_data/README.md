# Empirical & Reference CFD Validation Datasets

Curated, machine-readable CSV datasets for validating Computational Fluid Dynamics (CFD) simulations of the Ahmed bluff body beyond scalar drag comparisons.

All spatial coordinates across every file in this directory are standardized to **SI meters (`[m]`)** in the **ERCOFTAC Classic Collection (Case 082 / Case 9.4 — Lienhart, Stoots & Becker)** Cartesian coordinate frame—matching the repository's CAD geometries (`geometry/`) and OpenFOAM meshes (`openfoam_common/`) with **zero coordinate translation or unit scaling**:

- **Origin $(0, 0, 0)$:** Bottom-center of the vertical rear base projected onto the wind-tunnel floor ($x = 0$ at the rear base, $y = 0$ on the symmetry plane, $z = 0$ on the ground plane; $+x$ downstream, $+z$ up).
- **Body Bounds:** $x \in [-1.044,\; 0.000]\text{ m}$, $y \in [-0.1945,\; +0.1945]\text{ m}$, $z \in [0.050,\; 0.338]\text{ m}$ ($L = 1.044\text{ m}$, $W = 0.389\text{ m}$, $H = 0.288\text{ m}$, ground clearance $c = 0.050\text{ m}$, slant length $l_s = 0.222\text{ m}$).
- **Reference Frontal Area:** $A_{\text{ref}} = W \times H = 0.112032\text{ m}^2$ (body cross-section, tared mounting stilts excluded).

---

## Dataset Inventory

| File | Rows | Slant Angle(s) | Source | Description |
| :--- | ---: | :---: | :--- | :--- |
| [`ahmed_1984_drag_breakdown.csv`](ahmed_1984_drag_breakdown.csv) | 11 | $0^\circ \text{–} 40^\circ$ | Ahmed, Ramm & Faltin (1984) | Full "drag crisis" slant-angle sweep (including bi-stable $30^\circ$ states) with forebody, slant, vertical-base, and skin-friction drag breakdown. |
| [`force_benchmarks.csv`](force_benchmarks.csv) | 26 | $0^\circ \text{–} 40^\circ$ | Multi-study compilation | Published wind-tunnel experimental and peer-reviewed CFD $C_d$ & $C_l$ benchmarks with $Re_L$, blockage, ground/stilt conditions, solver, and mesh metadata. |
| [`ercoftac_case082/symmetry_whole_25deg.csv`](ercoftac_case082/symmetry_whole_25deg.csv) | 738 | $25^\circ$ | Lienhart, Stoots & Becker (2000/2003) | 24 vertical LDA profiles on the symmetry plane ($y = 0$, $x \in [-1.442, +0.638]\text{ m}$): 3D mean velocity, RMS fluctuations, Reynolds stresses, TKE, and triple moments. |
| [`ercoftac_case082/symmetry_whole_35deg.csv`](ercoftac_case082/symmetry_whole_35deg.csv) | 760 | $35^\circ$ | Lienhart, Stoots & Becker (2000/2003) | 24 vertical LDA profiles on the symmetry plane ($y = 0$, $x \in [-1.463, +0.637]\text{ m}$): 3D mean velocity, RMS fluctuations, Reynolds stresses, TKE, and triple moments. |
| [`ercoftac_case082/slant_planes_xz_25deg.csv`](ercoftac_case082/slant_planes_xz_25deg.csv) | 899 | $25^\circ$ | Lienhart, Stoots & Becker (2000/2003) | High-density longitudinal $x\text{–}z$ LDA profiles ($20\text{ mm}$ streamwise spacing over the rear slant & immediate wake) across 5 spanwise planes ($y \in \{-0.195, 0.000, 0.100, 0.180, 0.195\}\text{ m}$). |
| [`ercoftac_case082/slant_planes_xz_35deg.csv`](ercoftac_case082/slant_planes_xz_35deg.csv) | 666 | $35^\circ$ | Lienhart, Stoots & Becker (2000/2003) | High-density longitudinal $x\text{–}z$ LDA profiles over the $35^\circ$ slant & immediate wake across 3 spanwise planes ($y \in \{0.000, 0.100, 0.180\}\text{ m}$). |
| [`ercoftac_case082/slant_bl_symmetry_25deg.csv`](ercoftac_case082/slant_bl_symmetry_25deg.csv) | 328 | $25^\circ$ | Lienhart, Stoots & Becker (2000/2003) | Near-wall 2-component ($U, W$) symmetry-plane LDA boundary-layer profiles resolving the $25^\circ$ slant separation-and-reattachment bubble ($x \in [-0.243, -0.003]\text{ m}$). |
| [`ercoftac_case082/slant_bl_symmetry_35deg.csv`](ercoftac_case082/slant_bl_symmetry_35deg.csv) | 247 | $35^\circ$ | Lienhart, Stoots & Becker (2000/2003) | Near-wall 2-component ($U, W$) symmetry-plane LDA boundary-layer profiles over the separated $35^\circ$ slant ($x \in [-0.243, -0.003]\text{ m}$). |
| [`ercoftac_case082/wake_planes_yz_25deg.csv`](ercoftac_case082/wake_planes_yz_25deg.csv) | 5,487 | $25^\circ$ | Lienhart, Stoots & Becker (2000/2003) | 8 transverse $y\text{–}z$ LDA cross-flow planes ($x \in \{-0.178, -0.138, -0.088, -0.038, 0.000, 0.080, 0.200, 0.500\}\text{ m}$) capturing C-pillar vortex roll-up and wake evolution. |
| [`ercoftac_case082/wake_planes_yz_35deg.csv`](ercoftac_case082/wake_planes_yz_35deg.csv) | 3,366 | $35^\circ$ | Lienhart, Stoots & Becker (2000/2003) | 5 transverse $y\text{–}z$ LDA cross-flow planes ($x \in \{-0.088, 0.000, 0.080, 0.200, 0.500\}\text{ m}$) across the detached $35^\circ$ wake. |
| [`ercoftac_case082/surface_cp_25deg.csv`](ercoftac_case082/surface_cp_25deg.csv) | 433 | $25^\circ$ | Lienhart, Stoots & Becker (2000/2003) | Static surface pressure coefficient $C_p$ taps over the aft `roof`, `side`, `underbody`, $25^\circ$ `slant`, and `rear_base` ($y \le 0$ half-body). |
| [`ercoftac_case082/surface_cp_35deg.csv`](ercoftac_case082/surface_cp_35deg.csv) | 457 | $35^\circ$ | Lienhart, Stoots & Becker (2000/2003) | Static surface pressure coefficient $C_p$ taps over the aft `roof`, `side`, `underbody`, $35^\circ$ `slant`, and `rear_base` ($y \le 0$ half-body). |
| [`ercoftac_case082/inlet_profiles.csv`](ercoftac_case082/inlet_profiles.csv) | 93 | Both | Lienhart & Schenk (2000) | Upstream hot-wire inflow profiles $0.400\text{ m}$ ahead of the nose ($x = -1.444\text{ m}$ in rear-base coordinates; $y \in \{0.000, 0.200, 0.400\}\text{ m}$). |
| [`ercoftac_case082/body_bl_hotwire_25deg.csv`](ercoftac_case082/body_bl_hotwire_25deg.csv) | 785 | $25^\circ$ | Lienhart & Pashtrapanska (2000) | 17 hot-wire boundary-layer profiles along the central box section (`top`, `side`, and `bottom` underbody walls at $x = -0.500, -0.400\text{ m}$). |

---

## Column Schemas & OpenFOAM Mapping

### 1. `ahmed_1984_drag_breakdown.csv`
Measured at $U_\infty = 60\text{ m/s}$ ($Re_L = 4.29 \times 10^6$) in the DNW $3/4$-open wind tunnel on a stationary ground plane with tared stilts ($A_{\text{ref}} = 0.112032\text{ m}^2$, SAE Paper 840300, Fig. 4). At $\varphi_{\text{crit}} = 30^\circ$, both the attached vortex-dominated state (`high_drag_vortex`, achieved with boundary-layer trip/suction stability) and the naturally stalled separated state (`low_drag_separated`) are recorded.

| Column | Symbol | Units | OpenFOAM Equivalent (`openfoam_common/system/forceCoeffs`) |
| :--- | :---: | :---: | :--- |
| `slant_angle_deg` | $\varphi$ | $\text{deg}$ | `ANGLE` ($0 \text{ to } 40$) |
| `flow_regime` | — | — | `attached`, `high_drag_vortex`, or `low_drag_separated` |
| `cd_total` | $C_W$ ($C_d$) | $[-]$ | `forceCoeffs1` total `Cd` (`nose + box + slant + rear_base`) |
| `cd_forebody_pressure` | $C_K^*$ | $[-]$ | `forceCoeffs_nose` pressure drag `Cd(p)` |
| `cd_slant_pressure` | $C_S^*$ | $[-]$ | `forceCoeffs_slant` pressure drag `Cd(p)` |
| `cd_base_pressure` | $C_B^*$ | $[-]$ | `forceCoeffs_base` pressure drag `Cd(p)` |
| `cd_friction` | $C_R^*$ | $[-]$ | `forceCoeffs1` viscous drag `Cd(v)` (`nose + box + slant + rear_base`) |
| `has_pressure_taps` | — | bool | `true` for the interchangeable rear ends instrumented with static pressure taps ($5^\circ, 12.5^\circ, 30^\circ$); `false` for interpolated component curves |

### 2. ERCOFTAC Case 082 LDA Datasets (`ercoftac_case082/`)
Measured at bulk air velocity $U_b = 40\text{ m/s}$, kinematic viscosity $\nu = 1.5 \times 10^{-5}\text{ m}^2/\text{s}$ ($Re_H = 7.68 \times 10^5$, $Re_L = 2.784 \times 10^6$), freestream turbulence intensity $I_\infty < 0.25\%$, in the LSTM Erlangen $3/4$-open wind tunnel ($1.87 \times 1.40\text{ m}^2$ nozzle, $4\%$ blockage, $40{,}000$ realizations per point; $95\%$ CI $\approx 1\%$ on mean velocity and $1.5\%$ on RMS).

- **3-Component LDA files (`symmetry_whole_*`, `slant_planes_xz_*`, `wake_planes_yz_*`):**
  - Coordinates: `x_m`, `y_m`, `z_m` $[\text{m}]$ (converted from archive `[mm]`).
  - Mean velocity: `u_m_s` ($U_x$), `v_m_s` ($U_y$), `w_m_s` ($U_z$) $[\text{m/s}]$ → compare against OpenFOAM `U` (RANS) or `UMean` (LES/DDES).
  - RMS fluctuations & Reynolds shear stresses: `u_rms_m_s` ($\sqrt{\overline{u'u'}}$), `v_rms_m_s` ($\sqrt{\overline{v'v'}}$), `w_rms_m_s` ($\sqrt{\overline{w'w'}}$) $[\text{m/s}]$; `uv_m2_s2` ($\overline{u'v'}$), `uw_m2_s2` ($\overline{u'w'}$) $[\text{m}^2/\text{s}^2]$; and derived turbulent kinetic energy `tke_m2_s2` $= \frac{1}{2}(\overline{u'u'} + \overline{v'v'} + \overline{w'w'})$ $[\text{m}^2/\text{s}^2]$ → compare against OpenFOAM `UPrime2Mean` (`xx`, `yy`, `zz`, `xy`, `xz` components) or RANS `k`.
  - Third-order triple moments: `uuu_m3_s3`, `vvv_m3_s3`, `www_m3_s3`, `uuv_m3_s3`, `uuw_m3_s3`, `uvv_m3_s3`, `uww_m3_s3` $[\text{m}^3/\text{s}^3]$.
- **2-Component Slant Boundary-Layer files (`slant_bl_symmetry_*`):** Same convention for streamwise/vertical components (`u_m_s`, `w_m_s`, `u_rms_m_s`, `w_rms_m_s`, `uw_m2_s2`, and 3rd moments) measured down to $\sim 1.6\text{ mm}$ above the slant surface.
- **Surface Pressure files (`surface_cp_*`):** `x_m`, `y_m`, `z_m` $[\text{m}]$, dimensionless `cp` $= (p - p_\infty) / (\frac{1}{2}\rho U_b^2)$, and `surface_region` (`roof`, `side`, `underbody`, `slant`, `rear_base`) → compare against OpenFOAM `p / (0.5 * 40^2) = p / 800` (since kinematic pressure $p/\rho$ is used with $p_\infty = 0$).
- **Inlet Profiles (`inlet_profiles.csv`):** Note that in the raw ERCOFTAC `inlet-y*.dat` files, $x = -0.400\text{ m}$ was referenced to the *nose* ($x_{\text{nose}} = 0$). Here `x_m` has been shifted by $-1.044\text{ m}$ to **`-1.444000 m`** so it sits in the exact same rear-base coordinate frame as every other file.

---

## Primary References

1. **Ahmed, S. R., Ramm, G., & Faltin, G. (1984).** *Some Salient Features of the Time-Averaged Ground Vehicle Wake.* SAE Technical Paper 840300. [https://doi.org/10.4271/840300](https://doi.org/10.4271/840300)
2. **Lienhart, H., Stoots, C., & Becker, S. (2000).** *Flow and Turbulence Structures in the Wake of a Simplified Car Model (Ahmed Model).* DGLR Fach-Symposium der AG STAB, Universität Stuttgart. Hosted in **ERCOFTAC Classic Collection Database — Case 082**: [http://cfd.mace.manchester.ac.uk/ercoftac/doku.php?id=cases:case082](http://cfd.mace.manchester.ac.uk/ercoftac/doku.php?id=cases:case082)
3. **Lienhart, H., & Becker, S. (2003).** *Flow and Turbulence Structure in the Wake of a Simplified Car Model.* SAE Technical Paper 2003-01-0656. [https://doi.org/10.4271/2003-01-0656](https://doi.org/10.4271/2003-01-0656)
4. **Meile, W., Brenn, G., Reppenhagen, A., Lechner, B., & Fuchs, A. (2011).** *Experiments and numerical simulations on the aerodynamics of the Ahmed body.* CFD Letters, 3(1), 32–39. [https://www.akademiabaru.com/submit/index.php/cfdl/article/view/3333](https://www.akademiabaru.com/submit/index.php/cfdl/article/view/3333)
5. **Rossitto, G., Sicot, C., Ferrand, V., Borée, J., & Harambat, F. (2016).** *Influence of afterbody rounding on the pressure distribution over a fastback vehicle.* Experiments in Fluids, 57(3), 43. [https://doi.org/10.1007/s00348-016-2120-1](https://doi.org/10.1007/s00348-016-2120-1)
6. **Guilmineau, E. (2008).** *Computational study of flow around a simplified car body.* Journal of Wind Engineering and Industrial Aerodynamics, 96(6–7), 1207–1217. [https://doi.org/10.1016/j.jweia.2008.02.002](https://doi.org/10.1016/j.jweia.2008.02.002)
7. **Ashton, N., Maddix, D. C., Gundry, S., & Shabestari, P. M. (2024).** *AhmedML: High-Fidelity Computational Fluid Dynamics Dataset for Incompressible, Low-Speed Bluff Body Aerodynamics.* arXiv:2407.20801. [https://doi.org/10.48550/arXiv.2407.20801](https://doi.org/10.48550/arXiv.2407.20801)
8. **Möller, S., Suzzi, D., & Meile, W. (2008).** *Investigation of the flow around the Ahmed body using RANS and URANS with various turbulence models.* 3rd OpenFOAM Workshop, Politecnico di Milano. [TU Graz Archive](https://online.tugraz.at/tug_online/voe_main2.getVollText?pDocumentNr=81599)
