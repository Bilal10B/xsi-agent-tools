// Local runner for tests and benchmarks: wraps the Worker fetch handler in node:http. Not used in production.
import http from 'node:http';
import worker from './worker.mjs';
export function serve({ port = 0, env = {} } = {}) {
    const server = http.createServer(async (req, res) => {
        const chunks = []; for await (const c of req) chunks.push(c);
        const body = chunks.length ? Buffer.concat(chunks) : undefined;
        const request = new Request(`http://127.0.0.1${req.url}`, { method: req.method, headers: req.headers, body: ['GET', 'HEAD', 'OPTIONS'].includes(req.method) ? undefined : body });
        const r = await worker.fetch(request, env);
        res.writeHead(r.status, Object.fromEntries(r.headers)); res.end(Buffer.from(await r.arrayBuffer()));
    });
    return new Promise((resolve) => server.listen(port, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}
if (import.meta.url === `file://${process.argv[1]}`) serve({ port: Number(process.env.PORT || 8787), env: process.env }).then(({ port }) => console.log(`facade listening on :${port}`));
