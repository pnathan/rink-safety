# Articulated falls, indirect loading and brain deformation

## 1. Question and scope

A barefoot-equivalent standing height of 1.727 m and total system mass of 225 lb (102.058 kg including modeled skates) define a reference skater. How much rotational loading can the brain experience if a body lands and the head never makes contact? Which results survive plausible changes in neck mechanics? A mechanical simulation cannot by itself determine whether an individual sustained a clinical concussion.

There are three distinct experiments.

1. **Ordinary plane.** Let the entire body fall. Head contact is enabled. If the head remains above the floor, this is a naturally avoided head impact in the simulation.
2. **Recess.** Give the head a virtual opening with unlimited clearance while preserving all other ground contacts. This is a counterfactual body-only impact, including subsequent recoil. A negative minimum head height measures how far it would extend into that opening. No catcher, head restraint, fictitious upward force or imposed skull trajectory is used. It is physically different from avoiding contact on flat ground.
3. **Sled.** Reconstruct a mild published trunk perturbation without a head restraint, independently of the fall solver. Use it to constrain the passive sagittal joint. Do not equate a seated rear impact with a rink fall.

The reference cases have no arm catch. Shoulder and pelvic impact can precede the head. The earlier head-first scenario that excluded all torso arrest used prescribed initial impact states and is archived separately. Results across these experiments cannot be interpreted as matched helmet attenuation ratios. No human should attempt to reproduce the scenarios.

## 2. Traceability

The executable in this directory uses C++20 and MuJoCo 4.2.0. Angles are in radians unless explicitly labeled. Internal units are kg, m, s, N, N m, Pa and Pa s. Spatial vectors are right-handed with world x anterior at neutral, y left and z vertical upward. Skull-local x, y, z rotations correspond to coronal, sagittal and axial motion. Positive pitch flexes the neck. Reference gravity is $g=9.80665$ m/s².

| Component | Definition | Implementation |
|---|---|---|
| Mass, joint frames, ground proxies | Sections 3–4 | body.xml and Motion in fall.hpp |
| Muscle and passive moments | Section 5 | neck.hpp and simulate in fall.hpp |
| Independent neck calibration | Section 6 | Curve, sled and fitNeck in neck.hpp |
| Skull and floor | Section 7 | simulate and Deck in fall.hpp |
| Brain mechanics | Sections 8–9 | Brain and pulse in tissue.hpp |
| Trials and checks | Sections 10–11 | main.cpp, report.hpp and CSV outputs |

## 3. Generalized mechanics

Let $q$ contain the floating pelvic position and unit quaternion, then the joint angles. Generalized velocity $u$ uses a three-component angular velocity for the pelvis. The 19 position coordinates represent 18 velocity degrees of freedom. In MuJoCo notation,

$$
\dot q = H(q)u,\qquad
M(q)\dot u+b(q,u)=\tau_{\mathrm{passive}}+\tau_{\mathrm{active}}
+J_b^T\lambda_b+J_h^TF_h .
$$

$H$ is the quaternion kinematic map. $M$ is the joint-space inertia assembled from the rigid bodies. $b$ includes gravity, centrifugal and Coriolis terms. $J_b$ maps generalized velocity to body contacts and joint limits. $J_h$ maps it to the material point on the head. Internal joint moments generate reactions through the articulated equations. There is no prescribed head velocity after release. Relative brain motion is driven one way from the skull. Brain mass and inertia are already included in the head.

The integrator is MuJoCo Euler with its implicit joint damping, split at mj_step1 and mj_step2 to add state-dependent forces. Body contacts and limits use the pinned engine's regularized unilateral constraint solver. More explicitly, with zero-force acceleration $a_0$ and active constraint Jacobian $J$, the dual contact problem has the form

$$
\min_{\lambda\in\mathcal K}
\tfrac12\lambda^T(JM^{-1}J^T+R_c)\lambda+
(Ja_0-a_{\mathrm{ref}})^T\lambda .
$$

