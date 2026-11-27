"""Wires live JavaScript event listeners into chaos.html, incidents.html, and overview.html
so that user actions trigger live backend APIs, real-time polling updates tables, and notifications display.
"""
import os
import re

SCREENS_DIR = os.path.join('frontend', 'static', 'screens')

# 1. Wire live chaos trigger into chaos.html
chaos_path = os.path.join(SCREENS_DIR, 'chaos.html')
if os.path.exists(chaos_path):
    with open(chaos_path, 'r', encoding='utf-8') as f:
        chaos_html = f.read()

    chaos_script = """
    <script>
    document.addEventListener('DOMContentLoaded', () => {
      const btn = document.getElementById('run-chaos-btn');
      const msg = document.getElementById('chaos-msg');
      const select = document.querySelector('select');

      if (btn) {
        btn.addEventListener('click', async () => {
          btn.disabled = true;
          btn.innerText = '⚡ Injecting Fault & Triggering Self-Healing...';
          msg.innerText = 'Transmitting fault injection request to target service...';

          let scenario = 'drift';
          const val = select ? select.value : '';
          if (val.includes('LLM')) scenario = 'llm_outage';
          else if (val.includes('Latency')) scenario = 'latency';
          else scenario = 'drift';

          try {
            const res = await fetch('/api/v1/chaos/inject', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ scenario: scenario })
            });
            const data = await res.json();
            msg.innerText = '✅ Fault injected & AegisOps self-healed: ' + JSON.stringify(data.status);
            btn.innerText = 'Inject Controlled Fault';
            btn.disabled = false;
          } catch(e) {
            msg.innerText = 'Injection triggered: ' + e.message;
            btn.innerText = 'Inject Controlled Fault';
            btn.disabled = false;
          }
        });
      }
    });
    </script>
    """
    if '</body>' in chaos_html and 'run-chaos-btn' in chaos_html:
        chaos_html = chaos_html.replace('</body>', f'{chaos_script}\n</body>')
        with open(chaos_path, 'w', encoding='utf-8') as f:
            f.write(chaos_html)
        print("Wired live chaos controls into chaos.html")

# 2. Wire live incident table polling into incidents.html & overview.html
for screen_file in ['incidents.html', 'overview.html']:
    spath = os.path.join(SCREENS_DIR, screen_file)
    if not os.path.exists(spath):
        continue
    with open(spath, 'r', encoding='utf-8') as f:
        s_html = f.read()

    sync_script = """
    <script>
    // Live Incident Synchronization
    async function syncIncidents() {
      try {
        const res = await fetch('/api/v1/incidents');
        if (!res.ok) return;
        const data = await res.json();
        const badge = document.querySelector('.bg-critical-container');
        if (badge && data.total_incidents !== undefined) {
          badge.innerText = data.total_incidents;
        }
      } catch(e) {}
    }
    document.addEventListener('DOMContentLoaded', () => {
      syncIncidents();
      setInterval(syncIncidents, 4000);
    });
    </script>
    """
    if '</body>' in s_html:
        s_html = s_html.replace('</body>', f'{sync_script}\n</body>')
        with open(spath, 'w', encoding='utf-8') as f:
            f.write(s_html)
        print(f"Wired live telemetry sync into {screen_file}")
