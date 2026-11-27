size=param('bow_width',68.0)
thickness=param('bow_depth',10.0)
recess=param('bow_soft_recess_depth',3.2)
back_bulge=param('bow_back_bulge',6.0)
roundness=param('bow_outer_roundness',2.0)
s=size/60
sphere=Pos(0,part('bell').mount_y,part('bell').mount_z)*part('bell').envelope
loop=[(4,-1),(-9,7),(-25+roundness*.5,15.5),(-30+roundness,14-roundness*.5),(-32+roundness*.5,7),(-32-roundness*.5,-1),(-32+roundness*.5,-9),(-30+roundness,-16+roundness*.5),(-25+roundness*.5,-17.5),(-10,-7),(3,-5)]
cx=-19
cz=-1
from math import sin,cos,pi,hypot
outline=Spline(*[(x,z,0) for x,z in loop],periodic=True)
samples=[outline.position_at(i/360) for i in range(361)]
radials=[]
for i in range(48):
    a=2*pi*i/48
    dx,dz=cos(a),sin(a)
    hits=[]
    for p,q in zip(samples[:-1],samples[1:]):
        px,pz=p.X-cx,p.Y-cz
        ex,ez=q.X-p.X,q.Y-p.Y
        den=dx*ez-dz*ex
        if abs(den)>1e-9:
            r=(px*ez-pz*ex)/den
            u=(px*dz-pz*dx)/den
            if r>0 and 0<=u<=1:
                hits.append(r)
    radials.append((a,max(hits)))
radials=[(a,radials[min(i,48-i)][1]) for i,(a,r) in enumerate(radials)]
profiles=[Vertex(cx*s,back_bulge,cz*s)]
stations=[(back_bulge*.933,.2),(back_bulge*.667,.6),(back_bulge/6,.9),(-3*thickness/10,1),(-6*thickness/10,.95),(-8*thickness/10,.8),(-8.8*thickness/10,.63),((-8.8+recess*.15625)*thickness/10,.46),((-8.8+recess*.65625)*thickness/10,.25),((-8.8+recess*.9375)*thickness/10,.1)]
for y,k in stations:
    blend=max(0,min(1,(k-.25)/.38))
    points=[]
    for a,r in radials:
        core=1/hypot(cos(a)/15,sin(a)/14)
        radius=k*(r*blend+core*(1-blend))
        points.append(((cx+radius*cos(a))*s,y,(cz+radius*sin(a))*s))
    edge=Spline(*points,periodic=True)
    profiles.append(Face(Wire(edge)))
profiles.append(Vertex(cx*s,(-8.8+recess)*thickness/10,cz*s))
left=loft(profiles)
right=mirror(left,about=Plane.YZ)
natural=left+right
skin=Rot(0,0,12)*Pos(10,55,-82)*part('body').outer
world_bow=Pos(-10,-55,82)*Rot(0,0,-12)*(natural-sphere)
world_trimmed=world_bow-part('body').outer-(Pos(0,0,111.5)*part('cuff').ring)-part('bell').bow_holes_world[0]-part('bell').bow_holes_world[1]
bow=Rot(0,0,12)*Pos(10,55,-82)*world_trimmed
base_bow=bow
tail_pin_diameter=param('tail_pin_diameter',2.2)
tail_pin_projection=param('tail_pin_projection',1.8)
tail_pin_root=param('tail_pin_root',1.2)
tail_pin_interference=param('tail_pin_interference',0.1)
tail_pin_tip_gap=param('tail_pin_tip_gap',0.3)
tail_pin_leadin=param('tail_pin_leadin',0.25)
tail_pin_span=param('tail_pin_span',32.0)
tail_pin_plane_y=param('tail_pin_plane_y',-7.0)
tail_right_pin_inset=param('tail_right_pin_inset',0.7)
tail_pin_cap_min=param('tail_pin_cap_min',1.0)
tail_pins=[]
tail_holes=[]
tail_axes=[]
tail_contacts=[]
for sign in [-1,1]:
    x=sign*tail_pin_span/2
    y=tail_pin_plane_y+(tail_right_pin_inset if sign>0 else 0)
    hit=Edge.make_line((x,y,-40),(x,y,0))&base_bow
    z=min(h.bounding_box().min.Z for h in hit)
    contact=Vector(x,y,z)
    face=min(base_bow.faces(),key=lambda f:f.distance_to(Vertex(contact)))
    direction=-face.normal_at(contact)
    pin_plane=Plane(origin=contact-direction*tail_pin_root,z_dir=direction)
    pin_local=Cylinder(tail_pin_diameter/2,tail_pin_root+tail_pin_projection,align=(Align.CENTER,Align.CENTER,Align.MIN))
    pin_local=chamfer(pin_local.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:],tail_pin_leadin)
    pin=pin_plane*pin_local
    hole=pin_plane*Cylinder((tail_pin_diameter-tail_pin_interference)/2,tail_pin_root+tail_pin_projection+tail_pin_tip_gap,align=(Align.CENTER,Align.CENTER,Align.MIN))
    cap=Plane(origin=contact+direction*(tail_pin_projection+tail_pin_tip_gap),z_dir=direction)*Cylinder((tail_pin_diameter-tail_pin_interference)/2,tail_pin_cap_min,align=(Align.CENTER,Align.CENTER,Align.MIN))
    outside=cap-base_bow
    outside_volume=outside.volume if hasattr(outside,'volume') else sum(s.volume for s in (outside or []))
    assert outside_volume<1e-5
    tail_pins.append(pin)
    tail_holes.append(hole)
    tail_axes.append(direction)
    tail_contacts.append(contact)
bow=base_bow-tail_holes[0]-tail_holes[1]
assert bow.is_valid and len(bow.solids())==1
tail_connections=[{'id':'tail_left_locator','implementation':'free'},{'id':'tail_right_locator','implementation':'free'}]
assert len(tail_connections)==2

bow.color=srgb('#087c3c')
publish('bow',bow,'圆润外沿主蝴蝶结 v21',material='pla')