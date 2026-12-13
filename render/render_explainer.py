"""Original cinematic 3D explainer Shorts renderer. Run inside Blender."""
import argparse, math, shutil, subprocess, sys, wave, struct
from pathlib import Path
import bpy
from mathutils import Vector

FPS, WIDTH, HEIGHT = 18, 720, 1280

def get_args():
    av = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--duration", type=int, choices=(12,30,45), default=12)
    p.add_argument("--output", default="output/preview.mp4")
    return p.parse_args(av)

def material(name, color, rough=0.6, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metallic
    if "Subsurface Weight" in bs.inputs: bs.inputs["Subsurface Weight"].default_value=0.06
    return m

def cube(name,loc,size,mat,bevel=.05):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name
    o.dimensions=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Soft edges","BEVEL"); b.width=bevel; b.segments=3
    return o

def sphere(name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    return o

def cylinder(name,loc,radius,depth,mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=radius,depth=depth,location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(mat)
    b=o.modifiers.new("Rounded rim","BEVEL"); b.width=.035; b.segments=3
    return o

def parent_keep(o,root):
    world=o.matrix_world.copy(); o.parent=root; o.matrix_world=world

def build_character():
    skin=material("Warm skin",(0.58,.32,.22),.42)
    shirt=material("Deep teal fabric",(.018,.22,.25),.85)
    pants=material("Charcoal trousers",(.025,.035,.055),.8)
    hair=material("Dark hair",(.018,.012,.01),.7)
    eye=material("Dark eyes",(.005,.006,.009),.2)
    ivory=material("Eye whites",(.92,.87,.78),.25)
    rig=bpy.data.objects.new("Hero rig",None); bpy.context.collection.objects.link(rig)
    torso=sphere("Torso",(0,0,1.55),(.48,.30,.68),shirt); parent_keep(torso,rig)
    neck=cylinder("Neck",(0,0,2.23),.15,.25,skin); parent_keep(neck,rig)
    head=sphere("Head",(0,-.02,2.67),(.39,.34,.47),skin); parent_keep(head,rig)
    cap=sphere("Hair cap",(0,.015,2.98),(.405,.35,.23),hair); parent_keep(cap,rig)
    fringe=sphere("Hair fringe",(0,-.275,2.90),(.34,.11,.14),hair); parent_keep(fringe,rig)
    for x in (-.145,.145):
        for obj in (sphere("Eye white",(x,-.326,2.70),(.071,.035,.082),ivory),
                    sphere("Pupil",(x,-.357,2.695),(.032,.018,.047),eye),
                    cube("Eyebrow",(x,-.335,2.81),(.13,.04,.03),hair,.015)):
            parent_keep(obj,rig)
    parent_keep(sphere("Nose",(0,-.355,2.60),(.052,.065,.08),skin),rig)
    parent_keep(cube("Mouth",(0,-.337,2.48),(.12,.022,.024),eye,.008),rig)
    arms=[]; legs=[]
    for side,s in (("L",-1),("R",1)):
        pivot=bpy.data.objects.new(side+" shoulder",None); bpy.context.collection.objects.link(pivot)
        pivot.location=(s*.43,0,2.03); parent_keep(pivot,rig)
        parent_keep(sphere(side+" sleeve",(s*.49,0,1.93),(.19,.20,.28),shirt),pivot)
        parent_keep(sphere(side+" forearm",(s*.54,0,1.55),(.15,.17,.48),skin),pivot)
        parent_keep(sphere(side+" hand",(s*.56,-.02,1.12),(.13,.13,.15),skin),pivot)
        arms.append(pivot)
        hip=bpy.data.objects.new(side+" hip",None); bpy.context.collection.objects.link(hip)
        hip.location=(s*.20,0,.95); parent_keep(hip,rig)
        parent_keep(sphere(side+" trouser leg",(s*.20,0,.48),(.19,.21,.54),pants),hip)
        parent_keep(sphere(side+" shoe",(s*.20,-.10,.12),(.22,.32,.13),hair),hip)
        legs.append(hip)
    return {"root":rig,"arms":arms,"legs":legs}

def light(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=name
    l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()

def add_room_dressing():
    rug=material("Textured midnight rug",(.018,.045,.075),.98)
    trim=material("Dark walnut trim",(.055,.025,.014),.48)
    paper=material("Warm paper",(.72,.62,.43),.9)
    plant_green=material("Leaf green",(.035,.22,.105),.78)
    ceramic=material("Ceramic blue",(.025,.18,.25),.3)
    cube("Large woven rug",(0,.55,.025),(7.2,5.4,.06),rug,.12)
    cube("Back wall baseboard",(0,4.56,.18),(11.5,.12,.28),trim,.025)
    cube("Left wall baseboard",(-5.56,.2,.18),(.12,8.7,.28),trim,.025)
    for x,z,shade in ((.1,4.65,paper),(1.35,4.65,ceramic),(4.7,4.15,paper)):
        cube("Picture frame",(x,4.56,z),(1.0,.12,1.15),trim,.035)
        cube("Picture mat",(x,4.485,z),(.84,.035,.99),shade,.01)
        sphere("Picture abstract detail",(x,4.455,z+.08),(.22,.025,.28),ceramic)
    for i,(x,h,col) in enumerate(((-4.65,.52,ceramic),(-4.42,.62,paper),(-4.18,.46,plant_green))):
        book=cube("Desk book",(x,1.72,1.72+h/2),(.18,.52,h),col,.018)
        book.rotation_euler[1]=(-.08,.04,.11)[i]
    cube("Keyboard",(-3.8,1.48,1.68),(.9,.28,.045),trim,.025)
    for x in (-4.4,-3.2):
        sphere("Desk speaker",(x,2.05,1.9),(.12,.12,.22),trim)
    cube("Curtain rail",(-2.9,4.25,5.58),(3.45,.12,.10),trim,.04)
    for x in (-4.42,-1.38):
        cube("Curtain panel",(x,4.2,4.25),(.38,.18,2.55),ceramic,.08)
        for dx in (-.11,0,.11):
            cube("Curtain fold",(x+dx,4.08,4.25),(.035,.035,2.35),ceramic,.015)
    cylinder("Plant pot",(4.55,2.45,.52),.28,.72,ceramic)
    for i in range(7):
        angle=i*math.tau/7
        leaf=sphere("Plant leaf",(4.55+.28*math.cos(angle),2.45+.25*math.sin(angle),1.15),(.12,.12,.48),plant_green)
        leaf.rotation_euler[1]=math.cos(angle)*.55
        leaf.rotation_euler[0]=math.sin(angle)*.45
    for y in (-3.7,-2.6,-1.5,-.4,.7,1.8,2.9,4.0):
        cube("Floorboard seam",(0,y,.004),(11.3,.012,.008),trim,0)

def build_scene(duration):
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    wall=material("Warm plaster",(.29,.20,.15),.92)
    floor=material("Dark oak",(.09,.048,.027),.7)
    blue=material("Blue bedding",(.025,.11,.22),.9)
    wood=material("Walnut",(.12,.052,.024),.55)
    metal=material("Brushed metal",(.22,.25,.29),.3,.65)
    glass=material("Night window",(.01,.03,.085),.16,.25)
    red=material("Clock red",(.95,.018,.006),.25)
    gold=material("Lamp shade",(.95,.55,.18),.5)
    black=material("Silhouette",(.004,.006,.012),1)
    cube("Bedroom floor",(0,1,-.18),(12,12,.35),floor,0)
    cube("Back wall",(0,4.8,3.4),(12,.35,7),wall,0)
    cube("Side wall",(-5.8,0,3.4),(.35,10,7),wall,0)
    cube("Window frame",(-2.9,4.55,4.2),(2.9,.18,2.5),metal)
    cube("Window glass",(-2.9,4.43,4.2),(2.65,.08,2.25),glass,.02)
    cube("Window crossbar",(-2.9,4.34,4.2),(.07,.08,2.2),metal,.01)
    cube("Window crossbar",(-2.9,4.34,4.2),(2.6,.08,.07),metal,.01)
    cube("Bed frame",(1.25,1.4,.35),(3.6,4.2,.48),wood,.14)
    cube("Mattress",(1.25,1.35,.68),(3.5,4,.38),material("Mattress",(.72,.70,.64),.95),.16)
    cube("Pillow",(1.25,2.75,.95),(1.2,.72,.2),material("Pillow",(.9,.87,.8),.98),.09)
    cube("Blanket",(1.25,.45,.91),(3.42,2.25,.18),blue,.12)
    cube("Nightstand",(3.55,2.35,.72),(1,.9,1.35),wood,.07)
    cube("Drawer",(3.55,1.88,.72),(.84,.04,.34),metal,.02)
    cylinder("Lamp base",(3.55,2.35,1.45),.25,.10,metal)
    cylinder("Lamp stem",(3.55,2.35,1.78),.045,.60,metal)
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.38,radius2=.16,depth=.45,location=(3.55,2.35,2.18))
    bpy.context.object.name="Lamp shade"; bpy.context.object.data.materials.append(gold)
    cube("Clock body",(3.55,1.88,1.55),(.60,.16,.27),black,.04)
    for i in range(4): cube("Clock display",(3.34+i*.13,1.785,1.56),(.055,.018,.12),red,.008)
    cube("Desk top",(-3.8,1.7,1.55),(2.5,1.15,.18),wood,.07)
    for x in (-4.8,-2.8): cube("Desk leg",(x,1.7,.75),(.13,.13,1.5),wood,.02)
    cube("Monitor",(-3.8,2.1,2.35),(1.25,.12,.85),black,.05)
    cube("Monitor glass",(-3.8,2.025,2.36),(1.12,.025,.70),glass,.02)
    # A barely visible figure becomes the hallucination reveal.
    sphere("Hallucination head",(0,4,2.5),(.45,.35,.48),black)
    sphere("Hallucination body",(0,4,1.45),(.55,.34,.9),black)
    for x in (-.17,.17): sphere("Faint glowing eyes",(x,3.63,2.52),(.04,.025,.03),red)
    add_room_dressing()
    rig=build_character(); rig["root"].location=(.2,-.2,0)
    cd=bpy.data.cameras.new("Cinematic lens"); cam=bpy.data.objects.new("Cinematic camera",cd)
    bpy.context.collection.objects.link(cam); bpy.context.scene.camera=cam; cd.lens=42
    cd.dof.use_dof=True; cd.dof.aperture_fstop=4.5
    total=duration*FPS
    shots=[
      (1,(7,-9.5,5.3),(.4,1,1.7)),
      (int(total*.17),(3.8,-5,3.6),(.1,0,2.2)),
      (int(total*.34),(4.9,-.8,2.2),(3.55,1.85,1.55)),
      (int(total*.50),(-4,-5.5,3.5),(-3.5,1.5,2.1)),
      (int(total*.68),(0,-4.5,3),(0,3.8,2.1)),
      (int(total*.84),(4.3,-4.5,2.6),(.2,0,1.5)),
      (int(total*.94),(2.4,-5,2),(.2,0,1.1))]
    for frame,loc,target in shots:
        cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.keyframe_insert(data_path="location",frame=frame); cam.keyframe_insert(data_path="rotation_euler",frame=frame)
    if cam.animation_data:
        for fc in cam.animation_data.action.fcurves:
            for p in fc.keyframe_points:
                p.interpolation="BEZIER"
                p.handle_left_type="AUTO_CLAMPED"
                p.handle_right_type="AUTO_CLAMPED"
    focus=bpy.data.objects.new("Camera focus target",None); bpy.context.collection.objects.link(focus)
    focus.location=(.2,-.1,2.55); cd.dof.focus_object=focus
    for i,arm in enumerate(rig["arms"]):
        for frame,angle in ((1,0),(int(total*.20),-.95 if i==0 else .95),(int(total*.34),0),
                            (int(total*.72),-1.2 if i==0 else 1.1),(total,0)):
            arm.rotation_euler[1]=angle; arm.keyframe_insert(data_path="rotation_euler",frame=frame)
    for i,leg in enumerate(rig["legs"]):
        for frame,angle in ((1,0),(int(total*.20),.24 if i==0 else -.24),(int(total*.34),0)):
            leg.rotation_euler[1]=angle; leg.keyframe_insert(data_path="rotation_euler",frame=frame)
    for frame,x,z in ((1,.2,0),(int(total*.50),-3.8,0),(int(total*.84),-.2,0),(total,-.2,-.45)):
        rig["root"].location=(x,-.2,z); rig["root"].keyframe_insert(data_path="location",frame=frame)
    light("Warm key",(1,-4,8),1500,(1,.68,.42),6,(0,0,1.5))
    light("Cool window rim",(-4,3,5),1200,(.16,.38,1),4,(0,0,1.5))
    light("Soft fill",(5,-1,4),500,(1,.88,.72),5,(0,0,1.5))
    bpy.ops.object.light_add(type="POINT",location=(3.55,2,2.5))
    lamp=bpy.context.object; lamp.data.energy=170; lamp.data.color=(1,.48,.18); lamp.data.shadow_soft_size=1.1
    scene=bpy.context.scene
    engines={i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    try: scene.eevee.taa_render_samples=24
    except Exception: pass
    scene.render.resolution_x=WIDTH; scene.render.resolution_y=HEIGHT; scene.render.resolution_percentage=100
    scene.render.fps=FPS; scene.frame_start=1; scene.frame_end=total
    scene.render.use_motion_blur=True
    scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(.018,.024,.045,1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=.28
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGB"
    return scene

def beats_for(duration):
    data=[
      (0,.15,"WHAT HAPPENS IF YOU NEVER SLEEP?","Your brain starts to lose control."),
      (.15,.29,"AFTER 24 HOURS...","Your reaction time slows, like you're exhausted."),
      (.29,.43,"AFTER 48 HOURS...","Your body struggles to regulate itself."),
      (.43,.57,"AFTER 72 HOURS...","Your brain can begin to misread reality."),
      (.57,.73,"YOU MAY SEE THINGS THAT AREN'T THERE.","Even familiar shadows can look alive."),
      (.73,.88,"YOUR BODY IS BEGGING YOU TO STOP.","Concentration and judgment become dangerously impaired."),
      (.88,1,"SLEEP ISN'T OPTIONAL. IT'S SURVIVAL.","Your brain needs it every single day.")]
    return [(a*duration,b*duration,c,d) for a,b,c,d in data]

def stamp(t):
    ms=round(t*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def make_audio(beats,duration,out):
    parts=[]
    for i,(_,_,_,line) in enumerate(beats):
        p=out/f"voice_{i:02}.wav"
        subprocess.run(["espeak-ng","-v","en-us+f3","-s","158","-p","48","-a","165","-w",str(p),line],check=True)
        parts.append(p)
    listing=out/"voice_files.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts),encoding="utf-8")
    voice=out/"voice.wav"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-ar","44100","-ac","2",str(voice)],
                   check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    # Original quiet ambient drone generated with Python's standard library.
    sr=22050; total=int(sr*duration); music=out/"ambient.wav"
    with wave.open(str(music),"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        chunk=4096
        for start in range(0,total,chunk):
            buf=bytearray()
            for n in range(start,min(start+chunk,total)):
                t=n/sr; fade=min(1,t/1.2,(duration-t)/1.8)
                v=(.025*math.sin(2*math.pi*55*t)+.012*math.sin(2*math.pi*82.4*t)+.006*math.sin(2*math.pi*110*t))*(.5+.5*math.sin(2*math.pi*.12*t))*max(0,fade)
                q=max(-32767,min(32767,int(v*32767)))
                buf.extend(struct.pack("<hh",q,q))
            w.writeframes(buf)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(voice)],capture_output=True,text=True,check=True)
    voice_duration=float(probe.stdout.strip())
    tempo=max(0.75,min(1.75,voice_duration/duration))
    mixed=out/"mixed.wav"
    graph=f"[0:a]atempo={tempo:.4f},apad=pad_dur={duration},volume=1.0[v];[1:a]volume=0.45[m];[v][m]amix=inputs=2:duration=longest:dropout_transition=1,loudnorm=I=-16:TP=-1.5:LRA=11[a]"
    subprocess.run(["ffmpeg","-y","-i",str(voice),"-i",str(music),"-filter_complex",graph,
      "-map","[a]","-t",str(duration),"-ar","44100",str(mixed)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return mixed

def main():
    a=get_args(); output=Path(a.output).resolve(); output.parent.mkdir(parents=True,exist_ok=True)
    frames=output.parent/"frames"
    if frames.exists(): shutil.rmtree(frames)
    frames.mkdir(parents=True)
    beats=beats_for(a.duration); scene=build_scene(a.duration)
    scene.render.filepath=str(frames/"frame_")
    print("SCENE_BUILD_OK",flush=True); bpy.ops.render.render(animation=True)
    print("BLENDER_RENDER_OK",flush=True)
    srt=output.parent/"captions.srt"
    with srt.open("w",encoding="utf-8") as f:
        for i,(start,end,caption,_) in enumerate(beats,1):
            f.write(f"{i}\n{stamp(start)} --> {stamp(end)}\n{caption}\n\n")
    audio=make_audio(beats,a.duration,output.parent)
    vf="subtitles="+str(srt)+":force_style='FontName=DejaVu Sans,FontSize=21,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=105'"
    cmd=["ffmpeg","-y","-framerate",str(FPS),"-start_number","1","-i",str(frames/"frame_%04d.png"),
         "-i",str(audio),"-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","21",
         "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(output)]
    subprocess.run(cmd,check=True)
    if not output.exists() or output.stat().st_size<50000: raise RuntimeError("MP4 missing or too small")
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height","-show_entries",
      "format=duration,size","-of","json",str(output)],capture_output=True,text=True,check=True)
    import json
    data=json.loads(probe.stdout); video=next(s for s in data["streams"] if s["codec_name"]=="h264")
    assert video["width"]==WIDTH and video["height"]==HEIGHT,data
    assert any(s["codec_name"]=="aac" for s in data["streams"]),data
    assert float(data["format"]["duration"])>=a.duration-.5,data
    print("FINAL_VIDEO_OK"); print(probe.stdout); print("OUTPUT="+str(output))

if __name__=="__main__": main()
