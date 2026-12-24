// Clicks through the page like a visitor:  node argyle/test.mjs desktop gpu ""   or   node argyle/test.mjs phone gpu "q=low"
import { chromium } from 'playwright'
const [,, kind, gpu='cpu', q='nobake&q=low'] = process.argv
const b = await chromium.launch({ args: gpu === 'gpu' ? ['--ignore-gpu-blocklist', '--use-angle=d3d11'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), phone = kind === 'phone', c = await b.newContext(phone ? { viewport: { width: 390, height: 780 }, hasTouch: true, isMobile: true } : { viewport: { width: 1280, height: 760 } }), p = await c.newPage()
p.on('pageerror', e => console.log(kind, 'ERR', e.stack.slice(0, 500))); const T = Date.now(), ok = (n, v) => console.log(kind, v ? 'pass' : 'FAIL', n)
await p.goto('http://localhost:8123/world.html?' + q); await p.waitForFunction(() => window.world?.playing, null, { timeout: 90000 }); await p.waitForFunction(() => getComputedStyle(document.querySelector('#cover')).opacity === '0', null, { timeout: 20000 })
const still = () => p.waitForFunction(() => !world.glide && !document.querySelector('#fade.on') && [...world.pins].length, null, { timeout: 40000 }), name = () => p.textContent('#name'), tap = (x, y) => phone ? p.touchscreen.tap(x, y) : p.mouse.click(x, y)

// click the bare floor of the dining room, beside its label
const spot = await p.evaluate(() => { const w = world, v = w.camera.position.clone(); for (const [x, y] of [[13.2, 12], [13, 19.6], [23, 19.8], [16, 19.5], [22, 12]]) { v.set(w.X(x), .05, w.Z(y)).project(w.camera); const X = (v.x + 1)/2*innerWidth, Y = (1 - v.y)/2*innerHeight; if (document.elementFromPoint(X, Y)?.id === 'c' && w.roomUnder(X, Y) === 'dining') return [X, Y] } return null })
ok('found bare dining room floor', spot); if (spot) { await tap(...spot); await still(); ok('floor click opens dining room', await name() === 'Dining room') } else { await p.evaluate(() => world.go('dining')); await still() }
const vs = await p.$$eval('#views button', l => l.map(e => e.textContent)); ok('views listed: ' + vs.join(', '), vs.length === 5)
const before = await p.evaluate(() => world.cam.p.toArray()); await p.click('#views button:nth-child(2)'); await still(); ok('second view moves the camera', JSON.stringify(before) !== JSON.stringify(await p.evaluate(() => world.cam.p.toArray())))
await p.fill('#hour', '21'); await p.waitForFunction(() => Math.abs(world.hour - 21) < .01, null, { timeout: 40000 }); ok('slider reaches 9 pm, lamps on', await p.textContent('#clock') === '9:00 pm' && await p.evaluate(() => world.lamps.every(l => l.on)))

const pin = await p.$('.pin:not([hidden])'); if (pin) { const l = await pin.getAttribute('aria-label'); await pin.click(); await p.waitForTimeout(600); ok(`dot works: ${l} -> ${await pin.getAttribute('aria-label')}`, l !== await pin.getAttribute('aria-label')) } else ok('dot visible', false)
if (!phone) { await p.click('#map rect[data-id=bath]'); await still(); ok('map opens bathroom', await name() === 'Bathroom'); await p.keyboard.press('Escape'); await still(); ok('Esc returns to the house', await name() === 'The Argyle, 1922') } else { await p.click('#back'); await still(); ok('back button', await name() === 'The Argyle, 1922') }
await p.click('.tag >> text=Living room', { timeout: 5000 }).catch(e => ok('label click', false)); await still(); ok('label opens living room', await name() === 'Living room'); await p.click('#bPhoto'); await p.waitForTimeout(1200); ok('photo shows', await p.evaluate(() => +document.querySelector('#phNight').style.opacity === 1)); 
await p.fill('#hour', '9'); await p.waitForFunction(() => Math.abs(world.hour - 9) < .01, null, { timeout: 40000 }); ok('photo leaves at 9 am', await p.evaluate(() => !world.photo.on)); 
console.log(kind, 'done', (Date.now() - T)/1000 | 0, 's'); await b.close()
