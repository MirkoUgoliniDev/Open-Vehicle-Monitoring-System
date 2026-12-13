import sys,re,math,json
s=open(sys.argv[1]).read()
def tok(s):
    i=0;n=len(s)
    while i<n:
        c=s[i]
        if c in '()': yield c; i+=1
        elif c.isspace(): i+=1
        elif c=='"':
            j=i+1
            while s[j]!='"':
                if s[j]=='\\': j+=1
                j+=1
            yield ('S',s[i+1:j]); i=j+1
        else:
            j=i
            while j<n and not s[j].isspace() and s[j] not in '()': j+=1
            yield s[i:j]; i=j
def parse(t):
    st=[[]]
    for x in t:
        if x=='(':st.append([])
        elif x==')':l=st.pop();st[-1].append(l)
        else: st[-1].append(x[1] if isinstance(x,tuple) else x)
    return st[0][0]
root=parse(tok(s))
def find(l,k): return [x for x in l if isinstance(x,list) and x and x[0]==k]
out=[]
for fp in find(root,'footprint'):
    name=fp[1]; layer=find(fp,'layer')[0][1]
    at=find(fp,'at')[0]; x,y=float(at[1]),float(at[2]); r=float(at[3]) if len(at)>3 else 0
    ref=[p[2] for p in find(fp,'property') if p[1]=='Reference'][0]
    val=[p[2] for p in find(fp,'property') if p[1]=='Value'][0]
    pts=[]
    for g in fp:
        if isinstance(g,list) and g[0] in('fp_line','fp_rect','fp_poly','fp_circle','fp_arc'):
            ly=find(g,'layer')
            if ly and ly[0][1].endswith('CrtYd'):
                for k in ('start','end','mid','center'):
                    for e in find(g,k): pts.append((float(e[1]),float(e[2])))
                for p in find(g,'pts'):
                    for xy in find(p,'xy'): pts.append((float(xy[1]),float(xy[2])))
    if not pts:
        for pd in find(fp,'pad'):
            a=find(pd,'at')[0]; sz=find(pd,'size')[0]
            px,py=float(a[1]),float(a[2]); w,h=float(sz[1]),float(sz[2])
            pts+= [(px-w/2,py-h/2),(px+w/2,py+h/2)]
    th=math.radians(-r)
    g=[(x+px*math.cos(th)-py*math.sin(th), y+px*math.sin(th)+py*math.cos(th)) for px,py in pts]
    m=find(fp,'model')
    mods=[]
    for mm in m:
        off=find(mm,'offset'); 
        mods.append((mm[1], find(off[0],'xyz')[0][1:] if off else None, find(find(mm,'rotate')[0],'xyz')[0][1:] if find(mm,'rotate') else None))
    bb=(min(a for a,b in g),min(b for a,b in g),max(a for a,b in g),max(b for a,b in g)) if g else None
    out.append(dict(ref=ref,val=val,fp=name,layer=layer,x=x,y=y,rot=r,bb=bb,models=mods))
json.dump(out,open('fps.json','w'),indent=1)
for o in sorted(out,key=lambda o:o['ref']):
    bb=o["bb"] or (0,0,0,0)
    print(f"{o['ref']:6} {o['layer']:5} {o['x']:7.2f} {o['y']:7.2f} r{o['rot']:5.0f} bb {bb[0]:.1f},{bb[1]:.1f}..{bb[2]:.1f},{bb[3]:.1f} {o['fp'][:45]} | {o['val'][:25]} | {[m[0].split('/')[-1] for m in o['models']]}")