The admissible cone $\mathcal K$ imposes unilateral normals and pyramidal friction. $R_c$ is the solver's impedance regularizer and $a_{\mathrm{ref}}$ its spring-damper reference acceleration. The XML, version and overrides are part of the specification. The ground and body geoms have contact dimension 3, impedance parameters 0.6, 0.88, 0.02 and damping ratio 1. Body time constants are 6, 8 and 21 ms for rigid, wood and mat. The skate time constant is 4 ms with higher contact priority. Sliding friction is 0.45 for body and 0.025 for skate contacts. The body uses spheres against a plane. Geom masks disable self-collision. This omits self-bracing, soft tissue detail and wheel steering. Body compliance and the head's local deck oscillator are separate approximations. No wave propagates between them.

### Segment ledger

The canonical positions, local diagonal inertias and limit settings are stored literally in body.xml. Left and right thigh masses are 12 kg each, shanks 5 kg each, skate plus foot 2 kg each. Thigh and shank lengths are 425 and 420 mm. Ankle neutral height is 110 mm. The 43 kg torso includes the arms. The pelvis absorbs the head mass variation, $m_p=225(0.45359237)-38-43-m_h$. Pelvic inertia is fixed. Hip, knee and ankle are one-axis pitch hinges on each side. The torso has pitch, lateral bend and twist at 120 mm above the pelvic origin. The head center is a further 537 mm above the torso origin, with a three-axis neck pivot below it. Upright crown height is $0.955+0.120+0.537+0.115=1.727$ m before the small contact eccentricity.

Joint moments for linear hinges are $-kq-cu$ with additional unilateral soft limits as in body.xml. Hip, knee and ankle $(k,c)$ are (180,16), (100,10), (110,6). Torso bend, side and turn are (175,16), (140,12), (60,6). Neck tilt and yaw are (26,1.2), (18,1). Pitch is given below. Torque stiffness and damping units are N m/rad and N m s/rad.

## 4. Anatomy and release

The ensemble is an engineering design, without a fitted joint population distribution. For draw $i=0,\ldots,23$ define $u_b$ by reversing the base-$b$ digits of $43i+42$ after the radix point. For bounds $[l,h]$ take $l+(h-l)u_b$. The same draw is used on both sides of each matched contrast. The prime bases 2,3,5,7,11,13,17,19,23,29,31 correspond respectively to the following rows.

| Quantity | Bounds |
|---|---|
| Head mass | 3.8–5.0 kg |
| Neck pivot to head center | 130–170 mm |
| Shoulder contact radius | 77–117 mm |
| Shoulder-center half spacing | 150–200 mm |
| Effective brain radius | 65–75 mm |
| Flexion capacity | 11–19 N m |
| Response onset delay | 66–131 ms |
| Head friction | 0.12–0.45 |
| Backward lean | 0.16–0.34 rad |
| Initial backward pitch rate | 0.45–1.60 rad/s |
| Skull contact offset along local z | −10 to 10 mm |

Head inertia in local axes is $\operatorname{diag}(0.022,0.0242,0.0159)(m_h/4.6)(R/0.070)^2$. Radius is a size proxy. The skull contact ellipsoid stays fixed, and varying brain radius does not add a second mass. These choices are illustrative, not measurements of an individual. See anatomy.csv for the exact design.

At release the pelvis is rotated about y by $-\ell$. The ankles rotate by $+\ell$ so the skates start flat. Shift the pelvis vertically to let the lowest 40 mm wheel sphere touch the plane. Pelvic linear velocity is $-0.955\,\Omega(\cos\ell,0,\sin\ell)$ and angular velocity is $(0,-\Omega,0)$. The ankles initially counter-rotate at $+\Omega$. Other joints begin at rest. No extra forward skating speed is imposed. The model begins after imbalance has started.

## 5. Muscular and passive response

Let $q_n$ be relative pitch, $w_n=\dot q_n$, $d$ neural drive and $a$ activation. Starting at zero, integrate $\dot a=(d-a)/T$ with an exact zero-order hold,

$$
a_{j+1}=a_j+(d-a_j)(1-\exp(-\Delta t/T)),\qquad
T=0.035\ {\mathrm{s}}\ (d>a),\quad 0.065\ {\mathrm{s}}\ {\mathrm{otherwise}}.
$$

