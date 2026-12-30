"""Blender CLI renderer: original low-poly miniature stories, one shot per beat.

Usage: blender -b -P src/story_blender.py -- /path/to/story.json
No network or external assets; never execute text from the input.
"""
import bpy, json, math, random, sys
from mathutils import Vector
from pathlib import Path

plan=json.loads(Path(sys.argv[sys.argv.index("--")+1]).read_text())
out=Path(plan["output"]);out.mkdir(exist_ok=True)
rng=random.Random(plan["topic"])
# The distinct palettes and background forms make every story's setting identifiable.
PALETTES={
"Night market":("3B4160","75536E","F7B76C","C85870"),
"Museum ticket gate":("B4C8C8","465A64","3B7E86","E0B773"),
"Fruit market":("F3C88F","A57C53","268F78","E76545"),
"Train sorting yard":("ADC1C9","647F83","E3AC4A","325E82"),
"Recycling workshop":("8B9CA0","58696B","4D9F70","EDB954"),
"Record shop":("AC91B0","60516E","DE8897","E6BB72"),
"Election hall":("C4C9D8","61748B","5475B2","E69855"),
"Amusement carousel":("C5B1DF","6A7C96","E26183","EBC658"),
"Airport departure board":("93B8C6","647380","418C9B","F2C15C"),
"Flower shop":("B8D7AF","7B9C80","E2A5A8","F1CD80"),
"Ancient museum":("CFB38A","997F63","A65B43","E6C56D"),
"Roadside fuel circuit":("ABC7D1","697D76","D66F50","F4CB72"),
"Stone engraving studio":("CDB99D","A1866B","8B6856","E5B754"),
"Office filing room":("BECFD6","526A82","789CBD","DBAC5C"),
"Mosaic courtyard":("DBCAAD","88958B","428B92","D77E53"),
"Picnic planning table":("C9DCA7","749C7A","DD7762","F0BE65"),
"Theatre curtain workshop":("A987B1","705277","BA5B7B","E2B86B"),
"Race podium":("BDD1DA","617A82","D86E4C","ECC767"),
"City library":("D7C9AD","657C70","267E83","F9BD4E"),
}
scene=bpy.context.scene

def mat(name,c):
    m=bpy.data.materials.new(name)
    m.diffuse_color=tuple(int(c[i:i+2],16)/255 for i in (0,2,4))+(1,)
    return m

def assign(o,name,m,parent=None):
    o.name=name;o.data.materials.append(m)
    if parent:o.parent=parent
    return o

def box(n,p,d,m,bevel=.04,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object
    o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        md=o.modifiers.new("Rounded edges","BEVEL");md.width=bevel;md.segments=2
    return assign(o,n,m,parent)

def ball(n,p,s,m,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=p)
    o=bpy.context.object;o.scale=s;assign(o,n,m,parent)
    for f in o.data.polygons:f.use_smooth=True
    return o

def cyl(n,p,r,d,m,parent=None,rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=d,location=p);o=bpy.context.object
    if rot:o.rotation_euler=rot
    return assign(o,n,m,parent)

def group(name,p):
    o=bpy.data.objects.new(name,None);scene.collection.objects.link(o);o.location=p;return o

def label(text,p,size,m,parent=None):
    c=bpy.data.curves.new("Label","FONT");c.body=str(text);c.align_x="CENTER";c.align_y="CENTER";c.size=size;c.extrude=.004
    o=bpy.data.objects.new("Label",c);scene.collection.objects.link(o);o.location=p;o.rotation_euler=(math.pi/2,0,0)
    c.materials.append(m)
    if parent:o.parent=parent
    return o

def key(o,f,loc=None,rot=None,scale=None):
    for k,v in (("location",loc),("rotation_euler",rot),("scale",scale)):
        if v is not None:setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)

