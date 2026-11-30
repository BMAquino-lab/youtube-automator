#!/usr/bin/env python3
"""Procedural 3D Oreo Wrapper Sleeve and 3D Oreo Cookies (2000 Mega / 2026 Normal / 2050 Paper-Thin)."""
import math
import os
import bpy
import bmesh
from mathutils import Vector

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import TEX_DIR


def _make_oreo_pack_mat(name="OreoPack_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.22

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(TEX_DIR, "oreo_pack.png"), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    bump_path = os.path.join(TEX_DIR, "oreo_pack_bump.png")
    if os.path.exists(bump_path):
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = bpy.data.images.load(bump_path, check_existing=True)
        tb.image.colorspace_settings.name = "Non-Color"
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.28
        bmp.inputs["Distance"].default_value = 0.018
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        # Roughness variation from foil crinkles (0.22..0.38)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 0.22
        mr.inputs["To Max"].default_value = 0.38
        nt.links.new(tb.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def _make_wafer_mat(name="OreoWafer_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22

    tex_c = nt.nodes.new("ShaderNodeTexImage")
    tex_c.image = bpy.data.images.load(os.path.join(TEX_DIR, "oreo_wafer_col.png"), check_existing=True)
    nt.links.new(tex_c.outputs["Color"], bsdf.inputs["Base Color"])

    tex_b = nt.nodes.new("ShaderNodeTexImage")
    tex_b.image = bpy.data.images.load(os.path.join(TEX_DIR, "oreo_wafer_bump.png"), check_existing=True)
    tex_b.image.colorspace_settings.name = "Non-Color"
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.82
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(tex_b.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_cream_mat(name="OreoCream_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.99, 0.98, 0.94, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.58
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.22
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.98, 0.97, 0.92, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.22
    return mat


def _make_inner_foil_mat(name="OreoInnerFoil_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    # Deep dark hollow sleeve cavity shadow!
    bsdf.inputs["Base Color"].default_value = (0.008, 0.010, 0.018, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.15
    bsdf.inputs["Roughness"].default_value = 0.92
    return mat


def create_oreo_pack(name: str = "OreoPack", length: float = 1.44, radius_y: float = 0.19,
                     radius_z: float = 0.23, open_right_end: bool = True) -> bpy.types.Object:
    """Create realistic glossy foil Oreo sleeve with crimped sealed left end & fine foil tear mouth."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    nx = 28
    nt = 44

    rings = []
    for ix in range(nx + 1):
        u = ix / nx
        x = (u - 0.5) * length

        if u < 0.13:
            pinch = u / 0.13
            sy = 0.07 + 0.93 * math.sin(pinch * math.pi * 0.5)
            sz = 1.07 - 0.07 * pinch
        elif u > 0.90 and open_right_end:
            sy = 1.01
            sz = 1.01
        else:
            crinkle = 1.0 + 0.026 * math.sin(u * 29.0) + 0.012 * math.cos(u * 53.0)
            sy = crinkle
            sz = crinkle

        ring = []
        for it in range(nt + 1):
            v = it / nt
            ang = v * 2.0 * math.pi
            ca = math.cos(ang)
            sa = math.sin(ang)
            py = -math.copysign(abs(sa) ** 0.85, sa) * radius_y * sy
            pz = math.copysign(abs(ca) ** 0.85, ca) * radius_z * sz
            px = x
            if ix == nx and open_right_end:
                # Fine subtle realistic foil serration teeth (NOT giant sawteeth!)
                px += 0.009 if (it % 2 == 0) else -0.007
            vert = bm.verts.new((px, py, pz))
            ring.append((vert, u, 1.0 - v))
        rings.append(ring)

    for ix in range(nx):
        for it in range(nt):
            v00, u00, w00 = rings[ix][it]
            v10, u10, w10 = rings[ix + 1][it]
            v11, u11, w11 = rings[ix + 1][it + 1]
            v01, u01, w01 = rings[ix][it + 1]
            f = bm.faces.new((v00, v10, v11, v01))
            f.material_index = 0
            for loop, uv_c in zip(f.loops, [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]):
                loop[uv_layer].uv = uv_c

    left_center = bm.verts.new((-length * 0.5, 0.0, 0.0))
    for it in range(nt):
        v0, _, _ = rings[0][it]
        v1, _, _ = rings[0][it + 1]
        f = bm.faces.new((left_center, v1, v0))
        f.material_index = 0

    if open_right_end:
        inner_depth_vert = bm.verts.new((length * 0.12, 0.0, 0.0))
        for it in range(nt):
            v0, _, _ = rings[nx][it]
            v1, _, _ = rings[nx][it + 1]
            f = bm.faces.new((v0, v1, inner_depth_vert))
            f.material_index = 1
    else:
        right_center = bm.verts.new((length * 0.5, 0.0, 0.0))
        for it in range(nt):
            v0, _, _ = rings[nx][it]
            v1, _, _ = rings[nx][it + 1]
            f = bm.faces.new((right_center, v0, v1))
            f.material_index = 0

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(_make_oreo_pack_mat())
    obj.data.materials.append(_make_inner_foil_mat())
    bpy.context.collection.objects.link(obj)
    return obj


def _create_wafer_disc(name: str, radius: float, thickness: float, z_center: float, mat) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=44,
        radius1=radius, radius2=radius, depth=thickness,
    )
    rim_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
    bmesh.ops.bevel(bm, geom=rim_edges, offset=min(thickness * 0.28, 0.012), segments=3, affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=(0, 0, z_center), verts=bm.verts)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            u = 0.5 + (co.x / (radius * 2.04))
            v = 0.5 + (co.y / (radius * 2.04))
            loop[uv_layer].uv = (u, v)

    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def create_oreo_cookie(name: str, variant: str = "2026") -> bpy.types.Object:
    """Create 3D Oreo cookie calibrated to QA Audit #1 proportions."""
    mat_wafer = _make_wafer_mat()
    mat_cream = _make_cream_mat()

    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.2
    bpy.context.collection.objects.link(root)

    if variant == "2000":
        # Chunky wide Mega-Cream Oreo (width:height ~ 1.35:1, bright puffed milky cream!)
        rad = 0.30
        wafer_t = 0.052
        cream_t = 0.32
        cream_rad = rad * 0.99
    elif variant == "2026":
        rad = 0.23
        wafer_t = 0.044
        cream_t = 0.052
        cream_rad = rad * 0.92
    elif variant == "2050":
        # Pure paper-thin pathetic zero-cream black wafer disc!
        rad = 0.175
        wafer_t = 0.010
        cream_t = 0.0
        cream_rad = 0.0
    else:
        raise ValueError(f"Unknown Oreo variant: {variant}")

    if cream_t > 0.0:
        w_bot = _create_wafer_disc(f"{name}_WaferBot", rad, wafer_t, -(cream_t * 0.5 + wafer_t * 0.5), mat_wafer)
        w_top = _create_wafer_disc(f"{name}_WaferTop", rad, wafer_t, +(cream_t * 0.5 + wafer_t * 0.5), mat_wafer)
        w_bot.parent = root
        w_top.parent = root

        cmesh = bpy.data.meshes.new(f"{name}_Cream")
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=44,
            radius1=cream_rad, radius2=cream_rad, depth=cream_t + 0.012,
        )
        rim = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        bmesh.ops.bevel(bm, geom=rim, offset=min(cream_t * 0.26, 0.045), segments=5, affect="EDGES", clamp_overlap=True)
        bm.to_mesh(cmesh)
        bm.free()
        for p in cmesh.polygons:
            p.use_smooth = True
        cream = bpy.data.objects.new(f"{name}_Cream", cmesh)
        cream.data.materials.append(mat_cream)
        bpy.context.collection.objects.link(cream)
        cream.parent = root
    else:
        w_only = _create_wafer_disc(f"{name}_WaferThin", rad, wafer_t, 0.0, mat_wafer)
        w_only.parent = root

    return root
