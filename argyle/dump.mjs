// Saves the house geometry for argyle/bake.py:  node argyle/dump.mjs
import { chromium } from 'playwright'; import { writeFileSync, mkdirSync, existsSync, readFileSync } from 'fs'

const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--use-angle=d3d11'] }), p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => ['error', 'warning'].includes(m.type()) && console.log(m.text().slice(0, 600)))
await p.goto('http://localhost:8123/' + (process.argv[2] ?? 'world.html') + '?nobake'); await p.waitForFunction(() => window.world, null, { timeout: 60000 }); 
// an unchanged shape keeps its file date, so bake.py reuses the unwrap and light made earlier stays valid. bake/options: the same house with the furniture people can swap in
for (const opt of [false, true]) { const d = await p.evaluate(o => world.dump(o), opt), o = new URL(opt ? './bake/options/' : './bake/', import.meta.url); mkdirSync(o, { recursive: true })
  for (const k of ['pos', 'nor', ...(opt ? ['flag'] : [])]) { const f = new URL(k + (k === 'flag' ? '.u8' : '.f32'), o), n = Buffer.from(d[k], 'base64'); if (existsSync(f) && readFileSync(f).equals(n)) console.log(k, 'unchanged'); else { writeFileSync(f, n); console.log(k, 'CHANGED: calculate every hour again') } delete d[k] }
  writeFileSync(new URL('scene.json', o), JSON.stringify(d)); console.log(opt ? 'options:' : 'house:', 'points', d.verts, 'parts', d.parts.length) }
await b.close()
