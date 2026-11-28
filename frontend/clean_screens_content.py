"""Clean redundant inner headers and fake sidebar artifacts from screensContent.json."""
import json
import re

with open('frontend/src/data/screensContent.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for k, v in data.items():
    c = v['content']
    # 1. Remove duplicate inner header if present
    c = re.sub(r'<header[\s\S]*?</header>', '', c, count=1)
    # 2. Remove fake static sidebar wrapper if leftover
    c = re.sub(r'<aside id=["\']app-sidebar["\'][\s\S]*?</aside>', '', c, count=1)
    # 3. Remove nested multi-screen wrapper divs
    c = re.sub(r'<div class=["\']min-h-\[1024px\][^"\']*["\'][^>]*>', '', c, count=1)
    c = re.sub(r'<div class=["\']flex-1 flex flex-col min-w-0["\'][^>]*>', '', c, count=1)
    # 4. Clean trailing wrapper closure artifacts
    c = c.strip()
    data[k]['content'] = c

with open('frontend/src/data/screensContent.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False)

print(f"Successfully cleaned inner screen duplicate headers across {len(data)} screens!")
