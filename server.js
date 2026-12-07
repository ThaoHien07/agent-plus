'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const { execFile, spawn } = require('child_process');
const apiHandler = require('./api/index.js');

const PORT = Number(process.env.PORT) || 3000;
const HOST = process.env.HOST || '127.0.0.1';
const ROOT = __dirname;
const DE04_DIR = path.join(ROOT, 'artifacts', 'de04');
const DE04_ALLOWED_FILES = new Set([
  'clean.csv',
  'quarantine.csv',
  'duplicates.csv',
  'monthly_unit_kpi.csv',
  'quality_report.json'
]);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.csv': 'text/csv; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.ico': 'image/x-icon',
  '.txt': 'text/plain; charset=utf-8',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2'
};

const SECURITY_HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'no-referrer',
  'Content-Security-Policy': "default-src 'self' 'unsafe-inline' blob: data: https://fonts.googleapis.com https://fonts.gstatic.com; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
};

const BLOCKED_PREFIXES = ['/api/', '/tools/', '/demo/', '/test/'];
const BLOCKED_FILES = new Set(['/server.js', '/package.json', '/vercel.json', '/.gitignore']);

function stripSecureCookieForHttp(res) {
  const origSetHeader = res.setHeader.bind(res);
  res.setHeader = (name, value) => {
    if (String(name).toLowerCase() === 'set-cookie') {
      if (Array.isArray(value)) {
        value = value.map(v => String(v).replace(/;\s*Secure\b/gi, ''));
      } else {
        value = String(value).replace(/;\s*Secure\b/gi, '');
      }
    }
    return origSetHeader(name, value);
  };
}

