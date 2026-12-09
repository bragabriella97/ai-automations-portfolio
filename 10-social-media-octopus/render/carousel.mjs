// Fills the owner's own carousel design (a Claude Design export) with one post's text and renders it to PNG.
// The export keeps its fonts, header, pills, highlighter and footer. Only the slides between them are rebuilt.
// Usage: node render/carousel.mjs <post.json> <out-dir>              build from text, then render
//        node render/carousel.mjs --designed <export.html> <out-dir> she already designed it: render as is
// Prints {"slides": n, "overflow": [slide numbers whose text does not fit], "texts": [text of each slide]}.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import puppeteer from 'puppeteer-core';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const TEMPLATE = path.join(HERE, '..', 'template', 'claude-design-export.html');
const CHROME = process.env.CHROME_PATH || (process.platform === 'win32'
  ? 'C:/Program Files/Google/Chrome/Application/chrome.exe' : '/usr/bin/google-chrome');

const designed = process.argv[2] === '--designed';
const [input, outDir] = process.argv.slice(designed ? 3 : 2);
fs.mkdirSync(outDir, { recursive: true });
const file = designed ? path.resolve(input) : build(JSON.parse(fs.readFileSync(input, 'utf8')));

function build(post) {

// The design system, as the export uses it
const F = "font-family:'DM Sans',sans-serif";
const SER = "font-family:'Instrument Serif',serif";
const HL = 'background:linear-gradient(transparent 55%,#F4CDAB 55%)';
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const mark = s => esc(s).replace(/\[\[(.+?)\]\]/g, `<span style="${HL}">$1</span>`);   // [[text]] = highlighter
const noEmoji = s => s.replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{26FF}\u{FE0F}]/gu, '').trim();

const total = post.slides.length + 2;
const nn = n => String(n).padStart(2, '0');
const wrap = (label, cover, inner) => `<div data-screen-label="${label}" style="width:1080px;height:1350px;flex:none;position:relative;overflow:hidden;box-sizing:border-box;padding:72px 80px;display:flex;flex-direction:column;background:${cover ? '#B7D2DC' : '#FFFDF9'};background-image:radial-gradient(${cover ? 'rgba(255,253,249,.3)' : '#DCE9EE'} 2.5px,transparent 2.5px);background-size:40px 40px;${F};color:#3B322B">\n${inner}\n</div>\n`;
const header = n => `  <div style="display:flex;justify-content:space-between;${F};font-weight:500;font-size:24px;letter-spacing:.1em;text-transform:uppercase"><span>${esc(post.series)} ✦</span><span>${nn(n)} / ${nn(total)}</span></div>`;
const footer = (t = 'arrasta →') => `  <div style="margin-top:auto;display:flex;justify-content:space-between;${F};font-weight:500;font-size:24px;letter-spacing:.06em;padding-top:24px;border-top:3px solid #3B322B"><span>@automationlogics</span><span>${t}</span></div>`;
const pill = (t, filled) => `<span style="${filled ? 'background:#D89A6B;padding:12px 24px' : 'border:3px solid #3B322B;padding:9px 22px'};${F};font-weight:500;font-size:24px;letter-spacing:.1em;border-radius:999px;text-transform:uppercase">${esc(t)}</span>`;
const logoTile = size => `<svg width="${size}" height="${size}" viewBox="0 0 88 88" xmlns="http://www.w3.org/2000/svg"><rect width="88" height="88" rx="24" fill="#F6EDE3"/><g fill="none" stroke-width="4"><path d="M 22 58 A 22 22 0 0 1 66 58" stroke="#D89A6B"/><path d="M 30 58 A 14 14 0 0 1 58 58" stroke="#E0AE87"/><path d="M 38 58 A 6 6 0 0 1 50 58" stroke="#F4CDAB"/></g></svg>`;

const c = post.cover;
const slides = [wrap('01 Capa', true, [header(1),
  `  <div style="margin-top:200px;${SER};font-style:italic;font-size:76px;color:#2C4653;line-height:1">${esc(c.kicker)}</div>`,
  `  <div style="${SER};font-size:150px;line-height:.9;letter-spacing:-.035em;margin-top:22px;text-wrap:balance">${esc(c.title)} <span style="font-style:italic;color:#2C4653">${esc(c.title_italic)}</span></div>`,
  `  <div style="margin-top:60px;font-size:42px;font-weight:500;line-height:1.25;max-width:860px;text-wrap:pretty">${mark(c.subtitle)}</div>`,
  footer('arrasta pro lado →')].join('\n'))];

