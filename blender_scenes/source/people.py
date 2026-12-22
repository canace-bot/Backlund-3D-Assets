"""Repertory company. +X is forward. All lengths are in metres before costume fitting."""
from stage import *

@lru_cache(None)
def cloth(c):
    m=plain('Cloth '+c,c,.826)
    t=m.node_tree
    b=shader(m)
    b.inputs['Sheen Weight'].default_value=.052
    wool=noise(t,coord(t),187,3)
    dye=noise(t,coord(t),9,4,.66)
    connect(t,b.inputs['Base Color'],vec(t,'SCALE',linear(c),bias(t,add(t,wool,dye),1.04,.062)))
    weave=photo(t,ph/'quatrefoil_jacquard_fabric'/'Displacement.jpg',vec(t,'SCALE',coord(t),1.528),False)
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,add(t,wool,dye),mul(t,weave,.843)),Distance=.0029,Strength=.71).outputs[0])
    return m

def cut(name,profile,mat,parent,fold=0,n=40):
    # Elliptical sections. The vertical folds run out as they enter a dart.
    a=np.arange(n)*tau/n
    z,x,rx,ry=np.array(profile).T[:,:,None]
    u=(z-z.min())/(z.max()-z.min())
    q=a+.032*np.sin(3*a+2.1*u)+.047*u
    dr=fold*(1-u)**1.33*(np.cos(14*q)+.543*np.cos(9*q-1.84)+.132*np.sin(27*q))
    pos=np.stack((x+(rx+dr)*np.cos(a),(ry+dr)*np.sin(a),z+dr*.237),axis=-1)
    i=np.arange(n*(len(z)-1))
    j=i+1-n*((i+1)%n==0)
    if fold:
        gather=fold*.575*np.sin(u*31+np.cos(a*3+u*6.3)*1.49)*np.cos(5*a+.31*u)
        pos[:,:,0]+=gather*np.cos(a)
        pos[:,:,1]+=gather*np.sin(a)
        pos[:,:,2]+=.009*np.cos(5*a+u*2.)*(1-u)
    return mesh(name,pos.reshape(-1,3),np.stack((i,j,j+n,i+n),axis=1),mat,parent,smooth=True)

def parasol(parent,cover,stick,rim):
    hub=obj('Crook',parent=parent)
    rod('Ebony',[(-.083+.041*(1-cos(a)),0,-.042-.041*sin(a)) for a in np.linspace(.13,pi,15)]+[(0,0,1.052)],.009,stick,hub)
    cylinder('Ferrule',(0,0,1.061),.007,.099,rim,hub,18)
    n=10
    def panel(a,u):
        k=sin(pi*((a*n/tau)%1))**2
        r=.652*(1-.041*k)*u
        return (r*cos(a),r*sin(a),1.026-.111*u-.184*u**2.48-.042*u*k)
    v=[panel(a,u) for u in np.linspace(0,1,11) for a in np.linspace(0,tau,121)]
    mesh('Gored silk',v,grid(121,11),cover,hub,smooth=True)
    for i in range(n):
        a=tau*i/n
        rod('Rib',[panel(a,u) for u in np.linspace(0,1,11)],.0037,stick,hub)
        rod('Stretcher',[(0,0,.658),panel(a,.59)],.0028,rim,hub)
        cylinder('Tip',panel(a,1),.006,.021,rim,hub,10)
    rod('Piping',[panel(a,1) for a in np.linspace(0,tau,121)],.0042,cover,hub)
    return hub

@lru_cache(None)
def take(label):
    with np.load(assets/'motion'/(label+'.npz')) as a:
        return {k:a[k] for k in a.files}

def sample(track,phase):
    x=(phase%1)*len(track)
    i=int(x)
    return track[i]+(track[(i+1)%len(track)]-track[i])*(x-i)

