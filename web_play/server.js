const http = require('http');
const fs = require('fs');
const path = require('path');
const url = require('url');

const PORT = 8082;
const DIR = __dirname;
const logs = [];  // ← Add this

const MIME = {
  '.html': 'text/html',
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.json': 'application/json',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.mp3': 'audio/mpeg',
  '.wav': 'audio/wav'
};

const server = http.createServer((req, res) => {
  const parsedUrl = url.parse(req.url, true);
  let reqPath = parsedUrl.pathname;
  
  // ┌─ NEW: Game logging endpoints
  if (reqPath === '/api/log' && req.method === 'POST') {
    let body = '';
    req.on('data', chunk => body += chunk);
    req.on('end', () => {
      try {
        const log = JSON.parse(body);
        log.timestamp = new Date().toISOString();
        logs.push(log);
        console.log(`[${log.level}] ${log.event}: ${log.message}`, log.data || '');
        res.writeHead(200, {'Content-Type': 'application/json'});
        res.end(JSON.stringify({status: 'ok'}));
      } catch(e) {
        res.writeHead(400);
        res.end('Invalid JSON');
      }
    });
    return;
  }
  
  if (reqPath === '/api/logs' && req.method === 'GET') {
    const level = parsedUrl.query.level;
    const filtered = level ? logs.filter(l => l.level === level) : logs;
    res.writeHead(200, {'Content-Type': 'application/json'});
    res.end(JSON.stringify(filtered));
    return;
  }
  // └─
  
  // Static files
  if (reqPath === '/') reqPath = '/index.html';
  const filePath = path.join(DIR, reqPath);

  fs.readFile(filePath, (err, data) => {
    if (err) {
      res.writeHead(404);
      res.end('Not found');
      return;
    }
    const ext = path.extname(filePath).toLowerCase();
    res.writeHead(200, {
      'Content-Type': MIME[ext] || 'application/octet-stream',
      'Content-Length': data.length,
      'Accept-Ranges': 'bytes'
    });
    res.end(data);
  });
});

server.on('error', (err) => {
  if (err.code === 'EADDRINUSE') {
    console.error(`\n⚠️ Port ${PORT} is already in use by another process.`);
    console.error(`To free port ${PORT}, run:\n  powershell -Command "Stop-Process -Id (Get-NetTCPConnection -LocalPort ${PORT}).OwningProcess -Force"\n`);
  } else {
    console.error('Server error:', err);
  }
  process.exit(1);
});

server.listen(PORT, () => {
  console.log(`🎮 Game Server @ http://localhost:${PORT}/`);
  console.log(`📊 Logs @ POST /api/log | GET /api/logs?level=WARN`);
});