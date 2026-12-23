/*
  Washer Coin Blank Generator v1.7.1
  All physical geometry is calculated in millimeters.
  Use OpenSCAD Customizer (Window > Customizer) to adjust settings.

  Single-export disconnected-shell workflow:
    1. Set output_mode = "Color preview" and dual_color = true.
    2. Set color_separation_mm, starting at 0.005 mm.
    3. F6 render and export STL or 3MF.
    4. In PrusaSlicer, use Split to parts (NOT Split to objects).
    CAUTION: The washer cavity can become a third part after splitting.
    Mark that part as a NEGATIVE VOLUME in PrusaSlicer.

  Exports:
    - "Solid blank" is an uninterrupted cylinder for testing and engraving.
    - "Weighted blank" has an enclosed washer recess for pause-and-insert printing.
    - "Material A" and "Material B" export aligned, disjoint meshes.
    - When splitting a color-preview STL into parts, mark the washer cavity
      shell as a negative volume in PrusaSlicer.
    - "Color preview" shows both materials in F5; with lazy unions, F6
      outputs A and B as separate top-level parts in a single 3MF.

  CAUTION: To insert washers into a weighted blank, pause your printer BEFORE
  it prints the first layer that closes the recess. Check slicer preview.
*/

/* [Output] */
output_mode = "Color preview"; // [Color preview,Weighted blank,Solid blank,Material A,Material B]
blank_type = "Weighted"; // [Weighted,Solid]
dual_color = true;

/* [Units and printer] */
units = "mm"; // [mm,inch]
nozzle_diameter_mm = 0.4;
extrusion_width_mm = 0.45;
layer_height_mm = 0.2;
xy_clearance_mm = 0.2; // Clearance per side for washer OD and central post
z_clearance_mm = 0.2;  // Extra total washer-cavity height

/* [Washers] */
washer_outer_diameter = 25.0;
washer_inner_diameter = 10.0; // 0 = no center post; full cylindrical recess
washer_thickness = 1.5;
washer_quantity = 2;

/* [Coin profile (fixed diameter)] */
// Check exactly ONE of the two profile options.
fixed_diameter = true;
coin_outer_diameter = 32.0; // Physical coin diameter, in chosen units

/* [Coin profile (fixed perimeters)] */
fixed_perimeters = false;
outer_perimeters = 3; // Number of extrusion lines around cavity, per side

/* [Coin thickness (fixed thickness)] */
// Check exactly ONE thickness method. Exact thickness rounds to a whole layer.
fixed_thickness = false;
coin_total_thickness = 6.0;

/* [Coin thickness (cover layers)] */
fixed_cover_layers = true;
bottom_cover_layers = 4;
top_cover_layers = 4;

/* [Dual color - middle] */
// B diameter as percent of coin OD in the space between face color layers.
// 0 = all A, 100 = all B. The washer cavity is subtracted afterward.
color_middle_percent = 70; // [0:1:100]

/* [Dual color - top layers (inside to outside)] */
// T1 is closest to the coin center, T4 is closest to the top face.
// Only enabled layers consume height. For three top layers enable T1,T2,T3.
// Use a contiguous sequence of enabled layers starting at T1.
T1_enabled = true;
T1_B_percent = 0; // [0:1:100]
T2_enabled = true;
T2_B_percent = 0; // [0:1:100]
T3_enabled = true;
T3_B_percent = 100; // [0:1:100]
T4_enabled = false;
T4_B_percent = 100; // [0:1:100]

/* [Dual color - bottom layers (inside to outside)] */
// B1 is closest to the coin center, B4 is closest to the bottom face.
// Enable B1,B2,B3 to color the bottom three layers.
B1_enabled = true;
B1_B_percent = 0; // [0:1:100]
B2_enabled = true;
B2_B_percent = 0; // [0:1:100]
B3_enabled = true;
B3_B_percent = 0; // [0:1:100]
B4_enabled = false;
B4_B_percent = 0; // [0:1:100]

