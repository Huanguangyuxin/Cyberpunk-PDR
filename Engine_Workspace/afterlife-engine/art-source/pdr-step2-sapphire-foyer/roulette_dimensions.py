"""Shared physical dimensions and retirement bounds, in ForgeaX metres (Y up)."""
import math

TABLES=((-3.35,1),(-10.25,-1))
TX=-9.55
Y=1.005
DIAL_R=.272

def retired(kind,points):
    for tz,s in TABLES:
        if kind=='SF_Emerald_Felt' and all(abs(y-Y)<.00002 and abs(z-tz)<1.115 for x,y,z in points):
            return True
        if kind in ('SF_Champagne_Bronze','SF_Antique_Bronze','SF_Obsidian_Marble') and all(
                y>.9969 and math.hypot(x-TX,z-(tz-s*.56))<.361 for x,y,z in points):
            return True
    return False

