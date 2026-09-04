"""Extract embedded plot images from the Jupyter notebook outputs into ml_plots folder."""
import json, base64, os, sys

sys.stdout.reconfigure(encoding='utf-8')

with open('Green Computer Lab Power Usage Analysis System.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

os.makedirs('ml_plots', exist_ok=True)

# Map cell index -> filename for the 3 plot cells
plot_cells = {
    7:  'nb_eda_overview.png',
    10: 'nb_model_diagnostics.png',
    13: 'nb_environmental_impact.png',
}

for idx, fname in plot_cells.items():
    cell = nb['cells'][idx]
    if 'outputs' not in cell:
        print(f"Cell {idx}: no outputs found")
        continue
    
    for out in cell['outputs']:
        if out.get('output_type') == 'display_data':
            data = out.get('data', {})
            if 'image/png' in data:
                img_b64 = data['image/png']
                img_bytes = base64.b64decode(img_b64)
                path = os.path.join('ml_plots', fname)
                with open(path, 'wb') as img_f:
                    img_f.write(img_bytes)
                print(f"Extracted Cell {idx} -> {path} ({len(img_bytes)} bytes)")
                break
    else:
        print(f"Cell {idx}: no image/png found in outputs")

print("\nDone! All notebook plots extracted.")
