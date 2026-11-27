"""Removes data-phase2 attributes and blocking event listeners across all 15 screens
so that every link actually opens its respective screen immediately without showing a placeholder toast.
"""
import glob
import re

files = glob.glob('frontend/static/screens/*.html')
print(f"Removing data-phase2 blockers from {len(files)} files...")

for fpath in files:
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove data-phase2 attributes
    content = re.sub(r'\s*data-phase2=[\x22\x27][^\x22\x27]*[\x22\x27]', '', content)

    # 2. Neutralize the script intercepting data-phase2
    content = re.sub(
        r'document\.querySelectorAll\(\s*[\x22\x27]\[data-phase2\][\x22\x27]\s*\)\.forEach\([^)]+\)\s*\{[^}]+\}\s*\);',
        '// phase 2 blockers removed',
        content,
        flags=re.DOTALL
    )

    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(content)

print("Done! All links now navigate to the actual screens without blocking.")
