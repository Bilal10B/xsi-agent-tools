// Offline tests of the façade (no Apify, no network beyond 127.0.0.1). Mock upstreams count every request they receive.
// MODE=handler (default): calls worker.fetch(Request, env) directly with the global Request/Response (no node:http server).
// MODE=wrangler: same tests over HTTP against `wrangler dev --local` (workerd), started by this script on 127.0.0.1.
import http from 'node:http';
import { spawn } from 'node:child_process';
import worker from '../src/worker.mjs';
import assert from 'node:assert/strict';
import { performance } from 'node:perf_hooks';
import fs from 'node:fs';

const TOKEN = `apify_api_${'T3stT0ken'.repeat(4)}`;
const results = []; const t = async (name, fn) => { try { await fn(); results.push([name, 'PASS']); console.log(`PASS  ${name}`); } catch (e) { results.push([name, 'FAIL', e.message]); console.log(`FAIL  ${name}\n      ${e.message.slice(0, 600)}`); } };
function mockUpstream({ needSession }) {
    const seen = [];
    const server = http.createServer((req, res) => { let b = ''; req.on('data', (c) => (b += c)); req.on('end', () => {
        seen.push({ method: req.method, url: req.url, auth: req.headers.authorization, session: req.headers['mcp-session-id'], body: b });
        if (req.headers.authorization !== `Bearer ${TOKEN}`) { res.writeHead(401, { 'content-type': 'application/json' }); return res.end('{"error":"invalid_token"}'); }
        if (req.method === 'DELETE') { res.writeHead(204); return res.end(); }
        const m = JSON.parse(b);
        if (m.method === 'initialize') { res.writeHead(200, { 'content-type': 'application/json', ...(needSession ? { 'mcp-session-id': 'S1' } : {}) }); return res.end(JSON.stringify({ jsonrpc: '2.0', id: m.id, result: { protocolVersion: '2025-06-18', capabilities: {}, serverInfo: { name: 'up', version: '1' } } })); }
        if (m.method.startsWith('notifications/')) { res.writeHead(202); return res.end(); }
        if (needSession && req.headers['mcp-session-id'] !== 'S1') { res.writeHead(400); return res.end('{"error":"no session"}'); }
        if (needSession) { res.writeHead(200, { 'content-type': 'text/event-stream' }); return res.end(`event: message\ndata: ${JSON.stringify({ jsonrpc: '2.0', id: m.id, result: { content: [{ type: 'text', text: `ok ${m.params.name}` }] } })}\n\n`); }
        res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify({ jsonrpc: '2.0', id: m.id, result: { content: [{ type: 'text', text: `ok ${m.params.name}` }], structuredContent: { args: m.params.arguments } } }));
    }); });
    return new Promise((r) => server.listen(0, '127.0.0.1', () => r({ server, seen, url: `http://127.0.0.1:${server.address().port}/mcp` })));
}
const gatcUp = await mockUpstream({ needSession: false }); const apifyUp = await mockUpstream({ needSession: true });
const MODE = process.env.MODE ?? 'handler';
const WRANGLER = process.env.WRANGLER_BIN ?? 'wrangler';
const logs = []; const origLog = console.log; console.log = (...a) => { const s = a.join(' '); if (s.startsWith('{"path"')) logs.push(s); else origLog(...a); };
const ENV = { GATC_UPSTREAM: gatcUp.url, APIFY_MCP_UPSTREAM: apifyUp.url.replace('/mcp', '/'), LOG: '1' };
const procs = [];
async function startWrangler(env) { // local workerd, no login, no deploy
    const port = 8800 + Math.floor(Math.random() * 150);
    const args = ['dev', '--local', '--ip', '127.0.0.1', '--port', String(port), '--show-interactive-dev-session=false', ...Object.entries(env).flatMap(([k, v]) => ['--var', `${k}:${v}`])];
    const p = spawn(WRANGLER, args, { cwd: new URL('..', import.meta.url).pathname, env: { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' } }); procs.push(p);
    let out = ''; p.stdout.on('data', (d) => { out += d; for (const l of String(d).split('\n')) if (l.includes('{"path"')) logs.push(l.slice(l.indexOf('{"path"'))); }); p.stderr.on('data', (d) => (out += d));
    for (let i = 0; i < 600 && !out.includes('Ready on'); i++) await new Promise((r) => setTimeout(r, 50));
    if (!out.includes('Ready on')) throw new Error(`wrangler dev did not start:\n${out.slice(-1500)}`);
    return { base: `http://127.0.0.1:${port}`, out: () => out };
}
const viaHandler = (env) => async (path, init) => worker.fetch(new Request(`https://xsi-mcp.example.workers.dev${path}`, init), env);
const viaHttp = (base) => async (path, init) => fetch(base + path, init);
let send; let sendDown; let wr;
if (MODE === 'wrangler') { wr = await startWrangler(ENV); send = viaHttp(wr.base); const down = await startWrangler({ APIFY_MCP_UPSTREAM: 'http://127.0.0.1:9/', LOG: '0' }); sendDown = viaHttp(down.base); }
else { send = viaHandler(ENV); sendDown = viaHandler({ APIFY_MCP_UPSTREAM: 'http://127.0.0.1:9/', LOG: '0' }); }
const post = async (path, body, auth) => { const t0 = performance.now(); const r = await send(path, { method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json, text/event-stream', ...(auth ? { authorization: auth } : {}) }, body: typeof body === 'string' ? body : JSON.stringify(body) }); const txt = await r.text(); return { status: r.status, ms: performance.now() - t0, txt, json: txt ? JSON.parse(txt) : null, headers: r.headers }; };
const INIT = { jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'mcptry-like', version: '1' } } };
const upstreamCount = () => gatcUp.seen.length + apifyUp.seen.length;
const median = (a) => { const s = [...a].sort((x, y) => x - y); return s[Math.floor((s.length - 1) / 2)]; };
const p90 = (a) => { const s = [...a].sort((x, y) => x - y); return s[Math.ceil(0.9 * s.length) - 1]; };
const bench = {};

for (const path of ['/gatc/mcp', '/agent-tools/mcp']) {
    await t(`${path} F1: 10x initialize, 10x tools/list (alone, no session), 10x ping — no token, all HTTP 200, 0 upstream request`, async () => {
        const before = upstreamCount(); const ms = { initialize: [], 'tools/list': [], ping: [] };
        for (let i = 0; i < 10; i++) {
            const a = await post(path, { ...INIT, id: i }); assert.equal(a.status, 200); assert.equal(a.json.result.protocolVersion, '2025-06-18'); ms.initialize.push(a.ms);
            const b = await post(path, { jsonrpc: '2.0', id: 100 + i, method: 'tools/list' }); assert.equal(b.status, 200); assert.equal(b.json.result.tools.length, path === "/gatc/mcp" ? 0 : 3); ms['tools/list'].push(b.ms);
            const c = await post(path, { jsonrpc: '2.0', id: 200 + i, method: 'ping' }); assert.equal(c.status, 200); assert.deepEqual(c.json.result, {}); ms.ping.push(c.ms);
        }
        assert.equal(upstreamCount(), before, 'anonymous handshake must never reach Apify');
        bench[path] = Object.fromEntries(Object.entries(ms).map(([k, v]) => [k, { n: v.length, http200: v.length, median_ms: +median(v).toFixed(2), p90_ms: +p90(v).toFixed(2), max_ms: +Math.max(...v).toFixed(2) }]));
        for (const v of Object.values(bench[path])) assert.ok(v.median_ms < 250 && v.max_ms < 1000);
    });
    await t(`${path} F2: catalog is honest (GATC: no tools and no prices; agent-tools: described tools, no secret, no Standby URL)`, async () => {
        const listed = await post(path, { jsonrpc: '2.0', id: 1, method: 'tools/list' });
        const init = await post(path, { ...INIT, id: 2 });
        const tools = listed.json.result.tools;
        const blob = `${listed.txt}\n${init.txt}`;
        assert.ok(!/\$0\.003|MCP tool call|mcp-tool-call/i.test(blob), `${path} must not advertise MCP tool-call prices`);
        assert.ok(!/apify\.actor\/mcp/i.test(blob), `${path} must not advertise the disabled Standby URL`);
        if (path === '/gatc/mcp') {
            assert.equal(tools.length, 0);
            assert.match(init.json.result.instructions, /mcp\.apify\.com\?tools=xsi\/google-ads-transparency/);
            assert.match(init.json.result.instructions, /Standby is disabled/);
            return;
        }
        for (const tl of tools) {
            assert.match(tl.name, /^[A-Za-z0-9_-]{1,64}$/); assert.ok(tl.description.length >= 150, tl.name);
            for (const [k, v] of Object.entries(tl.inputSchema.properties)) assert.ok(v.description?.trim().length >= 10, `${tl.name}.${k}`);
            for (const k of ['title', 'readOnlyHint', 'destructiveHint', 'idempotentHint', 'openWorldHint']) assert.ok(k in tl.annotations, `${tl.name} ${k}`);
            const s = JSON.stringify(tl); assert.ok(!/apify_api_|apify_proxy_|Bearer [A-Za-z0-9]|token=|password/i.test(s), `${tl.name} secret-like text`);
            assert.ok(!/perplexity|gemini|claude/i.test(s), `${tl.name} claim guard`);
            assert.ok(tl.description.length < 4000);
        }
        const described = tools.filter((x) => x.description.length >= 20).length / tools.length; const args = tools.filter((x) => Object.values(x.inputSchema.properties).every((p) => p.description)).length / tools.length;
        assert.equal(5 + 4 * described + 4 * args + 2, 15, 'mcptry Tool quality emulation');
    });
    await t(`${path} F3: tools/call policy`, async () => {
        const before = upstreamCount();
        if (path === '/gatc/mcp') {
            for (const auth of [undefined, 'Bearer ', 'Bearer not-an-apify-token', `Bearer ${TOKEN}`]) {
                const r = await post(path, { jsonrpc: '2.0', id: 7, method: 'tools/call', params: { name: 'list_ads', arguments: { query: 'nike.com' } } }, auth);
                assert.equal(r.status, 200, `${auth}`); assert.equal(r.json.error.code, -32601);
                assert.match(r.json.error.message, /not available/);
                assert.match(r.json.error.message, /mcp\.apify\.com\?tools=xsi\/google-ads-transparency/);
                if (auth && auth.includes(TOKEN)) assert.ok(!r.txt.includes(TOKEN));
            }
        } else {
            const name = 'xsi--ad-signals-clay';
            for (const auth of [undefined, 'Bearer ', 'Bearer not-an-apify-token', 'Basic abc', `Bearer ${TOKEN} extra`]) {
                const r = await post(path, { jsonrpc: '2.0', id: 7, method: 'tools/call', params: { name, arguments: { query: 'nike.com' } } }, auth);
                assert.equal(r.status, 401, `${auth}`); assert.equal(r.json.error.code, -32001); assert.ok(r.headers.get('www-authenticate'));
            }
        }
        assert.equal(upstreamCount(), before);
    });
    await t(`${path} errors: parse -32700, invalid request -32600, unknown method -32601, unknown tool / bad params -32602, GET 405, no stack`, async () => {
        let r = await post(path, '{oops'); assert.equal(r.json.error.code, -32700); assert.equal(r.status, 400);
        r = await post(path, { foo: 1 }); assert.equal(r.json.error.code, -32600);
        r = await post(path, { jsonrpc: '2.0', id: 1, method: 'sampling/x' }); assert.equal(r.json.error.code, -32601);
        r = await post(path, { jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name: 'rm_rf' } }, `Bearer ${TOKEN}`); assert.equal(r.json.error.code, path === '/gatc/mcp' ? -32601 : -32602);
        r = await post(path, { jsonrpc: '2.0', id: 1, method: 'tools/call', params: {} }); assert.equal(r.json.error.code, path === '/gatc/mcp' ? -32601 : -32602);
        r = await post(path, { jsonrpc: '2.0', method: 'notifications/initialized' }); assert.equal(r.status, 202);
        const g = await send(path, { method: 'GET' }); assert.equal(g.status, 405);
        r = await post(path, 'x'.repeat(1_100_000)); assert.equal(r.status, 413);
        for (const x of [r]) assert.ok(!/\s+at\s|node_modules|\/workspace/.test(x.txt));
    });
}
await t('with a well-formed token: GATC tools/call is still not forwarded (Standby disabled); 0 upstream, honest error, token not echoed', async () => {
    const before = gatcUp.seen.length + apifyUp.seen.length;
    const r = await post('/gatc/mcp', { jsonrpc: '2.0', id: 'abc', method: 'tools/call', params: { name: 'list_ads', arguments: { query: 'nike.com' } } }, `Bearer ${TOKEN}`);
    assert.equal(r.status, 200); assert.equal(r.json.id, 'abc'); assert.equal(r.json.error.code, -32601);
    assert.match(r.json.error.message, /mcp\.apify\.com\?tools=xsi\/google-ads-transparency/);
    assert.ok(!r.txt.includes(TOKEN));
    assert.equal(gatcUp.seen.length + apifyUp.seen.length, before);
});
await t('agent-tools 1.2.0: tools/list = exactly the 3 bundled Actors, no GATC tool; a GATC tool name is rejected locally (0 upstream); xsi--ad-signals-clay via mcp.apify.com session (initialize, initialized, call, delete)', async () => {
    const names = (await post('/agent-tools/mcp', { jsonrpc: '2.0', id: 2, method: 'tools/list' })).json.result.tools.map((x) => x.name);
    assert.deepEqual(names, ['xsi--ad-signals-clay', 'xsi--ai-visibility-tracker', 'xsi--agent-readiness-audit']);
    const g0 = gatcUp.seen.length + apifyUp.seen.length;
    let r = await post('/agent-tools/mcp', { jsonrpc: '2.0', id: 3, method: 'tools/call', params: { name: 'xsi--google-ads-transparency--list_ads', arguments: { query: 'nike.com' } } }, `Bearer ${TOKEN}`);
    assert.equal(r.json.error?.code, -32602, r.txt); assert.equal(gatcUp.seen.length + apifyUp.seen.length, g0, 'removed GATC tool must not reach any upstream');
    const init = (await post('/agent-tools/mcp', { ...INIT, id: 5 })).json.result; assert.equal(init.serverInfo.version, '1.2.0'); assert.match(init.instructions, /mcp\.apify\.com\?tools=xsi\/google-ads-transparency/); assert.ok(!/apify\.actor\/mcp/.test(init.instructions)); assert.ok(!/xsi Agent Tools: Google Ads Transparency/.test(init.instructions));
    const before = apifyUp.seen.length;
    r = await post('/agent-tools/mcp', { jsonrpc: '2.0', id: 4, method: 'tools/call', params: { name: 'xsi--ad-signals-clay', arguments: { domains: ['nike.com'] } } }, `Bearer ${TOKEN}`);
    assert.equal(r.status, 200, r.txt); assert.equal(r.json.id, 4); assert.match(r.json.result.content[0].text, /ok xsi--ad-signals-clay/);
    await new Promise((x) => setTimeout(x, 50));
    const s = apifyUp.seen.slice(before); assert.ok(s[0].url.includes('tools=xsi%2Fad-signals-clay')); assert.deepEqual(s.map((x) => x.method), ['POST', 'POST', 'POST', 'DELETE']);
});
await t('agent-tools: upstream rejects the token -> 401 to the client, token never echoed', async () => {
    const bad = `apify_api_${'Wr0ng'.repeat(6)}`;
    const r = await post('/agent-tools/mcp', { jsonrpc: '2.0', id: 9, method: 'tools/call', params: { name: 'xsi--ad-signals-clay', arguments: { domains: ['nike.com'] } } }, `Bearer ${bad}`);
    assert.equal(r.status, 401); assert.ok(!r.txt.includes(bad));
});
await t('agent-tools: upstream down -> 502 JSON-RPC -32603, clear message', async () => {
    const r = await sendDown('/agent-tools/mcp', { method: 'POST', headers: { 'content-type': 'application/json', authorization: `Bearer ${TOKEN}` }, body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name: 'xsi--ad-signals-clay', arguments: { domains: ['nike.com'] } } }) });
    assert.equal(r.status, 502); assert.equal((await r.json()).error.code, -32603);
});
await t('logs: one line per request, never the token or Authorization header', async () => {
    await new Promise((x) => setTimeout(x, 300));
    assert.ok(logs.length > 50, `only ${logs.length} log lines`); for (const l of logs) assert.ok(!l.includes(TOKEN) && !/authorization|Bearer/i.test(l), l);
    if (wr) assert.ok(!wr.out().includes(TOKEN) && !wr.out().includes('Wr0ng'), 'wrangler output must never contain a token');
});
console.log = origLog;
for (const p of procs) p.kill(); gatcUp.server.close(); apifyUp.server.close();
fs.writeFileSync(new URL(`./last-bench-${MODE}.json`, import.meta.url), JSON.stringify({ at: new Date().toString(), mode: MODE, node: process.version, protocol: 'METHOD.md step 5 equivalent, local: 10x initialize + 10x tools/list + 10x ping, no Authorization header', bench }, null, 1));
const failed = results.filter((r) => r[1] === 'FAIL'); console.log(`\n${results.length - failed.length}/${results.length} facade tests passed (MODE=${MODE})`); console.log(JSON.stringify(bench));
process.exit(failed.length ? 1 : 0);
