from pathlib import Path
import csv,statistics as st
root=Path(__file__).resolve().parent
def read(f):return list(csv.reader((root/f).open()))[1:]
rows=read('runs.csv')
assert len(rows)==4608 and 'checks passed' in (root/'log.txt').read_text()
def band(v):
 x=sorted(v)
 return f'{st.median(x):.1f} <small>[{x[int(.05*len(x))]:.1f} – {x[int(.95*len(x))]:.1f}]</small>'
table=''
names=['Drop · stiff','Drop · resilient','Pivot · stiff','Pivot · resilient']
for i,name in enumerate(names):
 a=list(zip(*[list(map(float,x)) for x in rows if int(x[0])*2+int(x[1])==i]))
 table+='<tr><td>'+name+''.join('<td>'+band(a[j]) for j in [4,5,10,6,7])
test=''.join(f'<tr><td>{n}<td>{d}<td>{float(f):,.0f}<td>{float(e):+.2f}%' for n,d,k,f,e,x in read('check.csv'))
bars=''
for i in range(9):
 m=st.median(float(x[4]) for x in rows if x[:3]==['1','0',str(i)])
 n,d=read('check.csv')[i][:2]
 bars+=f'<div>n {n} · D {d} <span style="width:{m*2:.2f}%"></span> {m:.1f} kN</div>'
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Bare head | Rink safety</title>
<style>body{margin:4% auto;width:92%;max-width:950px;background:#faf8f2;color:#153440;font:17px/1.55 system-ui}h1,h2{font:2rem Georgia}h1{font-size:clamp(2.3rem,6vw,4rem);margin:10px 0}article{padding:18px;background:#ffebd8;border-left:5px solid #af4c1e}section{overflow:auto}table{width:100%;text-align:right;border-collapse:collapse;background:white;font-variant-numeric:tabular-nums}th,td{padding:10px;border-bottom:1px solid #ddd;white-space:nowrap}td:first-child,th:first-child{text-align:left}th{background:#183946;color:white}small{display:block;color:#4f616a}span{background:#247b78;height:13px;display:inline-block}a{color:#00665d}details{margin:24px 0}summary{font-weight:bold;cursor:pointer}div{font:14px/1.8 monospace}</style>
<b>RINK SAFETY &nbsp; / &nbsp; BARE HEAD 01</b><h1>Unbroken rear fall</h1>
<p>68 in · 225 lb · hardwood floor scenarios · 4,608 simulations</p>
<article><b>The intact-head assumption fails a plausibility check at rink speeds.</b> In the stiff pivot, 86% of modeled peak loads exceeded 14.1 kN, the maximum observed in a separate study of failure at several skull sites and loading rates. This comparison flags extrapolation. It gives neither an individual failure threshold nor a fracture or concussion probability.</article>
<h2>What the intact model demands</h2>
<p>Two entries into contact, each on two assumed floor structures. Drop starts at 5.82 m/s. Pivot starts at 6.60 m/s downward with 0.46 m/s tangential speed and −3.83 rad/s pitch. No arm or torso arrest precedes contact. In every run the first maximum normal load preceded modeled torso support. The torso still couples through the neck.</p>
<section><table><tr><th>Case<th>Normal kN<th>Raw head g<th>Peak force ms<th>Angular rad/s²<th>Relative angle °"""+table+"""</table></section>
<p>Median [5th–95th percentile] across equally weighted engineering scenarios. No population confidence or error guarantee. All outputs assume continued skull integrity. Floor force and head acceleration differ because friction and neck loads also act. The raw g values cannot be directly compared to filtered helmet results. The angular response is especially sensitive to neck and rebound assumptions.</p>
<h2>How much does contact mechanics matter?</h2>
<p>Each bar shows stiff-pivot median normal force for a different power n and damping D. All nine laws match the same low-speed force. The larger spread here is structural uncertainty.</p>"""+bars+"""
<h2>Two adult drop tests</h2><p>Six adult donor heads, occiput onto flat rigid aluminum. Fit 15 cm at 1.71 m/s to 3,785 ± 309 N. Reserve 30 cm at 2.42 m/s for comparison to 5,775 ± 835 N. These are aggregate measurements from the same study. The second speed checks peak force only. It provides no independent check of angles, duration or rink response.</p>
<table><tr><th>Power<th>Damping<th>30 cm N<th>Error"""+test+"""</table>
<details open><summary>Mechanical model and assumptions</summary>
<p>Six degrees of freedom for an ellipsoidal head with moving contact, principal inertia scaled by mass, friction and a normal spring–damper floor mode. The head rotates about its mass center. An elastic and viscous link at a 75 mm lever couples to a translating torso point with delayed unilateral support. No vertebral anatomy, muscle control, torso rotation or articulated leg dynamics. The fall speeds are initial conditions.</p>
<p>Effective scalp plus skull force F = K δⁿ max(0, 1 + D δ̇/v₀) for positive compression δ. K is fitted separately per law. No separate scalp layer, crack initiation or post-failure physics. Lab effective mass 3.28 kg inferred from 4.8 J at 1.71 m/s. The rink uses 4.1–5.1 kg, head semi-axes 115/78/100 mm, offsets ±12/8 mm, friction 0.1–0.5 and neck scale 0.25–1.25. Torso gap 20–80 mm. Floor modes use 8 or 5 kg, 5 or 1 MN/m, 2800 or 1100 N·s/m with ±20% variation. Actual rink properties unknown.</p>
<p>128 paired Sobol settings per law and case. K varies by the undamped scaling implied by ±309 N. Time step 2 µs, 50 kHz output for 30 ms. Peak angular acceleration uses a 300 Hz forward–reverse Butterworth filter. Three uncoupled linear oscillators driven by the head’s local angular acceleration estimate relative angle magnitude. No tissue stress, brain pressure, strain or clinical outcome is resolved.</p>
<p>Checks cover impulse, elastic rebound, mirrored offsets and central symmetry. Halving the integration step changed the four main peak metrics by less than 0.04% in 36 selected runs. Numerical agreement does not validate anatomy.</p></details>
<p><a href="https://scholars.duke.edu/publication/1040197">Loyd adult drops</a> · <a href="https://doi.org/10.1007/s10439-022-03099-5">Force data, Table 2</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/8683617/">Yoganandan failure experiments</a> · <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC7175617/">Brain oscillators</a> · <a href="https://github.com/pnathan/rink-safety/tree/main/bare">Code</a></p></html>"""
(root/'Bare-head.html').write_text(page)
