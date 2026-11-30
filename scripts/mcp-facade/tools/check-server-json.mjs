// Pre-publish guard: fails (exit 1) while a server.json still contains the <SUBDOMAIN> placeholder or a façade URL that is not https://xsi-mcp.<sub>.workers.dev.
// usage: node tools/check-server-json.mjs path/to/server.json [...]
import fs from 'node:fs';
let bad = 0;
for (const f of process.argv.slice(2)) {
    const d = JSON.parse(fs.readFileSync(f, 'utf8')); const urls = (d.remotes ?? []).map((r) => r.url);
    const facade = urls.filter((u) => u.includes('workers.dev') || u.includes('SUBDOMAIN'));
    for (const u of facade) if (/<|>|SUBDOMAIN/.test(u) || !/^https:\/\/xsi-mcp\.[a-z0-9-]+\.workers\.dev\/(gatc|agent-tools)\/mcp$/.test(u)) { console.log(`FAIL ${f}: façade URL not final: ${u}`); bad++; }
    if (!facade.length) { console.log(`FAIL ${f}: no façade remote`); bad++; } else if (!bad) console.log(`PASS ${f}: ${facade.join(', ')}`);
}
process.exit(bad ? 1 : 0);
