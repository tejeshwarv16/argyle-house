// Renders every photo spot by day and by evening:  node argyle/views.mjs   ->  argyle/photos/raw/<spot>.png, <spot>-night.png
import { chromium } from 'playwright'; import { writeFileSync, mkdirSync } from 'fs'

const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--use-angle=d3d11'] }), p = await b.newPage({ viewport: { width: 1008, height: 672 }, deviceScaleFactor: 1 }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => ['error', 'warning'].includes(m.type()) && console.log(m.text().slice(0, 300)))
await p.goto('http://localhost:8123/world.html'); await p.waitForFunction(() => window.world?.playing, null, { timeout: 60000 }); await p.waitForTimeout(4000); const o = new URL('./photos/raw/', import.meta.url); mkdirSync(o, { recursive: true })
for (const id of await p.evaluate(() => Object.keys(world.PHOTO))) for (const night of [0, 1]) {
  const [name, u] = await p.evaluate(async ([id, night]) => { const w = world, h = night ? 21 : 14; w.stop(); w.setHour(h); window.T ??= 1e5;      /* one clock for all pictures, or brightness is not measured again */ for (let i = 0; i < 1500 && Math.abs(w.hour - h) > .001; i++) { w.update(.05, T += 50); await new Promise(r => setTimeout(r, 5)) } w.at.room = id; w.at.view = 0; w.setPose(w.poseOf(id, 0)); for (let i = 0; i < 60; i++) { w.settle(); w.update(.05, T += 400); await new Promise(r => setTimeout(r, 15)) } w.draw(); return [w.PHOTO[id], document.querySelector('#c').toDataURL('image/png')] }, [id, night])
  writeFileSync(new URL(name + (night ? '-night' : '') + '.png', o), Buffer.from(u.split(',')[1], 'base64')); console.log('wrote', name, night ? 'evening' : 'day') }
await b.close()
