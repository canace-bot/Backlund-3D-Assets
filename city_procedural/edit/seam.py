"""Walkable transition stills only; all from one geometry load, never pasted background."""
from visits import *
from social import matched
import bk_station as station
from bk_quaylife import site as q
def choices():
    def eye(x,y,z,a,b,h,t,f=.89):return walk(x,y,z,(a,b,h),t=t,fl=f)
    return [
        ('north rear gates | street seam',eye(-332.,397.,0.,-357.,403.,5.3,27.335)),
        ('west to rooming | street seam',eye(-305.,397.,0.,-225.,410.,12.11,27.335)),
        ('rooming to east | street seam',eye(85.,391.97,0.,142.,393.,8.78,49.35)),
        ('east to west | street seam',eye(125.,392.,0.,80.,397.,8.78,49.35)),
        ('roof seam | middle turn',Visit((-328.,341.,62.),(-201.,446.,7.4),27.35,1.18)),
        ('roof seam | rear coal lane',Visit((-182.,390.,48.),(-199.,440.,5.),27.3,1.02)),
        ('roof seam | high to rented',Visit((-270.,511.,100.),(-307.,354.,21.),27.4,.96)),
        ('roof seam | both streets',Visit((-160.,42.,261.),(-167.,344.,17.),27.35,.96)),
        ('station to bridge',eye(110.,-84.,0.,110.,26.,8.,12.07)),
        ('bridge | across the city',eye(110.,-24.,4.,55.,18.,7.91,12.07)),
        ('landing | towpath',eye(110.,69.,2.,154.,63.,2.83,12.07)),
        ('station | carriage',walk(*station.site(220.03,20.74,11.3),station.site(219.913,6.55,13.04),t=9.19,fl=.824,id=3)),
    ]
if __name__=='__main__':survey_proof('seamA',choices(),n=656,cols=3)

