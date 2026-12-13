# Add copper zones (priority above GND) around power tracks so the fill widens the path where room allows.
import re,sys,uuid,math,subprocess,json,collections,shutil,os
KC=r"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
board,out,cfg=sys.argv[1],sys.argv[2],sys.argv[3]
NETS={'main':{'/Connectors/IN_12V':0.6,'/Connectors/IN_GND':0.6,'/Connectors/L2_12V':0.6,'EXT_12V':0.6,'VIN_PROT':0.6,'EXT_PWR':0.8,'MDM_PWR':0.8,'/Modem/VIN_MOD':0.8},
      'modem':{'/VBAT':0.8,'/MBUCK_OUT':1.0,'/EXT_PWR':0.55,'/MVIN':0.6}}[cfg]
R=float(sys.argv[4]) if len(sys.argv)>4 else 2.0
# Optional limits: only these layers, and per-net boxes the zone must stay inside (xmin,ymin,xmax,ymax)
LAYERS={'main':['F.Cu','B.Cu'],'modem':['F.Cu']}[cfg]
from shapely.geometry import box as _box
CLIP={'main':{},'modem':{'/VBAT':[(-1e3,-1e3,140.3,1e3)],'/MBUCK_OUT':[(88.2,-1e3,1e3,1e3)]}}[cfg]
s=open(board,encoding='utf-8',newline='').read()
seg=re.compile(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([^"]+)"\)\s*(?:\(locked [a-z]+\)\s*)?\(net "([^"]*)"\)')
from shapely.geometry import LineString
from shapely.ops import unary_union
import collections as _c
lines=_c.defaultdict(list)
for m in seg.finditer(s):
    x1,y1,x2,y2,w=map(float,m.group(1,2,3,4,5));lay,net=m.group(6),m.group(7)
    if net not in NETS or w<NETS[net]: continue
    if math.hypot(x2-x1,y2-y1)<0.01: continue
    lines[(net,lay)].append(LineString([(x1,y1),(x2,y2)]).buffer(R,cap_style='square',join_style='mitre'))
zones=[];prio={}
for (net,lay),g in lines.items():
    if lay not in LAYERS: continue
    u=unary_union(g)
    for b in CLIP.get(net,[]): u=u.intersection(_box(*b))
    u=u.simplify(0.05)
    polys=[u] if u.geom_type=='Polygon' else list(u.geoms)
    prio.setdefault(net,len(prio)+1)
    for P in polys:
        if P.is_empty or P.area<0.5: continue
        zones.append((net,lay,list(P.exterior.coords)[:-1]))
tpl='''	(zone
		(net "%s")
		(net_name "%s")
		(layer "%s")
		(uuid "%s")
		(name "PWR_%s")
		(hatch edge 0.5)
		(priority %d)
		(connect_pads yes
			(clearance 0.3)
		)
		(min_thickness 0.5)
		(filled_areas_thickness no)
		(fill yes
			(thermal_gap 0.5)
			(thermal_bridge_width 0.5)
			(island_removal_mode 0)
		)
		(polygon
			(pts
				%s
			)
		)
	)
'''
txt=''.join(tpl%(n,n,l,uuid.uuid4(),re.sub(r'\W','_',n),prio[n],' '.join('(xy %.4f %.4f)'%p for p in pts)) for n,l,pts in zones)
# drop the net_name line if the file format does not use it
if '(net_name' not in s: txt=re.sub(r'\t\t\(net_name "[^"]*"\)\n','',txt)
i=[m.start() for m in re.finditer(r'\n\t\(zone\r?\n',s)][-1]
if '\r\n' in s: txt=txt.replace('\n','\r\n')
s=s[:i+1]+txt+s[i+1:]
open(out,'w',encoding='utf-8',newline='').write(s)
print('zones added',len(zones))
