// Wire compatibility of the façade GATC catalog (from the 2.1.24 candidate) with the GATC build that tools/call actually reaches:
// the Standby serves the build tagged `latest` = 2.1.23 (30/11/2026; 2.1.24 frozen until 13/12/2026 16:03 Europe/Brussels).
// tools/source-gatc-2.1.23-live-tools-list.json = tools/list of the 2.1.23 zip (sha256 67bc7579…) run locally (no token, no network).
// Rule: every call valid for the advertised schema must be accepted by 2.1.23 → same tool names, every advertised argument exists
// upstream with the same type, same enums (or a subset), required ⊆ upstream-required ∪ advertised, constraints equal or stricter.
import fs from 'node:fs'; import assert from 'node:assert/strict';
const cat = JSON.parse(fs.readFileSync(new URL('../src/catalogs.json', import.meta.url)));
const live = Object.fromEntries(JSON.parse(fs.readFileSync(new URL('../tools/source-gatc-2.1.23-live-tools-list.json', import.meta.url))).result.tools.map((t) => [t.name, t]));
let n = 0;
const check = (name, upName, schema) => {
    const up = live[upName]; assert.ok(up, `${name}: tool ${upName} missing upstream`);
    const U = up.inputSchema.properties;
    for (const r of up.inputSchema.required ?? []) assert.ok((schema.required ?? []).includes(r), `${name}: upstream requires ${r} but the catalog does not`);
    for (const [k, v] of Object.entries(schema.properties)) {
        const u = U[k]; assert.ok(u, `${name}.${k} unknown upstream`);
        assert.equal(v.type, u.type, `${name}.${k} type`);
        if (u.enum) { assert.ok(v.enum, `${name}.${k} enum`); for (const e of v.enum) assert.ok(u.enum.includes(e), `${name}.${k} enum ${e}`); }
        for (const [lo, hi] of [['minimum', 'maximum'], ['minLength', 'maxLength']]) {
            if (u[lo] !== undefined) assert.ok(v[lo] !== undefined && v[lo] >= u[lo], `${name}.${k} ${lo}`);
            if (u[hi] !== undefined) assert.ok(v[hi] !== undefined && v[hi] <= u[hi], `${name}.${k} ${hi}`);
        }
        if (u.pattern) assert.equal(v.pattern, u.pattern, `${name}.${k} pattern`);
        n++;
    }
};
for (const t of cat.gatc.tools) check(`gatc/${t.name}`, cat.gatc.routes[t.name].tool, t.inputSchema);
for (const t of cat['agent-tools'].tools) { const r = cat['agent-tools'].routes[t.name]; if (r.upstream === 'gatc') check(`agent-tools/${t.name}`, r.tool, t.inputSchema); }
assert.equal(cat.gatc.serverInfo.version, '2.1.23', 'serverInfo must name the live upstream build');
console.log(`PASS catalog-vs-live: ${n} advertised GATC arguments accepted by live 2.1.23`);
