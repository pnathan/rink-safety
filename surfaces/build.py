import csv,statistics as st
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):return list(csv.reader((root/name).open()))[1:]
data=[list(map(float,r)) for f in ['hard.csv','foam.csv'] for r in read(f)]
assert len(data)==8064 and len(read('stress.csv'))==2160
def group(s,m):
 a=[x for x in data if x[0]==s and x[1]==m]
 assert len(a)==288
 return list(zip(*a))
def fmt(x,p=1):
 a=sorted(x)
 return f'{st.median(x):,.{p}f}<small>{a[14]:,.{p}f} – {a[-15]:,.{p}f}</small>'
surfaces=['Concrete · rigid','Hardwood · stiff','Gym mat · 2 in','Gym mat · 1¼ in']
modes=['Vertical drop','Matched velocity, no spin','Backward pivot','Pivot + twist','Pivot + 30° turn','Turn + twist','Turn + reverse twist']
def table(m):
 t='<div><table><tr><th>Surface<th>Normal kN<th>Raw g<th>Time to peak force, ms<th>Angular rad/s²<th>Spinal axis rad/s²<th>Brain lag °<th>Floor travel mm<th>Late load %'
 for s,label in enumerate(surfaces):
  a=group(s,m)
  t+='<tr><td>'+label+''.join('<td>'+fmt(a[j],int(j not in (5,6,14))) for j in [4,5,10,6,14,7,9])+f'<td>{100*st.mean(a[18]):.0f}'
 return t+'</table></div>'
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Surface and rotation | Rink safety</title>
<style>body{background:#f5f4ef;color:#16303c;margin:36px auto;width:min(94%,1080px);font:17px/1.55 system-ui}h1,h2{font:2rem Georgia}h1{font-size:clamp(2.3rem,6vw,4rem);margin:10px 0}p{max-width:82ch}section{padding:15px;border-left:5px solid #bf611d;background:#fff0d9}div{overflow:auto}table{border-collapse:collapse;background:white;text-align:right;font-size:14px;width:100%;font-variant-numeric:tabular-nums}td,th{padding:10px;border-bottom:1px solid #d6dfdf;white-space:nowrap}td:first-child,th:first-child{text-align:left;position:sticky;left:0;background:#e2efec;color:#103338}th{background:#183946;color:white}small{display:block;color:#526569}summary{cursor:pointer;font-weight:650;padding:10px 0}a{color:#00675a}span{display:inline-block;background:#137e77;height:13px}footer{margin-top:32px}</style>
<b>RINK SAFETY &nbsp; / &nbsp; BARE HEAD 02</b><h1>What changes when you turn?</h1>
<p>68 inches · 225 lb · backward fall without prior arm or torso arrest · 8,064 simulations</p>
<section>These are demands on a hypothetical intact head. Hard-surface loads extend into and beyond published skull failure data. Every 2-inch pivot run compresses the foam beyond its last measured material point. Neither fracture nor concussion probabilities can be read from these numbers.</section>
<h2>Backward pivot at 6.60 m/s</h2>
<p>Median raw peak acceleration. The thinner mat is a sensitivity check.</p>"""
for i,s in enumerate(surfaces):
 m=st.median(group(i,2)[5])
 html+=f'{s}<br><span style="width:{m/7}%"></span> {m:.0f} g<br>'
html+='<p>Each table gives medians and 5th–95th scenario percentiles across 9 head contact laws and 32 paired settings. Scroll horizontally for angular loads. These ranges omit structural error.</p>'+table(2)
html+="""<h2>Rotation has two distinct effects</h2>
<p>On hardwood, twisting about the spine at 6 rad/s while landing squarely more than doubles the median peak acceleration about that axis. The largest overall angular acceleration changes little because pitch dominates. Turning 30° beforehand changes the contact lever arm. With that turn, reversing the direction of twist changes the median resultant peak from 6,163 to 6,712 rad/s² while the linear peak stays near 395 g.</p>
<div><table><tr><th>Hardwood comparison<th>Raw g<th>Resultant rad/s²<th>Spinal axis rad/s²<th>Brain lag °"""
for i,m in enumerate(modes):
 a=group(1,i)
 html+='<tr><td>'+m+''.join('<td>'+fmt(a[j],int(j==7)) for j in [5,6,14,7])
html+='</table></div><h2>Other matched cases</h2>'
for i,m in enumerate(modes):
 if i!=2:html+='<details><summary>'+m+'</summary>'+table(i)+'</details>'
html+="""<h2>How to read the model</h2>
<p>The vertical drop starts at 5.82 m/s. All other cases share 6.5975 m/s normal and 0.4595 m/s tangential speed. The matched control sets every initial angular rate to zero. Pivot adds −3.829 rad/s pitch. Twist adds ±6 rad/s around the long axis, approximately one revolution per second. Turn sets a 30° initial head orientation about that axis. These are prescribed contact states. They do not reconstruct the preceding fall or model a shoulder landing first.</p>
<p>The rotating ellipsoid changes its lowest point, slip speed and moment arm every step. Head translation, three-axis rotation, neck link and delayed torso support are coupled. The torso is a point mass. Brain lag is the maximum magnitude of three modeled relative rotations within 30 ms. It cannot locate tissue strain. The spinal-axis peak is one component of head angular acceleration, not spinal loading. Peaks need not coincide.</p>
<p>Concrete is rigid. Hardwood uses the prior stiff support, 8 kg, 5 MN/m and 2,800 N·s/m, each varied ±20%. Neither floor was measured. Gym mats use a 2 lb/ft³ cross-linked polyethylene example over rigid backing with compression stresses 8.2 and 17.1 psi at 25% and 50%. We integrate a pressure curve over an expanding curved footprint. Densification above 50%, dynamic strength, damping, effective mass and a stiff stop at 95% are assumptions. The torso support delay increases by about half the mat thickness. Surface friction is matched at 0.1–0.5 to isolate compliance.</p>
<h2>Checks and limits</h2>
<p>Late load marks over 100 N at 30 ms, including recontact. About 34% of 2-inch pivot runs reach maximum brain lag in the final millisecond. Extending to 60 ms raised lag by about 5.5% at the 95th percentile of the 2-inch sensitivity sample. Halving neck coupling reduced median paired lag roughly 25–27% across surfaces. Friction strongly affects rotation. The direction of its effect depends on the contact offset. No floor treatment recommendation follows.</p>
<p>Halving the 2 µs step changed the four principal peaks by less than 0.05% in 252 checks. Head calibration uses adult rigid drops at 1.71 m/s with a 2.42 m/s check. Neither validates these higher speeds or the mat. A useful next experiment would record six-axis headform motion and synchronized force and deflection on actual floor samples at multiple angles and speeds.</p>
<footer><a href="https://scholars.duke.edu/publication/1040197">Adult drops</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/8683617/">Skull failure</a> · <a href="https://usgsa.org/understanding-mat-foam/">Mat construction</a> · <a href="https://www.thefoamfactory.com/tech/CrossLinkPolyethyleneTech.html">Foam properties</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/16871001/">Mat dynamics</a> · <a href="https://github.com/pnathan/rink-safety/tree/main/surfaces">Code</a></footer></html>"""
(root/'Surfaces.html').write_text(html)
