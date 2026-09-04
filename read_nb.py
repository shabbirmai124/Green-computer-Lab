import json, sys

sys.stdout.reconfigure(encoding='utf-8')

with open('Green Computer Lab Power Usage Analysis System.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cells = nb['cells']
print(f"Total cells: {len(cells)}")
print("="*80)

for i, c in enumerate(cells):
    ct = c['cell_type']
    src = ''.join(c['source'])
    # Show first 200 chars, strip non-ascii
    preview = src[:200].encode('ascii', 'replace').decode('ascii').replace('\n', ' | ')
    print(f"\n--- Cell {i} [{ct}] ---")
    print(preview)
    
    # Check for plot saves
    if 'savefig' in src:
        # Find all savefig filenames
        import re
        saves = re.findall(r"savefig\(['\"]([^'\"]+)['\"]", src)
        for s in saves:
            print(f"  >>> SAVES PLOT: {s} <<<")
    if 'plt.show' in src:
        print("  >>> CALLS plt.show() <<<")
    
    # Check for image outputs in outputs
    if 'outputs' in c:
        for j, out in enumerate(c['outputs']):
            if out.get('output_type') == 'display_data':
                if 'image/png' in out.get('data', {}):
                    print(f"  >>> HAS IMAGE OUTPUT (output {j}) <<<")
