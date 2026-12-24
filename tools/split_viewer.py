# Rewrite a ShowMeFEA/Bonito single-file viewer as index.html + data/<hash>.bin (gzipped chunks of the
# session blob) so every file stays under GitHub's 100 MB limit and the page can be served by GitHub Pages.
# The page fetches the chunks in parallel, from a CDN prefix first (jsDelivr mirrors GitHub repos, files
# up to 20 MB) and from its own folder if that fails, inflates them in the browser and hands the bytes to
# Bonito exactly as the single-file export does. Chunk names carry a content hash, so a republished model
# never collides with a cached chunk.
#   python3 split_viewer.py in.html outdir [chunk_mb] [cdn_prefix]
import re, base64, gzip, os, sys, hashlib, shutil
src, out = sys.argv[1], sys.argv[2]
chunk = (int(sys.argv[3]) if len(sys.argv) > 3 else 16) * 2**20
cdn = sys.argv[4] if len(sys.argv) > 4 else ""
lines = open(src, "rb").read().split(b"\n")
k = max(range(len(lines)), key=lambda i: len(lines[i]))           # the line holding the session script
m = re.match(rb'(.*?)<script src="data:application/javascript;base64,([A-Za-z0-9+/=]+)"[^>]*>(.*)$', lines[k], re.S)
pre, b64, rest = m.groups()
js = base64.b64decode(b64)
m2 = re.match(rb"Bonito\.init_session\(\"([0-9a-f-]+)\", Bonito\.fetch_binary\('data:application/octet-stream;base64,([A-Za-z0-9+/=]+)'\), (.*)\);\s*$", js, re.S)
sid, data, tail = m2.group(1).decode(), base64.b64decode(m2.group(2)), m2.group(3).decode()
ddir = os.path.join(out, "data"); shutil.rmtree(ddir, ignore_errors=True); os.makedirs(ddir)
names, sizes = [], []
for i in range(0, len(data), chunk):
    gz = gzip.compress(data[i:i + chunk], 7); name = f"data/{hashlib.sha1(gz).hexdigest()[:12]}.bin"
    open(os.path.join(out, name), "wb").write(gz); names.append(name); sizes.append(len(gz))
total_mb = sum(sizes) / 2**20
loader = f"""
const PARTS = {names!r}, SIZES = {sizes!r}, CDN = {cdn!r};
const note = document.createElement('div');
note.style.cssText = 'position:fixed;top:12px;left:50%;transform:translateX(-50%);padding:8px 14px;background:#fff;border:1px solid #ccc;border-radius:6px;font:14px -apple-system,Helvetica,Arial,sans-serif;color:#222;z-index:9999;box-shadow:0 2px 8px rgba(0,0,0,.15)';
let got = 0;
const show = () => note.textContent = 'Loading results (' + (got / 1048576).toFixed(0) + ' of {total_mb:.0f} MB) …';
show(); document.body.appendChild(note);
async function fetchPart(i) {{
    const urls = CDN ? [CDN + PARTS[i], PARTS[i]] : [PARTS[i]]; let err;
    for (const u of urls) {{
        try {{
            const r = await fetch(u);
            if (!r.ok) throw new Error('HTTP error, status = ' + r.status + ' for ' + u);
            const ab = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
            got += SIZES[i]; show(); return new Uint8Array(ab);
        }} catch (e) {{ err = e; console.warn('ShowMeFEA: ' + u, e); }}
    }}
    throw err;
}}
async function loadParts() {{
    const bufs = await Promise.all(PARTS.map((_, i) => fetchPart(i)));
    const n = bufs.reduce((s, b) => s + b.length, 0), all = new Uint8Array(n); let o = 0;
    for (const b of bufs) {{ all.set(b, o); o += b.length; }}
    note.textContent = 'Building the scene …'; setTimeout(() => note.remove(), 4000);
    return all.buffer;
}}
Bonito.init_session("{sid}", loadParts(), {tail});
"""
assert b"</script>" not in loader.encode()
newline = pre + b'<script type="module">' + loader.encode() + rest
html = b"\n".join(lines[:k] + [newline] + lines[k + 1:])
open(os.path.join(out, "index.html"), "wb").write(html)
print(f"session {len(data)/2**20:.1f} MB -> {len(names)} parts, {total_mb:.1f} MB gz, largest {max(sizes)/2**20:.1f} MB; index.html {len(html)/2**20:.1f} MB")
