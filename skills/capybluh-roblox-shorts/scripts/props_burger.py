#!/usr/bin/env python3
"""Procedural 3D Fast-Food Hinged Burger Clamshell Box, Triple Deluxe 2000 Burger, Flat Mini 2026 Burger & 2050 Sesame Seed.

Used for Episode #3: 'Burger 2000 vs 2026 vs 2050'.
Follows capybluh-roblox-shorts prop contrast & multi-state rules:
- Bold crimson-red & warm-cream hinged fast-food clamshell carton (closed at start -> animates wide open -128 deg!)
- Deep toasted brioche golden-brown buns (#A65E18), dark charbroiled beef patties, melted cheddar corners,
  ruffled vibrant green lettuce, juicy red tomato slices -> razor-sharp contrast against #FFDF1C yellow Roblox hands!
- Dramatic 3-tier shrinkflation contrast:
  * 2000: Towering overflowing TRIPLE deluxe cheeseburger
  * 2026: Sad squashed pancake-flat mini fast-food burger
  * 2050: One lonely deeply-toasted chestnut-amber sesame seed teardrop with crisp contact shadow!
"""
from __future__ import annotations
import math
import os
try:
    import bpy
    import bmesh
    from mathutils import Vector
except ImportError:
    bpy = None
    bmesh = None
    Vector = None

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import TEX_DIR, FONT_TITLE as FONT_BLACK


def gen_burger_box_texture():
    """Generate crisp crimson-red & warm-cream classic fast-food 'BURGER' clamshell box texture."""
    from PIL import Image, ImageDraw, ImageFont

    os.makedirs(TEX_DIR, exist_ok=True)
    w, h = 1024, 1024
    im = Image.new("RGB", (w, h), (196, 20, 26))
    draw = ImageDraw.Draw(im)

    # Crisp warm-cream & gold classic diner border stripes
    draw.rectangle([28, 28, w - 28, h - 28], outline=(255, 244, 214), width=18)
    draw.rectangle([56, 56, w - 56, h - 56], outline=(245, 186, 36), width=10)

    # Classic diner diamond badge in center of top lid / front face
    cx, cy = 512, 512
    draw.ellipse([cx - 330, cy - 235, cx + 330, cy + 235], fill=(255, 245, 222), outline=(245, 186, 36), width=16)
    draw.rounded_rectangle([cx - 380, cy - 95, cx + 380, cy + 95], radius=38, fill=(192, 16, 22), outline=(255, 245, 222), width=14)

    f_big = ImageFont.truetype(FONT_BLACK, 128)
    f_sub = ImageFont.truetype(FONT_BLACK, 48)
    draw.text((cx - 306, cy - 74), "BURGER", font=f_big, fill=(255, 255, 255), stroke_width=12, stroke_fill=(96, 8, 12))
    draw.text((cx - 170, cy + 124), "DELUXE", font=f_sub, fill=(192, 16, 22), stroke_width=5, stroke_fill=(255, 245, 222))
    draw.text((cx - 146, cy - 178), "CLASSIC", font=f_sub, fill=(192, 16, 22), stroke_width=5, stroke_fill=(255, 245, 222))

    out = os.path.join(TEX_DIR, "burger_box.png")
    im.save(out)
    print(f"Generated {out}")
    return out


