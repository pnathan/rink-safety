# Segmented cervical mechanics

## 1. What changed

This supplement supersedes the single-neck portions of the [baseline specification](Model.html). The attached BASE.md contains the baseline equations. The standing-height reference is 1.727 m with total mass 102.058 kg including skates. No arm catch or helmet is modeled. Two questions remain separate.

- Does the new representation improve the motion of the head during an externally measured trunk perturbation?
- How does an indirect, body-only impulse affect the predicted head response? The numerical strain output at fall severity has no established conversion to human concussion risk.

The segmentation is sagittal. Seven rigid bodies representing the effective mass of vertebrae and surrounding tissue join T1 to the skull. Eight hinges replace the former single pitch hinge. Tilt and yaw are retained at the upper junction only. The full system has 25 velocity degrees of freedom. This cannot resolve lateral motion at each level or individual ligament and disc loads.

## 2. Geometry and generalized coordinates

The baseline rigid-body equations and sign conventions apply. At neutral, positive x points anteriorly and z points up. Positive y-axis pitch flexes the head. Let $i=0,\ldots,7$ enumerate C7/T1, C6/C7, C5/C6, C4/C5, C3/C4, C2/C3, C1/C2, skull/C1. Relative joint deviations are $q_i$, in radians. Zero means the reference geometry. From Table 1 of [the female neck study](https://doi.org/10.3390/app15126519) take relative angles in caudal-to-cranial order and reverse the rotation sign to put C7 anterior to T1 as in Figure 3.

$$
\beta_i=-\frac{\pi}{180}(-20.8,5.6,5.2,4.7,5.3,3.8,1.2,-5.0)_i.
$$

For planar motion with T1 orientation $B$ the segment angles and attachment points satisfy

$$
\phi_i=B+\sum_{j=0}^i(\beta_j+q_j),\quad
p_{i+1}=p_i+L_i(\sin\phi_i,0,\cos\phi_i).
$$

C7 through C3 have length 14.4 mm and mass 94.6 g each. C2 and C1 have length 14.5 mm and mass 95.3 g each. Total 0.6636 kg is transferred from the pelvis for the full-body experiment. Each segment's center is halfway along its axis. For a uniform cylinder with $a=49.2$ mm, transverse inertia is $m(3a^2+L^2)/12$ and axial inertia $ma^2/2$. No contact geometry is attached to the neck cylinders. The skull center is 55 mm beyond the last joint. That offset, the 3.47 kg sled head's inertia (0.017, 0.018, 0.012 kg m²), and the cervical force laws are approximations. The mass follows Table 1. Full-body trials use the baseline head masses and inertias.

In the falls, translate the root to preserve the original neutral skull center at the nominal chain length. Then add $(L_{\mathrm{draw}}-0.156)/7$ m to each of seven joint spacings and subtract the total increment from the root height. This varies the effective lever with small residual shifts from curvature. The inertial cylinders retain nominal length and inertia. The shoulder and skate constraints are unchanged. The compiled model uses actual 3D frame compositions for pelvis, trunk, tilt and yaw. Summed pitch is the generalized-coordinate diagnostic, not an Euler-angle decomposition of total head orientation during twist.

## 3. Passive and active torque

Define $\theta=\sum q_i$, with the same expression for its time derivative. A common torque $T$ conjugate to $\theta$ does work $T\,d\theta=\sum T\,dq_i$. Thus each hinge receives the same torque, without multiplying the commanded power by eight. The local and global terms are

$$
\tau_i=-kq_i-[c+b A(s)]\dot q_i
-4000\,\operatorname{sgn}(q_i)[|q_i|-\pi/30]_+^3
+T_{\mathrm{active}}+T_{\mathrm{end}}.
$$

The local stop is progressive beyond 6°. The cubic coefficient has units N·m/rad³. For equal slow angles in the linear range the equivalent stiffness is $k/8$. MuJoCo integrates the local viscous terms implicitly. The activity envelope is

$$
A(s)=\max(0,\min(1,(s-.080)/.040,(.180-s)/.030)).
$$

$s$ is time from sled onset or first non-skate body contact. The 80–120 ms rise, plateau until 150 ms and release at 180 ms follow the timing in the published Figure 6 discussion. The amplitudes are fitted effective coefficients, not measured EMG. The sled uses $T_{\mathrm{active}}=0$ and the time-varying viscous response. In falls we additionally apply the earlier muscle drive

$$
T_{\mathrm{active}}=M_0 a e^{-(\theta/0.85)^2/2}
\operatorname{clip}(1-\dot\theta/12,0.05,1.35)-a(14\theta+1.2\dot\theta).
$$

The activation, onset, twist and lower-body commands are specified in baseline Section 5. This transfer combines two possible contributions to damping. It may double-count some muscle effects. The activation is not a closed-loop reflex model.

### Total-range intervention

The initial experiment used local stops alone. In 144 of 576 recess trials, the total absolute angle exceeded 90°. This prompted an explicit structural sensitivity run. With $\sigma=\operatorname{sgn}\theta$, define $d=[|\theta|-\theta_*]_+$, where $\theta_*=0.90$ rad for flexion and 1.05 rad for extension. We used the former model's soft-limit onsets as engineering reference values.

$$
T_{\mathrm{end}}=-\sigma\{1200d^3+12d[\sigma\dot\theta]_+\}.
$$

The conservative term stores $300d^4$ J. The damping term dissipates $12d[\sigma\dot\theta]_+^2$ W. There is no angle clipping. LOCAL_ONLY removes this term. These coefficients are analyst choices. Absence of angles above 90° after this intervention is not validation. The term activates in 572 of 576 recess runs, so the result depends heavily on assumed end-range behavior.

## 4. Sled input, calibration and validation

The primary no-head-restraint study used three female volunteers. We use a frame translating with T1, without rotating that frame. The root coordinate is the absolute C7 pitch deviation, so subtract $B$ and $\dot B$ when evaluating its relative angle and rate. In generalized forces add $k B + (c+bA)\dot B$ at that joint. Apply effective gravity $(-\ddot x_B,0,-g-\ddot z_B)$. These operations impose the translational and rotational base excitation without a moving head support. For the one-pivot comparison use the archived differential equation, effective inertia, activation and calibrated coefficients in baseline Section 6. This is a comparison between model generations, not an isolated test of vertebra count.

- Primary forcing is the previous 25 ms spline reconstruction of Figure 10, ensuring a matched input. The head's world displacement is its displacement relative to the translating frame plus double-integrated base acceleration. Both start with zero frame velocity. The reference figure uses a sled coordinate system. Do not treat reconstructed translation as absolute laboratory travel.
- The alternate input is a visually approximated acceleration sequence sampled at 10 ms from Figure 7. It retains the same pitch spline. Displacement and acceleration reconstructions are not constrained to integrate to one another. Differences in reference frames, filtering and chart precision matter.
- For the secondary study, approximate mean T1 inputs from Figure 11 of [the earlier rear-impact study](https://doi.org/10.1243/09544070JAUTO467). Keep the female anatomy and primary fit unchanged. Study populations differ. This is a qualitative transfer test. No raw trial or subject-level acceleration residuals are available.
- Initial posture checks distribute 8° or 16° of flexion equally across the joints and report change from that posture. This can introduce preload and is not a reproduction of the paper's muscle equilibration.

The fit minimizes $[E(0.2)-35]^2+[E(0.25)-50]^2$ in squared degrees, where $E$ is extension relative to T1. Targets are approximate readings inherited from the earlier appraisal of Figure 11. The 300 ms reference is an approximate 50–60° range. It did not enter the objective but was already known. Neither the late check nor the other times constitute an independent validation cohort.

| Parameter | Primary grid | Additional sensitivity values |
|---|---|---|
| $k$ N·m/rad | 8 through 72 by 4 | none |
| $c$ N·m·s/rad | 0.5, 1, 1.5, 2, 3, 4, 5, 6 | 8, 10, 14 |
| $b$ N·m·s/rad | 0, 1, 2, 4, 8 | 12, 16, 24, 32 |

The 680-point primary grid selects (24,6,8). Both damping terms are at upper bounds. The expanded 1,683-point grid selects (8,0.5,32), again a boundary solution. Do not identify either triplet with tissue properties. The primary replay gives 43.44°, 45.74° and 45.21° at 200, 250 and 300 ms. The earlier one-pivot replay gives 40.05°, 36.02° and 28.52°. The wider fit reaches 51.25° at 300 ms, yet its most negative acceleration is about −725 rad/s² versus −206 rad/s² in the primary run. The alternate forcing reduces the primary 300 ms result to 36.87°.

The secondary run gives roughly −240 rad/s² at 84 ms and +96 rad/s² at 150 ms. The earlier published computational curve in Figure 14 is approximately −250 rad/s² around 70–80 ms and +100 rad/s² near 200 ms. These are comparisons to a published simulation plotted with scattered volunteer curves. They are not an experimental acceptance corridor. The rebound timing differs materially.

## 5. Numerical protocol and interpretation

Sled fitting uses 0.2 ms Euler steps, replay 0.1 ms and refinement 0.05 ms. Output is sampled each millisecond. Head acceleration is calculated from the solver's acceleration state at the head center. The x channel is world-axis specific acceleration, not an anatomically aligned sensor measurement. Trial time starts at input onset. Check the sampled extrema as well as end points. The half-step 300 ms angle differs by less than 0.01°.

The full falls retain the earlier 24 draws, three surfaces, two turns, four activation profiles and two contact policies. The ordinary plane lets the head contact when its support point intersects the surface. A paired artificial recess removes all direct head force. It is not physically equivalent to avoiding a head strike on level ground. The recess test integrates the entire body arrest and recoil for 350 ms. Opposed bending counts time after body contact when the upper three and lower five pitch sums have opposite signs and each magnitude exceeds one degree. It is a descriptor of shape, not a neck injury classifier.

The same 24-shell linear tissue calculation in baseline Sections 8–9 runs in both cases. Its highest mild MRI comparison value was 0.053. All recess outputs exceed it, so no absolute strain or concussion percentage is inferred. The model has no clinical outcome mapping, damage mechanics, individual injury history or treatment recommendation.

Numerical checks include mass conservation by construction, zero recess force, identical paired behavior when neither trajectory strikes the floor, matched first body contact, and 48 hardwood pairs for each perturbation. The median absolute fractional change is calculated as the median of $100|E'_{95,\max}/E_{95,\max}-1|$. This measures numerical or structural sensitivity, never incidence or confidence.

## 6. Source map

- chain.hpp defines the cervical geometry, effective masses, segment damping and end resistance. body.xml supplies the pre-existing torso and limb geometry. The generator replaces the head subtree.
- sled.hpp and fit.cpp define the base inputs, model grid and seven sensitivity or transfer replays. neck.hpp contains the legacy comparator, spline and muscle activation. audit.cpp draws the charts from saved trajectories.
- fall.hpp, tissue.hpp and main.cpp perform the matched full-body and tissue integration. checks.csv includes solver-step, alternate-fit and shear-modulus perturbations. unrestricted retains the original local-only response.
- [2025 female cervical study](https://doi.org/10.3390/app15126519), Table 1 and Figures 3, 6, 7, 10 and 11. [Earlier sled analysis](https://doi.org/10.1243/09544070JAUTO467), Figures 11 and 14. [Backward fall study](https://pubmed.ncbi.nlm.nih.gov/28843128/). [Mild-motion MRI](https://pmc.ncbi.nlm.nih.gov/articles/PMC8049176/). Further references are in the baseline specification.
