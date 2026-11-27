base_radius=param('bell_radius',12.0)
size_scale=param('bell_size_scale',16.0/15.0)
band_projection=param('bell_band_projection',0.9)
band_height=param('bell_band_height',1.8)
band_rounding=param('bell_band_rounding',0.65)
wall=param('bell_wall_thickness',1.6)
slot_width=param('bell_through_slot_width',1.3)
end_hole_radius=param('bell_end_hole_radius',1.8)
end_height=param('bell_slot_end_height',-4.8)
mount_y=param('bell_mount_y',-15.0)
mount_z=param('bell_mount_z',-2.0)
pin_diameter=param('bell_locator_diameter',3.0)
pin_spacing=param('bell_locator_spacing',17.0)
pin_start=param('bell_locator_start',8.0)
pin_end=param('bell_locator_end',18.0)
pin_leadin=param('bell_locator_leadin',0.35)
bow_hole_clearance=param('bell_bow_hole_clearance',0.3)
body_interference=param('bell_body_hole_interference',0.1)
hole_tip_gap=param('bell_hole_tip_gap',0.4)
radius=base_radius*size_scale
body=Sphere(radius)
band=Cylinder(radius+band_projection,band_height)
band=fillet(band.edges().filter_by(GeomType.CIRCLE),band_rounding)
envelope=body+band
inner=Sphere(radius-wall)
slot_floor=-radius-2
slot=Pos(0,0,(slot_floor+end_height)/2)*Box(slot_width,2*radius+6,end_height-slot_floor)
from math import sqrt
end_y=sqrt(radius*radius-end_height*end_height)
openings=[]
for sign in [-1,1]:
    direction=Vector(0,sign*end_y/radius,end_height/radius)
    center=direction*(radius-wall/2)
    hole=Plane(origin=center,z_dir=direction)*Cylinder(end_hole_radius,wall+4)
    openings.append(hole)
bell=envelope-inner-slot-openings[0]-openings[1]
assert bell.is_valid
assert len(bell.solids())==1
pins=[]
body_holes=[]
bow_holes=[]
for sign in [-1,1]:
    x=sign*pin_spacing/2
    axis_plane=Plane(origin=(x,pin_start,0),z_dir=(0,1,0))
    pin=axis_plane*Cylinder(pin_diameter/2,pin_end-pin_start,align=(Align.CENTER,Align.CENTER,Align.MIN))
    tip=[e for e in pin.edges() if e.geom_type==GeomType.CIRCLE and abs(e.center().Y-pin_end)<.01]
    pin=chamfer(tip,pin_leadin)
    pins.append(pin)
    body_holes.append(axis_plane*Cylinder((pin_diameter-body_interference)/2,pin_end+hole_tip_gap-pin_start,align=(Align.CENTER,Align.CENTER,Align.MIN)))
    bow_holes.append(axis_plane*Cylinder((pin_diameter+bow_hole_clearance)/2,pin_end+hole_tip_gap-pin_start,align=(Align.CENTER,Align.CENTER,Align.MIN)))
bell=(bell+pins[0]+pins[1])-inner
bell_pose=Pos(-10,-55,82)*Rot(0,0,-12)*Pos(0,mount_y,mount_z)
body_holes_world=[bell_pose*h for h in body_holes]
bow_holes_world=[bell_pose*h for h in bow_holes]
connections=[{'id':'bell_left_locator','implementation':'free'},{'id':'bell_right_locator','implementation':'free'}]
assert len(connections)==2 and all(c['implementation']=='free' for c in connections)
assert bell.is_valid and len(bell.solids())==1
bell.color=srgb('#edb437')
publish('bell',bell,'空心贯通槽铃铛 v29',material='pla')