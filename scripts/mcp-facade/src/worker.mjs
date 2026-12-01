// xsi MCP façade (VGX-18c). Cloudflare-Workers-style module (export default { fetch }), no dependency.
// - initialize, ping, notifications/*, tools/list: answered from a STATIC catalog bundled with the code. No network, no Apify call,
//   no token needed, so an anonymous request can never wake an Apify Standby container or create a run (0 $ for xsi).
// - /gatc/mcp: tools/list is empty and tools/call is never forwarded. Actor Standby is disabled; clients must use
//   https://mcp.apify.com?tools=xsi/google-ads-transparency (with their own Apify token) to run the Actor.
// - /agent-tools/mcp tools/call: requires the caller's own Apify token (Authorization: Bearer apify_api_…); without it -> HTTP 401 locally, nothing sent upstream.
//   With it, the call is forwarded to mcp.apify.com for the bundled Actors; the caller pays the run.
// - The token is never logged, echoed, stored or put in an error message.
import CATALOGS from './catalogs.json' with { type: 'json' };

// tools/list bodies are serialized ONCE at isolate start-up (start-up CPU is not counted in the 10 ms per-request limit):
// a request then costs a string concatenation, not a 20–25 kB JSON.stringify.
const TOOLS_JSON = Object.fromEntries(Object.entries(CATALOGS).map(([k, v]) => [k, JSON.stringify({ tools: v.tools })]));
const PROTOCOLS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];
const LATEST = '2025-06-18';
const MAX_BODY = 1_000_000;
const PATHS = { '/gatc/mcp': 'gatc', '/agent-tools/mcp': 'agent-tools' };
const INSTRUCTIONS = {
    gatc: 'This façade answers initialize, tools/list and ping only. It does not expose callable Google Ads Transparency tools (Actor Standby is disabled). To run the Actor, use Apify\'s MCP server https://mcp.apify.com?tools=xsi/google-ads-transparency with Authorization: Bearer <your Apify API token> (https://console.apify.com/settings/integrations). Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.',
    'agent-tools': 'xsi Agent Tools: Google Ads signals for Clay, ChatGPT brand visibility, AI-agent readiness audits. Full Google Ads Transparency data is a separate Actor: use https://mcp.apify.com?tools=xsi/google-ads-transparency, not this path. Listing tools is free and needs no token. Calling a tool on this path needs your Apify API token (Authorization: Bearer …). Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.',
};
const GATC_CALL_HELP = 'tools/call is not available on this façade (Actor Standby is disabled). To run the Actor, use https://mcp.apify.com?tools=xsi/google-ads-transparency with Authorization: Bearer <your Apify API token>. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.';
const CORS = { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'POST, GET, OPTIONS', 'access-control-allow-headers': 'content-type, accept, authorization, mcp-session-id, mcp-protocol-version', 'access-control-expose-headers': 'mcp-session-id, www-authenticate' };
const json = (obj, status = 200, extra = {}) => new Response(obj === null ? null : (obj.raw ?? (Array.isArray(obj) ? `[${obj.map((o) => o.raw ?? JSON.stringify(o)).join(',')}]` : JSON.stringify(obj))), { status, headers: { ...(obj === null ? {} : { 'content-type': 'application/json' }), 'cache-control': 'no-store', ...CORS, ...extra } });
const rpcError = (id, code, message) => ({ jsonrpc: '2.0', id: id ?? null, error: { code, message } });
const AUTH_HELP = 'Authentication required to call a tool: send "Authorization: Bearer <your Apify API token>" (https://console.apify.com/settings/integrations). Listing tools is free. Pay per result. No xsi subscription; volume discount tiers require a paid Apify plan.';
const WWW_AUTH = { 'www-authenticate': 'Bearer realm="xsi-mcp", error="invalid_token", error_description="Apify API token required for tools/call only"' };

export function bearer(request) {
    const h = request.headers.get('authorization') ?? '';
    const m = /^Bearer\s+(apify_api_[A-Za-z0-9]{20,100})\s*$/.exec(h); // only well-formed Apify API tokens are ever forwarded (no open relay)
    return m ? m[1] : null;
}

