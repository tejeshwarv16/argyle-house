// Makes the fast, self-contained website in dist/argyle:  bun argyle/build.mjs
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'fs'; import { createHash } from 'crypto'; import { spawnSync } from 'child_process'; import { fileURLToPath } from 'url'
const here = fileURLToPath(new URL('.', import.meta.url)), root = fileURLToPath(new URL('..', import.meta.url)), out = root + 'dist/argyle/'
const html = readFileSync(root + 'world.html', 'utf8'), a = html.indexOf('<script type="module">'), b = html.indexOf('</script>', a), code = html.slice(a + 22, b)
mkdirSync(here + 'build', { recursive: true }); writeFileSync(here + 'build/app.js', code)
const r = await Bun.build({ entrypoints: [here + 'build/app.js'], target: 'browser', format: 'esm', minify: true }); if (!r.success) throw new AggregateError(r.logs)
const js = await r.outputs[0].text(), bake = readFileSync(here + 'bake/uv1.bin'), opt = readFileSync(here + 'bake/options/uv1.bin'), v = 'v-' + createHash('sha1').update(js).update(bake).update(opt).digest('hex').slice(0, 8)      // new folder for every version, so old copies never mix
rmSync(out, { recursive: true, force: true }); mkdirSync(out + v, { recursive: true }); writeFileSync(`${out}${v}/app.js`, js); writeFileSync(`${out}${v}/uv1.bin`, bake); writeFileSync(`${out}${v}/bake.json`, readFileSync(here + 'bake/bake.json')); mkdirSync(`${out}${v}/options`); writeFileSync(`${out}${v}/options/uv1.bin`, opt); writeFileSync(`${out}${v}/options/bake.json`, readFileSync(here + 'bake/options/bake.json'))
const p = spawnSync('uv', ['run', '--no-project', '--with', 'pillow', 'python', here + 'pictures.py', out + v, out], { stdio: 'inherit' }); if (p.status) process.exit(1)
const list = readFileSync(here + 'photos/list.js', 'utf8').trim()
const head = `<meta name="description" content="Look around a 1922 Sears mail-order bungalow, rebuilt in 3D from its original floor plan. Pick a room, change the view and see it at any hour. Free, in your browser, on phone or PC.">
<meta name="theme-color" content="#f3e7c4"><meta property="og:type" content="website"><meta property="og:title" content="The Argyle, 1922: every room at every hour"><meta property="og:description" content="A 1922 mail-order bungalow rebuilt in 3D from its floor plan. Click a room to look inside."><meta property="og:image" content="https://SITE_HOST/share.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath fill='%238c3b22' d='M2 17 16 5l14 12h-4v11H6V17z'/%3E%3Cpath fill='%23f3e7c4' d='M13 18h6v10h-6z'/%3E%3C/svg%3E">
<link rel="modulepreload" href="${v}/app.js"><script>window.ARGYLE_SITE = { base: '${v}/' }; ${list}</script>`
let page = html.slice(0, a) + `<script type="module" src="${v}/app.js"></script>\n<noscript>This 3D house needs JavaScript.</noscript>` + html.slice(b + 9)
page = page.replace(/<script type="importmap">.*?<\/script>\n?/s, '').replace('<script src="argyle/photos/list.js"></script>\n', '').replace('</title>', '</title>\n' + head).replace('url(argyle/exterior.jpg)', `url(${v}/exterior.webp)`)
page = page.replaceAll('SITE_HOST', process.env.SITE_HOST ?? 'argyle.tejesadhesdesigns.in'); if (/argyle\/(photos|bake|tex|plan)/.test(page)) throw Error('a development path is left in the page')
writeFileSync(out + 'index.html', page)
writeFileSync(out + '.htaccess', `Options -Indexes
DirectoryIndex index.html
AddType image/webp .webp
AddType application/javascript .js
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json application/octet-stream
</IfModule>
<IfModule mod_headers.c>
Header set X-Content-Type-Options nosniff
Header set Referrer-Policy strict-origin-when-cross-origin
<FilesMatch "\\.(webp|js|bin|json|jpg)$">
Header set Cache-Control "public, max-age=31536000, immutable"
</FilesMatch>
<FilesMatch "\\.html$">
Header set Cache-Control "public, max-age=300, must-revalidate"
</FilesMatch>
</IfModule>
`)
console.log('built', v, 'script', (js.length/1024).toFixed(0) + ' KB,', (Bun.gzipSync(js).length/1024).toFixed(0) + ' KB compressed')