With $[x]_+=\max(x,0)$, the net pitch moment, excluding engine soft limits, is

$$
\begin{aligned}
\tau_n={}&M_0 a\exp[-(q_n/0.85)^2/2]
\operatorname{clip}(1-w_n/12,0.05,1.35)\\
&-(k+14a)q_n-(c+1.2a)w_n\\
&-800\operatorname{sgn}(q_n)[|q_n|-0.56]_+^3 .
\end{aligned}
$$

$M_0$ is an isometric flexion capacity. The Gaussian and clipped velocity law approximate changing leverage and shortening or lengthening. Activation-dependent stiffness and damping represent cocontraction. The progressive term resists end-range rotation before the engine's soft limits at −1.05 and +0.90 rad. This is a phenomenological muscle group, not a vertebra-by-vertebra or individual-muscle model. The chosen constants for activation, cocontraction, force-length, force-velocity and end range are hypotheses. Recorded electrical activity cannot directly specify force.

| Drive index | Activation target | Onset | Whole-body effort |
|---|---:|---|---:|
| 0 late | 0.150 | First non-skate body contact + delay | 0 |
| 1 moderate | 0.445 | Release + delay | 0.750 |
| 2 stronger | 0.675 | Release + delay | 0.965 |
| 3 prepared | 0.753 | Release + delay | 1.120 |

Before onset $d=0$. The command persists over the analysis window. The late case is a delayed response, not a direct simulation of spinal reflex circuitry. Independently, $r=\operatorname{clip}((t-t_{\mathrm{delay}})/0.10,0,1)$ drives the optional torso twist at $34r$ N m. The effort $E$ adds $155Er$ N m to trunk pitch, $-155Er$ to each hip and $98Er$ to each knee. These represent prescribed flexion strategies. The larger efforts were explored to produce some no-contact outcomes. A drive comparison changes posture and neck activity simultaneously and cannot isolate a treatment effect.

## 6. Whiplash calibration independent of any skull contact

The female JARI volunteer study used three healthy participants, a rigid seat and no head restraint. Figures 10–11 of the 2025 reanalysis supply approximate motion corridors. A natural cubic spline through manually approximated 25 ms knots of T1 x, z and pitch supplies the motion of the base. The exact knots are in neck.hpp. The digitization is approximate and does not recover the raw experiments. Acceleration is especially sensitive to the shape of the interpolant.

For this check only, let $Q$ be absolute head pitch, $B$ prescribed T1 pitch, $q_n=Q-B$, $m=3.9$ kg, $L=0.15$ m and $I=0.020$ kg m². The center is at $(x+L\sin Q,z+L\cos Q)$. The planar balance about the translating pivot is

$$
(I+mL^2)\ddot Q=\tau_n+mL[(g+\ddot z)\sin Q-\ddot x\cos Q].
$$

Initial absolute angle and rate are zero. Use semi-implicit Euler at 0.1 ms, activation onset 80 ms, target 0.15 and capacity 15 N m. Choose $k=8,10,\ldots,36$ and $c=0.6,0.7,\ldots,3.0$ minimizing squared degree errors in relative angle at 200 and 250 ms against rounded chart targets −35° and −50°. Compare 300 ms separately with the approximate −50° to −60° late corridor. This last time is withheld within the same experiment. It is not an independent cohort. The optimum touches the low-stiffness bound. Do not interpret it as an identified anatomical constant. The former 32 and 1.4 pair is compared under the same new torque law.

The fall uses this sagittal fit at a different body size, load direction and severity. It can fail outside the calibration setting. A second check compares flat-mat impact velocities with Choi et al. The stimulus levels borrow the published mean EMG values, so that check is partly informed by the same study. The lower-limb strategy and floor were not measured there for this implementation.

## 7. Unhelmeted contact

Let $A$ be the orientation matrix from skull to world, $c$ the head center, $\hat z$ world up and $D=\operatorname{diag}(0.100,0.078,0.115)$ m. The minimum-height point on an eccentric ellipsoid is

$$
n=A^T\hat z,\quad
r=A\left(-D^2n/\|Dn\|+e\hat z_{\mathrm{local}}\right),\quad
x_c=c+r,\quad v_c=\dot c+\omega\times r .
$$