/* [Dual-color export separation] */
// Clearance carved from A around B, in mm; keep B at exact intended size.
// PrusaSlicer: F6 -> single STL -> Split to parts; assign the interior
// negative washer shell as a negative volume, just as in the v1.6 test.
// Smaller than 0.01 may be merged by the slicer or rounding in export.
// Try 0.005 first, then 0.002, 0.001. 0 means no intentional gap.
color_separation_mm = 0.005; // [0:0.001:0.05]

/* [Preview] */
// F5 preview will show a half-coin section so the washer cavity is visible.
// F6 rendering and exports always use the complete uncut coin.
preview_cutaway = true;
preview_show_washers = true; // Display stacked metal washers in F5 preview only
material_a_color = "DimGray";
material_b_color = "Gold";
preview_washer_color = "Silver";
preview_detail = 180; // [48:12:360]

/* [Hidden] */
$fn = preview_detail;
eps = 0.005;
function in_mm(x) = units == "inch" ? x * 25.4 : x;
function snap_up(x,step) = ceil((x - 0.00000001)/step)*step;
function snap_nearest(x,step) = round(x/step)*step;
function near(x,y) = abs(x-y) < 0.00001;

washer_od = in_mm(washer_outer_diameter);
washer_id = in_mm(washer_inner_diameter);
washer_t = in_mm(washer_thickness);
washer_stack_height = washer_t * washer_quantity;

cavity_od = washer_od + 2*xy_clearance_mm;
post_od = washer_id > 0 ? max(0,washer_id-2*xy_clearance_mm) : 0;
coin_od = fixed_perimeters
    ? cavity_od + 2*outer_perimeters*extrusion_width_mm
    : in_mm(coin_outer_diameter);

cavity_height = snap_up(washer_stack_height + z_clearance_mm,layer_height_mm);
bottom_cover_height = bottom_cover_layers*layer_height_mm;
top_cover_height = top_cover_layers*layer_height_mm;
requested_height = in_mm(coin_total_thickness);
coin_height = fixed_thickness
    ? snap_nearest(requested_height,layer_height_mm)
    : bottom_cover_height+cavity_height+top_cover_height;
actual_top_cover_height = coin_height-bottom_cover_height-cavity_height;

top_enabled = [T1_enabled,T2_enabled,T3_enabled,T4_enabled];
top_pct = [T1_B_percent,T2_B_percent,T3_B_percent,T4_B_percent];
bottom_enabled = [B1_enabled,B2_enabled,B3_enabled,B4_enabled];
bottom_pct = [B1_B_percent,B2_B_percent,B3_B_percent,B4_B_percent];
function count_enabled(arr) = len([for (v=arr) if(v) 1]);
// Prefix rule keeps numbering stable and makes Tn/Bn positions unambiguous.
function enabled_prefix(arr) = !arr[1] || arr[0];
function valid_prefix(arr) = enabled_prefix(arr) && (!arr[2] || arr[1]) && (!arr[3] || arr[2]);
num_top_color_layers = count_enabled(top_enabled);
num_bottom_color_layers = count_enabled(bottom_enabled);
color_top_height = num_top_color_layers*layer_height_mm;
color_bottom_height = num_bottom_color_layers*layer_height_mm;
color_middle_height = coin_height-color_top_height-color_bottom_height;
color_top_start = coin_height-color_top_height;
color_middle_start = color_bottom_height;
color_middle_diameter = coin_od*color_middle_percent/100;
// Individual face-layer locations (inside -> outside):
// Top T1 is the LOWEST face-color layer, Tn the highest.
// Bottom B1 is the HIGHEST face-color layer, Bn the lowest.
function top_layer_z(i) = coin_height - num_top_color_layers*layer_height_mm + i*layer_height_mm;
function bottom_layer_z(i) = (num_bottom_color_layers-i-1)*layer_height_mm;

