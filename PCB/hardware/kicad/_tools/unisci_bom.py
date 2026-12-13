"""Merge BOM rows that share the same LCSC code (JLCPCB treats each row as a separate part)
and apply Comment overrides. Usage: python unisci_bom.py bom.csv [REF=Comment ...]"""
import csv, sys
path = sys.argv[1]
over = dict(a.split('=', 1) for a in sys.argv[2:])
rows = list(csv.DictReader(open(path, encoding='utf-8-sig', newline='')))
out, idx = [], {}
for r in rows:
    refs = r['Designator'].split(',')
    for ref in refs:
        if ref in over and len(refs) == 1:
            r['Comment'] = over[ref]
    k = r['LCSC Part #']
    if k in idx:
        o = out[idx[k]]
        o['Designator'] += ',' + r['Designator']
        if r['Comment'] not in o['Comment'].split(' / '):
            o['Comment'] += ' / ' + r['Comment']
    else:
        idx[k] = len(out); out.append(dict(r))
with open(path, 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys(), quoting=csv.QUOTE_MINIMAL)
    w.writeheader(); w.writerows(out)
print(len(rows), '->', len(out), 'righe')
