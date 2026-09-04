import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('Green Computer Lab Power Usage Analysis System.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cells = nb['cells']

# Print cells 0 (markdown), 2, 4, 6, 7 (plot)
for i in [0, 2, 4, 6, 7]:
    ct = cells[i]['cell_type']
    src = ''.join(cells[i]['source'])
    preview = src.encode('ascii', 'replace').decode('ascii')
    print(f"\n{'='*80}")
    print(f"CELL {i} [{ct}]")
    print(f"{'='*80}")
    print(preview)
    
    if 'outputs' in cells[i]:
        for out in cells[i]['outputs']:
            if out.get('output_type') == 'stream':
                txt = ''.join(out.get('text', []))
                print(f"\n--- OUTPUT ---")
                print(txt[:2000].encode('ascii', 'replace').decode('ascii'))
