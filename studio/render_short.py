"""Render an original, Roblox-inspired vertical story short with Blender.

Cloud-runner compatibility fixes are verified by the workflow on renderer changes.

Run through Blender:
  blender --background --python studio/render_short.py -- --duration 15 --output output/preview.mp4
"""

import argparse
import math
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector


BUILT_IN_IDEAS = [
    "In This World, Everyone Has Three Lives — But I Was Born With One",
    "In This World, Your Shadow Shows What Happens Tomorrow",
    "In This World, Time Freezes at Midnight",
    "In This World, Everyone Gets a Superpower Every Day",
    "In This World, Nobody Can Lie — Except Me",
]


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--premise", default="")
    parser.add_argument("--duration", type=int, choices=(45, 60), default=45)
    parser.add_argument("--output", default="output/in-this-world-preview.mp4")
    return parser.parse_args(argv)


def material(name, color, metallic=0.0, roughness=0.7):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def cube(name, location, scale, mat, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft block edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj


def parent_keep_transform(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world


def make_character(name, x, shirt, skin, pants, accent):
    root = bpy.data.objects.new(name + " Root", None)
    bpy.context.collection.objects.link(root)
    root.location = (x, 0.0, 0.0)

    parts = [
        ("Torso", (x, 0.0, 2.0), (0.95, 0.52, 1.15), shirt),
        ("Head", (x, -0.01, 2.92), (0.78, 0.62, 0.78), skin),
        ("Left Arm", (x - 0.66, 0.0, 2.03), (0.34, 0.48, 1.05), skin),
        ("Right Arm", (x + 0.66, 0.0, 2.03), (0.34, 0.48, 1.05), skin),
        ("Left Leg", (x - 0.25, 0.02, 0.78), (0.38, 0.48, 0.95), pants),
        ("Right Leg", (x + 0.25, 0.02, 0.78), (0.38, 0.48, 0.95), pants),
    ]
    for part_name, loc, scale, mat in parts:
        obj = cube(name + " " + part_name, loc, scale, mat, 0.045)
        parent_keep_transform(obj, root)

    for eye_x in (-0.17, 0.17):
        eye = cube(name + " Eye", (x + eye_x, -0.327, 3.02), (0.075, 0.035, 0.09), accent, 0.015)
        parent_keep_transform(eye, root)
    emblem = cube(name + " Emblem", (x, -0.273, 2.18), (0.22, 0.035, 0.16), accent, 0.02)
    parent_keep_transform(emblem, root)

    return root


def key_location(obj, frame, x, z=0.0):
    obj.location = (x, 0.0, z)
    obj.keyframe_insert(data_path="location", frame=frame)


def make_scene(duration, premise):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    midnight = material("Midnight navy", (0.018, 0.035, 0.09))
    ground_mat = material("Deep blue floor", (0.035, 0.075, 0.15))
    building_a = material("Building blue", (0.055, 0.12, 0.23))
    building_b = material("Building violet", (0.12, 0.075, 0.24))
    hero_shirt = material("Hero teal jacket", (0.04, 0.62, 0.68))
    friend_shirt = material("Friend orange jacket", (0.95, 0.32, 0.09))
    skin = material("Warm skin", (0.78, 0.49, 0.31))
    pants = material("Dark trousers", (0.055, 0.075, 0.12))
    white = material("Bright white", (0.94, 0.97, 1.0), roughness=0.35)
    gold = material("Gold accent", (1.0, 0.68, 0.12), metallic=0.25)

    cube("Stage floor", (0, 1, -0.18), (30, 30, 0.35), ground_mat, 0.0)
    cube("Backdrop", (0, 5.5, 5), (28, 0.5, 12), midnight, 0.0)
    random.seed(7)
    for i in range(13):
        bx = -9 + i * 1.5
        height = random.uniform(2.0, 6.2)
        mat = building_a if i % 2 else building_b
        cube("Skyline block", (bx, 4.6, height / 2), (1.25, 0.7, height), mat, 0.025)
        for row in range(1, int(height / 0.8)):
            for col in (-0.3, 0.3):
                cube("Lit window", (bx + col, 4.22, row * 0.8), (0.12, 0.035, 0.2), gold, 0.01)

    hero = make_character("Kai", -1.7, hero_shirt, skin, pants, white)
    friend = make_character("Milo", 1.7, friend_shirt, skin, pants, gold)

    orb_mat = material("Mystery orb", (0.15, 0.55, 1.0), metallic=0.35, roughness=0.25)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.48, location=(0, -0.2, 4.2))
    orb = bpy.context.object
    orb.name = "Mystery orb"
    orb.data.materials.append(orb_mat)

    # A story-specific floating sign gives each premise a recognizable visual cue.
    premise_lower = premise.lower()
    if "three lives" in premise_lower or "3 lives" in premise_lower:
        sign_text = "3 LIVES"
    elif "shadow" in premise_lower:
        sign_text = "TOMORROW"
    elif "midnight" in premise_lower or "time freezes" in premise_lower:
        sign_text = "00:00"
    elif "superpower" in premise_lower:
        sign_text = "NEW POWER"
    elif "lie" in premise_lower:
        sign_text = "TRUTH?"
    else:
        sign_text = "IN THIS WORLD"

    sign_curve = bpy.data.curves.new("Story marker text", type="FONT")
    sign_curve.body = sign_text
    sign_curve.align_x = "CENTER"
    sign_curve.size = 0.42
    sign_curve.extrude = 0.012
    sign_obj = bpy.data.objects.new("Story marker", sign_curve)
    bpy.context.collection.objects.link(sign_obj)
    sign_obj.location = (0.0, -0.75, 5.25)
    sign_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
    sign_obj.data.materials.append(gold)
    for poly in orb.data.polygons:
        poly.use_smooth = True
    orb.keyframe_insert(data_path="location", frame=1)
    orb.location.z = 4.55
    orb.keyframe_insert(data_path="location", frame=max(2, int(duration * 7.5)))
    orb.location.z = 4.2
    orb.keyframe_insert(data_path="location", frame=duration * 15)

    bpy.ops.object.camera_add(location=(0, -14, 5.2))
    camera = bpy.context.object
    direction = Vector((0, 0.35, 2.35)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 52
    bpy.context.scene.camera = camera
    camera.location.x = -0.4
    camera.keyframe_insert(data_path="location", frame=1)
    camera.location.x = 0.4
    camera.keyframe_insert(data_path="location", frame=int(duration * 7.5))
    camera.location.x = 0.0
    camera.keyframe_insert(data_path="location", frame=duration * 15)

    bpy.ops.object.light_add(type="AREA", location=(0, -8, 10))
    key = bpy.context.object
    key.data.energy = 1700
    key.data.shape = "DISK"
    key.data.size = 8
    key.rotation_euler = (math.radians(25), 0, 0)

    bpy.ops.object.light_add(type="AREA", location=(-7, -2, 5))
    rim = bpy.context.object
    rim.data.energy = 900
    rim.data.color = (0.15, 0.45, 1.0)
    rim.data.size = 6
    rim.rotation_euler = (math.radians(20), 0, math.radians(-35))

    scene = bpy.context.scene
    engine_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    available_engines = {item.identifier for item in engine_items}
    if "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in available_engines:
        scene.render.engine = "BLENDER_EEVEE"
    elif "BLENDER_WORKBENCH" in available_engines:
        scene.render.engine = "BLENDER_WORKBENCH"
    else:
        scene.render.engine = "CYCLES"

    try:
        scene.eevee.taa_render_samples = 16
    except (AttributeError, TypeError):
        pass

    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = 15
    scene.frame_start = 1
    scene.frame_end = duration * 15
    scene.world.color = (0.025, 0.025, 0.025)

    # Use Blender's Standard transform and leave its default look untouched.
    # The look enum identifiers differ between Blender releases.
    scene.view_settings.view_transform = "Standard"

    end = scene.frame_end
    key_location(hero, 1, -2.5)
    key_location(hero, int(end * 0.22), -1.7)
    key_location(hero, int(end * 0.62), -1.35)
    key_location(hero, end, -1.7)
    key_location(friend, 1, 2.5)
    key_location(friend, int(end * 0.22), 1.7)
    key_location(friend, int(end * 0.62), 1.45)
    key_location(friend, end, 1.7)

    for obj, phase in ((hero, 0), (friend, 6)):
        for frame in (1 + phase, int(end * 0.5) + phase, end):
            obj.location.z = 0.05 if frame % 2 else 0.0
            obj.keyframe_insert(data_path="location", index=2, frame=frame)

    for obj in (hero, friend, camera, orb):
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for point in fc.keyframe_points:
                    point.interpolation = "BEZIER"

    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    return scene


def story_lines(premise, duration):
    title = premise.strip() or BUILT_IN_IDEAS[0]
    low = title.lower()
    if "three lives" in low or "3 lives" in low:
        lines = [
            (0.0, 2.6, "EVERYONE IS BORN WITH THREE LIVES."),
            (2.6, 5.3, "I WAS BORN WITH ONLY ONE."),
            (5.3, 8.2, "MY FRIEND SAID I WAS JUST UNLUCKY."),
            (8.2, 11.4, "THEN THE WARNING ABOVE HIS HEAD TURNED RED."),
            (11.4, 15.0, "HE HAD JUST LOST HIS LAST LIFE."),
        ]
    elif "shadow" in low:
        lines = [
            (0.0, 2.8, "OUR SHADOWS SHOW TOMORROW."),
            (2.8, 5.5, "MINE WAS WAVING AT SOMEONE."),
            (5.5, 8.4, "BUT I WAS COMPLETELY ALONE."),
            (8.4, 11.5, "THEN A SECOND SHADOW APPEARED."),
            (11.5, 15.0, "AND IT WAS STANDING BEHIND ME."),
        ]
    elif "midnight" in low or "time freezes" in low:
        lines = [
            (0.0, 2.8, "EVERY NIGHT, TIME STOPS AT MIDNIGHT."),
            (2.8, 5.5, "EVERYONE FREEZES. EVERYONE EXCEPT ME."),
            (5.5, 8.4, "TONIGHT, SOMEONE ELSE MOVED."),
            (8.4, 11.5, "THEY LOOKED STRAIGHT AT ME."),
            (11.5, 15.0, "THEN THEY WHISPERED: YOU'RE LATE."),
        ]
    elif "superpower" in low:
        lines = [
            (0.0, 2.8, "EVERYONE GETS A NEW POWER EACH DAY."),
            (2.8, 5.5, "TODAY, I GOT THE POWER TO HEAR THOUGHTS."),
            (5.5, 8.4, "MY FRIEND WAS THINKING ABOUT RUNNING."),
            (8.4, 11.5, "THEN I HEARD MY OWN VOICE."),
            (11.5, 15.0, "IT SAID: DON'T TRUST HIM."),
        ]
    elif "lie" in low:
        lines = [
            (0.0, 2.8, "IN THIS WORLD, NOBODY CAN LIE."),
            (2.8, 5.5, "EXCEPT ME."),
            (5.5, 8.4, "I THOUGHT THAT MADE ME SPECIAL."),
            (8.4, 11.5, "UNTIL MY FRIEND SAID ONE THING."),
            (11.5, 15.0, "I CAN LIE TOO."),
        ]
    else:
        lines = [
            (0.0, 2.8, "EVERYONE THOUGHT THIS WORLD WAS NORMAL."),
            (2.8, 5.5, "UNTIL THE RULES CHANGED."),
            (5.5, 8.4, "MY FRIEND TOLD ME TO RUN."),
            (8.4, 11.5, "I ASKED WHY."),
            (11.5, 15.0, "THEN I SAW WHAT HE WAS HIDING."),
        ]

    scale = duration / 15.0
    return [(a * scale, b * scale, text) for a, b, text in lines]


def write_srt(lines, path):
    def stamp(seconds):
        millis = int(round(seconds * 1000))
        hours, millis = divmod(millis, 3_600_000)
        minutes, millis = divmod(millis, 60_000)
        seconds_i, millis = divmod(millis, 1000)
        return f"{hours:02}:{minutes:02}:{seconds_i:02},{millis:03}"

    with open(path, "w", encoding="utf-8") as handle:
        for index, (start, end, text) in enumerate(lines, 1):
            handle.write(f"{index}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n")


def main():
    args = parse_args()
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    work = output.parent / "render_frames"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)

    premise = args.premise.strip() or BUILT_IN_IDEAS[0]
    scene = make_scene(args.duration, premise)
    scene.render.filepath = str(work / "frame_")
    print(f"Rendering premise: {premise}", flush=True)
    bpy.ops.render.render(animation=True)

    srt_path = output.parent / "captions.srt"
    write_srt(story_lines(premise, args.duration), srt_path)
    pattern = str(work / "frame_%04d.png")
    command = [
        "ffmpeg", "-y", "-framerate", "15", "-start_number", "1",
        "-i", pattern, "-i", str(srt_path),
        "-vf", "subtitles=" + str(srt_path) + ":force_style='FontName=DejaVu Sans,FontSize=14,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=65'",
        "-c:v", "libx264", "-preset", "fast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-t", str(args.duration), str(output),
    ]
    print("Encoding MP4 preview...", flush=True)
    subprocess.run(command, check=True)
    if not output.is_file() or output.stat().st_size < 10_000:
        raise RuntimeError(f"MP4 output missing or unexpectedly small: {output}")
    print(f"Created preview: {output} ({output.stat().st_size} bytes)", flush=True)


# ---------------------------------------------------------------------------
# STORY SHORT V2
# A staged, multi-location sequence with a reusable block-character rig.
# The original prototype helpers above are retained for easy rollback.
# ---------------------------------------------------------------------------

def make_character(name, x, shirt, skin, pants, accent):
    root = bpy.data.objects.new(name + " Root", None)
    bpy.context.collection.objects.link(root)
    root.location = (x, 0.0, 0.0)

    torso = cube(name + " Torso", (x, 0.0, 2.0), (0.95, 0.58, 1.12), shirt, 0.10)
    head = cube(name + " Head", (x, -0.02, 2.92), (0.82, 0.70, 0.82), skin, 0.12)
    parent_keep_transform(torso, root)
    parent_keep_transform(head, root)

    for eye_x in (-0.18, 0.18):
        eye = cube(name + " Eye", (x + eye_x, -0.382, 3.02), (0.10, 0.035, 0.12), accent, 0.025)
        parent_keep_transform(eye, root)

    # Shoulder pivots make the arms visibly gesture and react.
    arm_pivots = []
    for side, sign in (("L", -1), ("R", 1)):
        pivot = bpy.data.objects.new(name + " " + side + " Arm Pivot", None)
        bpy.context.collection.objects.link(pivot)
        pivot.location = (x + sign * 0.58, 0.0, 2.43)
        parent_keep_transform(pivot, root)
        arm = cube(name + " " + side + " Arm", (x + sign * 0.68, 0.0, 1.94),
                   (0.34, 0.52, 1.02), skin, 0.07)
        parent_keep_transform(arm, pivot)
        arm_pivots.append(pivot)

    leg_pivots = []
    for side, sign in (("L", -1), ("R", 1)):
        pivot = bpy.data.objects.new(name + " " + side + " Leg Pivot", None)
        bpy.context.collection.objects.link(pivot)
        pivot.location = (x + sign * 0.25, 0.0, 1.05)
        parent_keep_transform(pivot, root)
        leg = cube(name + " " + side + " Leg", (x + sign * 0.25, 0.02, 0.53),
                   (0.40, 0.50, 1.02), pants, 0.06)
        parent_keep_transform(leg, pivot)
        leg_pivots.append(pivot)

    badge = cube(name + " Jacket Badge", (x, -0.303, 2.20), (0.24, 0.035, 0.18), accent, 0.025)
    parent_keep_transform(badge, root)
    return {"root": root, "arms": arm_pivots, "legs": leg_pivots}


def key_rotation(obj, frame, axis, value):
    obj.rotation_euler[axis] = value
    obj.keyframe_insert(data_path="rotation_euler", index=axis, frame=frame)


def key_root(rig, frame, x, z=0.0):
    rig["root"].location = (x, 0.0, z)
    rig["root"].keyframe_insert(data_path="location", frame=frame)


def add_label(body, location, size, mat, name):
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.align_x = "CENTER"
    curve.size = size
    curve.extrude = 0.006
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (math.radians(90), 0.0, 0.0)
    obj.data.materials.append(mat)
    return obj


def look_at(camera, target):
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def make_scene(duration, premise):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    random.seed(19)

    # Palette: saturated, readable, game-like materials with cinematic lighting.
    navy = material("Night backdrop", (0.012, 0.022, 0.055))
    floor = material("Ground", (0.075, 0.10, 0.16))
    wall = material("Warm interior wall", (0.28, 0.20, 0.16))
    wall_blue = material("School wall", (0.045, 0.12, 0.23))
    glass = material("Window glass", (0.035, 0.20, 0.32), metallic=0.2, roughness=0.22)
    teal = material("Kai teal hoodie", (0.025, 0.48, 0.56))
    orange = material("Milo orange hoodie", (0.92, 0.25, 0.055))
    skin = material("Character skin", (0.78, 0.48, 0.30))
    pants = material("Charcoal pants", (0.025, 0.04, 0.075))
    white = material("White details", (0.95, 0.97, 1.0))
    gold = material("Warm gold", (1.0, 0.57, 0.08), metallic=0.15)
    shadow_mat = material("Shadow black", (0.006, 0.009, 0.018), roughness=1.0)
    red = material("Warning red", (0.9, 0.025, 0.035), metallic=0.05)
    green = material("Neon exit", (0.06, 0.9, 0.42), metallic=0.1)

    # Three sets are built along one street; the camera cuts between them.
    locations = {"school": -18.0, "home": 0.0, "street": 18.0}
    for key, center in locations.items():
        cube(key + " floor", (center, 1.0, -0.22), (17, 18, 0.4), floor, 0.0)

    # SCHOOL: locker wall, notice board, windows and overhead lights.
    sx = locations["school"]
    cube("School back wall", (sx, 5.0, 4.0), (17, 0.5, 8), wall_blue, 0.0)
    for i in range(8):
        x = sx - 7.0 + i * 1.9
        locker = material("Locker color " + str(i), (0.08 + (i % 3) * 0.025, 0.22, 0.34))
        cube("School locker", (x, 4.68, 2.0), (1.55, 0.18, 3.7), locker, 0.08)
        cube("Locker handle", (x + 0.48, 4.55, 2.0), (0.07, 0.05, 0.32), gold, 0.02)
    cube("School notice board", (sx, 4.55, 5.55), (4.2, 0.18, 1.2), gold, 0.06)
    add_label("LOOK BEHIND YOU", (sx, 4.42, 5.42), 0.34, navy, "School board text")
    for x in (sx - 6.4, sx + 6.4):
        cube("School window", (x, 4.55, 5.4), (2.0, 0.08, 2.2), glass, 0.03)

    # HOME: living room with a doorway, couch and a tall mirror.
    hx = locations["home"]
    cube("Home back wall", (hx, 5.0, 4.0), (17, 0.5, 8), wall, 0.0)
    cube("Home doorway", (hx + 5.4, 4.55, 2.1), (2.0, 0.16, 4.2), navy, 0.02)
    couch = material("Couch fabric", (0.08, 0.25, 0.34))
    cube("Couch base", (hx - 4.0, 1.4, 0.75), (5.0, 1.5, 1.0), couch, 0.22)
    cube("Couch back", (hx - 4.0, 2.0, 1.65), (5.0, 0.45, 1.8), couch, 0.18)
    mirror = material("Mirror", (0.15, 0.42, 0.58), metallic=0.65, roughness=0.12)
    cube("Tall mirror frame", (hx + 3.0, 4.35, 2.6), (2.1, 0.22, 5.0), gold, 0.12)
    cube("Mirror surface", (hx + 3.0, 4.20, 2.6), (1.75, 0.05, 4.62), mirror, 0.05)
    add_label("TOMORROW", (hx + 3.0, 4.12, 5.0), 0.28, white, "Mirror title")

    # STREET: buildings, lamps, road markings and a bus-stop sign.
    tx = locations["street"]
    cube("Street skyline", (tx, 6.0, 5.0), (17, 0.6, 10), navy, 0.0)
    for i in range(7):
        x = tx - 7.0 + i * 2.25
        h = 3.0 + (i % 3) * 1.2
        bmat = glass if i % 2 else wall_blue
        cube("Street building", (x, 5.4, h / 2), (1.8, 0.8, h), bmat, 0.04)
        for z in range(1, int(h), 2):
            cube("Building lit window", (x, 4.95, z), (0.28, 0.04, 0.35), gold, 0.02)
    for x in (tx - 6.5, tx + 6.5):
        cube("Street lamp pole", (x, 2.5, 3.0), (0.14, 0.14, 6), pants, 0.03)
        cube("Street lamp", (x, 2.5, 6.1), (1.1, 0.5, 0.22), gold, 0.08)
    cube("Bus stop sign", (tx + 5.2, 3.8, 2.6), (0.16, 0.18, 5.0), pants, 0.03)
    cube("Bus stop panel", (tx + 5.2, 3.65, 4.5), (1.2, 0.15, 1.0), green, 0.04)

    kai = make_character("Kai", sx - 2.0, teal, skin, pants, white)
    milo = make_character("Milo", sx + 2.0, orange, skin, pants, gold)
    shade = make_character("Tomorrow Shadow", sx + 1.0, shadow_mat, shadow_mat, shadow_mat, red)

    # Shadow remains a distinct, readable silhouette and moves before Kai does.
    shade["root"].scale = (1.02, 0.82, 1.0)
    shade["root"].location.y = 2.2

    # Camera cuts are hard cuts (constant interpolation) between purposeful shots.
    bpy.ops.object.camera_add(location=(sx, -15.5, 5.1))
    camera = bpy.context.object
    camera.data.lens = 48
    bpy.context.scene.camera = camera

    fps = 15
    total = duration * fps
    beats = [
        (1, (sx, -15.5, 5.0), (sx, 0.0, 2.1)),                  # school wide
        (int(total*.15), (sx-3.0, -10.0, 3.9), (sx-1.0, 0.0, 2.6)), # Kai reaction
        (int(total*.30), (hx-2.0, -13.0, 4.8), (hx, 0.0, 2.1)), # mirror reveal
        (int(total*.47), (hx+2.4, -8.5, 3.5), (hx+3.0, 0.0, 2.8)), # mirror close
        (int(total*.63), (tx, -15.0, 5.0), (tx, 0.0, 2.0)),     # street
        (int(total*.78), (tx+3.0, -9.0, 3.8), (tx+1.2, 0.0, 2.6)), # shadow behind
        (int(total*.91), (tx-1.0, -7.5, 3.0), (tx+0.5, 0.0, 2.7)), # twist close
    ]
    for frame, loc, target in beats:
        camera.location = loc
        look_at(camera, target)
        camera.keyframe_insert(data_path="location", frame=frame)
        camera.keyframe_insert(data_path="rotation_euler", frame=frame)
    if camera.animation_data and camera.animation_data.action:
        for fc in camera.animation_data.action.fcurves:
            for point in fc.keyframe_points:
                point.interpolation = "CONSTANT"

    # Character blocking: school -> home -> street. The shadow acts first.
    key_root(kai, 1, sx-2.0)
    key_root(kai, int(total*.15), sx-0.7)
    key_root(kai, int(total*.30), hx-2.0)
    key_root(kai, int(total*.47), hx-0.4)
    key_root(kai, int(total*.63), tx-2.0)
    key_root(kai, int(total*.78), tx+0.1)
    key_root(kai, total, tx+0.6)

    key_root(milo, 1, sx+2.0)
    key_root(milo, int(total*.15), sx+2.3)
    key_root(milo, int(total*.30), hx-5.0)
    key_root(milo, int(total*.63), tx+3.0)
    key_root(milo, total, tx+3.0)

    key_root(shade, 1, sx+1.0)
    key_root(shade, int(total*.15), sx+2.8)
    key_root(shade, int(total*.30), hx+0.5)
    key_root(shade, int(total*.47), hx+3.0)
    key_root(shade, int(total*.63), tx+0.5)
    key_root(shade, int(total*.78), tx+1.5)
    key_root(shade, total, tx+1.5)

    # Expressive gestures and simple walk cycles at key story beats.
    for rig, start in ((kai, 1), (milo, 1), (shade, 1)):
        for idx, pivot in enumerate(rig["arms"]):
            key_rotation(pivot, start, 0, 0.0)
            key_rotation(pivot, int(total*.12), 0, (-0.65 if idx == 0 else 0.65))
            key_rotation(pivot, int(total*.20), 0, 0.0)
    key_rotation(kai["arms"][0], int(total*.17), 0, -1.05)  # points at shadow
    key_rotation(kai["arms"][0], int(total*.24), 0, 0.0)
    key_rotation(kai["arms"][1], int(total*.48), 0, -1.15)  # reaches toward mirror
    key_rotation(kai["arms"][1], int(total*.56), 0, 0.0)
    key_rotation(shade["arms"][0], int(total*.40), 0, -1.35) # mirror waves first
    key_rotation(shade["arms"][0], int(total*.53), 0, 0.0)
    key_rotation(shade["arms"][1], int(total*.82), 0, -1.4)  # points behind Kai
    key_rotation(kai["arms"][0], int(total*.84), 0, -1.2)    # Kai recoils
    key_rotation(kai["arms"][0], int(total*.90), 0, 0.0)

    for rig in (kai, milo, shade):
        for i, pivot in enumerate(rig["legs"]):
            key_rotation(pivot, 1, 0, 0.0)
            key_rotation(pivot, int(total*.10), 0, (0.45 if i == 0 else -0.45))
            key_rotation(pivot, int(total*.18), 0, (-0.45 if i == 0 else 0.45))
            key_rotation(pivot, int(total*.26), 0, 0.0)

    # Dramatic lighting: warm school, cold home, blue/red street contrast.
    bpy.ops.object.light_add(type="AREA", location=(sx, -7, 10))
    key = bpy.context.object
    key.data.energy = 1900
    key.data.shape = "DISK"
    key.data.size = 9
    key.rotation_euler = (math.radians(25), 0, 0)
    bpy.ops.object.light_add(type="AREA", location=(hx-4, -3, 6))
    warm = bpy.context.object
    warm.data.energy = 1300
    warm.data.color = (1.0, 0.55, 0.28)
    warm.data.size = 7
    bpy.ops.object.light_add(type="AREA", location=(tx+4, -3, 7))
    rim = bpy.context.object
    rim.data.energy = 1800
    rim.data.color = (0.12, 0.28, 1.0)
    rim.data.size = 6

    scene = bpy.context.scene
    engine_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    available_engines = {item.identifier for item in engine_items}
    if "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in available_engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "CYCLES"
    try:
        scene.eevee.taa_render_samples = 24
    except (AttributeError, TypeError):
        pass

    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total
    scene.world.color = (0.018, 0.018, 0.025)
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    return scene


def story_lines(premise, duration):
    low = premise.lower()
    if "shadow" not in low and "tomorrow" not in low:
        # First production pass deliberately uses one fully staged story.
        low = "your shadow shows tomorrow"
    beats = [
        (0.0, .10, "IN THIS WORLD, YOUR SHADOW SHOWS TOMORROW."),
        (.10, .21, "MILO LAUGHED. 'THAT'S JUST A MYTH.'"),
        (.21, .32, "THEN MY SHADOW MOVED BEFORE I DID."),
        (.32, .43, "I RAN HOME AND CHECKED THE MIRROR."),
        (.43, .55, "MY REFLECTION WAS WAVING AT ME."),
        (.55, .67, "BUT MY HANDS WERE BOTH DOWN."),
        (.67, .79, "THAT NIGHT, THE SHADOW FOLLOWED US."),
        (.79, .90, "IT POINTED BEHIND ME. I TURNED AROUND..."),
        (.90, 1.0, "MILO HAD NO SHADOW AT ALL."),
    ]
    return [(a*duration, b*duration, text) for a, b, text in beats]


if __name__ == "__main__":
    main()