post.slides.forEach((s, i) => {
  slides.push(wrap(`${nn(i + 2)} ${noEmoji(s.title).slice(0, 24)}`, false, [header(i + 2),
    `  <div style="flex:1;display:flex;flex-direction:column;justify-content:center">`,
    `    <div style="display:flex;gap:16px">${pill(`Nº ${nn(i + 1)}`, true)}${pill(s.label, false)}</div>`,
    `    <div style="${SER};font-size:120px;line-height:.92;letter-spacing:-.03em;margin-top:30px;text-wrap:balance">${esc(noEmoji(s.title))}</div>`,
    `    <div style="${SER};font-style:italic;font-size:60px;color:#56808F;margin-top:22px;line-height:1.05;text-wrap:pretty">${esc(noEmoji(s.hook))}</div>`,
    `    <p style="margin:40px 0 0;font-size:38px;line-height:1.3;text-wrap:pretty">${mark(noEmoji(s.body))}</p>`,
    `    <div style="margin-top:30px;display:flex;flex-direction:column;gap:14px"><div style="display:flex;align-items:center;gap:14px"><span style="display:inline-block;width:48px;height:4px;background:#D89A6B;border-radius:2px"></span><span style="${F};font-weight:500;font-size:24px;letter-spacing:.1em;color:#8A6F5C;text-transform:uppercase">${esc(s.close_label)}</span></div><p style="margin:0;font-size:38px;line-height:1.3;font-weight:500;text-wrap:pretty">${esc(noEmoji(s.close))}</p></div>`,
    `  </div>`, footer()].join('\n')));
});

const f = post.final;
slides.push(wrap(`${nn(total)} Final`, true, [header(total),
  `  <div style="flex:1;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">`,
  `    <div style="${SER};font-style:italic;font-size:76px;color:#2C4653;line-height:1">${esc(noEmoji(f.kicker))}</div>`,
  `    <div style="${SER};font-size:150px;line-height:.9;letter-spacing:-.035em;margin-top:18px;text-wrap:balance">${esc(noEmoji(f.title))}</div>`,
  `    <div style="margin-top:44px;font-size:40px;font-weight:500;line-height:1.25;max-width:860px;text-wrap:pretty">${mark(noEmoji(f.line))}</div>`,
  `    <div style="margin-top:100px;display:flex;flex-direction:column;align-items:center;gap:22px">${logoTile(120)}`,
  `      <div style="${SER};font-size:60px;line-height:1.05;max-width:900px">aqui você aprende IA de um jeito simples.</div>`,
  `      <div style="${SER};font-style:italic;font-size:56px;color:#2C4653">siga pra mais</div>`,
  `      <div style="${SER};font-size:58px">@automationlogics</div></div>`,
  `  </div>`].join('\n')));

// Put the slides back inside the export, between its own head and tail, and re-escape for the bundle loader
const src = fs.readFileSync(TEMPLATE, 'utf8');
const m = src.match(/(<script type="__bundler\/template">\s*)([\s\S]*?)(\s*<\/script>)/);
const page = JSON.parse(m[2]);
const head = page.slice(0, page.indexOf('<div data-screen-label'));
const tail = page.slice(page.indexOf('\n</div>\n</x-dc>'));
const html = head + slides.join('\n') + tail;
const packed = JSON.stringify(html).split('/').join(String.fromCharCode(92) + 'u002F');
const bundle = src.slice(0, m.index) + m[1] + packed + m[3] + src.slice(m.index + m[0].length);
const out = path.join(outDir, 'carousel.html');
fs.writeFileSync(out, bundle);
return out;
}

// Render each slide as it would be posted
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'octopus-'));
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new', userDataDir: profile,
  args: ['--allow-file-access-from-files', '--no-first-run', '--no-sandbox', '--font-render-hinting=none', '--force-color-profile=srgb'] });
const tab = await browser.newPage();
await tab.setViewport({ width: 1400, height: 1600, deviceScaleFactor: 1 });
await tab.goto(pathToFileURL(file).href, { waitUntil: 'load', timeout: 30000 });
await tab.waitForSelector('[data-screen-label]', { timeout: 30000 });
await Promise.race([tab.evaluate(() => document.fonts.ready), new Promise(r => setTimeout(r, 6000))]);
await new Promise(r => setTimeout(r, 1000));
const texts = await tab.$$eval('[data-screen-label]', els => els.map(e => e.innerText.replace(/\s+/g, ' ').trim()));
const overflow = await tab.$$eval('[data-screen-label]', els => els.map((e, i) => e.scrollHeight > e.clientHeight + 1 ? i + 1 : 0).filter(Boolean));
const els = await tab.$$('[data-screen-label]');
for (let i = 0; i < els.length; i++) await els[i].screenshot({ path: path.join(outDir, `slide-${String(i + 1).padStart(2, "0")}.png`) });
await browser.close();
fs.rmSync(profile, { recursive: true, force: true });
console.log(JSON.stringify({ slides: els.length, overflow, texts }));
