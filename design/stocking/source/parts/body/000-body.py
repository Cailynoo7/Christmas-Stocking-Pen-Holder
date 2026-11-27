# cell: body
height=param('body_height',104.0)
width=param('body_width',156.0)
depth=param('body_depth',112.0)
opening=param('opening_diameter',100.0)
floor=param('floor_thickness',4.0)
wall=param('wall_thickness',3.2)
cuff_h=param('cuff_total_height',23.0)
wrap_fraction=param('cuff_wrap_fraction',2.0/3.0)
neck_r=param('neck_outer_radius',55.0)
cuff_drop=param('cuff_down_extension',4.0)
red_top=height-cuff_drop+cuff_h*wrap_fraction
neck_start=param('vertical_neck_start',84.0)
toe_bulge=param('toe_fullness',1.0)
heel_fullness=param('heel_fullness',1.0)
toe_projection=param('toe_projection_fraction',0.5)
heel_projection=param('heel_projection_fraction',0.5)
side_projection=param('side_projection_fraction',0.5)
heel_blend=param('heel_transition_softness',1.0)
toe_blend=param('toe_transition_softness',1.0)
toe_peak_softening=param('toe_peak_softening_mm',2.2)
toe_bottom_softening=param('toe_bottom_softening_mm',1.2)
from OCP.gp import gp_Pnt
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array2OfReal,TColStd_Array1OfReal,TColStd_Array1OfInteger
from OCP.Geom import Geom_BSplineSurface
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from math import sqrt
# Rational quadratic ellipses around, cubic control curves vertically.
rows=[(0,-11,64,54),(0,-14,72,61),(7,-18,88,74),(22,-19,101,79),(42,-20,100,79),(53,-21.5,93.5,76),(61,-15.5,78.5,69),(69,-3.5,64,63),(78,0,58,57.6),(86,0,55.5,55.45),(94,0,55,55),(102,0,55,55),(110,0,55,55),(red_top,0,55,55)]
adjusted=[]
for z,cx,rx,ry in rows:
    q=max(0,1-z/80)
    left=(cx-rx)*(1+((width/156-1)+(toe_bulge-1))*q)
    right=(cx+rx)*(1+((width/156-1)+(heel_fullness-1))*q)
    left += toe_blend*{53:1.5,61:2.8,69:-6.4,78:-2.5,86:-0.5}.get(z,0.0)
    left=-neck_r+toe_projection*(left+neck_r)
    if z==53:
        left+=toe_peak_softening
    if z==0 and cx==-14:
        left-=toe_bottom_softening
    right += heel_blend*{53:3.0,61:6.0,69:2.5}.get(z,0.0)
    right=neck_r+heel_projection*(right-neck_r)
    ry_scaled=ry*(1+(depth/112-1)*q)
    ry_scaled=neck_r+side_projection*(ry_scaled-neck_r)
    adjusted.append((z,(left+right)/2,(right-left)/2,ry_scaled))
rows=adjusted
dirs=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1),(1,0)]
N=len(rows)
poles=TColgp_Array2OfPnt(1,9,1,N)
weights=TColStd_Array2OfReal(1,9,1,N)
for j,(z,cx,rx,ry) in enumerate(rows,1):
    for i,(ux,uy) in enumerate(dirs,1):
        poles.SetValue(i,j,gp_Pnt(cx+rx*ux,ry*uy,z))
        weights.SetValue(i,j,1 if i%2 else sqrt(0.5))
u_knots=TColStd_Array1OfReal(1,5)
u_mults=TColStd_Array1OfInteger(1,5)
for i in range(1,6):
    u_knots.SetValue(i,(i-1)/4)
    u_mults.SetValue(i,3 if i in (1,5) else 2)
K=N-2
v_knots=TColStd_Array1OfReal(1,K)
v_mults=TColStd_Array1OfInteger(1,K)
for i in range(1,K+1):
    v_knots.SetValue(i,float(i-1))
    v_mults.SetValue(i,4 if i in (1,K) else 1)
surface=Geom_BSplineSurface(poles,weights,u_knots,v_knots,u_mults,v_mults,2,3,False,False)
side=Face(BRepBuilderAPI_MakeFace(surface,1e-7).Face())
bz,bx,brx,bry=rows[0]
bottom=(Pos(bx,0,bz)*Ellipse(brx,bry)).faces()[0]
top=(Pos(0,0,red_top)*Circle(neck_r)).faces()[0]
outer=Solid(Shell([side,bottom,top]))
cavity=Pos(0,0,floor)*Cylinder(opening/2,red_top+10,align=(Align.CENTER,Align.CENTER,Align.MIN))
locator_min_wall=param('locator_min_inner_wall',2.5)
locator_holes=part('bell').body_holes_world
locator_ligaments=[h.distance_to(cavity) for h in locator_holes]
assert min(locator_ligaments)>=locator_min_wall
body=outer-cavity-locator_holes[0]-locator_holes[1]
body.color=srgb('#cc0822')
publish('sock_body',body,'饱满圆润袜身',material='pla')

fit('bell','sock_body',kind='press_fit',budget_mm=0.1,reason='Integral 3mm locating pins in 2.9mm blind holes; 0.1mm diametral interference, 0.4mm end clearance')