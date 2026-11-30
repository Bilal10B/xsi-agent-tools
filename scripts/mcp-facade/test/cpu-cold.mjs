// First request CPU in a fresh process (closest local proxy for a fresh Workers isolate). Run: node test/cpu-cold.mjs <method>
const method = process.argv[2] ?? 'tools/list'; const path = process.argv[3] ?? '/agent-tools/mcp';
const w = (await import('../src/worker.mjs')).default;
const c0 = process.cpuUsage();
const r = await w.fetch(new Request(`https://xsi-mcp.example.workers.dev${path}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ jsonrpc: '2.0', id: 1, method }) }), { LOG: '0' });
await r.text(); const d = process.cpuUsage(c0); console.log(((d.user + d.system) / 1000).toFixed(2));
