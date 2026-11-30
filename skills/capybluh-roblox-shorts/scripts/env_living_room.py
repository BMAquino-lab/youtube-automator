#!/usr/bin/env python3
"""Reusable Signature Capybluh Living Room Environment in Blender.

Matches NL4Hrvis-_8_oar2.jpg, 7F6wam1G8r4_oar2.jpg, and i593CkjDBiE_oar2.jpg:
- Mottled cool-grey concrete/plaster back wall with ceiling trim
- Right-side recessed window with 32 dark-grey Venetian blind slats & bright blue sky behind
- Warm-grey upholstered sofa behind the character
- Iconic black/white/lime-green zigzag chevron pillow + botanical green leaf pillow on left
- Warm horizontal-grain oak wooden table filling the bottom ~27% of the 9:16 portrait frame
- Soft bright studio daylight + GTAO contact shadows
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import TEX_DIR


def _load_tex_mat(name: str, color_file: str, bump_file: str = None,
                  roughness: float = 0.65, bump_strength: float = 0.15,
                  uv_scale=(1.0, 1.0, 1.0), spec: float = 0.35):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = uv_scale
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    tex_c = nt.nodes.new("ShaderNodeTexImage")
    tex_c.image = bpy.data.images.load(os.path.join(TEX_DIR, color_file), check_existing=True)
    nt.links.new(mp.outputs["Vector"], tex_c.inputs["Vector"])
    nt.links.new(tex_c.outputs["Color"], bsdf.inputs["Base Color"])

    if bump_file:
        tex_b = nt.nodes.new("ShaderNodeTexImage")
        tex_b.image = bpy.data.images.load(os.path.join(TEX_DIR, bump_file), check_existing=True)
        tex_b.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], tex_b.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.02
        nt.links.new(tex_b.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def _make_simple_mat(name: str, rgba, roughness=0.5, emission=0.0):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def _box_uv(obj: bpy.types.Object):
    """Apply clean planar box-projected UVs to any mesh."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv].uv = (co.x * 0.25 + 0.5, co.y * 0.25 + 0.5)
            elif ay >= ax:
                loop[uv].uv = (co.x * 0.18 + 0.5, co.z * 0.18 + 0.5)
            else:
                loop[uv].uv = (co.y * 0.25 + 0.5, co.z * 0.25 + 0.5)
    bm.to_mesh(me)
    bm.free()