// Layer numbers counted starting at 1, for slicers that pause before a numbered layer.
// A safe physical insertion point is the exact top of the cavity, before bridging begins.
first_roof_layer = round((bottom_cover_height+cavity_height)/layer_height_mm)+1;
last_cavity_layer = first_roof_layer - 1;

// Suggested export filename. OpenSCAD cannot prefill the File > Export dialog.
// No pause is needed for a solid test blank.
function filename_token(s) =
    s == "Color preview" ? "ColorPreview" :
    s == "Weighted blank" ? "WeightedBlank" :
    s == "Solid blank" ? "SolidBlank" :
    s == "Material A" ? "MaterialA" :
    s == "Material B" ? "MaterialB" : s;
export_pause_token = (blank_type == "Solid" || output_mode == "Solid blank")
    ? "NA" : str(first_roof_layer);
suggested_export_filename = str(filename_token(output_mode), "-", blank_type,
                                "-", export_pause_token, ".stl");

assert(layer_height_mm > 0,"Layer height must be positive.");
assert(nozzle_diameter_mm > 0 && extrusion_width_mm > 0,"Nozzle and extrusion widths must be positive.");
assert(xy_clearance_mm >= 0 && z_clearance_mm >= 0,"Clearances must be nonnegative.");
assert(washer_quantity >= 1 && washer_quantity == floor(washer_quantity),"Washer quantity must be a positive integer.");
assert(washer_od > 0 && washer_t > 0,"Washer OD and thickness must be positive.");
assert(washer_id >= 0 && washer_id < washer_od,"Washer ID must be zero or less than OD.");
assert(fixed_diameter != fixed_perimeters,
       "Select EXACTLY ONE coin profile: fixed diameter OR fixed perimeters.");
assert(!fixed_perimeters || (outer_perimeters >= 1 && outer_perimeters == floor(outer_perimeters)),
       "Perimeter count must be a positive integer.");
assert(fixed_thickness != fixed_cover_layers,
       "Select EXACTLY ONE coin thickness: fixed thickness OR cover layers.");
assert(valid_prefix(top_enabled) && valid_prefix(bottom_enabled),
       "Enable color face layers consecutively from T1 or B1 (inside out).");
assert(bottom_cover_layers >= 1 && top_cover_layers >= 1,"Top and bottom covers require at least one layer each.");
assert(coin_od > cavity_od,"Coin OD must be larger than cavity OD.");
assert(actual_top_cover_height >= layer_height_mm - 0.00001,
       "Coin thickness leaves less than one layer over the washers. Increase coin thickness.");
assert(color_bottom_height >= 0 && color_top_height >= 0 && color_middle_height >= -0.00001,
       "Color top + bottom zones exceed coin height.");
assert(color_middle_percent >= 0 && color_middle_percent <= 100 &&
       min(top_pct) >= 0 && max(top_pct) <= 100 &&
       min(bottom_pct) >= 0 && max(bottom_pct) <= 100,
       "Color B percentages must be between 0 and 100.");
assert(color_separation_mm >= 0 && color_separation_mm <= 0.05,
       "Color separation must be within 0..0.05 mm.");


// Paste the single COIN_DEBUG line back when reporting a problem.
// The three B diameters are TOP / MIDDLE / BOTTOM, not identical unless
// the requested percentages produce identical diameters.
echo(str("COIN_DEBUG_V1_7_1 | output=",output_mode,
    " | blank=",blank_type," | dual=",dual_color,
    " | units=",units," | nozzle=",nozzle_diameter_mm,
    " | line=",extrusion_width_mm," | layer=",layer_height_mm,
    " | xy=",xy_clearance_mm," | z=",z_clearance_mm,
    " | washer_od=",washer_outer_diameter," | washer_id=",washer_inner_diameter,
    " | washer_t=",washer_thickness," | qty=",washer_quantity,
    " | fixed_diam=",fixed_diameter," | fixed_perim=",fixed_perimeters,
    " | diameter_input=",coin_outer_diameter," | perimeters=",outer_perimeters,
    " | fixed_thickness=",fixed_thickness," | fixed_covers=",fixed_cover_layers,
    " | height_input=",coin_total_thickness,
    " | bottom_covers=",bottom_cover_layers," | top_covers=",top_cover_layers,
    " | T_enabled=",top_enabled," | T_B_pct=",top_pct,
    " | B_enabled=",bottom_enabled," | B_B_pct=",bottom_pct,
    " | middle_B_pct=",color_middle_percent,
    " | actual_od_mm=",coin_od," | actual_height_mm=",coin_height,
    " | cavity_od_mm=",cavity_od," | cavity_height_mm=",cavity_height,
    " | cover_bottom_mm=",bottom_cover_height,
    " | cover_top_mm=",actual_top_cover_height,
    " | zones_mm_TMB=",color_top_height,"/",color_middle_height,"/",color_bottom_height,
    " | color_gap_mm=",color_separation_mm,
    " | preview_cutaway=",preview_cutaway," | preview_washers=",preview_show_washers,
    " | pause_before_layer=",first_roof_layer));

