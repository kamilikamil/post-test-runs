#!/bin/bash
# Great-circle distance (haversine, R = 6371 km) from Dubai to each Hetzner speed-test city,
# and the round-trip floor at 4.9 microseconds per km of fiber (AWS).
# City coordinates: city centres, rounded; Hetzner names the city of each site.
awk 'function rad(d){return d*3.141592653589793/180}
BEGIN{lat0=25.2048; lon0=55.2708}
{dl=rad($2-lat0); dn=rad($3-lon0); a=sin(dl/2)^2+cos(rad(lat0))*cos(rad($2))*sin(dn/2)^2; d=2*6371*atan2(sqrt(a),sqrt(1-a));
 printf "%-5s %-24s %6.0f km  floor RTT %5.1f ms\n",$1,$4,d,2*d*0.0049}' <<'X'
dxb 25.2048 55.2708 Dubai
sin 1.3521 103.8198 Singapore
fsn1 50.4833 12.3667 Falkenstein,Germany
ash 39.0438 -77.4874 Ashburn,Virginia
hil 45.5229 -122.9898 Hillsboro,Oregon
X
