// Hand-authored poses tell the contact sequence. They are independent of the
// solver's sampled peaks and do not use a real-time or distance scale.
const release = [[289,233],[310,176],[318,116],[321,79],[321,137],[365,181],5];
const straightPoses = [
 release,
 [[310,231],[313,186],[275,151],[249,124],[282,180],[336,202],-27],
 [[324,234],[284,230],[240,265],[187,212],[209,245],[301,246],-64],
 [[336,239],[285,234],[245,264],[167,253],[209,259],[299,253],-91],
 [[347,242],[294,240],[246,264],[164,245],[212,258],[312,253],-88]
];
const twistPoses = [
 release,
 [[309,232],[302,191],[266,148],[238,132],[270,174],[330,184],-51],
 [[326,235],[291,223],[236,265],[181,205],[206,244],[288,252],-87],
 [[340,240],[285,232],[244,264],[164,253],[208,259],[293,254],-120],
 [[352,244],[294,239],[247,264],[160,246],[210,258],[307,253],-126]
];
const stageStops = [0, .27, .53, .76, 1];
const stages = {
 straight: ['Release', 'Backward descent', 'Body contact', 'Rear head contact', 'Head rebounds'],
 twist: ['Release', 'Torso begins turning', 'Body contact', 'Rear head contact with rotation', 'Rotation continues'],
 slide: ['Release', 'Backward descent', 'Body contact', 'Interface slides at contact', 'Head rebounds'],
 drop: ['Release', 'Free fall', 'Approach', 'Rear head contact', 'Head rebounds']
};

$('scene-board').innerHTML = `<svg viewBox="0 0 520 316" role="img" aria-labelledby="scene-title scene-desc">
 <title id="scene-title">Impact schematic</title>
 <desc id="scene-desc"></desc>
 <defs>
  <pattern id="scene-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#31474e" stroke-width="1"/></pattern>
  <pattern id="floor-hatch" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M0 12L12 0" stroke="#435955" stroke-width="1"/></pattern>
  <marker id="scene-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5 0 10Z" fill="#f6c381"/></marker>
 </defs>
 <rect width="520" height="316" fill="url(#scene-grid)"/>
 <path d="M25 56V24H57M463 24H495V56M25 260V292H57M463 292H495V260" fill="none" stroke="#55716b"/>
 <rect x="43" y="274" width="434" height="16" fill="url(#floor-hatch)"/>
 <path d="M43 274H477" stroke="#8ca7a2" stroke-width="1.5"/>
 <text id="scene-surface" x="476" y="262" text-anchor="end" class="diagram-text">HARDWOOD</text>
 <g id="scene-drop-guide" fill="none" stroke="#f6c381" stroke-dasharray="5 5" marker-end="url(#scene-arrow)"><path d="M180 63V247"/></g>
 <text id="scene-drop-label" x="164" y="150" text-anchor="end" class="diagram-text">1.7272 m</text>
 <path id="scene-path" d="M324 78C272 94 214 151 164 230" stroke="#66877e" stroke-dasharray="4 7" fill="none"/>
 <g id="scene-rider" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path id="scene-back-limbs" stroke="#52736f" stroke-width="9"/>
  <path id="scene-body" stroke="#8ab1a6" stroke-width="19"/>
  <path id="scene-front-limbs" stroke="#a5cbbd" stroke-width="10"/>
  <path id="scene-neck" stroke="#a5cbbd" stroke-width="9"/>
  <path id="scene-skate" stroke="#d6e7df" stroke-width="3"/>
 </g>
 <g id="scene-head" stroke-linejoin="round">
  <path d="M-11 10C-21 2-19-15-6-19C5-23 18-16 19-6L24 0 18 4 16 12 8 15 7 22H-7L-8 13Z" fill="#537c73" stroke="#b3d8c9" stroke-width="1.6"/>
  <path id="scene-shell" d="M-18 10C-27 3-23-18-12-23C2-31 20-23 24-10L9-8-8-2-11 12Z" fill="#9ce4c1" stroke="#c5f1dc" stroke-width="1.3"/>
  <path d="M-12-12L-6-16M0-19L8-19" stroke="#24463f" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="1" cy="0" r="2" fill="#f6c381"/>
 </g>
 <g id="scene-turn" fill="none" stroke="#f6c381" stroke-width="2" marker-end="url(#scene-arrow)">
  <path d="M-38-6C-40-38 11-49 33-24"/>
 </g>
 <g id="scene-slide" class="diagram-text">
  <rect x="49" y="46" width="148" height="80" rx="5" fill="#162b31" stroke="#55716b"/>
  <text x="62" y="66" fill="#d6e7df">INTERFACE DETAIL</text>
  <rect x="70" y="96" width="103" height="11" rx="2" fill="#6a9489"/>
  <rect id="scene-slide-shell" x="69" y="82" width="90" height="10" rx="2" fill="#9ce4c1"/>
  <path d="M69 115H169" stroke="#f6c381" stroke-dasharray="3 4" marker-end="url(#scene-arrow)"/>
 </g>
 <g id="scene-contact">
  <circle r="5" fill="#f6c381"/>
  <path d="M0-3V-62" stroke="#f6c381" stroke-width="2" marker-end="url(#scene-arrow)"/>
  <text x="-8" y="-67" text-anchor="end" class="diagram-text force-label">NORMAL</text>
  <g id="scene-friction"><path d="M6 0H75" stroke="#f6c381" stroke-width="2" marker-end="url(#scene-arrow)"/>
  <text x="80" y="16" class="diagram-text force-label">FRICTION</text></g>
 </g>
 <g id="scene-body-contact"><circle r="5" fill="#9ce4c1"/><path d="M0-7V-31L25-56H81" fill="none" stroke="#9ce4c1"/>
 <text x="27" y="-64" class="diagram-text">BODY CONTACT</text></g>
 </svg>`;