The material point velocity differs from the derivative of the point of geometric support. Let $f$ be positive downward surface motion. Then $\delta=-x_{c,z}-f$, $\dot\delta=-v_{c,z}-\dot f$. With first-touch reference $v_*=\max(0.75,\dot\delta_{\mathrm{first}})$ m/s,

$$
N=K[\delta]_+^{1.5}[1+1.2\dot\delta/v_*]_+,\qquad
F_h=N\hat z-\mu N\,v_{c,\parallel}/\sqrt{\|v_{c,\parallel}\|^2+0.03^2}.
$$

Here $K=25,662,496.64$ N/m$^{1.5}$ is the middle contact law in bare/check.csv, fitted to an adult occipital 15 cm rigid drop. It predicts 5,723 N versus 5,775 N at 30 cm. Higher-energy impacts, other sites and damage were not fitted. The local torque is applied through the actual lever arm by mj_applyFT. The recess case sets $N=0$ for the entire simulation. It leaves all body constraints enabled.

Rigid concrete fixes $f=0$. Stiff hardwood uses $8\ddot f=N-5\,000\,000 f-2800\dot f$. The 50.8 mm mat uses $0.08\ddot f=N-S$, where $z=[f/0.0508]_+$ and

$$
\begin{aligned}
P&=16.4z^2+1.4[z-.25]_+^2+1150[z-.5]_+^4,\\
S&=\{2\pi(0.09)(0.0508)(6894.757)(1.75)P\\
 &\quad+2\cdot10^7[f-.95(0.0508)]_+\}[1+1.1\dot f/v_*]_+ .
\end{aligned}
$$

This integrates pressure over a paraboloid of 90 mm curvature radius. The derivative of $P$ gives 8.2 and 17.1 psi at 25% and 50% compression before dynamic scaling. The dynamic scale, damping, moving mass, high-compression behavior and support are assumptions. Angles, head contact loads and tissue results beyond material failure must be treated as stress tests.

## 8. Tissue mechanics

The modeled object is a homogeneous near-incompressible viscoelastic sphere of radius $R$ and density $\rho=1040$ kg/m³ with an outer face locked to the skull. Only torsional displacement is resolved. There is no regional anatomy, ventricle, falx, tissue boundary, fiber direction, CSF slip, pressure solution or fracture model. Radial shells can represent propagation of torsional shear, unlike a single lumped angle. They cannot identify the corpus callosum or brainstem.

Let $\theta(r,t)$ be a small rotation vector relative to the skull. The displacement field is $u=\theta\times x$. Its divergence is zero for radially varying $\theta$. Uniform rotation has no strain. The shear modulus is $G$, Kelvin–Voigt viscosity $\eta$. With the common angular inertia factor $8\pi/3$ canceled,

$$
\rho r^4(\ddot\theta+\alpha)=
\partial_r\left[r^4(G\partial_r\theta+\eta\partial_r\dot\theta)\right].
$$

This follows by integrating tangential traction moments on concentric spheres. At the center require regularity and zero torque flux. At the skull $\theta(R,t)=0$. Initialize relative velocity and displacement to zero at release. $\alpha$ is the time derivative of skull angular velocity in local axes. Since $\omega\times\omega=0$, its own rotating-frame derivative gives local angular acceleration. Superposition neglects Coriolis, centrifugal coupling, translation-driven deformation and nonlinear material response. The brain is a one-way observer. It does not exert a second torque on the skeleton.

### Spatial discretization

Divide $[0,R]$ into $N=24$ equal cells of width $\Delta r$. With faces $r_j=j\Delta r$ the cell mass and interior face stiffness factors are

$$
M_i=\rho(r_{i+1}^5-r_i^5)/5,\qquad k_j=r_j^4/\Delta r .
$$

The outer face uses $k_N=2R^4/\Delta r$ for a half-cell distance. The tridiagonal operator $K$ has diagonal $k_i+k_{i+1}$ and neighbors $-k_i,-k_{i+1}$. Thus $M\ddot q+\eta K\dot q+GKq=-M\mathbf1\alpha$. For zero input the continuous semi-discrete energy obeys

