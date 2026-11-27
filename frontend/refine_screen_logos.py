import os, glob, re

screen_files = glob.glob('frontend/static/screens/*.html')
print(f'Scanning {len(screen_files)} screen files...')

# Pattern for the brand header icon box in the sidebar:
# <div class="w-8 h-8 rounded-sm bg-primary-container border border-primary flex items-center justify-center shrink-0">
#   <span class="material-symbols-outlined text-primary text-lg" aria-hidden="true">shield_with_heart</span>
# </div>
# Or if it was already replaced by the fallback with:
# <div class="w-8 h-8 rounded-sm bg-primary-container border border-primary flex items-center justify-center shrink-0">
#   <img src="/logo.jpg" ... />
# </div>

replaced_count = 0
for sf in screen_files:
    with open(sf, 'r', encoding='utf-8') as f:
        content = f.read()

    new_content = re.sub(
        r'<div class="w-8 h-8 rounded-sm bg-primary-container border border-primary flex items-center justify-center shrink-0">\s*<img src="/logo\.jpg"[^>]*>\s*</div>',
        '<div class="w-8 h-8 rounded-sm overflow-hidden border border-primary/60 shadow-glow flex items-center justify-center shrink-0 bg-[#090D14]"><img src="/logo.jpg" alt="AegisOps Logo" class="w-full h-full object-cover" /></div>',
        content
    )
    if new_content == content:
        # Also check if it still had shield_with_heart
        new_content = re.sub(
            r'<div class="w-8 h-8 rounded-sm bg-primary-container border border-primary flex items-center justify-center shrink-0">\s*<span class="material-symbols-outlined[^"]*">shield_with_heart</span>\s*</div>',
            '<div class="w-8 h-8 rounded-sm overflow-hidden border border-primary/60 shadow-glow flex items-center justify-center shrink-0 bg-[#090D14]"><img src="/logo.jpg" alt="AegisOps Logo" class="w-full h-full object-cover" /></div>',
            content
        )

    if new_content != content:
        replaced_count += 1
        with open(sf, 'w', encoding='utf-8') as f:
            f.write(new_content)

print(f'Refined sidebar brand logo in {replaced_count} files.')