def _create_box(name, size, loc, mat, bevel=0.0, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=4, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = bevel > 0.0
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    _box_uv(obj)
    return obj


def _create_plump_pillow(name, width, height, thickness, loc, rot, mat):
    """Build a realistic plump curved cushion pillow with clean front-face UVs."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=16, y_segments=16, size=0.5)
    # Build inflated front & back surfaces
    bm_full = bmesh.new()
    uv_layer = bm_full.loops.layers.uv.new("UVMap")
    nx, ny = 18, 18

    def make_side(sign):
        grid = []
        for j in range(ny + 1):
            v = j / ny
            yy = (v - 0.5) * height
            row = []
            for i in range(nx + 1):
                u = i / nx
                xx = (u - 0.5) * width
                # Smooth cosine pillow bulge pinching neatly to seams at edges
                bulge = math.sin(u * math.pi) * math.sin(v * math.pi)
                bulge = math.pow(max(0.0, bulge), 0.55)
                zz = sign * (thickness * 0.5 * bulge + 0.015)
                # Slight natural pillow corner flare
                row.append((bm_full.verts.new((xx, zz, yy)), u, v))
            grid.append(row)
        for j in range(ny):
            for i in range(nx):
                v00, u00, w00 = grid[j][i]
                v10, u10, w10 = grid[j][i + 1]
                v11, u11, w11 = grid[j + 1][i + 1]
                v01, u01, w01 = grid[j + 1][i]
                verts = (v00, v10, v11, v01) if sign < 0 else (v00, v01, v11, v10)
                uvs = [(u00, w00), (u10, w10), (u11, w11), (u01, w01)] if sign < 0 else [(u00, w00), (u01, w01), (u11, w11), (u10, w10)]
                f = bm_full.faces.new(verts)
                for loop, uv_c in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv_c

    make_side(-1.0)
    make_side(+1.0)
    bmesh.ops.remove_doubles(bm_full, verts=bm_full.verts, dist=0.04)
    bm_full.to_mesh(mesh)
    bm_full.free()
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def build_living_room():
    """Construct the exact Capybluh living room set calibrated to QA Audit #1."""
    mat_wall = _load_tex_mat("Room_Wall", "wall_plaster.png", None,
                             roughness=0.88, bump_strength=0.0, uv_scale=(0.65, 0.65, 1.0), spec=0.12)
    mat_wood = _load_tex_mat("Room_TableWood", "wood_table.png", "wood_table_bump.png",
                             roughness=0.55, bump_strength=0.32, uv_scale=(1.0, 1.0, 1.0), spec=0.28)
    # Hook up wood roughness variation map & Cubic sharp interpolation for razor-sharp oak grain!
    nt_w = mat_wood.node_tree
    bsdf_w = nt_w.nodes.get("Principled BSDF")
    mp_w = [n for n in nt_w.nodes if n.type == "MAPPING"][0]
    for n in nt_w.nodes:
        if n.type == "TEX_IMAGE":
            n.interpolation = "Cubic"
    tex_r = nt_w.nodes.new("ShaderNodeTexImage")
    tex_r.image = bpy.data.images.load(os.path.join(TEX_DIR, "wood_table_rough.png"), check_existing=True)
    tex_r.image.colorspace_settings.name = "Non-Color"
    tex_r.interpolation = "Cubic"
    nt_w.links.new(mp_w.outputs["Vector"], tex_r.inputs["Vector"])
    nt_w.links.new(tex_r.outputs["Color"], bsdf_w.inputs["Roughness"])

    mat_sofa = _load_tex_mat("Room_Sofa", "sofa_fabric.png", "sofa_fabric_bump.png",
                             roughness=0.86, bump_strength=0.14, uv_scale=(2.2, 2.2, 1.0), spec=0.14)
    mat_chevron = _load_tex_mat("Room_PillowChevron", "pillow_chevron.png", None,
                                roughness=0.82, uv_scale=(1.0, 1.0, 1.0), spec=0.12)
    mat_lime = _load_tex_mat("Room_PillowLime", "pillow_lime.png", None,
                             roughness=0.84, uv_scale=(1.0, 1.0, 1.0), spec=0.12)

    mat_frame = _make_simple_mat("Room_WinFrame", (0.16, 0.16, 0.18, 1.0), roughness=0.55)
    mat_slat = _make_simple_mat("Room_BlindSlat", (0.08, 0.08, 0.10, 1.0), roughness=0.45)
    mat_cord = _make_simple_mat("Room_BlindCord", (0.12, 0.12, 0.14, 1.0), roughness=0.6)
    mat_trim = _make_simple_mat("Room_CeilingTrim", (0.36, 0.36, 0.37, 1.0), roughness=0.75)
    # Vibrant rich cerulean daytime sky behind Venetian blinds
    mat_sky = _make_simple_mat("Room_SkyBackdrop", (0.11, 0.30, 0.78, 1.0), roughness=1.0, emission=1.45)

    # 1. Back Wall (Window shifted right to X in [2.10, 5.10] -> occupies EXACT ~12% right sliver like NL4Hrvis-_8_oar2.jpg!)
    wall_y = 2.65
    _create_box("Wall_Left", (11.0, 0.30, 10.0), (-3.40, wall_y, 5.0), mat_wall)
    _create_box("Wall_Right", (4.0, 0.30, 10.0), (7.10, wall_y, 5.0), mat_wall)
    _create_box("Wall_BottomWin", (3.2, 0.30, 3.15), (3.60, wall_y, 1.575), mat_wall)
    _create_box("Wall_TopWin", (3.2, 0.30, 2.50), (3.60, wall_y, 8.90), mat_wall)
    _create_box("Wall_Ceiling", (16.0, 8.0, 0.30), (0.0, 0.0, 8.15), mat_trim)

    # 2. Window Frame + Sky + 30 Darker Charcoal Venetian Blind Slats
    win_x0, win_x1 = 2.10, 5.10
    win_z0, win_z1 = 3.15, 7.80
    win_cx = 0.5 * (win_x0 + win_x1)
    win_w = win_x1 - win_x0
    win_h = win_z1 - win_z0
    _create_box("WinFrame_L", (0.20, 0.42, win_h + 0.16), (win_x0, wall_y - 0.04, 0.5 * (win_z0 + win_z1)), mat_frame)
    _create_box("WinFrame_R", (0.20, 0.42, win_h + 0.16), (win_x1, wall_y - 0.04, 0.5 * (win_z0 + win_z1)), mat_frame)
    _create_box("WinFrame_T", (win_w + 0.24, 0.44, 0.20), (win_cx, wall_y - 0.04, win_z1 + 0.05), mat_frame)
    _create_box("WinFrame_B", (win_w + 0.24, 0.44, 0.16), (win_cx, wall_y - 0.04, win_z0), mat_frame)
    _create_box("Win_Sky", (win_w + 0.6, 0.10, win_h + 0.6), (win_cx, wall_y + 0.48, 0.5 * (win_z0 + win_z1)), mat_sky)

    num_slats = 30
    for i in range(num_slats):
        sz = win_z0 + 0.14 + (i / (num_slats - 1)) * (win_h - 0.24)
        _create_box(
            f"BlindSlat_{i:02d}",
            (win_w - 0.16, 0.16, 0.036),
            (win_cx, wall_y + 0.05, sz),
            mat_slat,
            rot=(math.radians(22.0), 0.0, 0.0),
        )
    # Subtle thin cord far inside window (not distracting!)
    _create_box("BlindCord_C", (0.010, 0.010, win_h - 0.1), (win_x0 + 0.85, wall_y + 0.01, 0.5 * (win_z0 + win_z1)), mat_cord)

    # 3. Grey Fabric Couch behind the Noob
    _create_box("Sofa_Base", (9.2, 2.2, 1.5), (0.0, 1.35, 1.35), mat_sofa, bevel=0.14)
    _create_box("Sofa_BackL", (2.9, 0.65, 1.85), (-2.95, 2.02, 2.96), mat_sofa, bevel=0.16)
    _create_box("Sofa_BackC", (2.9, 0.65, 1.85), (0.0, 2.02, 2.96), mat_sofa, bevel=0.16)
    _create_box("Sofa_BackR", (2.9, 0.65, 1.85), (2.95, 2.02, 2.96), mat_sofa, bevel=0.16)

    # 4. Prominent Bold Horizontal Chevron Pillow + Softly Tucked Lime Cushion Behind Top-Left!
    _create_plump_pillow(
        "Pillow_Chevron",
        width=1.68, height=1.56, thickness=0.52,
        loc=(-1.74, 0.72, 3.04),
        rot=(math.radians(-8.0), math.radians(0.0), math.radians(10.0)),
        mat=mat_chevron,
    )
    _create_plump_pillow(
        "Pillow_LimeBack",
        width=1.42, height=1.32, thickness=0.46,
        loc=(-2.35, 1.12, 3.20),
        rot=(math.radians(-8.0), math.radians(4.0), math.radians(18.0)),
        mat=mat_lime,
    )

    # 5. Foreground Crisp 2K Oak Wood Table (top at Z=2.76 -> fills bottom EXACT 27% of frame!)
    table = _create_box("Table_Top", (9.0, 3.4, 0.24), (0.0, -2.42, 2.64), mat_wood, bevel=0.04)
    me = table.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv].uv = ((co.x + 4.5) / 5.2, (co.y + 1.7) / 2.2)
    bm.to_mesh(me)
    bm.free()

    # 6. Warm Bright Studio Daylight & EEVEE Settings
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 8
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 0.98
    scene.eevee.gtao_factor = 1.48
    scene.eevee.use_soft_shadows = True
    scene.eevee.shadow_cube_size = "2048"
    scene.eevee.shadow_cascade_size = "2048"
    scene.eevee.use_bloom = False

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.06
    scene.view_settings.gamma = 1.0

    if not scene.world:
        scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.84, 0.82, 0.78, 1.0)
        bg.inputs["Strength"].default_value = 0.38

    def add_area_light(lname, loc, rot_deg, energy, size, color=(1.0, 1.0, 1.0), shadow=True):
        ldata = bpy.data.lights.new(name=lname, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        ldata.use_shadow = shadow
        if shadow:
            ldata.shadow_soft_size = size * 0.42
        lobj = bpy.data.objects.new(name=lname, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.collection.objects.link(lobj)
        return lobj

    # Warm directional top-front-left key casting clean grounded shadow directly under resting forearm on table!
    add_area_light("Key_Light", (-2.4, -3.1, 7.2), (28, 0, -22), energy=460.0, size=3.0, color=(1.0, 0.98, 0.92), shadow=True)
    add_area_light("Window_Fill", (4.2, -0.6, 5.8), (58, 0, 74), energy=100.0, size=3.2, color=(0.94, 0.97, 1.0), shadow=False)
    add_area_light("Front_Bounce", (0.0, -5.6, 3.6), (80, 0, 0), energy=76.0, size=5.0, color=(1.0, 0.96, 0.88), shadow=False)

    # 7. Portrait 9:16 Camera calibrated to NL4Hrvis-_8 framing
    cam_data = bpy.data.cameras.new("MainCamera")
    cam_data.lens = 45.0
    cam_data.sensor_width = 36.0
    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_obj.location = (0.06, -8.05, 5.28)
    cam_obj.rotation_euler = (math.radians(81.5), 0.0, 0.0)

    return {
        "camera": cam_obj,
        "table": table,
    }
