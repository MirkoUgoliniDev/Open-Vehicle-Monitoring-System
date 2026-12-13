# Effective copper cross-section along power tracks: tracks + filled power zones (+ pads ignored).
import re,sys,math,collections
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
board=sys.argv[1];cfg=sys.argv[2]
NETS={'main':{'/Connectors/IN_12V':0.6,'/Connectors/IN_GND':0.6,'/Connectors/L2_12V':0.6,'EXT_12V':0.6,'VIN_PROT':0.6,'EXT_PWR':0.8,'MDM_PWR':0.8,'/Modem/VIN_MOD':0.8},
      'modem':{'/VBAT':0.8,'/MBUCK_OUT':1.0,'/EXT_PWR':0.55,'/MVIN':0.6}}[cfg]
s=open(board,encoding='utf-8').read()
seg=re.compile(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([^"]+)"\)\s*(?:\(locked [a-z]+\)\s*)?\(net "([^"]*)"\)')
cu=collections.defaultdict(list);segs=[]
for m in seg.finditer(s):
    x1,y1,x2,y2,w=map(float,m.group(1,2,3,4,5));lay,net=m.group(6),m.group(7)
    if net in NETS:
        cu[(net,lay)].append(LineString([(x1,y1),(x2,y2)]).buffer(w/2,cap_style='round'))
        if w>=NETS[net]: segs.append((net,lay,x1,y1,x2,y2,w))
for zm in re.finditer(r'\(zone\s*\(net "([^"]*)"\).*?(?=\n\t\((?:zone|segment|via|footprint|gr_|group|embedded|generated)|\Z)',s,re.S):
    net=zm.group(1)
    if net not in NETS: continue
    for fp in re.finditer(r'\(filled_polygon\s*\(layer "([^"]+)"\)\s*\(pts(.*?)\)\s*\)',zm.group(0),re.S):
        pts=[(float(a),float(b)) for a,b in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)',fp.group(2))]
        if len(pts)>2: cu[(net,fp.group(1))].append(Polygon(pts).buffer(0))
reg={k:unary_union(v) for k,v in cu.items()}
res=collections.defaultdict(lambda:[9e9,0,None])
for net,lay,x1,y1,x2,y2,w in segs:
    L=math.hypot(x2-x1,y2-y1)
    if L<1.5: continue
    ux,uy=(x2-x1)/L,(y2-y1)/L
    n=max(2,int(L/0.25))
    for i in range(n+1):
        t=0.6+(L-1.2)*i/n
        px,py=x1+ux*t,y1+uy*t
        cut=LineString([(px-uy*10,py+ux*10),(px+uy*10,py-ux*10)]).intersection(reg[(net,lay)])
        parts=[cut] if cut.geom_type=='LineString' else list(getattr(cut,'geoms',[]))
        for p in parts:
            if p.distance(Point(px,py))<1e-6:
                r=res[net]; 
                if p.length<r[0]: r[0]=p.length;r[2]=(round(px,2),round(py,2),lay)
                r[1]=max(r[1],p.length)
for net in NETS:
    if net in res: print('%-22s sezione minima %.2f mm a %s'%(net,res[net][0],res[net][2]))