$$
\frac{d}{dt}\left(\tfrac12v^TMv+\tfrac12Gq^TKq\right)=-\eta v^TKv\le0 .
$$

### Time integration

Using the measured change of angular velocity $\Delta\omega$ over step $h$, solve for midpoint velocity $v_m$,

$$
\begin{aligned}
[M+(h\eta/2+h^2G/4)K]v_m
&=M(v_0-\mathbf1\Delta\omega/2)-(hG/2)Kq_0,\\
q_1&=q_0+h v_m,\qquad v_1=2v_m-v_0 .
\end{aligned}
$$

The left side is symmetric positive definite and identical each step. A tridiagonal factorization is cached for each trial. This midpoint update has the unforced discrete energy change $-h\eta v_m^TKv_m$. This stability property applies to the linear brain subproblem, not the entire hybrid contact system.

### Strain observable

At radius $r_i^*$ the shear amplitude is $s_i=r_i^*\|\partial_r\theta\|$. Use centered gradients with an even ghost at the center and odd ghost at the fixed surface. For polar angle $\beta$ relative to the local gradient axis, simple shear is $\gamma=s_i\sin\beta$. For uniform solid angle the volume fraction above a given shear $y$ is

$$
P_V(\gamma>y)=\sum_{i:s_i>y}
\frac{r_{i+1}^3-r_i^3}{R^3}\sqrt{1-(y/s_i)^2}.
$$

Invert for 0.05 with 16 bisections. For the resulting $\gamma_{95}$ the maximum principal Green–Lagrange strain of ideal simple shear is

$$
E_{95}=(\gamma_{95}^2+\gamma_{95}\sqrt{\gamma_{95}^2+4})/4.
$$

Record the maximum over time of the spatial percentile. This differs from taking a spatial percentile of independent voxel time maxima. The finite-shear conversion does not repair a small-motion field at large amplitudes. The raw column formal_peak retains such extrapolations for reproducibility only. Do not report them as biological strain or compare to an injury threshold.

## 9. MRI calibration and independent checks

Approximate each MRI stopping pulse by a half sine with published mean initial angular speed $w$ and peak deceleration $A$. Its duration $D=\pi w/(2A)$ ensures the integral stops the head. The code integrates the sine analytically over each step. Initial relative motion is zero. This omits the preparatory acceleration and uses no subject trajectories.

| Condition | $w$ rad/s | $A$ rad/s² | MRI MPS95 range | Use |
|---|---:|---:|---:|---|
| Axial rotation | 3.21 | 212.8 | 0.026–0.053 | Fit to interval midpoint |
| Neck extension | 1.75 | 282.8 | 0.019–0.029 | Withheld motion check |

At 70 mm radius and $\eta=3$ Pa s, bisect $G$ over 1–6 kPa for 18 iterations to target 0.0395. This is a range midpoint, not the reported mean. The result is an effective fitted coefficient conditional on viscosity and boundary assumptions. One scalar cannot determine both. The sphere is isotropic. Differences between axes for these tests arise solely from pulse histories. The two conditions come from the same publication. The check does not validate spatial distribution, regional axonal strain, severe impacts or whiplash injuries.

## 10. Design and numerical checks

24 draws × three surfaces × two twist states × four drive profiles × two head-contact conditions yield 1,152 trajectories. Trial pairs share geometry, strength and initial state. They are neither independent subjects nor an epidemiological sample. Run through 350 ms after the first non-skate body contact. The solver stops at 1.5 s if necessary. The fine step is 20 μs, reduced to 10 μs in repeat trials. Before body contact and above 250 mm clearance, take ten fine steps as one coarse step. Sample the tissue input every ten fine ticks with no future samples. In contrast to an acausal smoothing filter, the pre-contact estimate cannot see a later strike.

The executable checks mass, integration progress, zero tissue response to zero loading, absence of head force in recess runs, paired first-body timing and identical outcomes when the head clears the plane. Mesh refinement doubles radial resolution and halves the tissue step. checks.csv repeats 48 hardwood cases per perturbation. Test 0 halves time steps. Test 1 uses the old linear stiffness and damping coefficients under the new muscle and end-range laws. Tests 2 and 3 multiply the fitted shear modulus by 0.75 and 1.25. An additional linear-neck run removes only the cubic resistance term and recalibrates the neck. Compare linear_bench.csv and linear_neck.csv. High sensitivity is evidence of model dependence.

