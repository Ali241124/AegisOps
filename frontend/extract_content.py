"""
Improved content extractor - strips sidebar <aside> from each screen HTML.
Extracts only the main content flex-1 div.
"""

import os
import json
import re
from pathlib import Path
from html.parser import HTMLParser

SCREENS_DIR = Path(__file__).parent / "static" / "screens"
OUT_FILE = Path(__file__).parent / "src" / "data" / "screensContent.json"

SCREEN_META = {
    "overview":          {"title": "Operations Overview",         "icon": "dashboard"},
    "infrastructure":    {"title": "Infrastructure Monitoring",   "icon": "lan"},
    "incidents":         {"title": "Incident Management",         "icon": "warning"},
    "investigation":     {"title": "AI Investigation",            "icon": "manage_search"},
    "orchestration":     {"title": "Agent Orchestration",         "icon": "account_tree"},
    "remediation":       {"title": "Remediation Center",          "icon": "build"},
    "ml_monitoring":     {"title": "ML Model Monitoring",         "icon": "model_training"},
    "llm_observability": {"title": "LLM Observability",           "icon": "psychology"},
    "pipeline":          {"title": "Data Pipeline Monitoring",    "icon": "schema"},
    "chaos":             {"title": "Chaos Engineering",           "icon": "bolt"},
    "memory":            {"title": "Incident Intelligence",       "icon": "memory"},
    "experiments":       {"title": "Experiments & Evaluation",    "icon": "science"},
    "audit_security":    {"title": "Audit Logs & Security",       "icon": "security"},
    "integrations":      {"title": "Integrations Center",         "icon": "hub"},
    "settings":          {"title": "Settings & Configuration",    "icon": "settings"},
}


def remove_sidebar(html: str) -> str:
    """Remove the sidebar <aside> element and extract just the main content."""
    # The structure is:
    # <div class="...flex...">
    #   <aside id="app-sidebar" ...> ... </aside>
    #   <div class="flex-1 ..."> ... MAIN CONTENT ... </div>
    # </div>
    
    # Remove <aside id="app-sidebar" ...>...</aside> block
    # We use a depth-counting approach via regex is unreliable for nested tags
    # Instead we'll use a character-level approach
    
    # Find <aside id="app-sidebar"
    start = html.find('<aside id="app-sidebar"')
    if start == -1:
        # Try alternate: <aside class="w-64
        start = html.find('<aside class="w-64')
    if start == -1:
        # Try nav sidebar
        start = html.find('<nav ')
        
    if start == -1:
        return html  # No sidebar found, return as-is
    
    # Count tags to find the matching </aside>
    depth = 0
    i = start
    tag_name = 'aside' if html[start:start+6] == '<aside' else 'nav'
    
    while i < len(html):
        if html[i:].startswith(f'<{tag_name}'):
            depth += 1
            i += len(tag_name) + 1
        elif html[i:].startswith(f'</{tag_name}>'):
            depth -= 1
            if depth == 0:
                end = i + len(tag_name) + 3  # </aside>
                # Remove the aside block
                html = html[:start] + html[end:]
                break
            i += len(tag_name) + 2
        else:
            i += 1
    
    return html


def extract_body_content(html: str) -> str:
    """Extract body content, strip scripts with tailwind/font loading, strip sidebar."""
    # Get body content
    body_match = re.search(r'<body[^>]*>(.*?)</body>', html, re.DOTALL | re.IGNORECASE)
    if body_match:
        body = body_match.group(1).strip()
    else:
        body = html
    
    # Remove any injected postMessage scripts (from previous processing)
    body = re.sub(
        r'<script>\s*\(function\(\)\s*\{[^<]*postMessage[^<]*\}\)\(\);\s*</script>',
        '', body, flags=re.DOTALL
    )
    
    # Remove toast/status scripts that reference parent window
    body = re.sub(
        r'<script>[^<]*window\.parent\.postMessage[^<]*</script>',
        '', body, flags=re.DOTALL
    )
    
    # Remove sidebar
    body = remove_sidebar(body)
    
    # Unwrap the outer flex container if it's just wrapping
    # The outer div is typically: <div class="...flex... bg-surface...">
    # After removing sidebar, the remaining inner content should be the main area
    # The main content is the flex-1 div - we want to keep it but remove its outer wrapper
    
    # Find the outer-most wrapper div that just contained sidebar + main
    # It typically has class containing "flex" and "bg-surface" or "min-h"
    outer_match = re.match(
        r'^\s*(<div[^>]*class="[^"]*(?:min-h-\[1024px\]|min-h-screen)[^"]*"[^>]*>)(.*)(</div>)\s*$',
        body, re.DOTALL
    )
    if outer_match:
        inner = outer_match.group(2).strip()
        body = inner
    
    return body.strip()


def extract_scripts(html: str) -> list:
    """Extract meaningful inline scripts (behavior, not tailwind config)."""
    scripts = []
    # Find all inline scripts in body
    body_match = re.search(r'<body[^>]*>(.*?)</body>', html, re.DOTALL | re.IGNORECASE)
    if not body_match:
        return scripts
    body = body_match.group(1)
    
    # Find script tags without src attribute
    for m in re.finditer(r'<script(?!\s+src)[^>]*>(.*?)</script>', body, re.DOTALL | re.IGNORECASE):
        code = m.group(1).strip()
        if not code:
            continue
        # Skip tailwind config scripts, font loaders
        if any(skip in code[:300] for skip in ['globalThis.tailwind', 'tailwind.config', 'module.exports = globalThis']):
            continue
        # Skip postMessage interceptors (from previous iframe approach)
        if 'window.parent.postMessage' in code or 'postMessage' in code:
            continue
        scripts.append(code)
    
    return scripts


def process_screen(key: str, html_path: Path) -> dict:
    html = html_path.read_text(encoding='utf-8', errors='replace')
    
    content = extract_body_content(html)
    scripts = extract_scripts(html)
    
    return {
        "title": SCREEN_META[key]["title"],
        "icon": SCREEN_META[key]["icon"],
        "content": content,
        "scripts": scripts,
    }


result = {}
for key in SCREEN_META:
    fname = key + ".html"
    path = SCREENS_DIR / fname
    if path.exists():
        print(f"Processing {fname}...")
        result[key] = process_screen(key, path)
        c = result[key]['content']
        # Check if sidebar was removed
        has_sidebar = 'app-sidebar' in c or ('w-64' in c[:200] and '<aside' in c[:200])
        print(f"  Content: {len(c)} chars, scripts: {len(result[key]['scripts'])}, sidebar_removed: {not has_sidebar}")
        # Show first line of content
        first_line = c[:120].replace('\n', ' ')
        print(f"  Starts: {first_line}")
    else:
        print(f"WARNING: {fname} not found!")

OUT_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"\nWrote {len(result)} screens to {OUT_FILE}")
