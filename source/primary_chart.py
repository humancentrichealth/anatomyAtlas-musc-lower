# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Common muscular and fascial boundary for the registered layered teaching assembly."""
from math import cos,pi,sin,exp
import profiles as p

# y, lateral center, anterior center, transverse radius, AP radius (millimetres).
LEVELS=[
 (1001,-44,21,10,13),(984,-42,19,19,20),(961,-36,13,23,22),(944,-14,3,51,30),
 (925,-2,-8,57,39),(906,4,-3,61,60),(878,7,-5,64,66),(850,9,-2,67,75),
 (824,8,2,67,78),(799,5,9,65,79),(765,3,10,62,83),(735,2,11,61,85),
 (705,1,8,64,86),(672,1,7,65,88),(643,0,6,63,85),(610,0,5,60,80),
 (580,0,4,58,74),(551,0,4,55,64),(527,1,3,52,57),(505,2,3,47,51),
 (480,3,2,44,48),(459,4,1,45,47),(435,6,-6,44,52),(412,6,-9,47,55),
 (385,6,-8,50,56),(352,6,-7,49,55),(318,5,-5,46,54),(283,4,-2,44,49),
 (247,5,-1,40,43),(212,5,0,39,37),(179,6,-3,38,37),(145,6,-4,39,36),
 (116,5,-5,41,39),(100,4,-1,43,44),(86,4,11,46,56),
 (72,2,32,48,75),(59,-1,51,52,96),(48,-1,64,54,111),(39,-3,73,55,120),
 (29,-3,78,56,125),(21,-4,80,55,124),(14,-3,77,53,120),(9,-2,66,46,106),
 (5,0,54,37,91),(3,0,44,25,74)]
REGIONAL_RELIEF=[
 (0.18,704,146,.24,7.),(.78,644,130,.22,-5.),(1.16,635,130,.27,10.),
 (2.24,695,140,.22,-6.),(2.88,655,130,.24,10.),(-2.70,653,135,.23,8.),
 (-1.92,661,105,.29,-6.),(-.72,624,95,.22,7.),(.7,893,61,.22,12.),
 (2.8,849,82,.40,14.),(-2.50,853,72,.25,10.),(-1.66,854,60,.24,-7.),
 (.82,367,107,.21,-4.),(.60,327,96,.24,7.),(2.5,369,92,.38,10.),
 (-2.6,355,88,.37,11.),(3.12,366,80,.17,-6.),(1.64,345,90,.24,9.)
]

def exterior(side,n=56):
    rows=[]
    for y,cx,cz,rx,rz in LEVELS:
        points=[]
        for j in range(n):
            angle=2*pi*j/n
            radial=sum(amp*exp(-((y-level)/support)**2)*exp(-(((angle-dir+pi)%(2*pi)-pi)/width)**2)
                       for dir,level,support,width,amp in REGIONAL_RELIEF)
            if y<72:
                front=(cos(angle)+1)/2
                variable_width=.71+.34*front+.13*exp(-((front-.68)/.18)**2)
                lateral=(rx+radial)*sin(angle)*variable_width
                # Toe fan and longer first rays shape the distal boundary.
                toe_lobes=sum(amp*exp(-((sin(angle)-at)/.15)**2) for at,amp in ((-.73,5),(-.33,3),(.03,3),(.35,2),(.68,1)))
                anterior=(rz+radial)*cos(angle)+toe_lobes*max(0.,cos(angle))**3
            else:
                lateral=(rx+radial)*sin(angle)
                anterior=(rz+radial)*cos(angle)
            points.append(p.mul(p.point((cx+lateral,y,cz+anterior),side),.001))
        if side=='right':points.reverse()
        rows.append(points)
    return rows