def _make_mat(name: str, rgba, roughness=0.5, spec=0.3, bump_scale=0.0, bump_str=0.0, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    if bump_str > 0.0 and bump_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_box_lid_mat(name="BurgerBox_TopMat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(TEX_DIR, "burger_box.png"), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _make_tapered_clamshell_half(name: str, w_base: float, d_base: float, w_rim: float, d_rim: float,
                                 h: float, invert_z: bool, mat_out, mat_in, mat_top=None) -> bpy.types.Object:
    """Create a hollow thin-walled tapered fast-food clamshell carton half (bottom tray or top lid)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    # Outer 4-corner ring at z0 (closed end) and z1 (open rim), plus inner cavity!
    z0, z1 = (0.0, h) if not invert_z else (h, 0.0)
    t = 0.025  # cardboard wall thickness

    def make_rect(wx, dy, zv):
        return [
            bm.verts.new((-wx * 0.5, -dy * 0.5, zv)),
            bm.verts.new(( wx * 0.5, -dy * 0.5, zv)),
            bm.verts.new(( wx * 0.5,  dy * 0.5, zv)),
            bm.verts.new((-wx * 0.5,  dy * 0.5, zv)),
        ]

    o_base = make_rect(w_base, d_base, z0)
    o_rim  = make_rect(w_rim,  d_rim,  z1)
    i_rim  = make_rect(w_rim - 2 * t,  d_rim - 2 * t,  z1)
    i_base = make_rect(w_base - 2 * t, d_base - 2 * t, z0 + (t if not invert_z else -t))

    # Outer closed face (bottom of tray or TOP of lid — gets BURGER label!)
    f_closed = bm.faces.new(list(reversed(o_base)) if not invert_z else o_base)
    f_closed.material_index = 2 if mat_top else 0
    uvs_quad = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for lp, uv_c in zip(f_closed.loops, uvs_quad):
        lp[uv_layer].uv = uv_c

    # Inner floor/ceiling of cavity
    f_in = bm.faces.new(i_base if not invert_z else list(reversed(i_base)))
    f_in.material_index = 1

    # Outer walls, rim lip, and inner walls
    for j in range(4):
        jn = (j + 1) % 4
        if not invert_z:
            fo = bm.faces.new((o_base[j], o_base[jn], o_rim[jn], o_rim[j]))
            fr = bm.faces.new((o_rim[j], o_rim[jn], i_rim[jn], i_rim[j]))
            fi = bm.faces.new((i_rim[j], i_rim[jn], i_base[jn], i_base[j]))
        else:
            fo = bm.faces.new((o_rim[j], o_rim[jn], o_base[jn], o_base[j]))
            fr = bm.faces.new((i_rim[j], i_rim[jn], o_rim[jn], o_rim[j]))
            fi = bm.faces.new((i_base[j], i_base[jn], i_rim[jn], i_rim[j]))
        # Front wall (-Y, j==0) also shows BURGER logo nicely on closed box!
        fo.material_index = 2 if (mat_top and j == 0) else 0
        for lp, uv_c in zip(fo.loops, [(0.0, 0.22), (1.0, 0.22), (1.0, 0.78), (0.0, 0.78)]):
            lp[uv_layer].uv = uv_c
        fr.material_index = 1
        fi.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat_out)
    obj.data.materials.append(mat_in)
    if mat_top:
        obj.data.materials.append(mat_top)
    bpy.context.collection.objects.link(obj)
    return obj


def create_burger_box(name: str = "BurgerBox") -> dict:
    """Create animated hinged crimson-red fast-food clamshell burger carton!
    Returns {'root': root_empty, 'lid_hinge': hinge_empty}.
    Rotate lid_hinge.rotation_euler.x from 0 deg (CLOSED) -> -135 deg / -158 deg (WIDE OPEN)!
    """
    mat_red = _make_mat("BurgerBox_Red", (0.76, 0.06, 0.08, 1.0), roughness=0.44, spec=0.32)
    mat_in  = _make_mat("BurgerBox_Inside", (0.92, 0.86, 0.74, 1.0), roughness=0.78, spec=0.12)
    mat_lbl = _make_box_lid_mat("BurgerBox_Label")

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)

    # Wider tray with lower sleeker front lip (h=0.22) so 2000 burger never clips walls & 2026 mini-burger reads instantly!
    tray = _make_tapered_clamshell_half(
        f"{name}_Tray",
        w_base=0.92, d_base=0.80, w_rim=1.06, d_rim=0.90,
        h=0.22, invert_z=False, mat_out=mat_red, mat_in=mat_in, mat_top=mat_lbl,
    )
    tray.parent = root
    tray.location = (0.0, 0.0, 0.0)

    # Back-top hinge Empty at (0, +0.45, 0.22)
    hinge = bpy.data.objects.new(f"{name}_LidHinge", None)
    hinge.parent = root
    hinge.location = (0.0, 0.45, 0.22)
    bpy.context.collection.objects.link(hinge)

    # Top lid shifted forward -0.45 relative to hinge so it sits flush over tray when rot_x=0!
    lid = _make_tapered_clamshell_half(
        f"{name}_Lid",
        w_base=0.94, d_base=0.82, w_rim=1.08, d_rim=0.92,
        h=0.30, invert_z=True, mat_out=mat_red, mat_in=mat_in, mat_top=mat_lbl,
    )
    lid.parent = hinge
    lid.location = (0.0, -0.45, 0.0)

    return {"root": root, "lid_hinge": hinge, "tray": tray, "lid": lid}


def _create_bun_half(name: str, radius: float, height: float, is_top: bool, mat) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if is_top:
        # Plump rounded brioche dome bun
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
        for v in bm.verts:
            if v.co.z < 0.0:
                v.co.z *= 0.14
            v.co.x *= radius
            v.co.y *= radius
            v.co.z *= height
    else:
        # Classic slightly rounded bottom heel bun
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32,
                              radius1=radius * 0.94, radius2=radius, depth=height)
        rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        bmesh.ops.bevel(bm, geom=rim, offset=min(height * 0.35, 0.045), segments=4, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def _create_patty(name: str, radius: float, thickness: float, mat) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32,
                          radius1=radius, radius2=radius, depth=thickness)
    rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
    bmesh.ops.bevel(bm, geom=rim, offset=min(thickness * 0.38, 0.03), segments=3, affect="EDGES", clamp_overlap=True)
    # Organic bumpy handmade beef silhouette
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x)
        wob = 1.0 + 0.032 * math.sin(ang * 5.0) + 0.020 * math.cos(ang * 9.0)
        v.co.x *= wob
        v.co.y *= wob
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def _create_cheese_slice(name: str, half_size: float, droop: float, mat) -> bpy.types.Object:
    """Square cheddar slice with melted corners drooping realistically over the beef patty!"""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=10, y_segments=10, size=half_size)
    for v in bm.verts:
        r2 = (v.co.x / half_size) ** 2 + (v.co.y / half_size) ** 2
        if r2 > 0.72:
            v.co.z = -droop * ((r2 - 0.72) ** 1.35)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = 0.018
    bpy.context.collection.objects.link(obj)
    return obj


def _create_lettuce_ring(name: str, radius: float, mat) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=14, y_segments=14, size=radius * 1.04)
    to_del = []
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y) / radius
        ang = math.atan2(v.co.y, v.co.x)
        if r > 1.06 + 0.09 * math.sin(ang * 7.0):
            to_del.append(v)
        else:
            v.co.z = 0.032 * (r ** 1.4) * math.sin(ang * 9.0) + 0.014 * math.cos(ang * 5.0)
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = 0.014
    bpy.context.collection.objects.link(obj)
    return obj


def _create_sesame_seed_mesh(name: str, length: float, width: float, height: float, mat) -> bpy.types.Object:
    """Classic pointed oval teardrop sesame seed mesh."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
    for v in bm.verts:
        taper = 1.0 - 0.45 * max(0.0, v.co.x)
        v.co.x *= length * 0.5
        v.co.y *= (width * 0.5) * taper
        v.co.z *= (height * 0.5) * (0.85 + 0.15 * taper)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def create_burger(name: str, variant: str = "2000") -> bpy.types.Object:
    """Create 3D Burger prop with origin at BOTTOM CENTER (Z=0 rests flush on tabletop/hand!):
    - variant='2000': TOWERING overflowing triple deluxe cheeseburger (fits cleanly inside open tray!)
    - variant='2026': Sad squashed pancake-flat mini fast-food burger
    """
    mat_bun     = _make_mat("Burger_Bun",     (0.56, 0.24, 0.04, 1.0), roughness=0.46, spec=0.32, bump_scale=28.0, bump_str=0.14, coat=0.25)
    mat_patty   = _make_mat("Burger_Patty",   (0.14, 0.045, 0.018, 1.0), roughness=0.68, spec=0.20, bump_scale=42.0, bump_str=0.42)
    mat_cheese  = _make_mat("Burger_Cheese",  (0.92, 0.44, 0.02, 1.0), roughness=0.26, spec=0.45, coat=0.35)
    mat_lettuce = _make_mat("Burger_Lettuce", (0.10, 0.46, 0.06, 1.0), roughness=0.48, spec=0.30, bump_scale=22.0, bump_str=0.22)
    mat_tomato  = _make_mat("Burger_Tomato",  (0.76, 0.04, 0.03, 1.0), roughness=0.18, spec=0.55, coat=0.55)
    mat_seed_w  = _make_mat("Burger_SeedW",   (0.95, 0.88, 0.68, 1.0), roughness=0.42, spec=0.28)

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)

    if variant == "2000":
        # TOWERING TRIPLE DELUXE CHEESEBURGER (tightened radius=0.30 so it clears tray walls 100%!)
        rad = 0.30
        z = 0.0

        bot = _create_bun_half(f"{name}_BotBun", rad, 0.10, is_top=False, mat=mat_bun)
        bot.parent = root; bot.location = (0, 0, z + 0.05)
        z += 0.095

        let1 = _create_lettuce_ring(f"{name}_Lettuce1", rad * 1.04, mat_lettuce)
        let1.parent = root; let1.location = (0, 0, z + 0.015)
        z += 0.035

        for i in range(3):
            p = _create_patty(f"{name}_Patty{i}", rad * 1.02, 0.098, mat_patty)
            p.parent = root; p.location = (0, 0, z + 0.049)
            z += 0.094

            if i < 2:
                ch = _create_cheese_slice(f"{name}_Cheese{i}", rad * 0.94, droop=0.09, mat=mat_cheese)
                ch.parent = root
                ch.location = (0, 0, z + 0.008)
                ch.rotation_euler = (0, 0, math.radians(22 + i * 42))
                z += 0.022

            if i == 1:
                for ti, (tx, ty) in enumerate([(-0.10, -0.09), (0.12, -0.05), (0.0, 0.10)]):
                    tm = _create_patty(f"{name}_Tom{ti}", 0.125, 0.038, mat_tomato)
                    tm.parent = root; tm.location = (tx, ty, z + 0.018)
                z += 0.038

        let2 = _create_lettuce_ring(f"{name}_Lettuce2", rad * 1.04, mat_lettuce)
        let2.parent = root; let2.location = (0, 0, z + 0.015)
        let2.rotation_euler = (0, 0, math.radians(38))
        z += 0.035

        top_h = 0.21
        top = _create_bun_half(f"{name}_TopBun", rad * 1.02, top_h, is_top=True, mat=mat_bun)
        top.parent = root; top.location = (0, 0, z)

        for si in range(18):
            ang = si * 2.39996
            rr = 0.05 + 0.21 * math.sqrt(si / 18.0)
            nx = rr / (rad * 1.02)
            sz = top_h * math.sqrt(max(0.05, 1.0 - nx * nx))
            sd = _create_sesame_seed_mesh(f"{name}_Seed{si:02d}", 0.048, 0.026, 0.016, mat_seed_w)
            sd.parent = root
            sd.location = (math.cos(ang) * rr, math.sin(ang) * rr, z + sz - 0.002)
            sd.rotation_euler = (math.radians(28 * nx * math.sin(ang)), math.radians(-28 * nx * math.cos(ang)), ang)

    elif variant == "2026":
        # SAD SQUASHED FLAT MINI BURGER (immediately readable inside open tray & pathetic on palm!)
        rad = 0.21
        z = 0.0

        bot = _create_bun_half(f"{name}_BotBun", rad, 0.046, is_top=False, mat=mat_bun)
        bot.parent = root; bot.location = (0, 0, z + 0.023)
        z += 0.044

        p = _create_patty(f"{name}_Patty0", rad * 0.92, 0.028, mat_patty)
        p.parent = root; p.location = (0, 0, z + 0.014)
        z += 0.028

        ch = _create_cheese_slice(f"{name}_Cheese0", rad * 0.78, droop=0.024, mat=mat_cheese)
        ch.parent = root; ch.location = (0.03, -0.02, z + 0.005)
        ch.rotation_euler = (0, 0, math.radians(18))
        z += 0.012

        top_h = 0.068
        top = _create_bun_half(f"{name}_TopBun", rad, top_h, is_top=True, mat=mat_bun)
        top.parent = root; top.location = (0, 0, z)

        for si, (sx, sy) in enumerate([(-0.07, -0.05), (0.08, -0.04), (0.0, 0.07), (-0.02, -0.09)]):
            rr = math.hypot(sx, sy) / rad
            sz = top_h * math.sqrt(max(0.05, 1.0 - rr * rr))
            sd = _create_sesame_seed_mesh(f"{name}_Seed{si}", 0.036, 0.019, 0.012, mat_seed_w)
            sd.parent = root; sd.location = (sx, sy, z + sz - 0.001)

    return root


def create_single_sesame_seed_2050(name: str = "SesameSeed_2050") -> bpy.types.Object:
    """One pathetic tiny deeply-toasted chestnut-amber sesame seed (1.3x pop scale against bright yellow palm!)."""
    mat = bpy.data.materials.new(name="SesameSeed2050_Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.20, 0.08, 0.015, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.54, 0.26, 0.06, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.38
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35

    obj = _create_sesame_seed_mesh(name, length=0.188, width=0.114, height=0.068, mat=mat)
    for v in obj.data.vertices:
        v.co.z += 0.034
    obj.data.update()
    return obj


if __name__ == "__main__":
    gen_burger_box_texture()