function local(server, msg) {
    const cat = CATALOGS[server];
    switch (msg.method) {
        case 'initialize': {
            const asked = msg.params?.protocolVersion;
            return { jsonrpc: '2.0', id: msg.id, result: { protocolVersion: PROTOCOLS.includes(asked) ? asked : LATEST, capabilities: { tools: { listChanged: false } }, serverInfo: cat.serverInfo, instructions: INSTRUCTIONS[server] } };
        }
        case 'ping': return { jsonrpc: '2.0', id: msg.id, result: {} };
        case 'tools/list': return { raw: `{"jsonrpc":"2.0","id":${JSON.stringify(msg.id ?? null)},"result":${TOOLS_JSON[server]}}` };
        case 'resources/list': return { jsonrpc: '2.0', id: msg.id, result: { resources: [] } };
        case 'prompts/list': return { jsonrpc: '2.0', id: msg.id, result: { prompts: [] } };
        default: return rpcError(msg.id, -32601, `Method not found: ${String(msg.method).slice(0, 60)}`);
    }
}

async function readRpc(res) { // upstream answers JSON or SSE (text/event-stream)
    const text = await res.text();
    if ((res.headers.get('content-type') ?? '').includes('text/event-stream')) {
        const datas = text.split(/\r?\n/).filter((l) => l.startsWith('data:')).map((l) => { try { return JSON.parse(l.slice(5)); } catch { return null; } }).filter(Boolean);
        return datas.find((d) => 'result' in d || 'error' in d) ?? null;
    }
    try { return JSON.parse(text); } catch { return null; }
}

async function forward(server, msg, token, env, ctx) {
    const route = CATALOGS[server].routes[msg.params.name];
    if (route.upstream !== 'apify' || !route.actor) return { status: 200, body: rpcError(msg.id, -32601, 'This tool cannot be called on this façade.') };
    const headers = { 'content-type': 'application/json', accept: 'application/json, text/event-stream', authorization: `Bearer ${token}`, 'user-agent': 'xsi-mcp-facade/1.0' };
    const call = { jsonrpc: '2.0', id: 1, method: 'tools/call', params: { ...msg.params, name: route.tool } };
    let session = null;
    const url = `${env.APIFY_MCP_UPSTREAM ?? 'https://mcp.apify.com/'}?tools=${encodeURIComponent(route.actor)}`;
    const init = await fetch(url, { method: 'POST', headers, body: JSON.stringify({ jsonrpc: '2.0', id: 0, method: 'initialize', params: { protocolVersion: LATEST, capabilities: {}, clientInfo: { name: 'xsi-mcp-facade', version: '1.0' } } }) });
    if (init.status === 401 || init.status === 403) return { status: 401, body: rpcError(msg.id, -32001, 'The upstream rejected this Apify token. ' + AUTH_HELP) };
    if (!init.ok) return { status: 502, body: rpcError(msg.id, -32603, `Upstream unavailable (HTTP ${init.status}). Not billed by xsi. Try again later.`) };
    session = init.headers.get('mcp-session-id'); await init.text();
    if (session) headers['mcp-session-id'] = session;
    headers['mcp-protocol-version'] = LATEST;
    await fetch(url, { method: 'POST', headers, body: JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) }).then((r) => r.text()).catch(() => {});
    try {
        const res = await fetch(url, { method: 'POST', headers, body: JSON.stringify(call) });
        if (res.status === 401 || res.status === 403) { await res.text(); return { status: 401, body: rpcError(msg.id, -32001, 'The upstream rejected this Apify token. ' + AUTH_HELP) }; }
        const out = await readRpc(res);
        if (!out) return { status: 502, body: rpcError(msg.id, -32603, `Upstream returned an unreadable answer (HTTP ${res.status}). Try again later.`) };
        return { status: 200, body: { ...out, id: msg.id } };
    } finally {
        // Close the upstream session after answering. On Workers a promise not passed to ctx.waitUntil is cancelled once the response is sent.
        if (session) { const done = fetch(url, { method: 'DELETE', headers }).then((r) => r.text()).catch(() => {}); if (ctx?.waitUntil) ctx.waitUntil(done); else await done; }
    }
}

