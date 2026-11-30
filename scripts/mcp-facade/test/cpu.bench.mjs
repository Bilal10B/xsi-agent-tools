// CPU time per request of the Worker handler (Workers Free limit: 10 ms CPU per request). Node process.cpuUsage, 2,000 requests per method and path.
import fs from 'node:fs';
import worker from '../src/worker.mjs';
const env = { LOG: '0' };
const cases = { initialize: { jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'cpu', version: '1' } } }, 'tools/list': { jsonrpc: '2.0', id: 2, method: 'tools/list' }, ping: { jsonrpc: '2.0', id: 3, method: 'ping' }, 'tools/call (no token, 401)': { jsonrpc: '2.0', id: 4, method: 'tools/call', params: { name: 'list_ads', arguments: { query: 'nike.com' } } } };
const q = (a, p) => { const s = [...a].sort((x, y) => x - y); return +s[Math.min(s.length - 1, Math.ceil(p * s.length) - 1)].toFixed(3); };
const out = {};
for (const path of ['/gatc/mcp', '/agent-tools/mcp']) for (const [name, body] of Object.entries(cases)) {
    const raw = JSON.stringify(body); const ms = [];
    for (let i = 0; i < 2200; i++) {
        const c0 = process.cpuUsage();
        const r = await worker.fetch(new Request(`https://xsi-mcp.example.workers.dev${path}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: raw }), env);
        await r.arrayBuffer();
        const d = process.cpuUsage(c0); if (i >= 200) ms.push((d.user + d.system) / 1000); // first 200 = JIT warm-up, not counted
    }
    out[`${path} ${name}`] = { n: ms.length, cpu_ms_p50: q(ms, 0.5), cpu_ms_p99: q(ms, 0.99), cpu_ms_max: q(ms, 1) };
}
const first = {}; // very first request in a fresh isolate-like state is measured separately
console.table(out);
fs.writeFileSync(new URL('./last-cpu.json', import.meta.url), JSON.stringify({ at: new Date().toString(), node: process.version, limitFreeMs: 10, out }, null, 1));
