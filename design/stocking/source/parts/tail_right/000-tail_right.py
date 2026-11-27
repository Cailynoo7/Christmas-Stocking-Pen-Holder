thickness=param('tail_right_thickness',6.4)
width=param('tail_right_pillow_width',20.0)
height=param('tail_right_pillow_height',24.0)
lean=param('tail_right_body_lean',0.28)
fullness=param('tail_right_fullness_fraction',2.0/3.0)
inward=param('tail_right_inward_widening',3.0)
inner_arch=param('tail_right_inner_arch',2.0)
s=part('bow').s
pts=[(-5,-4),(-11,-8),(-20,-14),(-24,-19),(-24,-22),(-19,-23),(-16,-27),(-13,-28),(-10+inner_arch*1.25,-25),(-8+inner_arch*1.6,-18),(-5,-9)]
cx=-14
cz=-17
from math import sin,cos,pi,hypot
outline=Spline(*[(x,z,0) for x,z in pts],periodic=True)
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
apex_x=cx*s*width/20
apex_x+=inward*max(0,min(1,(apex_x+24*s)/(19*s)))
apex_z=cz*s*height/24
skin=Rot(0,0,12)*Pos(10,55,-82)*part('body').outer
ray=Edge.make_line((-1*apex_x,-80,apex_z),(-1*apex_x,180,apex_z))
hits=ray&skin
body_anchor=min(h.bounding_box().min.Y for h in hits)
anchor_base=body_anchor-lean*apex_z
target_puff=fullness*(body_anchor-(-12.2*thickness/6.4+lean*apex_z))
profiles=[Vertex(-1*apex_x,anchor_base+fullness*(6*thickness/6.4-anchor_base)+lean*apex_z,apex_z)]
for y,k in [(5.8,.15),(4.8,.45),(2.8,.75),(-.5,.95),(-4,1),(-7,.93),(-10,.65),(-11.8,.25),(-12.14,.1)]:
    points=[]
    for a,r in radials:
        core=1/hypot(cos(a)/8,sin(a)/11)
        blend=max(0,min(1,(k-.25)/.5))
        radius=k*(r*blend+core*(1-blend))
        px=(cx+radius*cos(a))*s*width/20
        px+=inward*max(0,min(1,(px+24*s)/(19*s)))
        pz=(cz+radius*sin(a))*s*height/24
        points.append((-1*px,anchor_base+fullness*(y*thickness/6.4-anchor_base)+lean*pz,pz))
    profiles.append(Wire(Spline(*points,periodic=True)))
profiles.append(Vertex(-1*apex_x,body_anchor+fullness*(-12.2*thickness/6.4+lean*apex_z-body_anchor),apex_z))
pillow=Solid.make_loft(profiles)
world_pillow=Pos(-10,-55,82)*Rot(0,0,-12)*pillow
world_main=Pos(-10,-55,82)*Rot(0,0,-12)*part('bow').base_bow
world_ball=Pos(-10,-55,82)*Rot(0,0,-12)*part('bow').sphere
world_cut=world_pillow-part('body').outer-world_main-world_ball
ribbon=Rot(0,0,12)*Pos(10,55,-82)*world_cut
ribbon=ribbon+part('bow').tail_pins[1]
assert ribbon.is_valid and len(ribbon.solids())==1
ribbon.color=srgb('#087c3c')
publish('tail_right',ribbon,'右侧内缘微拱贴身结带 v31',material='pla')
fit('tail_right','bow',kind='press_fit',budget_mm=0.1,reason='2.2mm short integral pin in 2.1mm blind socket, 0.1mm diametral interference and 0.3mm tip gap')