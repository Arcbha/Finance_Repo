// The three Tata Sons board members, drawn in code as editorial caricatures (COVER-PLAYBOOK §7c): flat tone shapes, ink lines,
// stylised; likeness read from the reference photos in studio/carousels/midday-2026-11-29-v2/assets (never traced, never pasted).
// Colours: color.json (colorist) skin / caricature ramps + pure greys (free). Shared by the cover and slide 3.
// Each head is drawn around (0,0) — the face centre — about 170 px wide; bust() hangs a suit below it.
(function () {
  const C = {
    sh: '#6E4030', mid: '#B5774F', lt: '#DCA27C', hi: '#F1CBA6',
    grey: '#D9D4C6', greyS: '#8E8C80', suit: '#16231C', suitL: '#2B3B31', shirt: '#F3EBDA', line: '#0E2118',
    pink: '#FF66C4', pinkD: '#C93A92', verd: '#8FD3BE', stone: '#E8D6A8', stoneL: '#F0E3BF',
    hairD: '#3a3a3a', hairM: '#5c5c5c', hairL: '#9a9a9a', white: '#F3EBDA',
  };
  const f = (n) => (+n).toFixed(1);

  // eye: almond white + iris/pupil pushed by gaze [gx, gy] in -1..1; `smile` lifts the lower lid
  function eye(x, y, w, h, gaze, smile, lid) {
    const gx = gaze[0] * w * 0.22, gy = gaze[1] * h * 0.25;
    const top = `M${f(x - w / 2)},${f(y)} C${f(x - w / 4)},${f(y - h)} ${f(x + w / 4)},${f(y - h)} ${f(x + w / 2)},${f(y)}`;
    const bot = `C${f(x + w / 4)},${f(y + h * (0.55 - smile))} ${f(x - w / 4)},${f(y + h * (0.55 - smile))} ${f(x - w / 2)},${f(y)} Z`;
    const id = 'e' + Math.round(x * 7 + y * 13 + w);
    return `<clipPath id="${id}"><path d="${top} ${bot}"/></clipPath>
      <path d="${top} ${bot}" fill="${C.white}"/>
      <g clip-path="url(#${id})"><circle cx="${f(x + gx)}" cy="${f(y - h * 0.2 + gy)}" r="${f(h * 0.62)}" fill="#2a2a2a"/>
      <circle cx="${f(x + gx)}" cy="${f(y - h * 0.2 + gy)}" r="${f(h * 0.3)}" fill="#0a0a0a"/>
      <circle cx="${f(x + gx + h * 0.22)}" cy="${f(y - h * 0.38 + gy)}" r="${f(h * 0.14)}" fill="${C.white}"/></g>
      <path d="${top}" fill="none" stroke="${C.line}" stroke-width="3.4" stroke-linecap="round"/>
      ${lid ? `<path d="M${f(x - w / 2 - 2)},${f(y + 1)} C${f(x - w / 4)},${f(y + h * (0.75 - smile))} ${f(x + w / 4)},${f(y + h * (0.75 - smile))} ${f(x + w / 2 + 2)},${f(y + 1)}" fill="none" stroke="${lid}" stroke-width="2.6" stroke-linecap="round"/>` : ''}`;
  }

  // ---------- N. Chandrasekaran: round full face, broad smile, rectangular dark frames, salt-and-pepper side-parted hair
  function chandra(o) {
    const g = o.gaze || [0, 0];
    return `<g class="head-chandra">
    <ellipse cx="-88" cy="8" rx="14" ry="23" fill="${C.mid}"/><ellipse cx="88" cy="8" rx="14" ry="23" fill="${C.lt}"/>
    <path d="M-86,-20 C-90,40 -70,92 -30,104 C-10,110 10,110 30,104 C70,92 90,40 86,-20 C84,-70 50,-100 0,-100 C-50,-100 -84,-70 -86,-20 Z" fill="${C.lt}"/>
    <path d="M-86,-20 C-90,40 -70,92 -30,104 C-10,110 0,110 8,109 C-40,96 -64,60 -70,10 C-74,-30 -70,-60 -50,-86 C-74,-70 -85,-48 -86,-20 Z" fill="${C.mid}" opacity="0.85"/>
    <path d="M-30,104 C-10,112 14,112 34,103 C20,118 -18,118 -30,104 Z" fill="${C.mid}"/>
    <ellipse cx="-46" cy="30" rx="22" ry="13" fill="${C.hi}" opacity="0.25"/><ellipse cx="48" cy="30" rx="22" ry="13" fill="${C.hi}" opacity="0.32"/>
    <!-- hair: salt and pepper, side part on his right, swept over -->
    <path d="M-88,-6 C-96,-60 -70,-108 -18,-116 C40,-124 92,-96 90,-6 C84,-30 76,-48 66,-56 C40,-70 4,-70 -22,-64 L-30,-90 C-40,-70 -60,-58 -78,-40 C-82,-28 -86,-18 -88,-6 Z" fill="${C.hairD}"/>
    <path d="M-30,-90 C-10,-100 30,-104 64,-86" fill="none" stroke="${C.hairL}" stroke-width="4" stroke-linecap="round" opacity="0.9"/>
    <path d="M-22,-80 C0,-90 34,-92 72,-72" fill="none" stroke="${C.hairM}" stroke-width="5" stroke-linecap="round"/>
    <path d="M-60,-82 C-70,-70 -78,-52 -82,-30" fill="none" stroke="${C.hairL}" stroke-width="3" stroke-linecap="round" opacity="0.8"/>
    <path d="M70,-70 C80,-56 86,-36 86,-14" fill="none" stroke="${C.hairL}" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M-86,-14 L-84,10" stroke="${C.hairL}" stroke-width="6" stroke-linecap="round"/><path d="M86,-14 L85,8" stroke="${C.hairL}" stroke-width="6" stroke-linecap="round"/>
    <path d="M-30,-90 L-38,-112" stroke="${C.hairL}" stroke-width="2.2" opacity="0.8"/>
    <!-- brows lifted -->
    <path d="M-62,-38 Q-38,-52 -14,-42" fill="none" stroke="${C.hairD}" stroke-width="8" stroke-linecap="round"/>
    <path d="M14,-42 Q38,-52 62,-38" fill="none" stroke="${C.hairD}" stroke-width="8" stroke-linecap="round"/>
    ${eye(-36, -8, 34, 14, g, 0.28, C.mid)}${eye(36, -8, 34, 14, g, 0.28, C.mid)}
    <!-- rectangular frames -->
    <rect x="-66" y="-30" width="56" height="38" rx="9" fill="none" stroke="${C.line}" stroke-width="4.2"/>
    <rect x="10" y="-30" width="56" height="38" rx="9" fill="none" stroke="${C.line}" stroke-width="4.2"/>
    <path d="M-10,-16 Q0,-22 10,-16" fill="none" stroke="${C.line}" stroke-width="3.6"/>
    <path d="M-66,-18 L-86,-12 M66,-18 L86,-12" stroke="${C.line}" stroke-width="3.6"/>
    <path d="M-60,-27 L-44,-27" stroke="${C.white}" stroke-width="2" opacity="0.5" stroke-linecap="round"/>
    <!-- nose -->
    <path d="M2,0 C4,16 10,28 14,34 C10,42 -2,44 -10,40 C-16,42 -24,38 -22,30" fill="none" stroke="${C.sh}" stroke-width="3.4" stroke-linecap="round"/>
${o.mouth === 'closed' ? `    <path d="M-40,58 C-20,74 20,74 40,58" fill="none" stroke="${C.line}" stroke-width="5" stroke-linecap="round"/>
    <path d="M-46,54 C-48,58 -46,62 -42,64 M46,54 C48,58 46,62 42,64" fill="none" stroke="${C.mid}" stroke-width="3" stroke-linecap="round"/>
    <path d="M-20,84 C-8,88 8,88 20,84" fill="none" stroke="${C.mid}" stroke-width="2.6" stroke-linecap="round"/>
` : `    <!-- the broad smile -->
    <path d="M-50,52 C-28,58 28,58 50,52 C40,76 18,86 0,86 C-18,86 -40,76 -50,52 Z" fill="${C.line}"/>
    <path d="M-46,54 C-24,60 24,60 46,54 L42,66 C20,71 -20,71 -42,66 Z" fill="${C.white}"/>
    <path d="M-26,78 C-12,86 12,86 26,78 C16,84 -16,84 -26,78 Z" fill="${C.mid}"/>
    <path d="M-58,44 C-62,58 -58,70 -50,78" fill="none" stroke="${C.mid}" stroke-width="3.4" stroke-linecap="round"/>
    <path d="M58,44 C62,58 58,70 50,78" fill="none" stroke="${C.mid}" stroke-width="3.4" stroke-linecap="round"/>
    <path d="M-52,52 C-54,50 -54,48 -51,46 M52,52 C54,50 54,48 51,46" stroke="${C.sh}" stroke-width="3" stroke-linecap="round"/>
`}
  </g>`;
  }

  // ---------- Noel Tata: longer face, thick silver hair swept back high, thin rimless frames, toothy grin, fair skin
  function noel(o) {
    const g = o.gaze || [0, 0];
    return `<g class="head-noel">
    <ellipse cx="-74" cy="6" rx="12" ry="22" fill="${C.lt}"/><ellipse cx="74" cy="6" rx="12" ry="22" fill="${C.hi}"/>
    <path d="M-74,-30 C-78,30 -60,88 -24,106 C-10,112 10,112 24,106 C60,88 78,30 74,-30 C72,-78 40,-104 0,-104 C-40,-104 -72,-78 -74,-30 Z" fill="${C.hi}"/>
    <path d="M-74,-30 C-78,30 -60,88 -24,106 C-14,110 -4,111 4,111 C-34,96 -56,56 -60,6 C-62,-30 -58,-62 -40,-92 C-62,-80 -73,-58 -74,-30 Z" fill="${C.lt}" opacity="0.9"/>
    <path d="M-24,106 C-10,114 12,114 26,104 C14,116 -12,118 -24,106 Z" fill="${C.lt}"/>
    <!-- silver hair, swept back with lift -->
    <path d="M-78,-8 C-92,-70 -66,-136 4,-140 C70,-142 96,-96 80,-8 C76,-40 70,-56 62,-62 C40,-74 -40,-78 -64,-60 C-72,-46 -76,-28 -78,-8 Z" fill="${C.grey}"/>
    <path d="M-64,-60 C-50,-96 -10,-122 40,-124 M-50,-66 C-30,-100 10,-118 56,-114 M-30,-72 C-6,-100 30,-112 70,-100 M-70,-40 C-70,-80 -50,-112 -10,-130 M10,-76 C34,-94 58,-96 76,-80" fill="none" stroke="${C.greyS}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M-20,-132 C10,-140 50,-134 70,-112" fill="none" stroke="${C.white}" stroke-width="4" stroke-linecap="round" opacity="0.7"/>
    <!-- brows -->
    <path d="M-56,-36 Q-36,-48 -14,-40" fill="none" stroke="${C.greyS}" stroke-width="7" stroke-linecap="round"/>
    <path d="M14,-40 Q36,-48 56,-36" fill="none" stroke="${C.greyS}" stroke-width="7" stroke-linecap="round"/>
    ${eye(-32, -10, 30, 12, g, 0.22, C.lt)}${eye(32, -10, 30, 12, g, 0.22, C.lt)}
    <path d="M-50,-2 L-58,4 M-52,-6 L-60,-4 M50,-2 L58,4 M52,-6 L60,-4" stroke="${C.lt}" stroke-width="2.4" stroke-linecap="round"/>
    <!-- thin rimless frames -->
    <path d="M-58,-26 L-8,-26 L-10,2 C-20,8 -48,8 -56,2 Z" fill="${C.white}" fill-opacity="0.12" stroke="${C.greyS}" stroke-width="2.2"/>
    <path d="M58,-26 L8,-26 L10,2 C20,8 48,8 56,2 Z" fill="${C.white}" fill-opacity="0.12" stroke="${C.greyS}" stroke-width="2.2"/>
    <path d="M-8,-20 Q0,-24 8,-20 M-58,-22 L-74,-16 M58,-22 L74,-16" fill="none" stroke="${C.greyS}" stroke-width="2.2"/>
    <!-- the long straight nose -->
    <path d="M4,-14 C6,8 12,26 14,36 C8,44 -4,44 -10,40" fill="none" stroke="${C.mid}" stroke-width="3.4" stroke-linecap="round"/>
${o.mouth === 'closed' ? `    <path d="M-30,62 C-14,70 14,70 30,62" fill="none" stroke="${C.line}" stroke-width="4.4" stroke-linecap="round"/>
    <path d="M-40,48 C-44,58 -42,66 -36,72 M40,48 C44,58 42,66 36,72" fill="none" stroke="${C.lt}" stroke-width="3" stroke-linecap="round"/>
` : `    <!-- grin -->
    <path d="M-36,56 C-18,62 18,62 36,56 C30,78 14,86 0,86 C-14,86 -30,78 -36,56 Z" fill="${C.line}"/>
    <path d="M-33,58 C-16,63 16,63 33,58 L30,68 C14,72 -14,72 -30,68 Z" fill="${C.white}"/>
    <path d="M-46,46 C-50,58 -46,68 -40,74 M46,46 C50,58 46,68 40,74" fill="none" stroke="${C.lt}" stroke-width="3" stroke-linecap="round"/>
`}
  </g>`;
  }

  // ---------- Venu Srinivasan: oval face, bald crown with grey sides, round wire frames, gentle closed smile
  function venu(o) {
    const g = o.gaze || [0, 0];
    return `<g class="head-venu">
    <ellipse cx="-80" cy="6" rx="13" ry="23" fill="${C.sh}"/><ellipse cx="80" cy="6" rx="13" ry="23" fill="${C.mid}"/>
    <path d="M-78,-30 C-82,34 -62,90 -24,106 C-10,112 10,112 24,106 C62,90 82,34 78,-30 C76,-90 44,-122 0,-122 C-44,-122 -76,-90 -78,-30 Z" fill="${C.mid}"/>
    <path d="M-78,-30 C-82,34 -62,90 -24,106 C-14,110 -4,111 4,111 C-36,96 -60,56 -64,4 C-66,-40 -60,-80 -40,-108 C-64,-96 -77,-66 -78,-30 Z" fill="${C.sh}" opacity="0.55"/>
    <ellipse cx="18" cy="-96" rx="30" ry="14" fill="${C.lt}" opacity="0.7"/><ellipse cx="26" cy="-100" rx="12" ry="5" fill="${C.hi}" opacity="0.7"/>
    <!-- grey sides -->
    <path d="M-80,-2 C-86,-36 -80,-66 -62,-86 C-66,-60 -68,-40 -66,-14 Z" fill="${C.grey}"/>
    <path d="M80,-2 C86,-36 80,-66 62,-86 C66,-60 68,-40 66,-14 Z" fill="${C.grey}"/>
    <path d="M-76,-60 L-72,-20 M72,-60 L70,-22" stroke="${C.greyS}" stroke-width="2.4" stroke-linecap="round"/>
    <path d="M-30,-104 C-14,-112 10,-114 30,-108" fill="none" stroke="${C.grey}" stroke-width="2.6" stroke-linecap="round" opacity="0.8"/>
    <!-- brows -->
    <path d="M-58,-36 Q-38,-46 -16,-38" fill="none" stroke="#4a4a4a" stroke-width="7" stroke-linecap="round"/>
    <path d="M16,-38 Q38,-46 58,-36" fill="none" stroke="#4a4a4a" stroke-width="7" stroke-linecap="round"/>
    ${eye(-34, -8, 30, 12, g, 0.2, C.sh)}${eye(34, -8, 30, 12, g, 0.2, C.sh)}
    <!-- round wire frames, faintly tinted -->
    <circle cx="-34" cy="-10" r="26" fill="rgba(232,214,168,0.25)" stroke="${C.stone}" stroke-width="2.6"/>
    <circle cx="34" cy="-10" r="26" fill="rgba(232,214,168,0.25)" stroke="${C.stone}" stroke-width="2.6"/>
    <path d="M-8,-14 Q0,-20 8,-14 M-60,-14 L-80,-8 M60,-14 L80,-8" fill="none" stroke="${C.stone}" stroke-width="2.4"/>
    <!-- broad nose -->
    <path d="M0,4 C2,18 8,28 18,34 C12,44 -2,46 -10,42 C-18,46 -26,40 -22,32" fill="none" stroke="${C.sh}" stroke-width="3.6" stroke-linecap="round"/>
    <!-- closed smile -->
    <path d="M-30,62 C-14,72 14,72 30,62" fill="none" stroke="${C.line}" stroke-width="4.6" stroke-linecap="round"/>
    <path d="M-34,58 C-36,62 -34,66 -31,68 M34,58 C36,62 34,66 31,68" fill="none" stroke="${C.sh}" stroke-width="3" stroke-linecap="round"/>
    <path d="M-16,80 C-6,84 6,84 16,80" fill="none" stroke="${C.sh}" stroke-width="2.6" stroke-linecap="round" opacity="0.7"/>
  </g>`;
  }

  // ---------- the suit: neck, collar, lapels; tie / open collar / pocket square; folded arms
  function bust(o) {
    const w = o.w || 150, skin = o.skin || C.lt, skinS = o.skinS || C.mid;
    let s = `<path d="M-30,92 L30,92 L34,140 L-34,140 Z" fill="${skinS}"/>
      <path d="M-${w},300 C-${w},196 -${w - 30},156 -54,134 L54,134 C${w - 30},156 ${w},196 ${w},300 Z" fill="${C.suit}"/>
      <path d="M${w - 40},170 C${w - 10},196 ${w},236 ${w},300 L${w - 30},300 C${w - 30},240 ${w - 40},200 ${w - 60},176 Z" fill="${C.suitL}" opacity="0.8"/>
      <path d="M-46,130 L0,236 L46,130 C30,120 -30,120 -46,130 Z" fill="${C.shirt}"/>`;
    if (o.tie) s += `<path d="M-12,152 L12,152 L8,166 L18,250 L0,272 L-18,250 L-8,166 Z" fill="${o.tie}"/><path d="M-12,140 L12,140 L14,156 L-14,156 Z" fill="${o.tieKnot || o.tie}"/>
      <path d="M-6,180 L10,196 M-10,206 L12,226" stroke="${o.tieStripe || C.line}" stroke-width="2" opacity="0.35"/>`;
    else s += `<path d="M-30,128 L0,178 L30,128 C16,140 -16,140 -30,128 Z" fill="${skin}"/><path d="M-18,132 L0,170 L18,132" fill="none" stroke="${skinS}" stroke-width="2.4"/>`;
    s += `<path d="M-46,126 L-58,146 L-20,176 L0,236 Z" fill="${C.shirt}"/><path d="M46,126 L58,146 L20,176 L0,236 Z" fill="${C.shirt}"/>
      <path d="M-58,136 L-100,190 L-60,206 L-80,232 L0,300 L0,236 L-20,176 Z" fill="${C.suitL}"/>
      <path d="M58,136 L100,190 L60,206 L80,232 L0,300 L0,236 L20,176 Z" fill="${C.suitL}"/>
      <path d="M-58,136 L-100,190 L-60,206 L-80,232 L0,300 M58,136 L100,190 L60,206 L80,232 L0,300" fill="none" stroke="${C.line}" stroke-width="2.2" opacity="0.6"/>`;
    if (o.square) s += `<path d="M58,222 L92,214 L96,226 L60,234 Z" fill="${C.suit}"/><path d="M62,224 L70,206 L78,220 L86,204 L92,218 Z" fill="${o.square}"/>`;
    if (o.folded) s += `<path d="M-${w - 10},250 C-90,236 60,226 ${w - 20},244 L${w - 14},300 L-${w - 4},300 Z" fill="${C.suitL}"/>
      <path d="M-${w - 10},250 C-90,236 60,226 ${w - 20},244" fill="none" stroke="${C.line}" stroke-width="2.4" opacity="0.7"/>
      <path d="M-${w - 4},276 C-80,262 40,258 ${w - 14},270" fill="none" stroke="${C.line}" stroke-width="2" opacity="0.5"/>
      <path d="M56,246 C70,236 92,236 104,244 C108,254 96,262 80,262 C68,262 58,256 56,246 Z" fill="${skin}"/>
      <path d="M70,246 L92,244 M68,252 L94,252" stroke="${skinS}" stroke-width="2" stroke-linecap="round"/>
      <path d="M-104,256 C-92,246 -70,246 -58,254 C-56,264 -70,270 -86,268 C-98,268 -106,264 -104,256 Z" fill="${skin}"/>`;
    return `<g class="bust">${s}</g>`;
  }

  // a hand resting flat on the table (seen from the front, fingers toward the viewer), x mirrored with flip
  function hand(skin, skinS, flip) {
    return `<g transform="scale(${flip ? -1 : 1} 1)"><path d="M-40,-6 C-20,-16 22,-16 40,-8 C50,-2 50,10 40,14 C16,20 -18,20 -40,14 C-50,10 -50,-2 -40,-6 Z" fill="${skin}"/>
      <path d="M-22,4 L-22,16 M-6,4 L-6,18 M10,4 L10,18 M26,2 L26,14" stroke="${skinS}" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M40,-8 C52,-12 60,-6 56,2 C52,6 44,4 40,2" fill="${skin}"/></g>`;
  }
  // Noel Tata seen from behind (over-the-shoulder on slide 3): silver hair swept back to the nape, the glasses' arms over the ears
  function noelBack(o) {
    const w = o.w || 170;
    return `<g class="noel-back">
    <path d="M-${w},420 C-${w},260 -${w - 30},200 -60,176 L60,176 C${w - 30},200 ${w},260 ${w},420 Z" fill="${C.suit}"/>
    <path d="M-${w - 20},250 C-${w - 40},210 -110,190 -60,178 C-90,200 -110,240 -116,300 Z" fill="${C.suitL}" opacity="0.7"/>
    <path d="M-10,180 L-14,420" stroke="${C.line}" stroke-width="2.4" opacity="0.5"/>
    <path d="M-52,150 C-30,166 30,166 52,150 L60,184 C30,196 -30,196 -60,184 Z" fill="${C.shirt}"/>
    <path d="M-40,96 L40,96 L46,160 L-46,160 Z" fill="${C.lt}"/>
    <path d="M-40,120 C-20,130 20,130 40,120" fill="none" stroke="${C.mid}" stroke-width="2.4" opacity="0.7"/>
    <ellipse cx="-80" cy="10" rx="13" ry="24" fill="${C.lt}"/><ellipse cx="80" cy="10" rx="13" ry="24" fill="${C.hi}"/>
    <path d="M-80,-4 C-78,-12 -70,-16 -60,-16 M80,-4 C78,-12 70,-16 60,-16" fill="none" stroke="${C.greyS}" stroke-width="2.6"/>
    <path d="M-78,-20 C-88,-90 -50,-136 2,-138 C56,-138 90,-92 78,-20 C80,40 60,96 30,112 C10,118 -10,118 -30,112 C-60,96 -80,40 -78,-20 Z" fill="${C.grey}"/>
    <path d="M-58,-96 C-30,-60 -40,10 -22,96 M-14,-126 C0,-70 -18,0 -4,104 M30,-122 C24,-70 40,10 22,100 M62,-80 C46,-30 60,30 44,88" fill="none" stroke="${C.greyS}" stroke-width="2.6" stroke-linecap="round" opacity="0.6"/>
    <path d="M-70,-40 C-60,0 -64,40 -50,80 M50,-100 C70,-60 66,0 60,60" fill="none" stroke="${C.white}" stroke-width="2.4" stroke-linecap="round" opacity="0.35"/>
    <path d="M-20,-128 C10,-136 44,-126 62,-104" fill="none" stroke="${C.white}" stroke-width="4" stroke-linecap="round" opacity="0.6"/>
  </g>`;
  }
  window.RM_PEOPLE = { C, chandra, noel, venu, bust, hand, noelBack };
})();