def character(p,first,last):
    root=group(plan["character"],p)
    box("Sweater",(0,0,1.17),(.57,.38,.66),shirt,.10,root)
    ball("Neck",(0,0,1.56),(.11,.10,.15),skin,root)
    ball("Head",(0,0,1.84),(.30,.25,.34),skin,root)
    ball("Hair",(0,.035,2.02),(.31,.26,.20),hair,root)
    for sign in (-1,1):
        ball("Ear",(sign*.27,0,1.81),(.064,.06,.09),skin,root)
        ball("Eye",(sign*.11,-.23,1.85),(.052,.028,.061),cream,root)
        ball("Pupil",(sign*.11,-.256,1.85),(.023,.013,.028),ink,root)
        box("Trouser",(sign*.15,0,.50),(.23,.23,.83),navy,.06,root)
        box("Shoe",(sign*.15,-.06,.10),(.25,.40,.18),cream,.06,root)
        arm=group("Arm",(sign*.34,0,1.38));arm.parent=root
        box("Sleeve",(0,0,-.18),(.18,.2,.38),shirt,.07,arm)
        ball("Hand",(0,0,-.42),(.09,.08,.12),skin,arm)
        key(arm,first,rot=(0,0,0));key(arm,(first+last)//2,rot=(-.75,0,.18*sign));key(arm,last,rot=(-.25,0,0))
    ball("Nose",(0,-.252,1.77),(.04,.04,.052),skin,root)
    box("Smile",(0,-.23,1.69),(.12,.025,.022),ink,.01,root)
    key(root,first,loc=p,rot=(0,0,-.10));key(root,last,loc=(p[0],p[1],p[2]+.015),rot=(0,0,.08))
    return root

def background(env):
    # Horizontal room with a central work surface, bespoke set dressing behind.
    box("Floor",(0,0,-.12),(15,16,.24),floor,0)
    box("Back wall",(0,4.7,3.8),(15,.30,7.6),wall,0)
    for x in (-6.9,6.9):box("Side wall",(x,0,3.8),(.28,10,7.6),wall,0)
    box("Wall trim",(0,4.48,4.6),(14,.2,.18),accent,.03)
    box("Sign",(0,4.48,3.96),(5.8,.21,.62),navy,.08)
    label(env.upper(),(0,4.355,3.96),min(.32,4.9/max(1,len(env)))*1.2,cream)
    # Settings have distinct silhouette, dressing and surfaces, not just different text.
    if env in ("City library","Record shop","Office filing room","Ancient museum"):
        for x in (-4.5,0,4.5):
            box("Cabinet",(x,3.9,1.7),(3.75,.65,3.25),wood,.05)
            for z in (.45,1.3,2.15,3.0):
                box("Shelf",(x,3.46,z),(3.7,.8,.13),wood,.025)
                for j in range(8):
                    h=.45+(j%3)*.12
                    box("Collection",(x-1.5+j*.42,3.45,z+.075+h/2),(.35,.38,h),colors[(j+int(z*2))%len(colors)],.025)
    elif env in ("Night market","Fruit market","Flower shop","Picnic planning table"):
        for x in (-4.3,4.3):
            box("Stall table",(x,3.7,1.1),(3.6,1.15,.18),wood)
            for xx in (x-1.5,x+1.5):box("Stall post",(xx,3.7,2.15),(.15,.15,2.8),wood)
            for j in range(5):
                box("Awning stripe",(x-1.5+j*.75,3.6,3.45),(.72,1.5,.17),accent if j%2==0 else cream,.02)
                if env=="Flower shop":
                    cyl("Vase",(x-1.3+j*.65,3.49,1.4),.14,.48,accent)
                    for k in range(3):ball("Flower",(x-1.3+j*.65+(k-1)*.12,3.47,1.78),(.15,.12,.15),colors[(j+k)%len(colors)])
                else:
                    for k in range(2):ball("Produce",(x-1.3+j*.65,3.42+k*.3,1.38),(.22,.22,.22),colors[(j+k)%len(colors)])
    elif env in ("Train sorting yard","Roadside fuel circuit","Airport departure board"):
        for x in (-4.7,4.7):
            box("Terminal shelter",(x,3.1,2.95),(3.4,1.8,.23),accent)
            for xx in (x-1.45,x+1.45):box("Support",(xx,3.2,1.45),(.20,.2,2.9),navy)
            box("Terminal window",(x,3.8,1.7),(2.5,.3,1.8),light,.06)
        for x in (-5.9,5.9):
            box("Track or road line",(x,-.2,.012),(.12,7,.02),cream,0)
        if env=="Roadside fuel circuit":
            for x in (-3.8,3.8):
                box("Fuel dispenser",(x,3.0,1.25),(.6,.48,2.3),accent)
                box("Price screen",(x,2.72,1.65),(.43,.1,.45),navy)
    elif env in ("Amusement carousel","Race podium","Election hall","Theatre curtain workshop"):
        for x in (-4.7,4.7):
            if env=="Amusement carousel":
                cyl("Carousel column",(x,3.3,1.6),.18,3.2,wood)
                cyl("Carousel roof",(x,3.3,3.2),1.6,.2,accent)
                for j in range(4):box("Seat",(x-1.1+j*.7,3.2,.8),(.55,.48,.55),colors[j],.08)
            elif env=="Race podium":
                for j in range(3):box("Podium",(x-.9+j*.9,3.4,.4+j*.12),(.77,.9,.8+j*.24),colors[j])
            else:
                for j in range(7):box("Curtain panel",(x-1.3+j*.43,3.8,1.8),(.44,.3,3.6),accent if j%2 else navy,.035)
    else:
        # Workshop, gate, mosaic and stone studio: a distinctive relief/workbench.
        for x in (-4.2,4.2):
            box("Workbench",(x,3.65,1.1),(3.7,1.2,.23),wood)
            for xx in (x-1.5,x+1.5):box("Bench leg",(xx,3.65,.5),(.17,.17,1),navy)
            for j in range(5):
                box("Tools or samples",(x-1.4+j*.65,3.5,1.45),(.45,.5,.45+(j%3)*.2),colors[j],.06)

def prop(value,p,w,h,m,kind):
    r=group("Value "+str(value),p)
    if kind=="book":
        box("Cover",(0,0,h/2),(w,.42,h),m,.04,r)
        box("Pages",(0,.02,h/2),(w-.08,.36,h-.08),cream,.015,r)
        box("Spine",(0,-.22,h/2),(w,.07,h),m,.03,r)
        box("Foil",(0,-.264,.16*h),(w*.72,.01,.035),gold,.005,r)
    elif kind in ("record","medal"):
        cyl("Disc",(0,0,h/2),w*.47,.23,m,r,(math.pi/2,0,0))
        cyl("Disc centre",(0,-.13,h/2),w*.17,.04,cream,r,(math.pi/2,0,0))
    elif kind=="coach":
        box("Carriage",(0,0,h/2),(w,.50,h),m,.09,r)
        for xx in (-w*.28,w*.28):ball("Wheel",(xx,-.05,.09),(.12,.13,.12),ink,r)
        box("Window",(0,-.26,h*.68),(w*.64,.04,.24),light,.04,r)
    elif kind=="pump":
        box("Pump",(0,0,h/2),(w,.52,h),m,.08,r)
        box("Display",(0,-.27,h*.64),(w*.74,.08,h*.42),navy,.03,r)
    elif kind=="basket":
        box("Basket",(0,0,h*.37),(w,.55,h*.72),m,.09,r)
        box("Rim",(0,0,h*.72),(w+.08,.61,.10),wood,.035,r)
    elif kind=="arch":
        for x in (-w*.39,w*.39):box("Gate side",(x,0,h*.43),(.15,.39,h*.86),m,.045,r)
        box("Gate top",(0,0,h*.88),(w,.39,.20),m,.045,r)
    elif kind in ("tag","ticket","letter","vote","folder","tablet","tile","price"):
        box("Plaque",(0,0,h/2),(w,.33,h),m,.055,r)
        box("Inset",(0,-.18,h/2),(w*.86,.04,h*.76),navy,.03,r)
    else:
        box("Crate",(0,0,h/2),(w,.52,h),m,.07,r)
        box("Front plate",(0,-.28,h/2),(w*.84,.045,h*.58),navy,.03,r)
    # Wide strings remain within the faces, never overlap their neighbours.
    size=min(.35, max(.10, w*1.15/max(1,len(str(value)))))
    label(value,(0,-.34,h*.52),size,cream if kind!="record" else ink,r)
    return r

def reset():
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    for block in list(bpy.data.materials):
        if block.users==0:bpy.data.materials.remove(block)
    for block in list(bpy.data.meshes):
        if block.users==0:bpy.data.meshes.remove(block)
    for block in list(bpy.data.curves):
        if block.users==0:bpy.data.curves.remove(block)

def render(beat,index):
    global wall,floor,accent,gold,navy,wood,cream,skin,hair,ink,shirt,light,colors
    reset()
    p=PALETTES[plan["environment"]]
    wall=mat("Wall",p[0]);floor=mat("Floor",p[1]);accent=mat("Accent",p[2]);gold=mat("Gold",p[3])
    navy=mat("Navy","344854");wood=mat("Warm wood","A47D56");cream=mat("Paper","FFF1D4")
    skin=mat("Skin","CB9168");hair=mat("Hair","28303B");ink=mat("Ink","202533");shirt=mat("Shirt",p[2]);light=mat("Glass","ADD9DD")
    colors=[accent,mat("Coral","C96557"),mat("Blue","547DA4"),mat("Green","639C78"),mat("Lilac","8979AB"),gold]
    background(plan["environment"])
    first,last=beat["first"],beat["last"]
    stage=beat["stage"]; rows=beat["rows"]; hero=stage in ("hook","setup","insight","result","question")
    # Worktable is a real physical surface, not a fullscreen slide.
    box("Display platform",(0,0,.62),(7.3,1.65,.25),wood,.075)
    box("Display front",(0,-.85,.59),(7.3,.12,.17),gold,.025)
    if hero:character((-.15,1.18,.48),first,last).scale=(1.35,1.35,1.35)
    # Each row is a physical arrangement corresponding to the verified state.
    for ri,row in enumerate(rows[:3]):
        row=list(map(str,row))
        if not row:row=["∅"]
        width=min(.95,6.5/max(1,len(row))*.83)
        height=.90 if len(rows)>1 else 1.35
        spacing=min(1.23,6.5/max(1,len(row)))
        ypos=.04+ri*.17; z=.76+(len(rows)-1-ri)*1.08
        if ri>0 or len(rows)>1:
            box("Secondary shelf",(0,ypos+.08,z-.075),(6.9,.70,.14),wood,.035)
        for j,v in enumerate(row):
            x=(j-(len(row)-1)/2)*spacing
            selected=stage=="walk" and (j==beat.get("active") or j in (beat.get("match") or []))
            m=gold if selected or stage=="result" else colors[j%len(colors)]
            r=prop(v,(x,ypos,z),width,height,m,plan["prop"])
            # Values arrive and settle; active value lifts for the comparison.
            key(r,first,loc=(x,ypos,z-.15 if stage=="walk" else z))
            key(r,min(last,first+max(1,(last-first)//4)),loc=(x,ypos,z+.28 if selected else z))
            key(r,last,loc=(x,ypos,z))
            if len(rows)==1:
                label(str(j),(x,-.90,.53),.17,ink)
    # Binary search midpoint gets a visible selection/retained-half metaphor.
    if beat.get("range"):
        direction=beat["direction"]
        bar_y=-.93;bar_z=.30
        if direction=="found":
            box("Found bar",(0,bar_y,bar_z),(5.5,.10,.15),mat("Success","75D3A0"))
        else:
            kept=1.44 if direction=="higher" else -1.44
            box("Kept half",(kept,bar_y,bar_z),(2.8,.10,.15),mat("Success","75D3A0"))
            box("Discarded half",(-kept,bar_y,bar_z),(2.8,.10,.15),navy)
    bpy.ops.object.camera_add()
    camera=bpy.context.object;scene.camera=camera;camera.data.lens=36
    # Per-beat cut and gentle orbit, keeping titles and captions in their safe areas.
    sign=-1 if index%2 else 1
    if hero:
        start=(sign*2.4,-10.8,4.3);end=(sign*1.15,-10.3,4.0);target=(0,.35,1.75)
    else:
        start=(sign*1.4,-10.3,3.8);end=(sign*.55,-9.5,3.45);target=(0,0,1.75 if len(rows)==1 else 2.1)
    for f,pos in ((first,start),(last,end)):
        camera.location=pos;camera.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
        key(camera,f,loc=pos,rot=camera.rotation_euler)
    scene.render.engine="BLENDER_WORKBENCH"
    scene.display.shading.light="STUDIO";scene.display.shading.studio_light="paint.sl"
    scene.display.shading.color_type="MATERIAL";scene.display.shading.show_shadows=True
    scene.display.shading.shadow_intensity=.32;scene.display.shading.show_cavity=True
    scene.display.shading.cavity_type="BOTH";scene.display.shading.show_object_outline=False
    scene.display.shading.background_type="WORLD";scene.world.color=(.15,.19,.24)
    scene.view_settings.view_transform="Standard"
    scene.render.resolution_x=432;scene.render.resolution_y=768;scene.render.resolution_percentage=100
    scene.render.fps=plan["fps"];scene.frame_start=first;scene.frame_end=last
    scene.display.render_aa="FXAA";scene.render.image_settings.file_format="PNG"
    scene.render.filepath=str(out/"frame_")
    print(f"Shot {index+1}: {stage}, frames {first}-{last}",flush=True)
    bpy.ops.render.render(animation=True)

for i,beat in enumerate(plan["beats"]):render(beat,i)