let progress = 0;
let started = null;
let frame = null;
const duration = 5100;
const timeline = $('timeline');

function mix(a, b, t) {
 return a + (b-a)*t;
}

function poseAt(poses) {
 const next = stageStops.findIndex(time => time > progress);
 if (next < 0) return poses.at(-1);
 const t = (progress - stageStops[next-1]) / (stageStops[next] - stageStops[next-1]);
 return poses[next-1].map((a, i) => Array.isArray(a)
  ? a.map((x,j) => mix(x, poses[next][i][j], t))
  : mix(a, poses[next][i], t));
}

const svgAttribute = (id, property, value) => $(id).setAttribute(property, value);
const show = (id, visible) => svgAttribute(id, 'visibility', visible ? 'visible' : 'hidden');
const move = (id, x, y, angle = 0) => svgAttribute(id, 'transform', `translate(${x} ${y}) rotate(${angle})`);
const stageStarts = [0, .12, .53, .76, .87];

function drawScene() {
 const key = selectedScenario;
 const drop = key === 'drop';
 const sliding = key === 'slide';
 const twisting = key === 'twist';
 const stageIndex = stageStarts.findLastIndex(time => time <= progress);
 const [foot, knee, hip, head, shoulder, wrist, angle] = poseAt(twisting ? twistPoses : straightPoses);
 const headX = drop ? 261 : head[0];
 const dropFall = Math.min(progress / .76, 1);
 const headY = drop ? 67 + 186 * dropFall**2 - Math.max(progress - .76, 0)*55 : head[1];
 const contact = stageIndex === 3;
 svgAttribute('scene-body', 'd', `M${hip} L${shoulder}`);
 svgAttribute('scene-neck', 'd', `M${shoulder} L${head}`);
 svgAttribute('scene-front-limbs', 'd', `M${foot} L${knee} L${hip} M${shoulder} L${wrist}`);
 svgAttribute('scene-back-limbs', 'd', `M${foot[0]+12} ${foot[1]+9} L${knee[0]+13} ${knee[1]+8} L${hip} M${shoulder} L${wrist[0]+15} ${wrist[1]-11}`);
 svgAttribute('scene-skate', 'd', `M${foot[0]-8} ${foot[1]+11} h25`);
 move('scene-head', headX, headY, drop ? -90 : angle);
 move('scene-turn', headX, headY);
 move('scene-contact', drop ? 261 : 154, 274);
 move('scene-body-contact', hip[0], 274);
 svgAttribute('scene-slide-shell', 'x', 69 + 22 * Math.max(0, Math.min(1, (progress-.76)/.11)));
 const shift = sliding ? 5 * Math.max(0, Math.min(1, (progress-.76)/.11)) : 0;
 svgAttribute('scene-shell', 'transform', `translate(0 ${shift})`);
 show('scene-rider', !drop);
 show('scene-path', !drop);
 show('scene-drop-guide', drop);
 show('scene-drop-label', drop);
 show('scene-slide', sliding);
 show('scene-turn', twisting ? stageIndex >= 1 : !drop && contact);
 show('scene-contact', contact);
 show('scene-friction', contact && !drop);
 show('scene-body-contact', !drop && stageIndex === 2);
 $('scene-surface').textContent = drop ? 'RIGID SUPPORT' : 'HARDWOOD';
 const stage = stages[key][stageIndex];
 if ($('stage').textContent !== stage) $('stage').textContent = stage;
 $('stage-number').textContent = (stageIndex+1) + ' / 5';
 timeline.value = Math.round(progress*1000);
 timeline.setAttribute('aria-valuetext', stage + ' · ' + Math.round(progress*100) + '%');
}

function stopPlayback() {
 cancelAnimationFrame(frame);
 frame = null;
 started = null;
 $('play').textContent = progress === 1 ? 'Replay' : 'Play';
}

function tick(now) {
 started ??= now - progress * duration;
 progress = Math.min(1, (now - started) / duration);
 drawScene();
 if (progress < 1) frame = requestAnimationFrame(tick);
 else stopPlayback();
}

function activateScenario(key) {
 selectScenario(key);
 progress = 0;
 stopPlayback();
 for (const button of $('scenario-options').children) {
  button.setAttribute('aria-pressed', button.value === key);
 }
 $('scene-desc').textContent = scenarios[key].description + ' The illustration is staged and uses no time scale.';
 $('scenario-description').textContent = scenarios[key].description;
 drawScene();
}

for (const [key, {label}] of Object.entries(scenarios)) {
 const button = document.createElement('button');
 button.type = 'button';
 button.textContent = label;
 button.value = key;
 button.addEventListener('click', () => activateScenario(key));
 $('scenario-options').append(button);
 $('results-scenario').add(new Option(label, key));
}
$('results-scenario').addEventListener('change', event => activateScenario(event.target.value));
timeline.addEventListener('input', () => {
 progress = Number(timeline.value) / 1000;
 stopPlayback();
 drawScene();
});
$('play').addEventListener('click', () => {
 if (frame !== null) {
  stopPlayback();
  return;
 }
 if (progress === 1) progress = 0;
 $('play').textContent = 'Pause';
 frame = requestAnimationFrame(tick);
});
activateScenario('straight');
