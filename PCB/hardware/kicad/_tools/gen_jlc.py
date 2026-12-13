# Generate JLCPCB BOM and CPL (pick-and-place) files from a KiCad 10 board.
#
# Usage: python gen_jlc.py <board.kicad_pcb> <lcsc_map.csv> <easyeda_dir> <output_prefix> [REF,REF...]
# The optional last argument lists references to leave out (hand-soldered parts).
#
# - lcsc_map.csv: "Ref,LCSC" rows for parts whose footprint has no LCSC property
#   (a footprint LCSC property wins, unless the map row's Ref starts with '!': then the map wins,
#   e.g. '!C45,C29823' to swap a part for a Basic code without touching the schematic).
# - easyeda_dir: folders <LCSC>.pretty/*.kicad_mod downloaded with easyeda2kicad. Their pad layout
#   is the orientation JLCPCB uses at rotation 0, so the script finds the JLCPCB rotation and centre
#   by matching pads by number. Without a downloaded footprint the KiCad origin and rotation are used
#   and the part is flagged for a manual check.
# - Parts excluded from assembly: footprints marked DNP, exclude_from_bom, exclude_from_pos_files,
#   board_only, without pads, and the references listed in EXCLUDE below.
import csv, glob, math, os, re, sys, collections

EXCLUDE_PREFIX = ('TP', 'H', 'MDM3D')


def tokens(s):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in '()':
            yield c; i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = i + 1; b = []
            while s[j] != '"':
                if s[j] == '\\':
                    b.append(s[j + 1]); j += 2
                else:
                    b.append(s[j]); j += 1
            yield ('S', ''.join(b)); i = j + 1
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in '()':
                j += 1
            yield ('A', s[i:j]); i = j


def parse(s):
    st = [[]]
    for t in tokens(s):
        if t == '(':
            st.append([])
        elif t == ')':
            x = st.pop(); st[-1].append(x)
        else:
            st[-1].append(t[1])
    return st[0][0]


def get(l, k):
    for x in l:
        if isinstance(x, list) and x and x[0] == k:
            return x


def getall(l, k):
    return [x for x in l if isinstance(x, list) and x and x[0] == k]


def rot(x, y, deg):
    # KiCad: positive angle is counter-clockwise on screen, Y axis pointing down.
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def local_pads(fp):
    pads = []
    for p in getall(fp, 'pad'):
        at = get(p, 'at')
        if p[2] == 'np_thru_hole':
            continue
        pads.append((p[1], float(at[1]), float(at[2])))
    return pads


def eda_pads(code, eda_dir):
    files = glob.glob(os.path.join(eda_dir, code + '.pretty', '*.kicad_mod'))
    if not files:
        return None
    fp = parse(open(files[0], encoding='utf-8').read())
    return local_pads(fp)


def fit(board_pads, eda, step=90):
    """Find JLCPCB rotation and centre that put the EasyEDA pads on the board pads."""
    bp = collections.defaultdict(list)
    for n, x, y in board_pads:
        bp[n].append((x, y))
    best = None
    ecount = collections.Counter(n for n, _, _ in eda)
    unique = [n for n in ecount if ecount[n] == 1 and len(bp.get(n, [])) == 1]
    if len(unique) >= 2 and len(unique) < len(ecount):
        # shield or thermal pads share a number and often differ between libraries: ignore them
        eda = [e for e in eda if e[0] in unique]
    for phi in range(0, 360, step):
        pairs = []
        for n, ex, ey in eda:
            if n in bp and n != '':
                rx, ry = rot(ex, ey, phi)
                # several pads may share a number (thermal vias, shields): pair with the nearest later
                pairs.append((n, rx, ry))
        if len(pairs) < 2:
            continue
        cx = sum(min(bp[n], key=lambda q: 0)[0] - rx for n, rx, ry in pairs) / len(pairs)
        cy = sum(min(bp[n], key=lambda q: 0)[1] - ry for n, rx, ry in pairs) / len(pairs)
        # refine with nearest same-number pad
        for _ in range(3):
            dx = dy = 0; err = 0
            for n, rx, ry in pairs:
                qx, qy = min(bp[n], key=lambda q: (q[0] - cx - rx) ** 2 + (q[1] - cy - ry) ** 2)
                dx += qx - cx - rx; dy += qy - cy - ry
            cx += dx / len(pairs); cy += dy / len(pairs)
        err = 0
        for n, rx, ry in pairs:
            qx, qy = min(bp[n], key=lambda q: (q[0] - cx - rx) ** 2 + (q[1] - cy - ry) ** 2)
            err = max(err, math.hypot(qx - cx - rx, qy - cy - ry))
        if best is None or err < best[0]:
            best = (err, phi, cx, cy, len(pairs))
    return best


def fit_geometric(board_pads, eda, step=90):
    """Pad numbering differs: match pad positions only (nearest neighbour), all four rotations."""
    B = [(x, y) for _, x, y in board_pads]
    best = None
    for phi in range(0, 360, step):
        E = [rot(ex, ey, phi) for _, ex, ey in eda]
        cx = sum(x for x, _ in B) / len(B) - sum(x for x, _ in E) / len(E)
        cy = sum(y for _, y in B) / len(B) - sum(y for _, y in E) / len(E)
        for _ in range(5):
            dx = dy = 0
            for ex, ey in E:
                qx, qy = min(B, key=lambda q: (q[0] - cx - ex) ** 2 + (q[1] - cy - ey) ** 2)
                dx += qx - cx - ex; dy += qy - cy - ey
            cx += dx / len(E); cy += dy / len(E)
        err = 0
        for ex, ey in E:
            qx, qy = min(B, key=lambda q: (q[0] - cx - ex) ** 2 + (q[1] - cy - ey) ** 2)
            err = max(err, math.hypot(qx - cx - ex, qy - cy - ey))
        if best is None or err < best[0]:
            best = (err, phi, cx, cy, len(E))
    return best


