"""Back-wall ironwork; materials differ by handling and proximity to the tide."""
from bk_wharf_r import *
import bk_quaylife as dock
def bars(q,x,y,z,h=.93):
    for i in range(5):
        t=(i+.5)*.2
        radius=(.291+.061*sin(pi*t))*h
        q.rod(x,y,z+t*h,radius,.205*h,'664932',34)
        if i in (0,2,4):q.rod(x,y,z+(t+.04*(-1 if i==0 else 1))*h,radius+.014,.056,IRON,32)
    q.rod(x+.087,y-.136,z+h+.012,.043,.044,'563B25',34)
def packets(q,x,y,z,k):
    rng=random.Random(3811+k)
    for j in range(2+k%3):
        xx=x+rng.uniform(-.114,.114);yy=y+rng.uniform(-.084,.084);zz=z+.119+j*.185
        shade=rng.choice(('89765A','A38F6E','9A7D56','745F47'))
        q.block(xx,yy,zz,.943,.766,.162,shade,31)
        for sign in (-1.,1.):
            q.s.sphere(q.p(xx+.442*sign,yy,zz),(.113,.386,.084),shade,31,q.R,low=True)
            q.block(xx+.272*sign,yy,zz,.042,.796,.198,'564535',34)
            q.block(xx,yy+sign*.386,zz+.034,.841,.025,.025,'854734',31)
            q.block(xx,yy+sign*.386,zz+.077,.852,.031,.011,'783D2E',31)
        if j==0:
            q.block(xx+.476,yy+.073,zz+.067,.221,.32,.019,'B6A78C',36)
def reserve(q,x,y,z,index):
    if index%8==2:return
    if index%4==3:
        bars(q,x-.251,y+.193,z,.946)
        bars(q,x+.217,y-.438,z,.864)
    elif index%4==1:packets(q,x,y,z,index)
    else:q.crate(x,y,z,index,1.292,1.4,.971 if index%3 else .819)
def yard(s,m):
    q=Bay(s,m,.0,.0);q.origin=dock.BASE;q.R=dock.R
    b=q.block;l=q.line;r=q.rod
    # Rows in true dock local frame: west end of tally house to cooper's yard.
    for k,(u,v) in enumerate([(-27.74,-9.5),(-9.384,-1.627),(-1.02,15.48),(33.16,44.34)]):
        for x in (u+.16,v-.16):
            r(x,-10.113,2.489,.084,4.936,'584236',32)
            r(x,-10.115,4.693,.179,.323,IRON,32)
            for j in range(3):
                r(x,-10.109,.312+j*1.791,.112,.083,BRASS,39)
                b(x,-10.029,.312+j*1.791,.049,.231,.058,IRON,6)
            l((x,-10.106,.43),(x,-10.558,.142),.083,IRON,32,False)
            b(x,-10.517,.061,.316,.427,.072,'433C35',32)
        for xx in np.arange(u+1.012,v-.4,2.841):
            b(xx,-9.961,2.178,.371,.293,4.471,'674332',35)
            b(xx,-10.05,.371,.491,.389,.533,'514338',37)
            if math.cos(xx*1.07)>.24:continue
            x=xx-.773
            b(x,-9.934,3.519,.85,.082,.749,'202729',6)
            for sign in (-1.,1.):
                b(x+sign*.491,-9.975,3.519,.127,.143,.831,'7E6B54',37)
                b(x,-10.016,3.519+sign*.418,1.07,.269,.131,'725D49',37)
            for j in range(-2,3):b(x+j*.151,-10.105,3.519,.039,.044,.728,BLACK,6)
        b(.5*(u+v),-10.036,4.604,v-u,.374,.203,IRON,32)
        if k%2:
            for i in range(5):l((u+.139,-10.315,.991+.302*i),(v-.299,-10.315,.919+.302*i),.067 if i<3 else .047,IRON,32,False)
        else:
            for x in (u+3.715,v-2.931):
                b(x,-10.418,.184,1.322,.733,.24,DARK)
                bars(q,x,-10.457,.318,.868)
                b(x+.471,-10.456,.678,.354,.415,.728,'765134',34)
    # Slim brick and iron channel below the line of drip heads. No heavy objects in the loading clearance.
    for x in np.arange(-28.32,15.19,.51):
        b(x,-10.779,.061,.502,.261,.087,'624832',35.1)
    # Lead cistern with takeoff opposite the timekeeper's loading hatch.
    for sign in (-1.,1.):
        xx=-23.73+sign*.913
        b(xx,-10.53,1.815,.348,.676,3.443,DARK)
    b(-23.73,-10.819,2.044,2.671,.537,1.802,'3D453D',32)
    for a in (-1.,1.):b(-23.73,-11.109,2.044+.661*a,2.767,.073,.095,'6A5342',32)
    b(-23.73,-11.21,1.173,.186,.436,.215,IRON,32)
    for i in range(4):b(-23.73,-11.309,1.448+i*.385,2.651,.097,.037,BLACK,32)
    for x,d in [(749.,13.54),(754.,15.1),(749.,10.56),(755.,11.59),(763.,9.206)]:
        f=Bay(s,m,x,d)
        for j in range(3):f.crate(j*1.61-1.611,.0,.027,int(x*4)+j)
        f.crate(-1.611,.0,1.169,int(x)+4)
    depot=Bay(s,m,791.,49.05)
    for sign in (-1,1):
        for j in range(11):
            x=sign*1.693;y=j*.911-4.58
            depot.block(x,y,.861,.129,.75,.071,'5E4531',34)
        for j in range(4):bars(depot,sign*1.267,-4.97+j*.442,.81,.8+j*.081)
        # Small local, dim work lamps face into the storage bays, away from the central track.
        for y in (-3.736,2.533):
            x=sign*1.93
            depot.line((x,y,5.542),(x,y,2.937),.027,IRON)
            depot.rod(x,y,2.892,.118,.294,'C88C4E',4)
            depot.rod(x,y,3.066,.242,.094,BLACK)
    for y in (-1.289,2.831):
        for sign in (-1,1):
            x=sign*1.7
            depot.line((x,y,5.77),(sign*3.92,y,4.096),.079,DARK)

