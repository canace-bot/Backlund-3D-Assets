"""Non-hero Minsk neighbors; new lots replace all three forward lots including yards and outlines."""
from coal import *
import bk_cherwood as old
def keep(p):
    return ~((p[:,0]>-208.965)&(p[:,0]<-179.035)&(p[:,1]>406.25)&(p[:,1]<436.87))
def fixed(s):
    for a,b in zip(s.parts,old.make()[0]):
        if len(b):a.extend(b[keep(b)])
def mesh():
    t=old.mesh().reshape(-1,3,10)
    return t[keep(t.mean(axis=1))].reshape(-1,10)

