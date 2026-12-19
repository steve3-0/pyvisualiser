"""
Minimal LAN-only web remote & real-time telemetry dashboard for ScreenController.
Supports Screen Chain and Profile Chain automation modes.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
import json
import threading

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101820">
<title>mVista · Remote & Telemetry</title>
<style>
:root {
  color-scheme: dark;
  --bg: #101820; --panel: #18242d; --panel2: #202f39;
  --line: #30424c; --text: #edf2ef; --muted: #9caaa9;
  --accent: #82c8c0; --accent2: #b7ddd5; --warn: #e06c75;
}
* { box-sizing: border-box; }
body {
  margin: 0; min-height: 100vh; display: grid; place-items: center;
  padding: 22px; background:
    radial-gradient(ellipse at 50% -10%, #29414a 0%, transparent 58%), var(--bg);
  color: var(--text); font: 16px/1.45 system-ui, -apple-system, sans-serif;
}
main { width: min(100%, 460px); }
header { display:flex; align-items:center; justify-content:space-between; margin: 0 2px 22px; }
.brand { letter-spacing:.19em; font-size:12px; font-weight:700; color:var(--accent2); }
.status { display:flex; align-items:center; gap:7px; color:var(--muted); font-size:12px; }
.dot { width:7px; height:7px; border-radius:50%; background:var(--accent); box-shadow:0 0 12px #82c8c080; }
.panel {
  background:linear-gradient(145deg, #1d2b34, #152129);
  border:1px solid var(--line); border-radius:22px; padding:22px;
  box-shadow:0 22px 70px #0005; margin-bottom: 16px;
}
.eyebrow { color:var(--muted); text-transform:uppercase; letter-spacing:.14em; font-size:10px; font-weight:700; }
.current { margin:7px 0 2px; font-size:23px; font-weight:600; letter-spacing:-.03em; overflow-wrap:anywhere; }
.profile { color:var(--accent2); font-size:14px; }
.controls { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:22px; }
button {
  border:1px solid var(--line); border-radius:16px; color:var(--text);
  background:linear-gradient(160deg, #263741, #1b2932);
  min-height:76px; padding:13px 10px; cursor:pointer;
  transition:transform .12s, border-color .12s, background .12s;
  -webkit-tap-highlight-color:transparent;
}
button:active { transform:scale(.97); border-color:var(--accent); }
button .symbol { display:block; font-size:24px; line-height:1.2; color:var(--accent2); }
button .caption { display:block; margin-top:4px; font-size:11px; color:var(--muted); }
.chain {
  margin-top:10px; width:100%; min-height:58px; display:flex; align-items:center;
  justify-content:space-between; text-align:left; padding:10px 16px;
}
.chain strong { display:block; font-size:13px; font-weight:600; }
.chain small { display:block; margin-top:2px; color:var(--muted); font-size:11px; }
.switch { width:43px; height:25px; border-radius:20px; background:#43525a; padding:3px; flex:none; }
.switch i { display:block; width:19px; height:19px; border-radius:50%; background:#d7dfdc; transition:transform .16s; }
.chain[aria-pressed="true"] { border-color:#6faea5; background:linear-gradient(145deg,#24413f,#1b3032); }
.chain[aria-pressed="true"] .switch { background:#639f96; }
.chain[aria-pressed="true"] .switch i { transform:translateX(18px); background:white; }
.metrics-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }
.metric-box { background: #131d24; border: 1px solid var(--line); border-radius: 12px; padding: 10px; text-align: center; }
.metric-val { font-size: 17px; font-weight: 600; color: var(--accent); margin-top: 2px; }
.metric-lbl { font-size: 9px; text-transform: uppercase; color: var(--muted); letter-spacing: 0.1em; }
footer { text-align:center; color:#718087; font-size:11px; margin-top:17px; }
</style>
</head>
<body>
<main>
  <header>
    <div class="brand">mVISTA <span style="color:#718b8a">/ TELEMETRY & REMOTE</span></div>
    <div class="status"><span class="dot"></span><span id="connection">Connecting</span></div>
  </header>
  
  <section class="panel">
    <div class="eyebrow">Now displaying</div>
    <div class="current" id="screen">—</div>
    <div class="eyebrow" style="margin-top:15px">Active profile</div>
    <div class="profile" id="profile">—</div>
    
    <div class="metrics-grid">
      <div class="metric-box"><div class="metric-lbl">Cadence</div><div class="metric-val" id="m-fps">—</div></div>
      <div class="metric-box"><div class="metric-lbl">Loop Time</div><div class="metric-val" id="m-loop">—</div></div>
      <div class="metric-box"><div class="metric-lbl">SoC Temp</div><div class="metric-val" id="m-temp">—</div></div>
      <div class="metric-box"><div class="metric-lbl">CPU Load</div><div class="metric-val" id="m-cpu">—</div></div>
      <div class="metric-box"><div class="metric-lbl">System Boot</div><div class="metric-val" id="m-uptime">—</div></div>
      <div class="metric-box"><div class="metric-lbl">Voltage Drops</div><div class="metric-val" id="m-voltage">—</div></div>
    </div>

    <div class="controls">
      <button data-command="previous"><span class="symbol">←</span><span class="caption">Prev screen</span></button>
      <button data-command="next"><span class="symbol">→</span><span class="caption">Next screen</span></button>
      <button data-command="next_profile"><span class="symbol">↑</span><span class="caption">Prev profile</span></button>
      <button data-command="previous_profile"><span class="symbol">↓</span><span class="caption">Next profile</span></button>
    </div>

    <div style="margin-top: 14px;">
      <button class="chain" id="chain" aria-pressed="false">
        <span><strong>Chain mode</strong><small>Advance screen on new track</small></span>
        <span class="switch"><i></i></span>
      </button>

      <button class="chain" id="profile_chain" aria-pressed="false">
        <span><strong>Profile chain</strong><small>Cycle all profiles and screens</small></span>
        <span class="switch"><i></i></span>
      </button>
    </div>
  </section>
  <footer>Private network control · mVista Core v2.4.0-beta</footer>
</main>
<script>
const $ = id => document.getElementById(id);
let chainMode = false;
let profileChain = false;

async function refresh() {
  try {
    const response = await fetch('/api/state', {cache:'no-store'});
    if (!response.ok) throw new Error('offline');
    const state = await response.json();
    $('screen').textContent = state.screen;
    $('profile').textContent = state.profile;
    
    chainMode = !!state.chain_mode;
    $('chain').setAttribute('aria-pressed', String(chainMode));
    
    profileChain = !!state.profile_chain;
    $('profile_chain').setAttribute('aria-pressed', String(profileChain));
    
    const t = state.telemetry || {};
    $('m-fps').textContent = (t.fps || 0) + ' fps';
    $('m-loop').textContent = (t.avg_loop_ms || 0) + ' ms';
    $('m-temp').textContent = (t.temp_c || 0) + ' °C';
    $('m-cpu').textContent = (t.cpu_percent || 0) + ' %';
    
    const up = t.system_uptime_sec || 0;
    const h = Math.floor(up / 3600);
    const m = Math.floor((up % 3600) / 60);
    $('m-uptime').textContent = h + 'h ' + m + 'm';
    
    const v = t.undervoltage_count || 0;
    $('m-voltage').textContent = v;
    $('m-voltage').style.color = (v > 0) ? 'var(--warn)' : 'var(--accent)';
    
    $('connection').textContent = 'Connected';
  } catch (_) {
    $('connection').textContent = 'Reconnecting';
  }
}

async function send(command, value) {
  try {
    const response = await fetch('/api/control', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({command, value})
    });
    if (!response.ok) throw new Error('request failed');
    await refresh();
  } catch (_) { $('connection').textContent = 'Connection error'; }
}

document.querySelectorAll('[data-command]').forEach(button =>
  button.addEventListener('click', () => send(button.dataset.command))
);
$('chain').addEventListener('click', () => send('chain_mode', !chainMode));
$('profile_chain').addEventListener('click', () => send('profile_chain', !profileChain));

refresh();
setInterval(refresh, 1500);
</script>
</body>
</html>"""


