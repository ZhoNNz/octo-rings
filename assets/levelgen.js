/* Octo Rings level generator. Shared by the game (levels past the designed set)
   and by tools/gen-levels.js (the designed levels 1..1000).
   A level is an array of arms; an arm is an array of colour indexes, bottom first. */
function OctoGenInit(root){
const CAP = 4, NCOL = 14;

function rng(seed){ // mulberry32
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const top = a => a[a.length-1];
const mono = a => a.length && a.every(c => c === a[0]);
const full = a => a.length === CAP && mono(a);
function legal(arms, s, t){
  const A = arms[s], B = arms[t];
  if(s === t || !A.length || full(A) || B.length >= CAP) return false;
  return !B.length || top(B) === top(A);
}
function useful(arms, s, t){
  if(!legal(arms, s, t)) return false;
  const A = arms[s], B = arms[t];
  return !(mono(A) && (!B.length || !mono(B)));
}
/* Depth-first search. Returns nodes visited, or -1 if not solved within the limit.
   With r, moves of equal priority are tried in random order (for the difficulty score). */
function solve(arms, limit = 40000, r = null){
  const seen = new Set(); let nodes = 0;
  const key = a => a.map(x => x.join('')).sort().join('|');
  const go = a => {
    if(a.every(x => !x.length || full(x))) return true;
    if(++nodes > limit) return false;
    const k = key(a); if(seen.has(k)) return false; seen.add(k);
    const mv = [];
    for(let s = 0; s < a.length; s++) for(let t = 0; t < a.length; t++)
      if(useful(a, s, t)) mv.push([s, t, (a[t].length ? 2 : 0) + (r ? r() : 0)]);
    mv.sort((x, y) => y[2] - x[2]);
    for(const [s, t] of mv){ const b = a.map(x => x.slice()); b[t].push(b[s].pop()); if(go(b)) return true; }
    return false;
  };
  return go(arms) ? nodes : -1;
}
/* True only when the search ran out of moves without hitting the limit: the board
   can no longer be finished, even though some moves may still be possible. */
/* True only when an exhaustive search proves there is no way to win from here.
   It tries every legal move except splitting a one-colour arm onto an empty arm: that
   move can never help (the empty arm is worth more than a second one-colour pile).
   If the search runs out of budget it answers false, so the game never calls a
   board lost unless it is sure. */
const exitMove = (a, s, t) => legal(a, s, t) && !(mono(a[s]) && !a[t].length);
function stuck(arms, limit = 30000){
  const seen = new Set(); let nodes = 0, hit = false;
  const key = a => a.map(x => x.join('')).sort().join('|');
  const go = a => {
    if(a.every(x => !x.length || full(x))) return true;
    if(++nodes > limit){ hit = true; return false; }
    const k = key(a); if(seen.has(k)) return false; seen.add(k);
    for(let s = 0; s < a.length; s++) for(let t = 0; t < a.length; t++)
      if(exitMove(a, s, t)){ const b = a.map(x => x.slice()); b[t].push(b[s].pop()); if(go(b)) return true; if(hit) return false; }
    return false;
  };
  return !go(arms) && !hit;
}
/* A whole winning line from this position (list of [from, to] moves), or null when none
   is found within the budget. Same move set as stuck(), preferring moves onto a matching
   ring. The game keeps the line, so following hints always makes progress. */
function hint(arms, limit = 60000){
  const seen = new Set(), path = []; let nodes = 0;
  const key = a => a.map(x => x.join('')).sort().join('|');
  const go = a => {
    if(a.every(x => !x.length || full(x))) return true;
    if(++nodes > limit) return false;
    const k = key(a); if(seen.has(k)) return false; seen.add(k);
    const mv = [];
    for(let s = 0; s < a.length; s++) for(let t = 0; t < a.length; t++)
      if(exitMove(a, s, t)) mv.push([s, t, (a[t].length ? 2 : 0) + (mono(a[t]) && a[t].length ? 1 : 0) - (mono(a[s]) ? 1 : 0)]);
    mv.sort((x, y) => y[2] - x[2]);
    for(const [s, t] of mv){ const b = a.map(x => x.slice()); b[t].push(b[s].pop()); if(go(b)){ path.push([s, t]); return true; } }
    return false;
  };
  return go(arms) ? path.reverse() : null;
}
/* Difficulty: average search effort over several random move orders, plus how many
   of them fail inside the budget. Higher means more dead ends for a player. */
function score(arms, r, runs = 6, limit = 30000){
  let tot = 0, fail = 0;
  for(let i = 0; i < runs; i++){ const n = solve(arms, limit, r); if(n < 0){ fail++; tot += limit; } else tot += n; }
  return Math.log2(1 + tot / runs) + fail * 2;
}

/* Difficulty curve.
   1-10   tutorial: arms, colours and mixing grow each level
   11-39  12-13 colour sets, fully mixed, 8 colours
   40+    14 sets (16 arms on screen); one more colour every 40 levels up to 14
   300+   "Zor" levels with only one empty arm, more often as levels go on   */
function spec(L){
  if(L <= 10){
    const sets = Math.min(12, L + 2);
    return {sets, empties: 2, nc: L < 4 ? 2 + L : L < 8 ? sets : 8, swaps: L >= 10 ? Infinity : 6 + L * 6, hard: false};
  }
  const every = L < 300 ? 0 : L < 500 ? 10 : L < 700 ? 6 : L < 900 ? 4 : 3;
  if(every > 0 && L % every === 0) // one empty arm: only solvable with fewer sets and repeated colours
    return {sets: L < 500 ? 10 : 12, empties: 1, nc: L < 600 ? 5 : 6, swaps: Infinity, hard: true};
  const sets = L < 20 ? 12 : L < 40 ? 13 : 14;
  const nc = L < 40 ? 8 : Math.min(NCOL, 8 + Math.floor((L - 40) / 40) + 1);
  return {sets, empties: 2, nc, swaps: Infinity, hard: false};
}
function deal(sp, r){
  const {sets, empties, nc, swaps} = sp;
  // colours: use nc distinct colours, repeat them when there are more sets than colours
  const order = Array.from({length: nc <= 8 ? 8 : NCOL}, (_, i) => i); // the 8 classic colours first
  for(let i = order.length - 1; i > 0; i--){ const j = r() * (i + 1) | 0; [order[i], order[j]] = [order[j], order[i]]; }
  const pal = sets <= 3 ? [0, 1, 2, 3].slice(0, nc) : order.slice(0, nc);
  const flat = []; for(let i = 0; i < sets; i++) for(let k = 0; k < CAP; k++) flat.push(pal[i % nc]);
  if(swaps === Infinity){ for(let i = flat.length - 1; i > 0; i--){ const j = r() * (i + 1) | 0; [flat[i], flat[j]] = [flat[j], flat[i]]; } }
  else for(let k = 0; k < swaps; k++){ const i = r() * flat.length | 0, j = r() * flat.length | 0; [flat[i], flat[j]] = [flat[j], flat[i]]; }
  const out = []; for(let i = 0; i < sets; i++) out.push(flat.slice(i * CAP, i * CAP + CAP));
  for(let e = 0; e < empties; e++) out.push([]);
  for(let i = out.length - 1; i > 0; i--){ const j = r() * (i + 1) | 0; [out[i], out[j]] = [out[j], out[i]]; }
  return out;
}
/* Make `want` solvable candidates for level L (deterministic for a given seed). */
function candidates(L, want, seed, opts = {}){
  const sp = spec(L), r = rng(seed), out = [];
  const tries = opts.tries || (sp.hard ? 400 : 80), limit = opts.limit || (sp.hard ? 120000 : 40000);
  for(let i = 0; i < tries && out.length < want; i++){
    const arms = deal(sp, r);
    if(arms.filter(full).length > 0 && L > 10) continue;
    if(arms.filter(full).length > sp.sets / 3) continue;
    if(arms.some(a => a.length === CAP && a.slice(1).every(c => c === a[0])) && L > 40) continue; // no near-finished arms late on
    if(solve(arms, limit) < 0) continue;
    out.push(arms);
  }
  return {sp, list: out};
}
const enc = arms => arms.map(a => a.map(c => String.fromCharCode(97 + c)).join('')).join(',');
const dec = s => s.split(',').map(a => [...a].map(ch => ch.charCodeAt(0) - 97));

/* Levels past the designed ones: hardest of a few candidates, same layout every time. */
function endless(L){
  const r = rng(L * 2654435761);
  let {list, sp} = candidates(L, 3, L * 7919, {tries: 40, limit: 20000});
  if(!list.length && sp.hard){ const c = candidates(L, 2, L * 7919 + 1, {tries: 40, limit: 20000}); list = c.list; }
  if(!list.length){ const s2 = {...spec(L), empties: 2}; const r2 = rng(L); return deal(s2, r2); }
  let best = list[0], bs = -1;
  for(const a of list){ const s = score(a, r, 2, 6000); if(s > bs){ bs = s; best = a; } }
  return best;
}

root.OctoGen = {CAP, NCOL, rng, solve, stuck, hint, score, spec, deal, candidates, enc, dec, endless, full, useful, legal, mono, top,
  // source of this whole module, so the game can run stuck() in a Web Worker
  src: '(' + OctoGenInit.toString() + ')(self);'};
}
OctoGenInit(typeof window !== 'undefined' ? window : globalThis);
if(typeof module !== 'undefined') module.exports = globalThis.OctoGen;
