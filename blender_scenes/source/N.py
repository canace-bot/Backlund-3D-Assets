"""Close of day on Iron Gate Street. The door draws in the sound of the bar."""
from stage import *
from public_house import tavern,bracket
from lane import paving
from weather import rain
from steam import haze
S.frame_end=168
C.max_bounces=5
C.diffuse_bounces=2
C.transmission_bounces=4
C.transparent_max_bounces=12
C.volume_max_steps=43
C.volume_step_rate=3.49
C.adaptive_min_samples=6
C.adaptive_threshold=.0151
R.motion_blur_shutter=.477
cam=camera(41.89,1.77)
cam.data.shift_y=.036
for f in shutter_frames():
    u=(f-1)/167
    move=u*.439+(1-(1-u)**2.667 if u<1 else 1)*.561
    walk=u*.362+.638*u*u*(3-2*u)
    eye=Vector((-1.725+2.982*move,-.942+1.158*walk,1.303+.053*walk))
    target=Vector((.016+.304*walk,13.452,1.416))
    pull=.5+.5*math.tanh((u-.142)*19.93)
    near=2.28-eye.y
    focus=1/((1-pull)/near+pull/(12.891-eye.y))
    lens(cam,f,eye,target,focus)
environment('courtyard_night',.276,.372)
light('Last light',(-3.936,7.924,8.719),(.296,.481,1),1088,(14.131,6.28),(-1.125,10.171,.096)).visible_glossy=False
light('Slates',(-8.316,12.284,5.37),(.371,.612,1),632,(1.718,4.615),(.764,10.19,1.416)).visible_glossy=False
light('From a bakery',(11.632,8.934,2.786),(1,.486,.188),487,(2.123,1.879),(.11,9.378,1.344)).visible_glossy=False
light('Blue alley',(7.914,14.462,4.137),(.391,.591,1),787,(2.498,3.153),(2.862,9.624,1.87)).visible_glossy=False
tavern()
from portraits import close_cast
close_cast()
# The shops to either side fall into shadow.
from public_house import oak,board,front
for s in (-1,1):
    box('Adjacent shop',(s*7.47,13.735,2.485),(2.459,.853,5.228),oak,.052)
    for i in range(5):
        box('Shutter',(s*(6.362+.326*i),front-.41,1.837),(.304,.064,3.592),board,.013)
    for z in (.449,1.592,3.187,3.714):box('Brace',(s*7.161,front-.473,z),(1.951,.134,.174),oak,.012)
p=(-1.939,2.28,1.768)
bracket(p)
group('05 | The last shower')
paving(592,15.337,2.279,13.729,quay=True)
rain(138,((-8.39,1.84,0),(8.82,12.779,5.889)),p,2297,6.143)
for material_rain in [m for m in D.materials if m.name.startswith('Twilight rain')]:
    nodes=material_rain.node_tree
    power=nodes.nodes.get('Emission').inputs['Strength']
    connect(nodes,power,bias(nodes,power.links[0].from_socket,1.66,.124))
m,t,o=material('November rain')
haze(t,o,.0066,(.476,.571,.713),.186)
box('Fine mist',(0,10.782,2.718),(19.782,14.31,5.901),m)
