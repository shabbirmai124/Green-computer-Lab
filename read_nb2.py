import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('Green Computer Lab Power Usage Analysis System.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cells = nb['cells']

# Print full source of cells with plots (7, 10, 13) and key code cells (4, 6, 9, 12)
for i in [0, 4, 6, 7, 9, 10, 12, 13]:
    ct = cells[i]['cell_type']
    src = ''.join(cells[i]['source'])
    print(f"\n{'='*80}")
    print(f"CELL {i} [{ct}]")
    print(f"{'='*80}")
    print(src.encode('ascii', 'replace').decode('ascii'))
    
    # Print text outputs
    if 'outputs' in cells[i]:
        for out in cells[i]['outputs']:
            if out.get('output_type') == 'stream':
                txt = ''.join(out.get('text', []))
                print(f"\n--- OUTPUT ---")
                print(txt[:2000].encode('ascii', 'replace').decode('ascii'))
            elif out.get('output_type') == 'execute_result':
                txt = ''.join(out.get('data', {}).get('text/plain', []))
                print(f"\n--- RESULT ---")
                print(txt[:1000].encode('ascii', 'replace').decode('ascii'))
