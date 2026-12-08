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
    parser.add_argument("--duration", type=int, choices=(15, 20, 25), default=15)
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


if __name__ == "__main__":
    main()