const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
    const pathname = decodeURIComponent(url.pathname);

    if (pathname === '/api/de04/report' && req.method === 'GET') {
      const repPath = path.join(DE04_DIR, 'quality_report.json');
      if (!fs.existsSync(repPath)) {
        res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
        return res.end(JSON.stringify({ error: 'Chưa có artifacts/de04/quality_report.json. Hãy chạy prep_de04.py trước.' }));
      }
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
      return res.end(fs.readFileSync(repPath, 'utf8'));
    }

    if (pathname === '/api/de04/download' && req.method === 'GET') {
      const fname = String(url.searchParams.get('file') || '');
      if (!DE04_ALLOWED_FILES.has(fname)) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        return res.end(JSON.stringify({ error: 'Tệp không hợp lệ.' }));
      }
      const fpath = path.join(DE04_DIR, fname);
      if (!fs.existsSync(fpath)) {
        res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
        return res.end(JSON.stringify({ error: 'Không tìm thấy tệp ' + fname }));
      }
      const ext = path.extname(fname).toLowerCase();
      res.writeHead(200, {
        'Content-Type': MIME[ext] || 'application/octet-stream',
        'Content-Disposition': `attachment; filename="${fname}"`,
        'Cache-Control': 'no-store'
      });
      return fs.createReadStream(fpath).pipe(res);
    }

    if (pathname === '/api/export-kpi-docx' && req.method === 'POST') {
      const chunks = [];
      let total = 0;
      for await (const chunk of req) {
        total += chunk.length;
        if (total > 10 * 1024 * 1024) {
          res.writeHead(413, { 'Content-Type': 'application/json; charset=utf-8' });
          return res.end(JSON.stringify({ error: 'Payload quá lớn.' }));
        }
        chunks.push(chunk);
      }
      const bodyBuf = Buffer.concat(chunks);
      const pyBin = path.join(ROOT, '.venv', 'Scripts', 'python.exe');
      const script = path.join(ROOT, 'scripts', 'build_dynamic_kpi_docx.py');
      const pythonExe = fs.existsSync(pyBin) ? pyBin : 'python';

      let safeName = 'Bao_cao_KPI_ChoVietSo.docx';
      try {
        const parsed = JSON.parse(bodyBuf.toString('utf8'));
        const ds = String(parsed.dataset || 'ChoVietSo').replace(/[^a-zA-Z0-9_-]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48);
        if (ds) safeName = `Bao_cao_KPI_${ds}.docx`;
      } catch (_) {}

      return await new Promise((resolve) => {
        const child = spawn(pythonExe, [script], { cwd: ROOT });
        const outChunks = [];
        const errChunks = [];
        child.stdout.on('data', d => outChunks.push(d));
        child.stderr.on('data', d => errChunks.push(d));
        child.on('close', (code) => {
          if (code !== 0) {
            res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
            res.end(JSON.stringify({ error: Buffer.concat(errChunks).toString('utf8') || 'Lỗi xuất Word (.docx)' }));
            return resolve();
          }
          const docxBuf = Buffer.concat(outChunks);
          res.writeHead(200, {
            'Content-Type': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'Content-Disposition': `attachment; filename="${safeName}"`,
            'Content-Length': String(docxBuf.length),
            'Cache-Control': 'no-store'
          });
          res.end(docxBuf);
          resolve();
        });
        child.stdin.end(bodyBuf);
      });
    }

    if (pathname === '/api/export-audit-bundle' && req.method === 'POST') {
      const chunks = [];
      let total = 0;
      for await (const chunk of req) {
        total += chunk.length;
        if (total > 50 * 1024 * 1024) {
          res.writeHead(413, { 'Content-Type': 'application/json; charset=utf-8' });
          return res.end(JSON.stringify({ error: 'Payload quá lớn.' }));
        }
        chunks.push(chunk);
      }
      const bodyBuf = Buffer.concat(chunks);
      const pyBin = path.join(ROOT, '.venv', 'Scripts', 'python.exe');
      const script = path.join(ROOT, 'scripts', 'build_audit_package_zip.py');
      const pythonExe = fs.existsSync(pyBin) ? pyBin : 'python';

      let safeName = '2_Ho_so_Du_lieu_va_Phan_tich.zip';
      try {
        const parsed = JSON.parse(bodyBuf.toString('utf8'));
        const repObj = parsed.rep || parsed;
        const ds = String(repObj.dataset || 'ChoVietSo').replace(/[^a-zA-Z0-9_-]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 44);
        if (ds) safeName = `2_Ho_so_Du_lieu_va_Phan_tich_${ds}.zip`;
      } catch (_) {}

      return await new Promise((resolve) => {
        const child = spawn(pythonExe, [script], { cwd: ROOT });
        const outChunks = [];
        const errChunks = [];
        child.stdout.on('data', d => outChunks.push(d));
        child.stderr.on('data', d => errChunks.push(d));
        child.on('close', (code) => {
          if (code !== 0) {
            res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
            res.end(JSON.stringify({ error: Buffer.concat(errChunks).toString('utf8') || 'Lỗi đóng gói Hồ sơ kiểm thử (.zip)' }));
            return resolve();
          }
          const zipBuf = Buffer.concat(outChunks);
          res.writeHead(200, {
            'Content-Type': 'application/zip',
            'Content-Disposition': `attachment; filename="${safeName}"`,
            'Content-Length': String(zipBuf.length),
            'Cache-Control': 'no-store'
          });
          res.end(zipBuf);
          resolve();
        });
        child.stdin.end(bodyBuf);
      });
    }

    if (pathname === '/api/de04/run' && req.method === 'POST') {
      const pyBin = path.join(ROOT, '.venv', 'Scripts', 'python.exe');
      const script = path.join(ROOT, '.agent', 'skills', 'data_prep', 'scripts', 'prep_de04.py');
      const pythonExe = fs.existsSync(pyBin) ? pyBin : 'python';
      return execFile(pythonExe, [script, '--data-dir', 'Du_lieu/De_04', '--out-dir', 'artifacts/de04'], { cwd: ROOT }, (err, stdout, stderr) => {
        if (err) {
          res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
          return res.end(JSON.stringify({ error: stderr || err.message }));
        }
        const repPath = path.join(DE04_DIR, 'quality_report.json');
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        return res.end(fs.readFileSync(repPath, 'utf8'));
      });
    }

    if (pathname === '/api' || pathname.startsWith('/api/')) {
      if (!req.socket.encrypted) stripSecureCookieForHttp(res);
      return await apiHandler(req, res);
    }

    if (req.method !== 'GET' && req.method !== 'HEAD') {
      res.writeHead(405, { 'Content-Type': 'text/plain; charset=utf-8' });
      return res.end('Method Not Allowed');
    }

    const relPath = pathname === '/' ? '/index.html' : pathname;
    if (
      BLOCKED_FILES.has(relPath) ||
      BLOCKED_PREFIXES.some(p => relPath.startsWith(p)) ||
      relPath.includes('/.')
    ) {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      return res.end('Not Found');
    }

    const fullPath = path.resolve(ROOT, '.' + relPath);
    if (fullPath !== ROOT && !fullPath.startsWith(ROOT + path.sep)) {
      res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
      return res.end('Forbidden');
    }

    fs.stat(fullPath, (err, stat) => {
      if (err || !stat.isFile()) {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        return res.end('Not Found');
      }
      const ext = path.extname(fullPath).toLowerCase();
      const headers = {
        ...SECURITY_HEADERS,
        'Content-Type': MIME[ext] || 'application/octet-stream',
        'Cache-Control': 'no-cache'
      };
      res.writeHead(200, headers);
      if (req.method === 'HEAD') return res.end();
      const stream = fs.createReadStream(fullPath);
      stream.on('error', () => {
        if (!res.headersSent) res.writeHead(500);
        res.end();
      });
      stream.pipe(res);
    });
  } catch (e) {
    console.error(e);
    if (!res.headersSent) res.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Internal Server Error');
  }
});

server.listen(PORT, HOST, () => {
  console.log(`Chợ Việt Số localhost đang chạy tại: http://localhost:${PORT}`);
});
