// GATC tools are no longer advertised on the façade: Actor Standby is disabled, so tools/call
// must not be forwarded to https://xsi--google-ads-transparency.apify.actor/mcp.
// The 2.1.23 / 2.1.24 snapshots under tools/ remain frozen historical captures (not served).
// agent-tools may not route any tool to a GATC / Standby upstream.
import fs from 'node:fs'; import assert from 'node:assert/strict';
const cat = JSON.parse(fs.readFileSync(new URL('../src/catalogs.json', import.meta.url)));
assert.deepEqual(cat.gatc.tools, [], 'façade must not list GATC tools');
assert.deepEqual(cat.gatc.routes, {}, 'façade must not define GATC tools/call routes');
const catalogText = JSON.stringify(cat);
assert.ok(!/\$0\.003|MCP tool call|mcp-tool-call/i.test(catalogText), 'served catalog must not mention MCP tool-call prices');
assert.ok(!/apify\.actor\/mcp/i.test(catalogText), 'served catalog must not mention the Standby URL');
for (const t of cat['agent-tools'].tools) {
    const r = cat['agent-tools'].routes[t.name];
    assert.ok(r, `${t.name} missing route`);
    assert.notEqual(r.upstream, 'gatc', `${t.name} must not route to GATC Standby`);
}
console.log('PASS catalog-vs-live: GATC tools not exposed; agent-tools has no GATC/Standby route');
