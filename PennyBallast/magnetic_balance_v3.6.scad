// Magnetic Balance Experiment | Version 3.6
// 2026-12-23 | Units: millimeters
// V3.6: Explicit decimal Customizer steps for all continuous dimensions.
// V3.5: Four independent quadrant inserts; beam or separate-print modes.
// V3.4: Independent even/odd quadrant depths and outline depth.
// V3.3: Reorganized Customizer groups; engraved solid-quadrant CoM symbol.
// V3.2: Optional disconnected shells for combined beam-interlock exports.
// Individual aligned material exports retain the original touching interface.
// Ballast: 38.1 mm; stand: 76.2 mm; shared OD: 25 mm (defaults).

/* [Output] */
part="assembly"; // [assembly,ballast,body,base,stand,stand_body,stand_section,section,quadrant_1,quadrant_2,quadrant_3,quadrant_4]
attachment="press_fit"; // [press_fit,beam_interlocked]
magnets=true;
// Keep rigid bodies at assembled Z for multipart slicing; disable for separate printing.
aligned=true;
// Combined beam-interlock export only: tiny gap to preserve separate shells. Zero retains touching faces.
color_separation_mm=0.005; // [0:0.001:0.05]
/* [Shared] */
// Outside diameter of both assemblies.
od=25.0; // 0.01
// Exposed TPU base height, included in both assembled heights.
base_height=9.0; // 0.01
/* [Ballast] */
ballast_height=38.1; // 0.01
penny_od=19.05; // 0.01
xy_clearance=0.475; // 0.001
floor_thickness=2.0; // 0.01
window_count=3;
window_width=8.0; // 0.01
window_height=20.0; // 0.01
window_bottom_offset=0.0; // 0.01
window_radius=2.0; // 0.01
window_angle=0.0; // 0.01
/* [Stand] */
stand_height=76.2; // 0.01
stand_contact_d=25.0; // 0.01
// Zero = flat full diameter top.
stand_contact_height=0.0; // 0.01
// Outside diameter of engraved circle.
symbol_d=15.0; // 0.01
// Engraving depth of circle and crosshairs.
symbol_depth=0.8; // 0.01
// Quadrants numbered counterclockwise from upper right (1).
// Depth of quadrants 1 and 3.
symbol_odd_depth=0.4; // 0.01
// Depth of quadrants 2 and 4. Zero leaves them at the top surface.
symbol_even_depth=0.0; // 0.01
// Width of circle outline and crosshair strokes.
symbol_line=1.2; // 0.01
// Extension of each crosshair beyond the circle.
symbol_crosshair_extension=2.0; // 0.01
// Engraved only, multipart beam interlock, or separately printed inserts.
quadrant_mode="beam_interlocked"; // [engraved,beam_interlocked,separate_print]
// Insert thickness below its visible surface.
quadrant_insert_thickness=3.0; // 0.01
// Clearance per side for separately printed inserts.
quadrant_fit_clearance=0.1; // 0.01
// Clearance below separately printed inserts.
quadrant_axial_clearance=0.1; // 0.01
/* [Press fit - shared] */
engagement_d=16.0; // 0.01
engagement_h=4.0; // 0.01
interference=0.15; // 0.01
axial_clearance=0.2; // 0.01
bead_enabled=true;
bead_height=0.4; // 0.01
bead_width=1.2; // 0.01
bead_center=2.0; // 0.01
groove_radial_clearance=0.1; // 0.01
groove_axial_clearance=0.15; // 0.01
lead_chamfer=0.5; // 0.01
/* [Magnets - shared] */
magnet_d=10.0; // 0.01
magnet_h=2.0; // 0.01
magnet_count=2;
magnet_radial_clearance=0.15; // 0.01
magnet_axial_clearance=0.2; // 0.01
magnet_bottom_skin=0.8; // 0.01
magnet_top_skin=0.8; // 0.01
/* [Beam interlocking - shared] */
beam_reserved_depth=3.0; // 0.01
/* [Hidden] */
$fn=96;
eps=0.01;
press=attachment=="press_fit";
id=penny_od+2*xy_clearance;
body_h=ballast_height-base_height;
stand_body_h=stand_height-base_height;
socket_r=engagement_d/2;
male_r=socket_r+interference;
socket_h=engagement_h+axial_clearance;
coin_floor=floor_thickness+(press?socket_h:beam_reserved_depth);
magnet_top=magnet_bottom_skin+magnet_count*magnet_h+magnet_axial_clearance;
groove_r=male_r+bead_height+groove_radial_clearance;
assert(attachment=="press_fit" || attachment=="beam_interlocked");
assert(od-id>=2.4,"Tube wall too thin");
assert(window_count>=1 && window_count==floor(window_count));
assert(window_width>2*window_radius && window_height>2*window_radius);
assert(window_width<penny_od,"Penny escape risk");
assert(window_width<2*(id/2)*sin(180/window_count)-1.5 || window_count==1,"Window ribs too narrow");
assert(coin_floor+window_bottom_offset+window_height<body_h-1.5,"Window exceeds tube");
assert(!press || od/2-(bead_enabled?groove_r:socket_r)>=2,"Socket wall too thin");
assert(!press || !bead_enabled || (bead_center-bead_width/2-groove_axial_clearance>lead_chamfer && bead_center+bead_width/2+groove_axial_clearance<engagement_h),"Bead outside engagement");
assert(!magnets || magnet_top+magnet_top_skin<=base_height-(press?0:beam_reserved_depth),"Magnet conflicts with interface");
assert(!magnets || magnet_d/2+magnet_radial_clearance<od/2-1.5);
assert(symbol_line>0 && symbol_line<symbol_d/2,"Invalid symbol stroke");
assert(symbol_crosshair_extension>=0 && min(symbol_depth,symbol_odd_depth,symbol_even_depth)>=0,"Invalid symbol dimensions");
assert(symbol_d+2*symbol_crosshair_extension <= (stand_contact_height>0?stand_contact_d:od)-1,"Symbol exceeds stand contact face");
assert(stand_contact_d<=od && stand_contact_height>=0 && stand_contact_height<stand_body_h);
assert(window_bottom_offset>=0);
assert(stand_body_h-max(symbol_depth,symbol_odd_depth,symbol_even_depth)>(press?socket_h:beam_reserved_depth));
echo(penny_capacity=floor((body_h-coin_floor)/1.52), magnet_pause_roof_z=magnet_top, ballast_assembled_height=ballast_height, stand_assembled_height=stand_height);
module rounded_window(){
 hull() for(x=[-window_width/2+window_radius,window_width/2-window_radius]) for(z=[-window_height/2+window_radius,window_height/2-window_radius]) translate([x,z]) circle(r=window_radius,$fn=32);
}
module socket_cut(){
 if(press){
 translate([0,0,-eps]) cylinder(r=socket_r,h=socket_h+eps);
 translate([0,0,-eps]) cylinder(r1=socket_r+lead_chamfer,r2=socket_r,h=lead_chamfer+eps);
 if(bead_enabled) translate([0,0,bead_center-bead_width/2-groove_axial_clearance]) cylinder(r=groove_r,h=bead_width+2*groove_axial_clearance);
 }
}
module body(){difference(){
 cylinder(d=od,h=body_h);
 translate([0,0,coin_floor]) cylinder(d=id,h=body_h-coin_floor+eps);
 translate([0,0,body_h-0.5]) cylinder(d1=id,d2=id+1,h=0.5+eps);
 socket_cut();
 for(i=[0:window_count-1]) rotate([0,0,window_angle+i*360/window_count]) translate([0,od/2+eps,coin_floor+window_bottom_offset+window_height/2]) rotate([90,0,0]) linear_extrude(height=od/2) rounded_window();
}}
module base(){difference(){union(){
 cylinder(d=od,h=base_height);
 if(press){
 translate([0,0,base_height-eps]) cylinder(r=male_r,h=engagement_h-lead_chamfer+eps);
 translate([0,0,base_height+engagement_h-lead_chamfer]) cylinder(r1=male_r,r2=male_r-lead_chamfer,h=lead_chamfer);
 if(bead_enabled) rotate_extrude() translate([male_r,base_height+bead_center]) scale([bead_height,bead_width/2]) circle(r=1,$fn=48);
 }}
 if(magnets) translate([0,0,magnet_bottom_skin]) cylinder(d=magnet_d+2*magnet_radial_clearance,h=magnet_top-magnet_bottom_skin);
}}
module symbol_outline(){
 span=symbol_d+2*symbol_crosshair_extension;
 union(){
  difference(){circle(d=symbol_d);circle(d=symbol_d-2*symbol_line);}
  square([span,symbol_line],center=true);
  square([symbol_line,span],center=true);
 }
}
module symbol_quadrants(odd=true){
 // Leave the outline and crosshair footprint independent of the quadrant floors.
 for(a=odd?[0,180]:[90,270]) rotate(a) intersection(){
  circle(d=symbol_d-2*symbol_line+eps);
  translate([symbol_line/2-eps,symbol_line/2-eps]) square([symbol_d,symbol_d]);
 }
}
function qdepth(i)=i%2==0?symbol_odd_depth:symbol_even_depth;
function qtop(i)=stand_body_h-qdepth(i);
function qbottom(i)=qtop(i)-quadrant_insert_thickness;
function qgap(combined)=quadrant_mode=="separate_print"?quadrant_fit_clearance:(combined?color_separation_mm:0);
function qzgap(combined)=quadrant_mode=="separate_print"?quadrant_axial_clearance:(combined?color_separation_mm:0);
module quadrant_shape(i){
 rotate(i*90) intersection(){
  circle(d=symbol_d-2*symbol_line);
  translate([symbol_line/2,symbol_line/2]) square([symbol_d,symbol_d]);
 }
}
module quadrant_insert(i,combined=false,local=false){
 g=qgap(combined);
 translate([0,0,local?0:qbottom(i)]) linear_extrude(height=quadrant_insert_thickness)
  offset(delta=-g) quadrant_shape(i);
}
module quadrant_pocket(i,combined=false){
 translate([0,0,qbottom(i)-qzgap(combined)]) linear_extrude(height=quadrant_insert_thickness+qdepth(i)+qzgap(combined)+eps) quadrant_shape(i);
}
assert(quadrant_insert_thickness>0 && quadrant_fit_clearance>=0 && quadrant_axial_clearance>=0);
assert(quadrant_mode=="engraved" || min([for(i=[0:3]) qbottom(i)])-quadrant_axial_clearance>(press?socket_h:beam_reserved_depth),"Quadrant pockets conflict with base interface");
module stand_body(combined=false){difference(){
 union(){cylinder(d=od,h=stand_body_h-stand_contact_height);if(stand_contact_height>0)translate([0,0,stand_body_h-stand_contact_height-eps]) cylinder(d=stand_contact_d,h=stand_contact_height+eps);}
 if(symbol_depth>0) translate([0,0,stand_body_h-symbol_depth]) linear_extrude(height=symbol_depth+eps) symbol_outline();
 if(quadrant_mode!="engraved") for(i=[0:3]) quadrant_pocket(i,combined);
 if(quadrant_mode=="engraved" && symbol_odd_depth>0) translate([0,0,stand_body_h-symbol_odd_depth]) linear_extrude(height=symbol_odd_depth+eps) symbol_quadrants(true);
 if(quadrant_mode=="engraved" && symbol_even_depth>0) translate([0,0,stand_body_h-symbol_even_depth]) linear_extrude(height=symbol_even_depth+eps) symbol_quadrants(false);
 socket_cut();
}}
// Remove a tiny slab from the rigid body, preserving total assembled height.
// Never apply to separate aligned exports or retained press-fit geometry.
module combined_rigid(is_stand=false){
 difference(){
  if(is_stand) stand_body(true); else body();
  if(!press && color_separation_mm>0)
   translate([-od,-od,-eps]) cube([2*od,2*od,color_separation_mm+eps]);
 }
}
assert(color_separation_mm>=0 && color_separation_mm<=0.05);
module stand(){
 color("gray")translate([0,0,base_height])combined_rigid(true);
 color("steelblue")base();
 if(quadrant_mode!="engraved") for(i=[0:3])
  color(i%2==0?"black":"white") translate([0,0,base_height]) quadrant_insert(i,true);
}
module assembly(){color("orange")translate([0,0,base_height])combined_rigid();color("steelblue")base();}
if(part=="body") translate([0,0,aligned?base_height:0])body();
else if(part=="base")base();
else if(part=="stand_body")translate([0,0,aligned?base_height:0])stand_body();
else if(part=="quadrant_1" || part=="quadrant_2" || part=="quadrant_3" || part=="quadrant_4") {
 i=part=="quadrant_1"?0:part=="quadrant_2"?1:part=="quadrant_3"?2:3;
 assert(quadrant_mode!="engraved","Select an insert mode");
 translate([0,0,aligned?base_height:0]) quadrant_insert(i,false,!aligned);
}
else if(part=="stand")stand();
else if(part=="ballast")assembly();
else if(part=="stand_section")difference(){stand();translate([-od,-od,-eps])cube([2*od,od,stand_height+2*eps]);}
else if(part=="section") difference(){assembly();translate([-od,-od,-eps])cube([2*od,od,ballast_height+2*eps]);}
else {assembly();translate([od+8,0,0])stand();}
