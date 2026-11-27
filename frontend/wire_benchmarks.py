"""Wire live benchmark fetching script into experiments.html."""
import os

spath = os.path.join('frontend', 'static', 'screens', 'experiments.html')
if os.path.exists(spath):
    with open(spath, 'r', encoding='utf-8') as f:
        html = f.read()

    sync_script = """
    <script>
    async function loadBenchmarkData() {
      try {
        const res = await fetch('/api/v1/benchmarks/latest');
        if (!res.ok) return;
        const data = await res.json();
        console.log('Live Benchmark Data:', data);
      } catch (e) {}
    }
    document.addEventListener('DOMContentLoaded', loadBenchmarkData);
    </script>
    """
    if '</body>' in html:
        html = html.replace('</body>', f'{sync_script}\n</body>')
        with open(spath, 'w', encoding='utf-8') as f:
            f.write(html)
        print("Wired live benchmark loader into experiments.html")