if (output_mode == "Color preview" && dual_color)
    echo("MULTIMATERIAL EXPORT: With color_separation_mm > 0, try PrusaSlicer Split to parts (not objects) on combined STL. 3MF may still be a single object.");

// Console report appears on every render or export.
echo("ACTIVE COIN PROFILE",fixed_diameter ? "Fixed diameter" : "Fixed perimeters");
echo("ACTIVE THICKNESS",fixed_thickness ? "Fixed thickness" : "Cover layers");
echo("COLOR FACE LAYERS (T/B)",num_top_color_layers,num_bottom_color_layers);
echo("COIN OD (mm)",coin_od);
echo("COIN HEIGHT (mm)",coin_height);
echo("WASHER STACK (mm)",washer_stack_height);
echo("CAVITY OD (mm)",cavity_od);
echo("CAVITY HEIGHT (mm)",cavity_height);
echo("CENTER POST OD (mm; zero means no post)",post_od);
echo("BOTTOM COVER (mm / layers)",bottom_cover_height,bottom_cover_layers);
echo("TOP COVER (mm / layers)",actual_top_cover_height,round(actual_top_cover_height/layer_height_mm));
echo("PAUSE: after layer (1-based)",last_cavity_layer);
echo("PAUSE: before layer (1-based)",first_roof_layer);
echo("PAUSE Z (mm)",bottom_cover_height+cavity_height);
echo("WARNING: Match the actual pause command to your slicer's layer numbering and preview.");
if (fixed_thickness && !near(coin_height,requested_height))
    echo("NOTICE: Coin thickness was rounded to the nearest full layer",coin_height);
if (fixed_diameter && (coin_od-cavity_od)/2 < extrusion_width_mm)
    echo("WARNING: Outer wall is thinner than one extrusion line.");
if (post_od > 0 && post_od < extrusion_width_mm)
    echo("WARNING: Center post may be too narrow to print reliably.");
if (dual_color && (color_middle_percent > 0 && color_middle_percent < 100 ||
    len([for (i=[0:3]) if (top_enabled[i] && top_pct[i]>0 && top_pct[i]<100) 1])>0 ||
    len([for (i=[0:3]) if (bottom_enabled[i] && bottom_pct[i]>0 && bottom_pct[i]<100) 1])>0))
    echo("NOTE: Some layers contain BOTH materials; a simple layer swap cannot print them.");

module full_blank() {
    cylinder(d=coin_od,h=coin_height);
}

module washer_recess() {
    // Cut the washer outer volume; keep an inner post if washer ID > 0.
    translate([0,0,bottom_cover_height])
        difference() {
            cylinder(d=cavity_od,h=cavity_height);
            if (post_od > 0)
                translate([0,0,-eps]) cylinder(d=post_od,h=cavity_height+2*eps);
        }
}

