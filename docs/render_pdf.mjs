import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const ROOT = path.resolve('c:/Users/ahmed/Downloads/New-Assiut-Water-main/New-Assiut-Water-main');
const HTML_PATH = path.join(ROOT, 'docs', 'documentation_source.html');
const OUT_PDF_DOCS = path.join(ROOT, 'docs', 'New_Assiut_Water_Digital_Twin_Documentation.pdf');
const OUT_PDF_ROOT = path.join(ROOT, 'New_Assiut_Water_Digital_Twin_Documentation.pdf');
const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PORT = 9227;
const USER_DATA = 'C:/Users/ahmed/.gemini/antigravity/brain/eb4a72e1-edaa-4a6c-8926-e928a1b69178/scratch/chrome-profile-pdf';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const chrome = spawn(CHROME, [
  `--remote-debugging-port=${PORT}`,
  '--headless=new',
  '--no-first-run',
  '--no-default-browser-check',
  `--user-data-dir=${USER_DATA}`,
  'about:blank'
], { stdio: 'ignore' });

async function waitForPage() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      if (r.ok) {
        const list = await r.json();
        const page = list.find((t) => t.type === 'page');
        if (page) return page.webSocketDebuggerUrl;
      }
    } catch {}
    await sleep(250);
  }
  throw new Error('Chrome debugger timeout');
}

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 1;
    this.pending = new Map();
    this.ready = new Promise((res, rej) => {
      this.ws.addEventListener('open', res);
      this.ws.addEventListener('error', rej);
    });
    this.ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      }
    });
  }
  async send(method, params = {}) {
    await this.ready;
    const id = this.id++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  close() { this.ws.close(); }
}

async function main() {
  try {
    const wsUrl = await waitForPage();
    const cdp = new CDP(wsUrl);
    await cdp.send('Page.enable');
    await cdp.send('Page.navigate', { url: pathToFileURL(HTML_PATH).href });
    await sleep(3000);

    const headerTemplate = `
      <div style="width:100%; font-family:'Segoe UI',sans-serif; font-size:8pt; color:#64748B; padding:0 18mm; display:flex; justify-content:space-between; align-items:center;">
        <span>Sphinx University &mdash; Faculty of Computers &amp; AI</span>
        <span>New Assiut Water Digital Twin &mdash; Graduation Project Documentation</span>
      </div>`;

    const footerTemplate = `
      <div style="width:100%; font-family:'Segoe UI',sans-serif; font-size:8.5pt; color:#475569; text-align:center; padding:0 18mm;">
        Page <span class="pageNumber"></span> of <span class="totalPages"></span>
      </div>`;

    const { data } = await cdp.send('Page.printToPDF', {
      printBackground: true,
      preferCSSPageSize: true,
      displayHeaderFooter: true,
      headerTemplate,
      footerTemplate,
    });

    const buf = Buffer.from(data, 'base64');
    fs.writeFileSync(OUT_PDF_DOCS, buf);
    fs.writeFileSync(OUT_PDF_ROOT, buf);
    console.log(`Generated PDF: ${OUT_PDF_DOCS} (${(buf.length / 1024 / 1024).toFixed(2)} MB)`);
    cdp.close();
  } finally {
    chrome.kill();
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