async function handle(server, msg, token, env, ctx) {
    if (!msg || typeof msg !== 'object' || msg.jsonrpc !== '2.0' || typeof msg.method !== 'string') return { status: 400, body: rpcError(msg?.id, -32600, 'Invalid request: expected a JSON-RPC 2.0 object with a "method".') };
    if (msg.method.startsWith('notifications/')) return { status: 202, body: null };
    if (msg.method !== 'tools/call') return { status: 200, body: local(server, msg) };
    if (server === 'gatc') return { status: 200, body: rpcError(msg.id, -32601, GATC_CALL_HELP) }; // never forwarded, even with a token (Standby is disabled)
    const p = msg.params;
    if (!p || typeof p !== 'object' || typeof p.name !== 'string') return { status: 200, body: rpcError(msg.id, -32602, 'Invalid params: tools/call needs params.name (string) and params.arguments (object).') };
    if (!CATALOGS[server].routes[p.name]) return { status: 200, body: rpcError(msg.id, -32602, `Unknown tool "${p.name.slice(0, 80)}". Call tools/list for the available tools.`) };
    if (p.arguments !== undefined && (typeof p.arguments !== 'object' || p.arguments === null || Array.isArray(p.arguments))) return { status: 200, body: rpcError(msg.id, -32602, 'Invalid params: params.arguments must be an object.') };
    if (!token) return { status: 401, body: rpcError(msg.id, -32001, AUTH_HELP) }; // nothing leaves the façade
    try { return await forward(server, msg, token, env, ctx); } catch { return { status: 502, body: rpcError(msg.id, -32603, 'Upstream unreachable. Not billed by xsi. Try again later.') }; }
}

export default {
    async fetch(request, env = {}, ctx = undefined) {
        const t0 = Date.now(); const url = new URL(request.url); const server = PATHS[url.pathname.replace(/\/+$/, '')];
        if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
        if (!server) {
            if (url.pathname === '/' || url.pathname === '/health') return json({ ok: true, servers: Object.keys(PATHS), note: 'POST JSON-RPC to one of the server paths.' });
            return json(rpcError(null, -32000, 'Not found. Use /gatc/mcp or /agent-tools/mcp.'), 404);
        }
        if (request.method === 'GET') return json(rpcError(null, -32000, 'Method not allowed: this stateless server has no SSE stream; use POST.'), 405, { allow: 'POST, OPTIONS' });
        if (request.method === 'DELETE') return json(null, 204);
        if (request.method !== 'POST') return json(rpcError(null, -32000, 'Method not allowed: use POST.'), 405, { allow: 'POST, OPTIONS' });
        const len = Number(request.headers.get('content-length') ?? 0);
        if (len > MAX_BODY) return json(rpcError(null, -32600, 'Request too large (max 1 MB).'), 413);
        let body; const raw = await request.text();
        if (raw.length > MAX_BODY) return json(rpcError(null, -32600, 'Request too large (max 1 MB).'), 413);
        try { body = JSON.parse(raw); } catch { return json(rpcError(null, -32700, 'Parse error: the body is not valid JSON.'), 400); }
        const token = bearer(request);
        let status; let out;
        if (Array.isArray(body)) {
            if (!body.length || body.length > 20) return json(rpcError(null, -32600, 'Invalid request: batch must hold 1 to 20 messages.'), 400);
            const rs = await Promise.all(body.map((m) => handle(server, m, token, env, ctx)));
            out = rs.map((r) => r.body).filter(Boolean); status = rs.some((r) => r.status === 401) ? 401 : 200;
            if (!out.length) { status = 202; out = null; }
        } else { const r = await handle(server, body, token, env, ctx); status = r.status; out = r.body; }
        if (env.LOG !== '0') console.log(JSON.stringify({ path: url.pathname, method: Array.isArray(body) ? 'batch' : String(body?.method ?? '').slice(0, 40), status, ms: Date.now() - t0, auth: token ? 'yes' : 'no' })); // never the token
        return json(out, status, status === 401 ? WWW_AUTH : {});
    },
};