// Actual metal washers, for visualizing occupied space in F5 preview only.
// These are NOT included in any rendered (F6) or exported geometry.
module preview_washer_stack() {
    for (i = [0 : washer_quantity-1]) {
        translate([0,0,bottom_cover_height + i*washer_t])
            difference() {
                cylinder(d=washer_od,h=washer_t);
                if (washer_id > 0)
                    translate([0,0,-eps])
                        cylinder(d=washer_id,h=washer_t+2*eps);
            }
    }
}

module weighted_blank() {
    difference() {
        full_blank();
        washer_recess();
    }
}

module selected_blank() {
    if (blank_type == "Solid") full_blank();
    else weighted_blank();
}

// Build one B envelope from the middle and the individual face layers.
// Each layer is a disk with diameter = coin OD * the chosen B percentage.
// A subtracts a slightly expanded envelope, making a sub-nozzle-size gap.
module b_layer(d,z,extra=0) {
    if (d > 0)
        translate([0,0,z-eps-extra])
            cylinder(d=d + 2*extra + (d >= coin_od-eps ? 2*eps : 0),
                     h=layer_height_mm+2*eps+2*extra);
}
module material_b_envelope(extra=0) {
    union() {
        if (color_middle_percent > 0 && color_middle_height > 0)
            translate([0,0,color_middle_start-eps-extra])
                cylinder(d=color_middle_diameter+2*extra +
                    (color_middle_percent == 100 ? 2*eps : 0),
                    h=color_middle_height+2*eps+2*extra);
        for (i=[0:3]) {
            if (top_enabled[i])
                b_layer(coin_od*top_pct[i]/100,top_layer_z(i),extra);
            if (bottom_enabled[i])
                b_layer(coin_od*bottom_pct[i]/100,bottom_layer_z(i),extra);
        }
    }
}

// The washer cavity is explicitly subtracted from EACH material.
// These are physical solids, not an exported negative cavity mesh.
module material_b() {
    if (dual_color)
        difference() {
            intersection() {
                full_blank();
                material_b_envelope();
            }
            if (blank_type == "Weighted") washer_recess();
        }
}

module material_a() {
    if (dual_color)
        difference() {
            full_blank();
            material_b_envelope(color_separation_mm);
            if (blank_type == "Weighted") washer_recess();
        }
    else selected_blank();
}

// Apply the cut only during interactive F5 preview. $preview is false when
// OpenSCAD renders with F6 or exports an STL, preventing accidental half STLs.
module selected_output() {
    if (output_mode == "Solid blank")
        full_blank();
    else if (output_mode == "Weighted blank")
        weighted_blank();
    else if (output_mode == "Material A")
        material_a();
    else if (output_mode == "Material B")
        material_b();
    else {
        color(material_a_color) material_a();
        if (dual_color) color(material_b_color) material_b();
    }
}

module preview_clipping() {
    if (preview_cutaway)
        // Keep the rear half of the coin, exposing the washer space.
        translate([-coin_od,0,-eps])
            cube([2*coin_od,coin_od,coin_height+2*eps]);
    else
        translate([-coin_od,-coin_od,-eps])
            cube([2*coin_od,2*coin_od,coin_height+2*eps]);
}

module preview_scene() {
    intersection() {
        selected_output();
        preview_clipping();
    }
    if (preview_show_washers && blank_type == "Weighted" &&
        output_mode != "Solid blank")
        color(preview_washer_color)
            intersection() {
                preview_washer_stack();
                preview_clipping();
            }
}

// IMPORTANT: These TWO sibling objects must be called from global scope.
// With experimental lazy unions enabled, 3MF export may retain A and B as
// independently assignable parts, at the same XY/Z coordinates.
// Do not wrap them in union(), intersection(), or one difference().
// The cutaway / preview washers are *never* included in F6 or exports.
if ($preview) {
    preview_scene();
} else if (output_mode == "Color preview") {
    color(material_a_color) material_a();
    if (dual_color) color(material_b_color) material_b();
} else {
    selected_output();
}

// Keep filename as the last ECHO so it is easy to find in the console.
echo(str("SUGGESTED_EXPORT_FILENAME: ", suggested_export_filename));