def main():
    board, mapfile, eda_dir, prefix = sys.argv[1:5]
    extra = set(sys.argv[5].split(',')) if len(sys.argv) > 5 and sys.argv[5] else set()
    pcb = parse(open(board, encoding='utf-8').read())
    lmap = {}
    if os.path.exists(mapfile):
        for r in csv.DictReader(open(mapfile, encoding='utf-8')):
            lmap[r['Ref'].strip()] = r['LCSC'].strip()
    parts, skipped = [], []
    for fp in getall(pcb, 'footprint'):
        props = {p[1]: p[2] for p in getall(fp, 'property')}
        ref = props.get('Reference', '?')
        attr = get(fp, 'attr') or []
        flags = set(attr[1:]) | ({'dnp'} if get(fp, 'dnp') and get(fp, 'dnp')[1:] == ['yes'] else set())
        pads = getall(fp, 'pad')
        why = None
        if 'dnp' in flags: why = 'DNP (non montato)'
        elif 'exclude_from_bom' in flags or 'board_only' in flags: why = 'escluso dalla distinta'
        elif 'exclude_from_pos_files' in flags: why = 'escluso dalle posizioni (saldatura a mano o non è un componente)'
        elif not pads: why = 'senza piazzole'
        elif ref.startswith(EXCLUDE_PREFIX): why = 'punto di test / foro'
        elif ref in extra: why = 'saldato a mano'
        if why:
            skipped.append((ref, props.get('Value', ''), why)); continue
        layer = get(fp, 'layer')[1]
        at = get(fp, 'at'); X, Y = float(at[1]), float(at[2])
        R = float(at[3]) if len(at) > 3 else 0.0
        bpads = []
        for n, px, py in local_pads(fp):
            ax, ay = rot(px, py, R)
            bpads.append((n, X + ax, Y + ay))
        lcsc = lmap.get('!' + ref) or props.get('LCSC') or lmap.get(ref, '')
        thtype = 'THT' if any(p[2] == 'thru_hole' for p in pads) else 'SMD'
        parts.append(dict(ref=ref, val=props.get('Value', ''), fpname=fp[1].split(':')[-1], layer=layer,
                          X=X, Y=Y, R=R % 360, lcsc=lcsc, pads=bpads, kind=thtype))
    # rotation and centre for JLCPCB
    rep = []
    for p in parts:
        eda = eda_pads(p['lcsc'], eda_dir) if p['lcsc'] else None
        res = fit(p['pads'], eda) if eda else None
        if res and res[0] < 0.5:
            err, phi, cx, cy, n = res
            p.update(jx=cx, jy=cy, jr=phi % 360, how='EasyEDA %d pad per numero, scarto %.2f mm' % (n, err), check=err >= 0.25)
        elif eda and fit_geometric(p['pads'], eda)[0] < 0.5:
            err, phi, cx, cy, n = fit_geometric(p['pads'], eda)
            p.update(jx=cx, jy=cy, jr=phi % 360, check=True,
                     how='EasyEDA per forma (numeri dei pad diversi), scarto %.2f mm: verificare il verso' % err)
        else:
            p.update(jx=p['X'], jy=p['Y'], jr=p['R'], check=True,
                     how=('impronta EasyEDA non scaricata' if not eda else
                          'numerazione pad diversa da EasyEDA (scarto %.2f)' % res[0] if res else 'nessun pad in comune con EasyEDA'))
        rep.append(p)
    # BOM
    groups = collections.OrderedDict()
    for p in sorted(parts, key=lambda p: (p['lcsc'], p['val'], natural(p['ref']))):
        k = (p['lcsc'], p['val'], p['fpname'])
        groups.setdefault(k, []).append(p['ref'])
    with open(prefix + '_BOM_JLCPCB.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
        for (lcsc, val, fpn), refs in groups.items():
            w.writerow([val, ','.join(sorted(refs, key=natural)), fpn, lcsc])
    with open(prefix + '_CPL_JLCPCB.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for p in sorted(parts, key=lambda p: natural(p['ref'])):
            w.writerow([p['ref'], '%.4fmm' % p['jx'], '%.4fmm' % (-p['jy']),
                        'Top' if p['layer'] == 'F.Cu' else 'Bottom', '%g' % round(p['jr'], 2)])
    with open(prefix + '_rotazioni.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Ref', 'Valore', 'LCSC', 'Tipo', 'Rotazione KiCad', 'Rotazione JLCPCB', 'Spostamento centro mm', 'Metodo', 'Da verificare'])
        for p in sorted(rep, key=lambda p: natural(p['ref'])):
            w.writerow([p['ref'], p['val'], p['lcsc'], p['kind'], '%g' % p['R'], '%g' % p['jr'],
                        '%.2f' % math.hypot(p['jx'] - p['X'], p['jy'] - p['Y']), p['how'], 'SI' if p['check'] else ''])
    with open(prefix + '_esclusi.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Ref', 'Valore', 'Motivo'])
        for r in sorted(skipped, key=lambda r: natural(r[0])):
            w.writerow(r)
    missing = [p['ref'] for p in parts if not p['lcsc']]
    print('montati', len(parts), 'righe BOM', len(groups), 'esclusi', len(skipped),
          'senza LCSC', missing, 'da verificare', [p['ref'] for p in rep if p['check']])


def natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]


if __name__ == '__main__':
    main()
