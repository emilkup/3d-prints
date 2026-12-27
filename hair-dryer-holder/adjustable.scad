// SPDX-License-Identifier: MIT
// Revision 2, straight gussets. The back plate lies on the print bed. Units in mm.

part = "holder"; // [holder,gauge]
hole_pitch = 50;
seat_diameter = 80;
handle_gap = 52;
seat_width = 10;
seat_wall = 6;
screw_d = 5.2;
head_d = 10.4;
$fn = 192;

cy = 26;
cz = 53;
r = seat_diameter/2;
xc = handle_gap/2+seat_width/2;

module backplate() {
    linear_extrude(7) offset(r=7) square([76,96],center=true);
}
module extrude_x(x0,b) {
    multmatrix([[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(b) children();
}
module cylinder_x(radius,x0,b,y,z) {
    translate([x0,y,z]) rotate([0,90,0]) cylinder(h=b,r=radius);
}
module slot(y,travel,radius,z,h) {
    hull() for(dy=[-travel,travel])
        translate([0,y+dy,z]) cylinder(h=h,r=radius,$fn=96);
}

module holder() {
    assert(hole_pitch>=40 && hole_pitch<=70);
    assert(handle_gap>=46 && handle_gap<=56);
    assert(seat_diameter>=76 && seat_diameter<=84);
    difference() {
        union() {
            backplate();
            for (s=[-1,1]) let(x=s*xc) {
                extrude_x(x-seat_width/2,seat_width)
                    intersection() {
                        translate([cy,cz]) circle(r=r+seat_wall);
                        translate([-74,0]) square([100,120]);
                    }
                // Overlap the backplate and saddle at the lip. Without this
                // web the outer arc just touches the plate along a line.
                extrude_x(x-seat_width/2,seat_width)
                    translate([cy-14,5]) square([14, 10]);
                extrude_x(x-6,12) polygon([[-42,5],[22,5],[-15,90]]);
            }
        }
        cylinder_x(r,-65,130,cy,cz);
        for(a=[[hole_pitch/2,0],[-hole_pitch/2,2]]) {
            slot(a[0],a[1],screw_d/2,-1,9);
            slot(a[0],a[1],head_d/2,4,5);
        }
    }
}

module gauge() {
    // Thin rings match the seat radius and spacing.
    // Handheld fit check only. Never load this gauge.
    multmatrix([[0,0,1,-cz+r+3],[0,1,0,0],[-1,0,0,handle_gap/2+4],[0,0,0,1]])
        union() {
            for(x=[-handle_gap/2-4,handle_gap/2]) extrude_x(x,4)
                intersection() {
                    translate([cy,cz]) difference() {circle(r=r+3);circle(r=r);}
                    translate([-74,0]) square([100,120]);
                }
            translate([-handle_gap/2-4,20,cz-r-3]) cube([handle_gap+8,6,4]);
        }
}

assert(part == "gauge" || part == "holder");
if(part=="gauge") gauge();else holder();
