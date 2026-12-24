// Works out when direct sun comes through each room's windows, by drawing lines from the glass to the sun:  node argyle/sun.mjs   -> prints the SUN table for world.html
import { chromium } from 'playwright'

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 320, height: 240 } }); p.on('pageerror', e => console.error('ERR', e.message))
await p.goto('http://localhost:8123/world.html?nobake&q=low'); await p.waitForFunction(() => window.world, null, { timeout: 60000 })
console.log(JSON.stringify(await p.evaluate(async () => {
  const w = world, { X, Z, F } = w; w.stop(); const THREE = await import('three'), ray = new THREE.Raycaster(), meshes = w.staticMeshes.filter(m => !['glass', 'lace'].includes(m.material.name) && !w.doors.some(d => d.leaf === m.parent)); w.scene.updateMatrixWorld(true)
  const inside = (x, y) => w.ROOMS.find(({ r }) => x > r[0] && x < r[2] && y > r[1] && y < r[3]), wins = []
  for (const [along, t0, t1, , , ops] of w.WALLS) for (const o of ops) if (o.t === 'w') for (const [t, s] of [[t1, 1], [t0, -1]]) { const m = (o.a + o.b)/2, r = along === 'x' ? inside(m, t + s*.3) : inside(t + s*.3, m); if (!r) continue
    const pts = []; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const a = o.a + (o.b - o.a)*(i + .5)/4, h = o.sill + (o.head - o.sill)*(j + .37)/4; pts.push(along === 'x' ? new THREE.Vector3(X(a), h, Z(t)) : new THREE.Vector3(X(t), h, Z(a))) } wins.push({ id: r.id, pts, out: along === 'x' ? new THREE.Vector3(0, 0, -s) : new THREE.Vector3(-s, 0, 0) }) }
  const res = {}; for (let h = 6.5; h <= 17.75; h += .25) { w.light(h); const d = w.sun.position.clone().normalize(); for (const n of wins) { if (d.dot(n.out) < .12) continue; let c = 0; for (const q of n.pts) { ray.set(q, d); ray.far = 30; let hit = false; for (const m of meshes) if (ray.intersectObject(m, false).length) { hit = true; break } if (!hit) c++ } if (c >= 3) (res[n.id] ??= new Set()).add(h) } }
  return Object.fromEntries(Object.entries(res).map(([id, s]) => { const v = [...s].sort((a, b) => a - b), out = []; for (const h of v) { const l = out.at(-1); if (l && h - l[1] < .3) l[1] = h; else out.push([h, h]) } return [id, out.filter(([a, b]) => b > a)] }))
}))); await b.close()