## 11. Archived solver crosswalk

The previous fall/engine.cpp and fall/model.py implement the same basic coordinate conventions and support point construction. The historical neck lever was 105 mm and pitch stiffness/damping were 32 and 1.4. The historic head contact exponent and loss varied per calibrated law. The previous unidirectional flexion command and twist used a linear 80 ms ramp with fixed asymptotic torque and no activation state. The historical sampler switched at 180 mm or 0.95 s. It stopped 100 ms after head contact or 450 ms after a body impact without head contact.

The archived study.py rotated the measured angular histories into local components, applied a 300 Hz forward–reverse Butterworth filter to angular acceleration and integrated three independent lumped relative angles $I_i\ddot\theta_i+c_i\dot\theta_i+k_i\theta_i=-I_i\alpha_i$. Its $(I,k,c)$ values in SI were (0.016,322.1,1.024), (0.024,493.2,1.824) and (0.022,562.6,1.320). The previous peak angle in degrees is not a tissue strain and has no direct conversion to the new observable. The legacy 20-column ABI is confined to the historical study. The new executable owns its MuJoCo instances and uses no Python objects.

## 12. Evidence and limits

- [Female rear sled reconstruction, figures 10 and 11](https://doi.org/10.3390/app15126519). T1 motion and approximate relative head extension, including the late-time discrepancy.
- [Measured isometric moments](https://pubmed.ncbi.nlm.nih.gov/11568704/). Five female participants, mean flexion 15 ± 4 N m at the lower cervical reference. Transfer to a single pivot is approximate.
- [EMG onset in rear impacts](https://pubmed.ncbi.nlm.nih.gov/10333150/). Short onset of 65.6 ms relative to sled acceleration motivates a latency scale. It does not specify fall reflex timing.
- [Human backward falls](https://pubmed.ncbi.nlm.nih.gov/28843128/). Activation levels and vertical and horizontal speeds.
- [In vivo tagged MRI](https://pmc.ncbi.nlm.nih.gov/articles/PMC8049176/). Motion parameters, MPS95 ranges and regional differences.
- [Rigid adult drops](https://scholars.duke.edu/publication/1040197) and [force review, Table 2](https://doi.org/10.1007/s10439-022-03099-5). Load calibration.
- [Material failure experiments](https://pubmed.ncbi.nlm.nih.gov/8683617/). The upper observed load of 14.1 kN across varied tests is an extrapolation marker only.
- [Two-pound foam compression](https://www.thefoamfactory.com/tech/CrossLinkPolyethyleneTech.html). Data end at 50% compression.
- [Laksari et al.](https://pubmed.ncbi.nlm.nih.gov/31856650/). Historical angle model and directional injury metrics.
- [CDC](https://www.cdc.gov/traumatic-brain-injury/about/index.html). Indirect loading can cause concussion. Model output is not clinical evidence of a diagnosis.

The missing validation target is a measured, head-clear fall with synchronized thoracic motion, six-axis skull kinematics and contact video. Clinical calibration separately needs injury and non-injury outcomes. No output estimates individual concussion probability or clearance to skate.

## 13. Reading the numerical audit

The new segmented-body results remain conditional. The whiplash fit changes the earlier angle predictions but misses the late reference. The soft joint limits can release or absorb work and influence peak angular acceleration. A flagged result may depend on the penalty constraint more than the intended muscle dynamics. Maximum strain is a mechanical diagnostic only. All 576 recessed peaks are beyond the largest reported value of the mild MRI benchmark. In this regime the correct interpretation is **outside the tested domain**, even when a solver produces repeatable numbers.

The implementations are deterministic per draw. In checks.csv the maximum relative change in formal peak across 48 matched half-step pairs was 1.25% rounded. This is a numerical sensitivity result, not a bound on physical error. In the historical regression, all 768 main, 296 check and 288 variant records and the stored example histories were byte-identical after refactoring the interface.
