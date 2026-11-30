#!/usr/bin/env python3
"""Procedural 3D Potato Chips Foil Bag (Sealed, Balloon, Open), High-Contrast Toasted Chips & Wispy Wind Jets.

Used for Original Channel Pilot Short #2: 'Chips 2000 vs 2026 vs 2050'.
Upgraded per Chips Storyboard QA #1:
- High-contrast crimson-red + rich toasted amber-gold foil bag (separates sharply from #FFDF1C yellow Roblox arms!)
- Sealed crimped foil top seam (F1/F161/F321) -> POP open mouth -> Giant taut 2050 balloon bag -> Deflated flat bag!
- Rich crispy toasted golden-brown potato chips with dark browned edges & seasoning specks
- Dramatic 3-tier shrinkflation sizes: MASSIVE 2000 chip -> modest 2026 chip -> TINY jagged toasted 2050 crumb!
- Translucent Fresnel-faded wispy side-billowing cartoon wind streaks that leave a 100% clear center window over the face!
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
from paths import TEX_DIR, FONT_TITLE


def gen_chips_bag_texture():
    """Generate high-contrast crimson-red & deep golden-amber 'CHIPS CLASSIC' foil bag texture (front + back)."""
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np

    os.makedirs(TEX_DIR, exist_ok=True)
    w, h = 2048, 1024
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]

    # Rich deep fiery golden-orange-amber metallic gradient (zero yellow-on-yellow blending with Roblox arms!)
    grad = 0.5 + 0.5 * np.sin(y * math.pi)
    r = np.clip((218 + 26 * grad) * np.ones_like(x), 0, 255).astype(np.uint8)
    g = np.clip((108 + 38 * grad) * np.ones_like(x), 0, 255).astype(np.uint8)
    b = np.clip((10 + 12 * grad) * np.ones_like(x), 0, 255).astype(np.uint8)
    im = Image.fromarray(np.stack([r, g, b], axis=-1))
    draw = ImageDraw.Draw(im)

    # Bold CRIMSON-RED top & bottom metallic foil crimp bands on BOTH front and back!
    draw.rectangle([0, 0, w, 128], fill=(196, 18, 22))
    draw.rectangle([0, h - 128, w, h], fill=(196, 18, 22))
    draw.rectangle([0, 124, w, 138], fill=(255, 240, 180))
    draw.rectangle([0, h - 138, w, h - 124], fill=(255, 240, 180))
    for cy in range(0, 74, 10):
        c = (148, 12, 16) if (cy // 10) % 2 == 0 else (218, 32, 36)
        draw.rectangle([0, cy, w, cy + 10], fill=c)
        draw.rectangle([0, h - cy - 10, w, h - cy], fill=c)

    # Crisp dark crimson vertical side seams separating front & back clearly
    draw.rectangle([0, 0, 22, h], fill=(160, 16, 18))
    draw.rectangle([1012, 0, 1036, h], fill=(160, 16, 18))
    draw.rectangle([w - 22, 0, w, h], fill=(160, 16, 18))

    # FRONT (x in 0..1024): Iconic bold red crest + white outline + big "CHIPS" logo + toasted golden chips!
    cx, cy = 512, 415
    draw.ellipse([cx - 290, cy - 225, cx + 290, cy + 225], fill=(208, 18, 22), outline=(255, 255, 255), width=18)
    draw.rounded_rectangle([cx - 350, cy - 82, cx + 350, cy + 82], radius=36, fill=(196, 14, 18), outline=(255, 255, 255), width=14)

    font_path = FONT_TITLE
    f_big = ImageFont.truetype(font_path, 148)
    f_sub = ImageFont.truetype(font_path, 52)
    f_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)

    draw.text((cx - 268, cy - 84), "CHIPS", font=f_big, fill=(255, 255, 255), stroke_width=14, stroke_fill=(108, 8, 10))
    draw.text((cx - 148, cy + 102), "CLASSIC", font=f_sub, fill=(255, 240, 150), stroke_width=8, stroke_fill=(120, 14, 10))

    # Illustrated crispy toasted chips around lower front
    for (px, py, rx, ry) in [(290, 745, 115, 70), (515, 795, 130, 76), (745, 740, 115, 70), (410, 695, 95, 56), (640, 700, 95, 56)]:
        draw.ellipse([px - rx, py - ry, px + rx, py + ry], fill=(208, 128, 28), outline=(124, 62, 10), width=9)
        draw.ellipse([px - rx * 0.65, py - ry * 0.55, px + rx * 0.65, py + ry * 0.55], fill=(238, 174, 58))

    # BACK (x in 1024..2048): Bold crimson banner + crisp Nutrition Facts + high-contrast Barcode!
    draw.rounded_rectangle([1130, 165, 1930, 305], radius=22, fill=(196, 18, 22), outline=(255, 255, 255), width=8)
    draw.text((1205, 206), "100% CRISPY FUN!", font=f_sub, fill=(255, 255, 255))

    draw.rectangle([1145, 350, 1605, 825], fill=(255, 252, 242), outline=(28, 22, 18), width=7)
    draw.rectangle([1145, 350, 1605, 412], fill=(28, 22, 18))
    draw.text((1175, 366), "NUTRITION FACTS", font=f_sm, fill=(255, 255, 255))
    for i, (k, v) in enumerate([("Calories", "160"), ("Crispness", "100%"), ("Potatoes", "???"), ("Air Content", "EXTRA"), ("Sodium", "170mg")]):
        yy = 435 + i * 70
        draw.text((1175, yy), k, font=f_sm, fill=(25, 25, 25))
        draw.text((1455, yy), v, font=f_sm, fill=(196, 20, 22))
        draw.line([(1160, yy + 44), (1590, yy + 44)], fill=(175, 175, 175), width=2)

    # Compact high-contrast Barcode
    draw.rectangle([1655, 490, 1935, 780], fill=(255, 255, 255), outline=(28, 22, 18), width=5)
    rng = np.random.default_rng(77)
    bx = 1678
    while bx < 1912:
        bw = int(rng.choice([4, 6, 9]))
        draw.rectangle([bx, 512, min(bx + bw, 1912), 742], fill=(12, 12, 14))
        bx += bw + int(rng.choice([4, 6]))

    out = os.path.join(TEX_DIR, "chips_bag.png")
    im.save(out)
    print(f"Generated high-contrast crimson-amber {out}")
    return out


def _make_bag_mat(name="ChipsBag_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = 0.26
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(TEX_DIR, "chips_bag.png"), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bump_path = os.path.join(TEX_DIR, "oreo_pack_bump.png")
    if os.path.exists(bump_path):
        tex_b = nt.nodes.new("ShaderNodeTexImage")
        tex_b.image = bpy.data.images.load(bump_path, check_existing=True)
        tex_b.image.colorspace_settings.name = "Non-Color"
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.24
        bump.inputs["Distance"].default_value = 0.016
        nt.links.new(tex_b.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_foil_inside_mat(name="ChipsInside_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.17, 0.20, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.34
    return mat


def _make_chip_mat(name="PotatoChip_Mat", dark_crumb: bool = False):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    # Rich toasted crispy golden-brown kettle-chip shading + baked seasoning specks!
    # Pops razor-sharp against bright lemon-yellow (#FFDF1C) Roblox hands!
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 16.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    # High-frequency seasoning specks
    specks = nt.nodes.new("ShaderNodeTexNoise")
    specks.inputs["Scale"].default_value = 75.0
    specks.inputs["Detail"].default_value = 4.0
    nt.links.new(tex_coord.outputs["Object"], specks.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    if dark_crumb:
        # Extra-toasted deep golden-brown crumb for maximum contrast at tiny size on yellow palm!
        ramp.color_ramp.elements[0].position = 0.28
        ramp.color_ramp.elements[0].color = (0.18, 0.06, 0.01, 1.0)
        ramp.color_ramp.elements[1].position = 0.76
        ramp.color_ramp.elements[1].color = (0.48, 0.19, 0.025, 1.0)
    else:
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (0.28, 0.11, 0.015, 1.0)
        e_mid = ramp.color_ramp.elements.new(0.55)
        e_mid.color = (0.52, 0.23, 0.03, 1.0)
        ramp.color_ramp.elements[2].position = 0.85
        ramp.color_ramp.elements[2].color = (0.70, 0.34, 0.05, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    # Multiply subtle dark roasted seasoning specks
    sp_ramp = nt.nodes.new("ShaderNodeValToRGB")
    sp_ramp.color_ramp.elements[0].position = 0.62
    sp_ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    sp_ramp.color_ramp.elements[1].position = 0.78
    sp_ramp.color_ramp.elements[1].color = (0.45, 0.28, 0.16, 1.0)
    nt.links.new(specks.outputs["Fac"], sp_ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.85
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(sp_ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.58
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    return mat


def _make_air_puff_mat(name="AirPuff_Mat"):
    """Wispy translucent Fresnel-faded cartoon air-stream shader (NEVER opaque white snowballs!)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.blend_method = "BLEND"
    mat.shadow_method = "NONE"
    mat.use_backface_culling = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.98, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.94, 0.98, 1.0, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.18

    # Soft center-faded wispy steam/air opacity (max ~0.34 in center, fades to 0.0 at silhouette edges!)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.34, 0.34, 0.34, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.02, 0.02, 0.02, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Alpha"])
    return mat