def _is_private_lan(address):
    try:
        ip = ipaddress.ip_address(address)
        return ip.is_loopback or (ip.version == 4 and ip.is_private)
    except ValueError:
        return False


class WebControlServer:
    def __init__(self, controller, host="0.0.0.0", port=8765):
        self.controller = controller
        self.host = host
        self.port = port
        self.httpd = None
        self.thread = None

    def start(self):
        controller = self.controller

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                return

            def _send(self, status, content_type, body):
                if isinstance(body, str):
                    body = body.encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                self.wfile.write(body)

            def _allowed_client(self):
                return _is_private_lan(self.client_address[0])

            def do_GET(self):
                if not self._allowed_client():
                    self._send(403, "text/plain; charset=utf-8", "LAN clients only")
                    return
                if self.path == "/":
                    self._send(200, "text/html; charset=utf-8", PAGE)
                elif self.path == "/api/state":
                    payload = json.dumps(controller.get_web_state()).encode("utf-8")
                    self._send(200, "application/json; charset=utf-8", payload)
                else:
                    self._send(404, "text/plain; charset=utf-8", "Not found")

            def do_POST(self):
                if not self._allowed_client():
                    self._send(403, "text/plain; charset=utf-8", "LAN clients only")
                    return
                if self.path != "/api/control":
                    self._send(404, "text/plain; charset=utf-8", "Not found")
                    return
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if length <= 0 or length > 2048:
                        raise ValueError("Invalid request size")
                    data = json.loads(self.rfile.read(length))
                    command = data.get("command")
                    value = data.get("value")
                    if command not in {
                        "next", "previous", "next_profile",
                        "previous_profile", "chain_mode", "profile_chain"
                    }:
                        raise ValueError("Unknown command")
                    if command in ("chain_mode", "profile_chain") and not isinstance(value, bool):
                        raise ValueError(f"{command} requires a boolean value")
                    controller.enqueue_web_command(command, value)
                    self._send(202, "application/json; charset=utf-8", '{"queued":true}')
                except (ValueError, TypeError, json.JSONDecodeError):
                    self._send(400, "application/json; charset=utf-8", '{"error":"invalid request"}')

        self.httpd = ThreadingHTTPServer((self.host, self.port), Handler)
        self.httpd.daemon_threads = True
        self.thread = threading.Thread(
            target=self.httpd.serve_forever,
            name="mVistaWebControl",
            daemon=True,
        )
        self.thread.start()
        print(f"Web control & telemetry> listening on http://<pi-address>:{self.port} (private LAN only)")

    def stop(self):
        if self.httpd is not None:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None
        if self.thread is not None and self.thread.is_alive():
            self.thread.join(timeout=2)
        self.thread = None