def walker(name,p,heading,speed,phase,*,height=1.74,coat='252627',trim='19191c',
           skirt=None,hat='tall',umbrella=None,glance=.19,load=False,work=False,push=False,stoop=0,gait='07_01',offer=False,seat=None):
    k=height/1.74
    base=obj(name,p=p)
    base.scale=(k,)*3
    base.rotation_euler.z=heading
    root=obj('Travel',parent=base)
    body=obj('Waist',parent=root)
    face=obj('Gaze',parent=body,p=(.018,0,.562))
    jacket=cloth(coat)
    accent=cloth(trim)
    trousers=cloth('272628' if hat!='cap' or offer=='gate' else '403932')
    boot=plain('Boot leather','211a15',.355,.038,.19)
    skin=plain('Skin','986550' if not skirt else 'b37d65',.624)
    hair=plain('Hair','2a1b14' if not skirt else '3a2218',.442)
    gilt=plain('Pin','b2834f',.34,.776)
    shirt=cloth('d0be9d' if hat!='cap' else '857457')
    dark=cloth('16141a')
    if skirt:
        outer=cloth(skirt)
        gown=cut('Box pleats',[(.053,-.073,.408,.323),(.071,-.071,.407,.322),(.149,-.076,.383,.304),
            (.31,-.077,.354,.262),(.547,-.079,.31,.218),(.753,-.091,.247,.192),
            (.833,-.067,.216,.188),(.941,-.027,.169,.162),(1.036,0,.116,.135)],outer,root,.026,84)
        gown.data.materials.append(accent)
        for poly in list(gown.data.polygons)[:84]:poly.material_index=1
        for v in gown.data.vertices:
            x,y,z=v.co
            v.co.z+=max(0,1-z/.332)*(.018+.042*max(0,x+.037))
        gown.shape_key_add(name='Hem')
        fabric=[]
        # The waist follows the pelvis. Wet wool at the hem follows later.
        for i in range(3):
            shape=gown.shape_key_add(name='Waist following',from_mix=False)
            shape.slider_min=-1
            for v in shape.data:
                v.co[i]+=.056*min(1,max(0,(v.co.z-.09)/.761))
            fabric.append(shape)
        steps=[]
        for side in (-1,1):
            shape=gown.shape_key_add(name='Sweep',from_mix=False)
            for v in shape.data:
                x,y,z=v.co
                hem=max(0,1-z/.7)**1.72
                h=hem*max(0,.55+side*y*1.43)*max(.05,.42+x*2.1)
                v.co+=Vector((h*.178-hem*.046,side*hem*.059,h*.033+hem*.009*cos(31*y)))
            steps.append(shape)
        cut('Basque',[(-.158,-.069,.247,.208),(-.138,-.065,.242,.202),(-.021,-.021,.167,.166),
            (.081,0,.121,.14),(.151,0,.108,.134),(.27,.015,.134,.157),(.364,.029,.142,.174),
            (.432,.012,.127,.187),(.485,0,.091,.184),(.527,.012,.062,.07)],jacket,body,.012)
        cut('Sash',[(.089,0,.125,.146),(.146,0,.118,.141)],accent,body)
        ribbons=[]
        for s in (() if work else (-1,1)):
            rod('Bow',[(-.14-.04*cos(a),s*.087*(1+.81*sin(a)),.097+.029*sin(a*2)) for a in np.linspace(0,tau,28)],.023,accent,body,True)
            tail=rod('Ribbon',[(-.138-.28*u,.076*s+.034*sin(7*u),.097-.433*u) for u in np.linspace(0,1,13)],.017,accent,body)
            tail.shape_key_add(name='Tied')
            ribbon=tail.shape_key_add(name='Trailing end')
            ribbon.slider_min=-1
            for i,v in enumerate(ribbon.data):
                q=(i/12)**1.574
                v.co.x-=.043*q
                v.co.y+=.052*s*q
                v.co.z+=.035*q
            ribbons.append(ribbon)
        mantle=cut('Mantle',[(.291,0,.192,.328),(.302,0,.19,.322),(.42,.012,.144,.293),(.493,.008,.116,.237),
            (.539,.009,.095,.123),(.568,.012,.072,.079)],jacket,body,.011,60)
        mantle.data.materials.append(accent)
        for v in mantle.data.vertices:
            x,y,z=v.co
            v.co.z+=min(0,x)*max(0,.49-z)*1.736
        for poly in list(mantle.data.polygons)[:60]:poly.material_index=1
        if work:
            # An older wool wrap fastened at the front, the back cut to a point.
            wrap=cut('Shawl',[(-.036,-.031,.259,.367),(-.018,-.029,.25,.364),(.169,-.023,.237,.351),
                            (.323,.002,.219,.337),(.451,.003,.157,.295),(.525,.009,.111,.19),(.591,0,.082,.111)],jacket,body,.015,76)
            for v in wrap.data.vertices:
                x,y,z=v.co
                v.co.z+=max(0,.311-z)*min(1,(abs(y)+max(0,x))*1.975)
            wrap.data.materials.append(accent)
            for q in list(wrap.data.polygons)[:76]:q.material_index=1
            for i in range(61):
                a=tau*i/61
                x,y,z=wrap.data.vertices[round(76*i/61)].co
                rod('Fringe',[(x,y,z),(x-.014,y+.007*sin(a),z-.048-.009*sin(a*4.42))],.0031,accent,body)
        else:
            for s in (-1,1):
                rod('Mantle piping',[(-.151,.054*s,.301),(-.132,.064*s,.409),(-.094,.051*s,.498),(-.061,.029*s,.55)],.0061,accent,body)
            cylinder('Brooch',(-.177,0,.285),.021,.017,gilt,body,24,(0,pi/2,0))
            for s in (-1,1):
                rod('Ruffle',[(-.149-.026*cos(a),s*(.112+.069*sin(a)),.104+.049*cos(2*a)) for a in np.linspace(0,tau,27)],.017,jacket,body,True)

    else:
        hem=-.293 if offer=='gate' else -.104 if seat else (-.146-.025*cos(phase*13.2)) if work else -.119 if hat=='cap' else -.369
        frock=cut('Frock',[(hem,-.028,.191 if work else .209,.224 if work else .253),(hem+.041,-.032,.188 if work else .207,.221 if work else .246),(-.058,-.024,.177,.221),
            (.074,.001,.14,.185),(.193,.009,.152,.19),(.357,.017,.156,.204),(.435,.006,.142,.235),
            (.495,0,.114,.211),(.524,.004,.084,.138),(.533,.009,.076,.084)],jacket,body,.016,60)
        for v in frock.data.vertices:
            x,y,z=v.co
            folds=.0081*sin(82*z+5*sin(y*26)-x*5.1)*exp(-((z-.178)*6.7)**2)
            v.co.x+=folds*x/.184
            if v.co.z<0:v.co.x-=max(0,-v.co.z-.033)*.086
        frock.shape_key_add(name='Cloth')
        vent=frock.shape_key_add(name='Coat tails')
        vent.slider_min=-1
        for v in vent.data:
            x,y,z=v.co
            l=max(0,z/hem)**1.824
            v.co+=Vector((-.019*l,l*(.031+.052*x),.021*l*sin(18*y)))
        if work:
            cut('Old scarf',[(.423,.011,.147,.217),(.451,.008,.161,.208),(.493,.014,.137,.174),(.566,.009,.116,.136),
                (.603,.014,.102,.11)],accent,body,.021,48)
            if push:
                for s in (-1,1):
                    rod('Braces',[(-.178,.126*s,-.027),(-.139,.051*s,.168),(-.154,0,.293),(-.116,.12*s,.461),(-.008,.166*s,.51),(.136,.129*s,.41),(.151,.108*s,.207),(.13,.113*s,.04)],.021,boot,body)
                cut('Cinch',[(-.021,-.021,.181,.221),(.039,-.014,.17,.209)],boot,body)
        else:
            shoulder_patch=cut('Shoulder yoke',[(.37,-.007,.154,.221),(.409,-.003,.157,.243),(.449,0,.142,.251),
                (.483,0,.127,.229),(.501,0,.113,.196),(.521,.006,.092,.137)],jacket,body,.004,48)
            for v in shoulder_patch.data.vertices:
                x,y,z=v.co
                v.co.z-=max(0,-x)*max(0,.462-z)*1.84
        rod('Back seam',[(-.248,0,hem),(-.208,0,-.073),(-.144,0,.084),(-.145,0,.336),(-.106,0,.49)],.004,accent,body)
        cut('Back belt',[(.056,0,.152,.196),(.095,0,.149,.195)],jacket,body)
        for s in (-1,1):
            cylinder('Button',(-.134,.094*s,.074),.012,.011,boot,body,16,(0,pi/2,0))
            mesh('Lapel',[(.183,0,.272),(.132,s*.179,.414),(.126,s*.113,.443),(.065,s*.155,.497),(.083,.058*s,.524)],[(0,1,2,3,4)],accent,body)
        for s in (-1,1):
            rod('Waist seam',[(-.114,.114*s,.048),(-.121,.102*s,.165),(-.127,.108*s,.285),(-.117,.139*s,.431)],.0042,jacket,body)
        for j in range(4):
            cylinder('Horn',(.158+.009*j,-.023,j*.053+.123),.009,.007,boot,body,16,(0,pi/2,0))
    if seat=='box' or offer in ('gate','overcoat'):
        collar=cut('Driving cape',[(.169,-.041,.309,.355),(.186,-.043,.302,.349),(.319,-.011,.238,.337),(.432,-.006,.191,.297),
            (.5,.002,.159,.257),(.533,0,.138,.169),(.594,.002,.108,.143),(.618,-.01,.108,.131)],jacket,body,.022,68)
        for v in collar.data.vertices:
            x,y,z=v.co
            v.co.z+=max(.364-z,0)*min(1.24,max(-.361,3.812*x+.174))
        if offer=='gate':
            for v in collar.data.vertices:
                v.co.z+=min(.198,max(0,(.42-v.co.z)*(.646+v.co.x)))
        if offer=='overcoat':
            for v in collar.data.vertices:
                v.co.x*=.872
                v.co.z+=min(.124,max(0,(.369-v.co.z)*.529))
        collar.data.materials.append(accent)
        for q in list(collar.data.polygons)[:68]:q.material_index=1
    cylinder('Shirt band',(.017,0,.555),.073,.092,shirt,body,28)
    cut('Standing collar',[(.479,0,.126,.19),(.517,0,.105,.135),(.571,.009,.086,.096),(.579,.012,.084,.093)],accent,body)
    head=cut('Profile',[(.008,.031,.046,.043),(.029,.048,.057,.057),(.077,.019,.084,.074),(.123,.019,.091,.078),
        (.176,.011,.088,.078),(.218,0,.067,.053),(.246,0,.025,.023)],skin,face)
    cut('Bridge',[(.073,.106,.011,.013),(.086,.116,.017,.016),(.132,.099,.008,.008)],skin,face,n=12)
    # Model the eye sockets and cheeks in silhouette. Shade stays under the brim.
    for v in head.data.vertices:
        x,y,z=v.co
        if x>.069 and abs(z-.123)<.01:
            v.co.x-=.012*exp(-((abs(y)-.033)/.027)**2)
    head.modifiers.new('Cheek planes','SUBSURF').render_levels=1
    lip=plain('Lip','754339' if not skirt else '8c4943',.684)
    for s in (-1,1):
        rod('Temple',[(.102,.012*s,.126),(.101,.026*s,.131),(.093,.044*s,.13),(.081,.057*s,.126)],.0042,hair,face)
        rod('Eyelid',[(.098,.02*s,.111),(.094,.031*s,.114),(.087,.046*s,.111)],.0032,hair,face)
        rod('Lips',[(.103,0,.054),(.101,.008*s,.056),(.096,.022*s,.052)],.0031,lip,face)
        if not skirt and (hat=='bowler' or phase>.292):
            rod('Moustache',[(.107,.004*s,.069),(.104,.016*s,.066),(.095,.029*s,.061),(.083,.043*s,.05)],.009,hair,face)
            rod('Whiskers',[(.032,.073*s,.104),(.041,.069*s,.081),(.053,.061*s,.053),(.074,.042*s,.028)],.012,hair,face)
    if (hat=='bowler' or seat=='box') and not skirt:
        cut('Chin beard',[(-.017,.067,.024,.026),(.007,.062,.038,.047),(.042,.058,.049,.057),(.062,.059,.036,.043)],hair,face,.004)
    cut('Nape',[(.041,-.049,.042,.048),(.081,-.037,.061,.083),(.129,-.025,.083,.086),(.18,-.007,.107,.094),
        (.215,0,.089,.083),(.238,-.007,.058,.052),(.25,0,.004,.004)],hair,face)
    for j in range(13):
        a=tau*(.267+.459*j/12)
        lock=rod('Nape locks',[(-.019+.083*cos(a+.071*sin(8*u)),.081*sin(a+.083*cos(9*u)),.143-u*(.091+.012*cos(j*2))) for u in np.linspace(0,1,10)],.007,hair,face)
        if name=='In the nave':
            for i,pt in enumerate(lock.data.splines[0].points):
                pt.radius=1.07-(i/9)**3
    for s in (-1,1):
        cylinder('Ear',(.006,.078*s,.095),.017,.039,skin,face,16,lip=.007)
        for j in range(3):
            rod('Lock',[(.018+.009*j+.01*sin(11*u-j),s*(.071+.01*cos(u*6)+.004*j),.164-.082*u) for u in np.linspace(0,1,13)],.006,hair,face)
    crown=obj('Hat',p=(.008,0,.164),parent=face)
    crown.rotation_euler=(.045 if skirt else 0,.119 if hat=='cap' else .139 if seat=='box' else .075,.027)
    if hat=='veil':
        hood=cut('Chapel veil',[(-.416,-.192,.133,.277),(-.385,-.187,.132,.269),(-.196,-.116,.168,.226),
            (-.036,-.073,.157,.143),(.109,-.009,.138,.126),(.181,.003,.139,.116),
            (.244,.007,.108,.09),(.274,.014,.053,.047),(.28,.011,.001,.001)],accent,face,.012,72)
        for v in hood.data.vertices:
            x,y,z=v.co
            v.co.z+=(.16-z)*max(0,min(1,(x+.108)*4.677))*max(0,min(1,(.124-z)*4.89))
        hood.data.materials.append(jacket)
        for p in list(hood.data.polygons)[:72]:p.material_index=1
        hood.modifiers.new('Veil folds','SUBSURF').render_levels=2
        for h in (0,.016):
            hemline=[(q.co.x-.002,q.co.y,q.co.z+h) for q in list(hood.data.vertices)[:72]]
            rod('Stitching',hemline,.0033,jacket,face,True)
        # The warps run down from the parting over the back of the head.
        for j in range(24):
            a=1.713+j*.121
            strand=[]
            for h,x,rx,ry in [(.248,.012,.107,.089),(.176,.003,.142,.119),(.099,-.011,.138,.128),
                    (-.033,-.074,.162,.143),(-.19,-.117,.171,.226),(-.391,-.19,.135,.271)]:
                angle=a+.023*sin(h*15+a*9)
                strand.append((x+rx*cos(angle),ry*sin(angle),h))
            thread=rod('Fine braid',strand,.0021,accent,face)
            thread.data.splines[0].type='NURBS'
            thread.data.splines[0].use_endpoint_u=True
    elif hat in ('bare','in hand'):
        cut('Swept hair',[(.146,-.019,.094,.086),(.189,-.009,.108,.091),(.241,-.003,.074,.067),(.263,-.009,.006,.007)],hair,face,.005,44)
    elif skirt:
        for j in range(6):
            cylinder('Twist',(-.111,0,.064+j*.011),.053+.004*j,.017,hair,face,26,(0,-.27,.38*j),.006)
        if hat=='bonnet':
            cut('Linen',[(.056,-.061,.061,.076),(.138,-.049,.126,.107),(.195,-.023,.143,.127),(.242,-.032,.102,.091),(.267,-.031,.009,.009)],accent,face,.009)
        else:
            revolve('Velvet',ZERO,[(0,-.011),(.119,-.011),(.187,0),(.213,.014),(.207,.021),(.184,.012),(.114,.005),(.111,.076),(.104,.094),(.084,.11),(0,.11)],accent,crown,56)
            cylinder('Ribbon',(0,0,.031),.116,.039,jacket,crown,48)
            for i in range(6):
                rod('Trimming',[(-.075-.086*sin(a)**2,.076+.048*cos(a),.056+.042*sin(a+.67*i)) for a in np.linspace(0,tau,29)],.016,jacket,crown,True)
            for i in range(5):
                rod('Quill',[(-.092-.141*u,.097-.033*u,.082+.183*u*(1-.43*u)-i*.015*u) for u in np.linspace(0,1,13)],.005,accent,crown)
            cylinder('Hatpin',(-.064,.108,.067),.022,.012,gilt,crown,24,(pi/2,0,0))
    elif hat=='cap':
        cut('Cloth flat cap',[(-.022,0,.099,.091),(.01,.011,.129,.106),(.042,.011,.128,.099),(.081,-.029,.05,.057),(.085,-.037,.01,.009)],accent,crown)
        cylinder('Peak',(.083,0,.002),.081,.012,boot,crown,36)
        if work:crown.scale=(1.086,1.061,1.103)
    else:
        profile=[(0,-.005),(.106,-.005),(.151,.003),(.157,.012),(.149,.015),(.111,.007)]
        profile+=[(.107,.071),(.114,.147),(.112,.158),(0,.158)] if hat=='tall' else [(.108,.035),(.098,.072),(.081,.096),(.054,.109),(.027,.115),(0,.116)]
        revolve('Beaver',ZERO,profile,dark,crown,52).scale.y=.891
        cylinder('Hatband',(0,0,.027),.113,.032,boot,crown).scale.y=.892
    if load:
        parcel=obj('Parcel',parent=body,p=(.327,0,.225))
        box('Parcel',ZERO,(.307,.424,.248),cloth('9b7650'),.012,parcel)
        for s in (-1,1):box('Twine',(0,s*.113,0),(.31,.006,.252),shirt,.002,parcel)

    limbs=[]
    prop=parasol(root,cloth(umbrella),boot,gilt) if umbrella else None
    for s in (-1,1):
        leg=[]
        arm=[]
        for parts,title,mat,ra,rb in [(leg,'Trousers',trousers,.105,.076),(leg,'Turn-up',trousers,.074,.072),
                (arm,'Sleeve',jacket,.081,.061),(arm,'Cuff',jacket,.062,.05)]:
            part=revolve(title,ZERO,[(0,-1.067),(rb*.91,-1.02),(rb,-.988),(rb,-.931),(rb*1.045,-.91),
                (rb*.974,-.864),(rb*1.053,-.69),((rb+ra)*.574,-.449),(ra*1.028,-.163),(ra,-.054),
                (.954*ra,.054),(.711*ra,.126),(0,.148)],mat,root,20)
            for v in part.data.vertices:
                x,y,z=v.co
                a=atan2(y,x)
                scale=1+.044*cos(43*z+1.805*sin(3*a+7*z))+.021*cos(21*z+5*a)
                v.co.x*=scale
                v.co.y*=scale
            if hat=='in hand' and title=='Sleeve':
                for v in part.data.vertices:
                    if v.co.z>-.163:v.co.z=.74*v.co.z-.04
            if title=='Turn-up':
                for v in part.data.vertices:
                    x,y,z=v.co
                    radial=.977+.057*sin(25*z+3*atan2(y,x))*exp(-((z+.821)*4.1)**2)
                    v.co.x*=radial
                    v.co.y*=radial
            if title=='Cuff':
                cylinder('Cuff braid',(0,0,-.898),.0552,.045,accent,part,28)
                for j in range(3):
                    cylinder('Sleeve button',(-.017,.053*s,-.865+j*.078),.0062,.01,boot,part,14,(pi/2,0,0))
            if skirt and parts is leg:
                if len(leg)==0:part.hide_render=True
                else:
                    for v in part.data.vertices:
                        if v.co.z>-.61:v.co.z=-.61
            part.rotation_mode='QUATERNION'
            parts.append(part)
        shoe=obj('Step',parent=root)
        cut('Oxford',[(-.072,.052,.134,.053),(-.053,.052,.136,.055),(-.026,.037,.119,.054),
            (-.006,.009,.087,.052),(.016,-.009,.056,.045),(.048,-.011,.037,.032)],boot,shoe,n=28)
        if name in ('In the nave','Door attendant','Iron Gate customer','Newsboy','Tally clerk','Hansom driver'):
            # The camera sees the tread during toe-off. Keep both contact pivots at -91 mm.
            edge=plain('Leather welt','4c3024',.62)
            heel=[(-.077,0),(-.074,.021),(-.062,.037),(-.045,.046),(-.019,.046),(.004,.042)]
            fore=[(.031,.044),(.064,.052),(.102,.058),(.132,.054),(.155,.047),(.172,.034),(.181,.02),(.184,0)]
            for label,path,z0,z1,material in [('Stacked heel',heel,-.091,-.074,boot),
                    ('Waist of sole',heel+fore,-.078,-.064,edge),('Outsole',fore,-.091,-.074,boot)]:
                border=path+[(x,-y) for x,y in path[::-1] if y>0]
                n=len(border)
                verts=[(x,y+.004*s*sin(17*x),z) for z in (z0,z1) for x,y in border]
                faces=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
                bevel(mesh(label,verts,faces+[tuple(range(n)),tuple(reversed(range(n,2*n)))],material,shoe),.0026)
            rod('Counter seam',[(-.081,0,-.064),(-.085,0,-.05),(-.083,0,-.024),(-.078,0,.011)],.002,edge,shoe)
        else:
            box('Heel',(-.036,0,-.078),(.087,.095,.027),boot,.008,shoe)
            box('Sole',(.066,0,-.078),(.241,.102,.022),boot,.01,shoe)
        glove=obj('Hand',parent=root)
        glove.rotation_mode='QUATERNION'
        cut('Glove',[(-.121,0,.008,.011),(-.111,.001,.032,.023),(-.067,0,.041,.028),(-.032,.004,.042,.027),
            (.009,.002,.036,.032),(.039,0,.03,.029)],boot if umbrella or hat!='cap' or offer=='gate' else skin,glove,n=18)
        for j in range(4):
            x=.026-j*.017
            l=.111+.018*sin(j*.97)
            rod('Finger',[(x,0,-.071),(x,-.009*s,-l),(x,-.021*s,-l-.009),(x,-.029*s,-l+.006)],.009,boot if umbrella or hat!='cap' or offer=='gate' else skin,glove)
        cylinder('Thumb',(.032,-.023*s,-.045),.016,.059,boot if hat!='cap' or offer=='gate' else skin,glove,12,(0,.361,0))
        limbs.append((leg,arm,shoe,glove))
        if hat=='in hand' and s<0:
            brim=obj('Felt hat',parent=glove,p=(.013,-.036,-.263))
            brim.rotation_euler=(pi/2-.278,-.066,-.128)
            revolve('Beaver',ZERO,[(0,-.005),(.124,-.005),(.157,.002),(.169,.014),(.138,.027),
                (.107,.009),(.106,.067),(.116,.141),(.108,.155),(0,.156)],dark,brim,56).scale.y=1.069
            cylinder('Ribbon',(0,0,.033),.109,.036,boot,brim,48).scale.y=1.068

    def solve(pair,a,b,reach,bend):
        d=b-a
        pole=Vector((-d.z,0,d.x)).normalized()
        gap=reach**2-d.length_squared*.25
        # A soft end to the knee extension keeps the knee moving through toe-off.
        joint=(a+b)*.5+pole*(bend*sqrt(.00012+.5*(gap+sqrt(gap*gap+.0058**2))))
        if offer=='gate' and bend<0:
            joint=hip+orientation@Vector((.137,.225*s,.143+.022*s))
        for segment,start,stop in zip(pair,(a,joint),(joint,b)):
            z=(start-stop).normalized()
            x=Vector((0,1,0)).cross(z).normalized()
            rot=Matrix((x,z.cross(x),z)).transposed().to_quaternion()
            key(segment,'location',start,f)
            key(segment,'rotation_quaternion',rot,f)
            key(segment,'scale',(1,1,(start-stop).length),f)
    if push:barrow=obj('Barrow',parent=root)
    walking=bool(speed)
    if offer=='lever':
        grips=[]
        for s in (-1,1):
            pivot=obj('Steam lever',p=(.419,s*.178,.563),parent=base)
            cylinder('Lever',(.419,s*.178,.279),.042,.586,gilt,base,16)
            cylinder('Gate',(.419,s*.178,.563),.088,.107,boot,base,26,(pi/2,0,0))
            cylinder('Rod',(0,0,.291),.023,.591,gilt,pivot,16)
            cylinder('Knob',(0,0,.591),.042,.12,boot,pivot,18)
            grips.append(pivot)
    step_length=min(1.339,.762+.425*speed/k)*(.89 if skirt else .953 if push else 1)
    style=take(gait)
    # The plate and the load travel steadily. A person's pelvis leads and follows each step.
    side_phase=float(style['phase'])
    offset=(phase*7.3)%tau
    for f in shutter_frames():
        t=(f-1)/24
        dist=speed/k*(t+.027*sin(t*1.72+phase)-.027*sin(phase))
        u=phase+dist/step_length
        key(root,'location',(dist,0,0),f)
        breath=sin(t*1.781+offset)+.32*sin(2.43*t+phase)
        look=.5+.5*math.tanh((t-1.534-.66*phase)*2.43)
        look-=.5+.5*math.tanh((t-3.931-.75*phase)*1.77)
        if walking:
            w=sample(style['body'],u)
            if push:
                load_pose=sample(take('81_05')['body'],u)
                w[1:8]=w[1:8]*.695+load_pose[1:8]*.305
            travel,shift,rise,roll,tilt,twist,nod,h_yaw,h_roll=w[:9]
            hip=Vector((.736*travel,.83*shift,.948+rise-.011*bool(push)))
            twist*=.59 if push or load else 1.
        else:
            hold=sin(.819*t+offset)
            hip=Vector((.009*breath,.031*hold,.943+.003*breath))
            roll,tilt,twist,nod,h_yaw,h_roll=(.016*hold,.005*breath,.051*hold,.017*breath,0,-.039*hold)
            if seat:
                hip=Vector((.004*breath,.008*hold,.002*breath))
                h_roll*=.21
                if seat=='box':
                    tilt+=.027*sin(17.46*t+.51)+.064*look+.023*sin(3.67*t)
                    nod+=.013*cos(17.46*t)
                elif seat=='pew':
                    prayer=.5+.5*math.tanh((t-.47-4.369*phase)*1.893)
                    tilt+=.03+.137*prayer
                    nod+=.163+.401*prayer
                    twist*=.34
        if offer=='gate':
            hip.x-=.027
            hip.y+=.019
            nod+=.109+.018*look+.148*exp(-((t-3.219)/.447)**2)
            twist-=.108*look
        if offer=='overcoat':nod+=.133*exp(-((t-3.51)/.338)**2)
        if offer in ('signal','line','lever','watch'):
            heave=.5+.5*math.tanh(1.13*(t-3.624))
            nod+=(.028 if offer=='lever' else .111)-heave*(.372 if offer=='signal' else .663 if offer in ('line','watch') else .214)
            if offer=='line':
                tilt+=.069-.203*heave+.037*breath
                hip+=Vector((-.047*heave,.027*sin(t),-.037+.011*breath))
                twist+=.176-.274*heave
        if skirt:
            low=sample(style['body'],u-.127) if walking else np.zeros(3)
            wave=Vector((.761*low[0],1.032*low[1],.814*low[2]))
            key(gown,'location',wave,f)
            key(gown,'rotation_euler',(0,0,.039*breath-.48*h_yaw),f)
            for i,value in enumerate(hip-Vector((0,0,.947))-wave):
                key(fabric[i],'value',max(-1,min(1,value/.056)),f)
            for j,ribbon in enumerate(ribbons):
                key(ribbon,'value',.52*sin(tau*(u-.26)+j*.72)+.35*cos(t*3.52+j*.28),f)
        else:
            key(vent,'value',.541*sin(tau*(u-.137))+.27*cos(3.207*t+phase),f)
        key(body,'location',hip,f)
        lean=stoop+(.052 if load or hat=='cap' else .014)+.006*breath+tilt
        key(body,'rotation_euler',(roll,lean,twist+.042*glance*look),f)
        key(face,'rotation_euler',(-.59*roll,.036+nod-.51*tilt+.017*breath-.114*bool(push),glance*(.107+.872*look)-.39*twist+.039*sin(1.1*t+offset)),f)
        orientation=body.rotation_euler.to_matrix()
        for j,s in enumerate((-1,1)):
            leg,arm,shoe,glove=limbs[j]
            if walking:
                a=(u-side_phase*j)%1
                trace=style['rl'[j]]
                adv,clear,pitch,out=trace[-1] if a>1-1/len(trace) else sample(trace,a)
                pitch*=.84 if skirt else 1.
                pivot=.184 if pitch>=0 else -.077
                dx=step_length*(.251-a+adv)
                yaw=s*.076
                offset_x=.091*sin(pitch)+pivot*(1-cos(pitch))
                ankle=pivot*sin(pitch)+.091*cos(pitch)
                foot=Vector((dx+offset_x*cos(yaw),s*.084+out+offset_x*sin(yaw),ankle+clear))
            else:
                foot=Vector((s*.097,s*.137,.091))
                pitch=0
                yaw=s*.137
                if seat:foot=Vector((.508 if seat=='box' else .417,s*.151,.091-base.location.z/k if seat=='pew' else -.517))
            key(shoe,'location',foot,f)
            key(shoe,'rotation_euler',(0,pitch,yaw),f)
            solve(leg,hip+Vector((-s*.105*h_yaw,s*.105,s*.093*h_roll)),foot,.444 if walking else .437,1)
            if skirt:
                weight=.119+.83*max(0,cos(tau*(a+.091)))**1.163 if walking else .16+.081*breath
                key(steps[j],'value',weight,f)
            shoulder=hip+orientation@Vector((.005,.201*s,.456))
            if walking:
                swing,out,lift=w[9+j*3:12+j*3]
                swing*=(.80 if skirt else .891)*(1+.062*breath-.071*look)
                if hat=='in hand' and j==0:
                    swing*=.614
                    out-=.084
                    lift+=.102
                    key(brim,'rotation_euler',(pi/2-.278+.062*sin(tau*u-.417),-.066+.14*swing,-.119+.124*sin(tau*u-1.08)),f)
            else:swing,out,lift=(.02*s*cos(t+phase),.009*s*sin(t+offset),.006*breath)
            if prop and j==0:
                palm=hip+orientation@Vector((.254-.036*look,-.286-.019*look,.294+.022*look))
                handle=palm+Vector((.029,0,-.059))
                key(prop,'location',handle,f)
                key(prop,'rotation_euler',(-.125+.018*sin(t+tau*u)-.047*look,-.203+.026*cos(t*1.8+phase),.172*sin(1.4*t)),f)
            elif push:
                if not j:
                    tab,turn=push(f,dist,hip.z)
                    key(barrow,'location',tab,f)
                    key(barrow,'rotation_euler',turn,f)
                palm=tab+turn.to_matrix()@Vector((.533,s*.307,1.068))
            elif seat=='box':
                palm=hip+orientation@Vector((.321+.029*s+.027*sin(t*8.7)-.039*look,s*(.106+.019*look),.286+.016*breath+.018*cos(t*4.128)))
            elif seat=='pew':
                palm=hip+orientation@Vector((.281+.016*s,s*.048,.192+.039*prayer+.006*breath))
            elif seat:
                palm=hip+orientation@Vector((.296+.018*s,s*.043,.137+.019*breath))
            elif load:palm=hip+orientation@Vector((.344,s*.209,.136))
            elif offer=='lever':
                until=.382 if j else 5.682
                past=5.104 if j else 7.77
                q=.5*(math.tanh((t-until)*2.192)-math.tanh((t-past)*2.83))
                angle=.163-(.462 if j else .384)*q
                key(grips[j],'rotation_euler',(0,angle,0),f)
                palm=grips[j].location+grips[j].rotation_euler.to_matrix()@Vector((-.032,0,.639))
            elif offer=='gate':
                palm=hip+orientation@Vector((.186+.003*s,-.074*s,.211+.056*s+.005*breath))
            elif offer=='line':
                palm=hip+orientation@Vector((.368+s*.091,s*.089,.167+.087*heave+s*(-.074+.167*heave)))
            elif offer=='signal' and j==1:
                # Raise the left arm to the winch driver. Brake as the box clears.
                salute=.5*(math.tanh((t-.837)*2.781)-math.tanh((t-5.174)*2.691))
                sweep=.253+.206*sin(4.87*t+.214)
                palm=hip+orientation@Vector((.122+salute*sweep,.278+.077*salute,.075+(.763+.066*sin(t*4.87))*salute))
            elif offer is True and j==1:
                # A hesitant offer at the hiring corner. Wrist and upper arm follow the turn.
                offer_out=.5*(math.tanh((t-2.37)*2.41)-math.tanh((t-5.413)*1.95))
                palm=hip+orientation@Vector((.143+.327*offer_out,.217-.078*offer_out,.059+.175*offer_out+.023*breath))
            elif not walking and hat=='bowler':palm=hip+orientation@Vector((.226+.019*s,s*.042,.085+.018*s))
            else:
                reach=.056+swing
                hang=-min(.59-.35*lift,sqrt(.616**2-reach**2-.074**2))
                palm=shoulder+Vector((reach,s*.064+out*.477,hang))
            solve(arm,shoulder,palm,.311,-1)
            key(glove,'location',palm,f)
            key(glove,'rotation_quaternion',(1,0,0,0) if (prop and j==0) or push or offer=='lever' else arm[1].rotation_quaternion,f)
    return base