def create_chips_bag(name: str = "ChipsBag", width: float = 0.94, height: float = 1.24,
                     puffiness: float = 0.36, open_top: bool = True, balloon: bool = False) -> bpy.types.Object:
    """Create a glossy inflated pillow foil chips bag standing along Z.
    - open_top=False: SEALED crimped flat foil top seam (for before-rip frames & 2050 balloon bag!)
    - open_top=True: Flared open mouth with dark metallic interior (after rip!)
    - balloon=True: Comically taut over-inflated spherical-pillow balloon bag about to explode!
    """
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    nz = 26
    nt = 36

    rings = []
    for iz in range(nz + 1):
        v = iz / nz  # 0 = bottom crimped edge, 1 = top edge
        z = (v - 0.5) * height

        if v < 0.11:
            pinch = v / 0.11
            sy = 0.04 + 0.96 * math.sin(pinch * math.pi * 0.5) * (0.45 if not balloon else 0.72)
            sx = 1.05 - 0.05 * pinch
        elif not open_top and v > 0.89:
            # SEALED FLAT CRIMPED FOIL TOP SEAM! Zero hole before opening!
            pinch = (1.0 - v) / 0.11
            sy = 0.04 + 0.96 * math.sin(pinch * math.pi * 0.5) * (0.45 if not balloon else 0.72)
            sx = 1.05 - 0.05 * pinch
        elif open_top and v > 0.85:
            t_top = (v - 0.85) / 0.15
            sy = 0.72 + 0.14 * t_top
            sx = 1.0 + 0.06 * t_top
        else:
            if balloon:
                bulge = math.sin(v * math.pi) ** 0.48
                sy = 0.35 + 0.95 * bulge
                sx = 0.98 + 0.24 * bulge
            else:
                bulge = math.sin(v * math.pi) ** 0.65
                sy = 0.25 + 0.85 * bulge
                sx = 0.94 + 0.08 * bulge

        crinkle = 1.0 + (0.008 if balloon else 0.024) * math.sin(v * 22.0)
        ring = []
        for it in range(nt + 1):
            u = it / nt  # u in [0,0.5] front (-Y), u in [0.5,1.0] back (+Y)
            ang = u * 2.0 * math.pi
            px = -math.cos(ang) * (width * 0.5) * sx * crinkle
            py = -math.sin(ang) * puffiness * sy * crinkle
            pz = z
            if iz == nz and open_top:
                pz += 0.018 * math.sin(u * 16.0 * math.pi)
            vert = bm.verts.new((px, py, pz))
            ring.append((vert, u, v))
        rings.append(ring)

    for iz in range(nz):
        for it in range(nt):
            v00, u00, w00 = rings[iz][it]
            v10, u10, w10 = rings[iz][it + 1]
            v11, u11, w11 = rings[iz + 1][it + 1]
            v01, u01, w01 = rings[iz + 1][it]
            f = bm.faces.new((v00, v10, v11, v01))
            f.material_index = 0
            for loop, uv_c in zip(f.loops, [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]):
                loop[uv_layer].uv = uv_c

    # Bottom flat crimped seal
    bot_c = bm.verts.new((0.0, 0.0, -height * 0.5))
    for it in range(nt):
        v0, _, _ = rings[0][it]
        v1, _, _ = rings[0][it + 1]
        f = bm.faces.new((bot_c, v1, v0))
        f.material_index = 0

    if open_top:
        # Dark recessed inner foil cavity when opened
        in_c = bm.verts.new((0.0, 0.0, -height * 0.15))
        for it in range(nt):
            v0, _, _ = rings[nz][it]
            v1, _, _ = rings[nz][it + 1]
            f = bm.faces.new((v0, v1, in_c))
            f.material_index = 1
    else:
        # Sealed top crimped foil edge
        top_c = bm.verts.new((0.0, 0.0, height * 0.5))
        for it in range(nt):
            v0, _, _ = rings[nz][it]
            v1, _, _ = rings[nz][it + 1]
            f = bm.faces.new((top_c, v0, v1))
            f.material_index = 0

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(_make_bag_mat())
    obj.data.materials.append(_make_foil_inside_mat())
    bpy.context.collection.objects.link(obj)
    return obj


