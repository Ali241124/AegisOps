import os, glob, re

screen_files = glob.glob('frontend/static/screens/*.html')
print(f'Found {len(screen_files)} screen html files')

pattern = re.compile(r'<div class="h-8 w-8 rounded-lg bg-primary/20 flex items-center justify-center border border-primary/40 shadow-glow">\s*<span class="material-symbols-outlined text-primary text-lg" aria-hidden="true">shield_with_heart</span>\s*</div>')

replaced_count = 0
for sf in screen_files:
    with open(sf, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = pattern.sub(
        '<div class="h-9 w-9 rounded-lg overflow-hidden flex items-center justify-center border border-primary/40 shadow-glow bg-[#0b132b]"><img src="/logo.jpg" alt="AegisOps Logo" class="w-full h-full object-cover" /></div>',
        content
    )
    if new_content != content:
        replaced_count += 1
        with open(sf, 'w', encoding='utf-8') as f:
            f.write(new_content)

print(f'Replaced in {replaced_count} files via primary pattern')

rem_count = 0
for sf in screen_files:
    with open(sf, 'r', encoding='utf-8') as f:
        content = f.read()
    if 'shield_with_heart' in content:
        new_content = re.sub(
            r'<span class="material-symbols-outlined[^"]*">shield_with_heart</span>',
            '<img src="/logo.jpg" alt="AegisOps Logo" class="w-7 h-7 object-cover rounded" />',
            content
        )
        with open(sf, 'w', encoding='utf-8') as f:
            f.write(new_content)
        rem_count += 1

print(f'Replaced in additional {rem_count} files via fallback pattern')
