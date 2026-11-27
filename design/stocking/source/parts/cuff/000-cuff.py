# cell: cuff
# cell: cuff
opening=part('body').opening
height=param('cuff_height',27.0)
radius=param('cuff_outer_radius',66.0)
edge=param('cuff_rounding',5.5)
wrap=part('body').wrap_fraction
neck_r=part('body').neck_r
lip=param('cuff_lip_radius',58.5)
clearance=param('cuff_lower_clearance',0.12)
h=height/2
step=-h+height*wrap
pts=[(lip,0,-h),(radius-4,0,-h+1.5),(radius-1,0,-h+6.5),(radius,0,0),(radius-1,0,h-6.5),(radius-4,0,h-1.5),(lip,0,h)]
outer_edge=(Plane.XZ*EllipticalCenterArc((lip,0),radius-lip,h,start_angle=-90,end_angle=90)).edges()[0]
inside=[(lip,0,h),(opening/2,0,h),(opening/2,0,step),(neck_r,0,step),(neck_r,0,-h+6),(neck_r+clearance,0,-h),(lip,0,-h)]
edges=[outer_edge]+[Edge.make_line(a,b) for a,b in zip(inside,inside[1:])]
face=Face(Wire(edges))
ring=revolve(face,axis=Axis.Z)
rim=[e for e in ring.edges() if e.geom_type==GeomType.CIRCLE and abs(e.radius-opening/2)<0.01 and abs(e.center().Z-h)<0.01]
ring=fillet(rim,0.8)
ring.color=srgb('#faf7f0')
publish('cuff',ring,'饱满弧面袜口 v8',material='pla')