def create_potato_chip(name: str, radius: float = 0.24, curl: float = 0.068,
                       thickness: float = 0.026, jagged_crumb: bool = False) -> bpy.types.Object:
    """Create a realistic toasted golden-brown saddle-curved potato chip (or tiny jagged broken crumb shard)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if jagged_crumb:
        # Irregular crisp triangular broken potato chip crumb shard!
        pts = [
            (-radius * 1.10, -radius * 0.65, 0.008),
            (radius * 0.95,  -radius * 0.50, -0.006),
            (radius * 0.55,   radius * 0.78, 0.012),
            (-radius * 0.35,  radius * 0.85, -0.004),
            (-radius * 0.95,  radius * 0.15, 0.005),
        ]
        vs = [bm.verts.new(p) for p in pts]
        bm.faces.new(vs)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
    else:
        bmesh.ops.create_grid(bm, x_segments=12, y_segments=12, size=radius)
        to_del = []
        for v in bm.verts:
            nx = v.co.x / radius
            ny = v.co.y / (radius * 0.84)
            if nx * nx + ny * ny > 1.06:
                to_del.append(v)
            else:
                # Realistic rippled kettle-chip saddle curvature!
                v.co.z = curl * (nx * nx - ny * ny) + 0.018 * math.sin(nx * 5.0)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(_make_chip_mat("PotatoCrumb_Mat" if jagged_crumb else "PotatoChip_Mat", dark_crumb=jagged_crumb))
    mod = obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = thickness
    bpy.context.collection.objects.link(obj)
    return obj


def create_chip_mountain(name: str = "ChipMountain_2000", count: int = 24) -> bpy.types.Object:
    """Build a hilarious overflowing fountain/mound of 24 toasted curved chips for 2000!"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for i in range(count):
        ang = i * 2.39996
        r = 0.08 + 0.34 * math.sqrt(i / count)
        z = 0.40 - 0.42 * (i / count)
        ch = create_potato_chip(f"{name}_c{i:02d}", radius=0.22, curl=0.072)
        ch.parent = root
        ch.location = (math.cos(ang) * r, math.sin(ang) * r * 0.75, z)
        ch.rotation_euler = (
            math.radians(25 + (i * 37) % 65),
            math.radians(-30 + (i * 53) % 60),
            ang,
        )
    return root


