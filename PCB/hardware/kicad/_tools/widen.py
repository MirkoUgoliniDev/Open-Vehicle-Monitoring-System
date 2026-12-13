# Iteratively widen power tracks: try the widest level, refill zones, run DRC,
# step down only the segments that cause new violations.
import re,sys,json,subprocess,shutil,os,collections
KC=r"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
board,workdir,cfgname=sys.argv[1],sys.argv[2],sys.argv[3]
CFG={
 'main':{'nets':{'/Connectors/IN_12V':0.6,'/Connectors/IN_GND':0.6,'/Connectors/L2_12V':0.6,'EXT_12V':0.6,'VIN_PROT':0.6,'EXT_PWR':0.8,'MDM_PWR':0.8,'/Modem/VIN_MOD':0.8},
         'levels':[2.0,1.8,1.5,1.3,1.2]},
 'modem':{'nets':{'/VBAT':0.8,'/MBUCK_OUT':1.0,'/EXT_PWR':0.55,'/MVIN':0.6},
          'levels':[2.5,2.0,1.8,1.5,1.3,1.2]},
}[cfgname]
os.makedirs(workdir,exist_ok=True)
base=os.path.basename(board); pro=board[:-len('.kicad_pcb')]+'.kicad_pro'
shutil.copy(pro,workdir)
src=open(board,encoding='utf-8',newline='').read()
segre=re.compile(r'(\(segment\s*\(start [^)]*\)\s*\(end [^)]*\)\s*\(width )([\d.]+)(\)\s*\(layer "[^"]+"\)\s*(?:\(locked [a-z]+\)\s*)?\(net "([^"]*)"\)\s*\(uuid "([^"]+)"\))')
segs={m.group(5):(m.group(4),float(m.group(2))) for m in segre.finditer(src)}
cand={u:(n,w) for u,(n,w) in segs.items() if n in CFG['nets'] and w>=CFG['nets'][n]}
print('candidates',len(cand))
lvl={u:0 for u in cand}           # index into levels; len(levels) = original width
def width(u):
    i=lvl[u]; L=CFG['levels']
    return max(cand[u][1], L[i]) if i<len(L) else cand[u][1]
def build():
    def rep(m):
        u=m.group(5)
        return m.group(1)+('%g'%width(u) if u in cand else m.group(2))+m.group(3)
    return segre.sub(rep,src)
def drc(text):
    p=os.path.join(workdir,base); open(p,'w',encoding='utf-8',newline='').write(text)
    out=os.path.join(workdir,'drc.json')
    subprocess.run([KC,'pcb','drc','--refill-zones','--save-board','--severity-error','--format','json','-o',out,p],capture_output=True)
    d=json.load(open(out,encoding='utf-8'))
    return d['violations']
basev=drc(src); basekeys=collections.Counter((v['type'],tuple(sorted(i.get('uuid','') for i in v['items']))) for v in basev)
print('baseline errors',len(basev))
for it in range(12):
    v=drc(build())
    new=[x for x in v if (x['type'],tuple(sorted(i.get('uuid','') for i in x['items']))) not in basekeys]
    bad={i.get('uuid') for x in new for i in x['items']} & set(cand)
    print('iter',it,'new errors',len(new),'segments to step down',len(bad))
    if not new: break
    if not bad:
        for x in new[:10]: print('  unresolved',x['type'],x['description'][:60],[i['description'][:50] for i in x['items']])
        break
    for u in bad: lvl[u]=min(lvl[u]+1,len(CFG['levels']))
final=build()
open(os.path.join(workdir,'result.kicad_pcb'),'w',encoding='utf-8',newline='').write(final)
rep=collections.defaultdict(list)
for u,(n,w) in cand.items(): rep[n].append((w,width(u)))
for n,l in rep.items():
    print(n,'prima min %.2f -> dopo min %.2f max %.2f'%(min(a for a,b in l),min(b for a,b in l),max(b for a,b in l)), collections.Counter(b for a,b in l))
json.dump({u:[cand[u][0],cand[u][1],width(u)] for u in cand},open(os.path.join(workdir,'widths.json'),'w'),indent=1)