def create_air_puff_cloud(name: str = "AirPuff") -> bpy.types.Object:
    """Create wispy translucent side-billowing cartoon wind jets & curls that frame the head (100% CLEAR FACE!)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    mat = _make_air_puff_mat()

    # Twin symmetrical sweeping wind ribbons + wispy side plumes strictly OUTSIDE |x| >= 0.72 so eyes/mouth are 100% clear!
    specs = [
        # (x, y, z, scale_xyz, rot_deg)
        (-0.82, -0.05, 0.25, (0.34, 0.14, 0.14), (0, 0, -34)),
        (-1.18,  0.02, 0.62, (0.42, 0.18, 0.18), (0, 0, -52)),
        (-1.42,  0.08, 1.05, (0.28, 0.22, 0.22), (0, 0, -18)),
        ( 0.82, -0.05, 0.25, (0.34, 0.14, 0.14), (0, 0,  34)),
        ( 1.18,  0.02, 0.62, (0.42, 0.18, 0.18), (0, 0,  52)),
        ( 1.42,  0.08, 1.05, (0.28, 0.22, 0.22), (0, 0,  18)),
        # High swirling wisps well ABOVE the crown of his head (Z >= 1.55)
        (-0.55,  0.05, 1.52, (0.32, 0.14, 0.12), (0, 0, -24)),
        ( 0.55,  0.05, 1.52, (0.32, 0.14, 0.12), (0, 0,  24)),
    ]
    for i, (ox, oy, oz, sc, rot) in enumerate(specs):
        mesh = bpy.data.meshes.new(f"{name}_w{i}")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0)
        bm.to_mesh(mesh)
        bm.free()
        for p in mesh.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(f"{name}_w{i}", mesh)
        o.location = (ox, oy, oz)
        o.scale = sc
        o.rotation_euler = tuple(math.radians(a) for a in rot)
        o.data.materials.append(mat)
        o.parent = root
        bpy.context.collection.objects.link(o)
    return root


if __name__ == "__main__":
    gen_chips_bag_texture()
