#!/usr/bin/env python3
"""Reusable Capybluh-grade Roblox R6 Soft-Bend Blender Character Rig (v3 - Native 2-Bone Arm IK).

Features:
- Classic Roblox pill-cylinder head (radius=0.57, height=1.18, smooth rounded dome)
- Large distortion-free curved front 2D Face Decal (arc=110 deg, h=1.00) driven by 30fps face_engine sequence
- Native Blender 2-Bone Arm IK with HandIK_L/R + ElbowPole_L/R control Empties!
  Animating ANY pose (holding Oreo sleeve, catching cookie, lifting to mouth, crossing arms,
  putting on sunglasses) is now literally positioning HandIK_L and HandIK_R in 3D space with
  butter-smooth, crease-free, 1-axis Capybluh L-bent blocky elbows!
- CorrectiveSmooth + Dual-Quaternion Preserve Volume on all bendable limbs
- Bone-parented HandAnchor_L/R empties for zero-float prop attachment
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def make_plastic_material(name: str, srgb_rgb, roughness: float = 0.35, spec: float = 0.40):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    lin = tuple(srgb_to_linear(v) for v in srgb_rgb) + (1.0,)
    bsdf.inputs["Base Color"].default_value = lin
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.03
        bsdf.inputs["Subsurface Radius"].default_value = (0.2, 0.15, 0.1)
    return mat


def make_face_decal_material(name: str, face_seq_dir: str, total_frames: int = 480):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.blend_method = "BLEND"
    mat.shadow_method = "NONE"

    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")

    first_frame = os.path.join(face_seq_dir, "face_0001.png")
    img = bpy.data.images.load(first_frame, check_existing=False)
    if total_frames > 1:
        img.source = "SEQUENCE"
        tex.image_user.frame_duration = total_frames
        tex.image_user.frame_start = 1
        tex.image_user.frame_offset = 0
        tex.image_user.use_auto_refresh = True
        tex.image_user.use_cyclic = False
    tex.image = img
    tex.extension = "CLIP"

    bsdf.inputs["Roughness"].default_value = 0.78
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _create_quad_bend_limb(name: str, sx: float, sy: float, sz: float,
                           center: Vector, corner_r: float = 0.095,
                           corner_seg: int = 4, z_rings: int = 28) -> bpy.types.Object:
    """Create a 100% PURE-QUAD rounded-rectangle limb prism stacked along Z.

    Eliminates every diagonal triangulation/bisect crease artifact inside sharp 90-deg elbow bends!
    """
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()

    # Build 2D rounded-rectangle cross-section perimeter points (CCW)
    hx = sx * 0.5 - corner_r
    hy = sy * 0.5 - corner_r
    profile = []
    corners = [(hx, hy, 0.0), (-hx, hy, math.pi * 0.5), (-hx, -hy, math.pi), (hx, -hy, math.pi * 1.5)]
    for cx, cy, a0 in corners:
        for s in range(corner_seg + 1):
            ang = a0 + (s / corner_seg) * (math.pi * 0.5)
            profile.append((cx + math.cos(ang) * corner_r, cy + math.sin(ang) * corner_r))
    np_ring = len(profile)

    # Create end-beveled vertical profile heights along Z (clean quad rings with rounded top/bottom bevel!)
    cap_bevel = corner_r * 0.85
    z_levels = []
    # Bottom cap bevel (3 rings)
    for k in range(3):
        t = k / 3.0
        ang = (1.0 - t) * (math.pi * 0.5)
        z_levels.append((-sz * 0.5 + cap_bevel * (1.0 - math.sin(ang)), 1.0 - (cap_bevel / (sx * 0.5)) * (1.0 - math.cos(ang))))
    # Shaft rings (uniform dense quad grid along entire limb!)
    for i in range(z_rings + 1):
        t = i / z_rings
        z_val = (-sz * 0.5 + cap_bevel) + t * (sz - 2.0 * cap_bevel)
        z_levels.append((z_val, 1.0))
    # Top cap bevel (3 rings)
    for k in range(1, 4):
        t = k / 3.0
        ang = t * (math.pi * 0.5)
        z_levels.append((sz * 0.5 - cap_bevel * (1.0 - math.cos(ang)), 1.0 - (cap_bevel / (sx * 0.5)) * (1.0 - math.sin(ang))))

    rings = []
    for zv, sc in z_levels:
        ring = [bm.verts.new((px * sc + center.x, py * sc + center.y, zv + center.z)) for (px, py) in profile]
        rings.append(ring)

    for r_i in range(len(rings) - 1):
        r0, r1 = rings[r_i], rings[r_i + 1]
        for j in range(np_ring):
            jn = (j + 1) % np_ring
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))

    # Clean flat bottom & top caps
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _create_beveled_box(name: str, sx: float, sy: float, sz: float,
                        center: Vector, bevel_w: float = 0.095, bevel_seg: int = 5,
                        z_cuts: int = 0) -> bpy.types.Object:
    if z_cuts > 0:
        return _create_quad_bend_limb(name, sx, sy, sz, center, corner_r=bevel_w, corner_seg=bevel_seg, z_rings=z_cuts)

    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)

    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=bevel_w,
        segments=bevel_seg,
        profile=0.5,
        affect="EDGES",
        clamp_overlap=True,
    )

    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _create_roblox_head(name: str, radius: float, height: float, center: Vector) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=48,
        radius1=radius,
        radius2=radius,
        depth=height,
    )
    rim_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
    bmesh.ops.bevel(
        bm,
        geom=rim_edges,
        offset=radius * 0.48,
        segments=12,
        profile=0.55,
        affect="EDGES",
        clamp_overlap=True,
    )
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()

    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _create_curved_face_decal(name: str, head_radius: float, head_center: Vector,
                              arc_deg: float = 110.0, patch_h: float = 1.00) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    nu = 32
    nv = 18
    r = head_radius + 0.006
    half_rad = math.radians(arc_deg * 0.5)

    grid = []
    for iv in range(nv + 1):
        v = iv / nv
        z = head_center.z + (v - 0.5) * patch_h
        row = []
        for iu in range(nu + 1):
            u = iu / nu
            ang = -half_rad + u * (2.0 * half_rad)
            x = head_center.x + math.sin(ang) * r
            y = head_center.y - math.cos(ang) * r
            vert = bm.verts.new((x, y, z))
            row.append((vert, u, v))
        grid.append(row)

    for iv in range(nv):
        for iu in range(nu):
            v00, u00, w00 = grid[iv][iu]
            v10, u10, w10 = grid[iv][iu + 1]
            v11, u11, w11 = grid[iv + 1][iu + 1]
            v01, u01, w01 = grid[iv + 1][iu]
            f = bm.faces.new((v00, v10, v11, v01))
            for loop, uv_c in zip(f.loops, [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]):
                loop[uv_layer].uv = uv_c

    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _assign_rigid_weight(obj: bpy.types.Object, bone_name: str):
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")


def _assign_soft_bend_weights(obj: bpy.types.Object, upper_bone: str, lower_bone: str,
                              bend_z: float, blend_half_width: float = 0.42):
    vg_up = obj.vertex_groups.new(name=upper_bone)
    vg_lo = obj.vertex_groups.new(name=lower_bone)
    for v in obj.data.vertices:
        dz = (v.co.z - bend_z) / blend_half_width
        t = max(0.0, min(1.0, 0.5 + 0.5 * dz))
        w_up = t * t * t * (t * (t * 6.0 - 15.0) + 10.0)
        w_lo = 1.0 - w_up
        if w_up > 1e-4:
            vg_up.add([v.index], w_up, "REPLACE")
        if w_lo > 1e-4:
            vg_lo.add([v.index], w_lo, "REPLACE")


def build_roblox_noob(
    name: str = "Noob",
    face_seq_dir: str = None,
    total_frames: int = 480,
    colors: dict = None,
    location=(0.0, 0.0, 0.0),
    use_arm_ik: bool = True,
):
    """Build complete Capybluh-grade rigged Roblox Noob character with Native 2-Bone Arm IK.

    Returns dict with:
      - 'armature': Armature object
      - 'hand_ik': {'R': Empty, 'L': Empty}  (in rig-local space! Move these to pose hands effortlessly!)
      - 'elbow_pole': {'R': Empty, 'L': Empty} (in rig-local space! Controls elbow flare direction!)
      - 'anchors': {'R': Empty, 'L': Empty}  (bone-parented to Forearm tips!)
      - 'head', 'face_decal', 'parts'
    """
    palette = {
        # Calibrated warm golden-lemon yellow (zero green-olive shadow tint!) & rich royal cobalt blue
        "head": (1.00, 0.87, 0.11),
        "arms": (1.00, 0.87, 0.11),
        "torso": (0.08, 0.42, 0.78),
        "legs": (0.62, 0.87, 0.21),
    }
    if colors:
        palette.update(colors)

    mat_yellow = make_plastic_material(f"{name}_Yellow", palette["head"], roughness=0.42, spec=0.34)
    mat_blue = make_plastic_material(f"{name}_Blue", palette["torso"], roughness=0.40, spec=0.36)
    mat_green = make_plastic_material(f"{name}_Green", palette["legs"], roughness=0.40, spec=0.34)

    arm_data = bpy.data.armatures.new(f"{name}_Armature")
    arm_obj = bpy.data.objects.new(f"{name}_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    arm_obj.location = location

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(bname, head, tail, parent=None, connected=False, roll=0.0):
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.roll = roll
        if parent:
            b.parent = parent
            b.use_connect = connected
        return b

    b_root = add_bone("Root", (0, 0, 0), (0, 0, 0.8))
    b_pelvis = add_bone("Pelvis", (0, 0, 2.0), (0, 0, 2.6), parent=b_root)
    b_torso = add_bone("Torso", (0, 0, 2.0), (0, 0, 3.92), parent=b_pelvis)
    b_head = add_bone("Head", (0, 0, 3.92), (0, 0, 5.14), parent=b_torso)

    # Arms attached cleanly at narrower torso shoulders (X = +/-1.34) with subtle elbow pre-bend
    b_uarm_r = add_bone("UpperArm.R", (-1.34, 0.0, 3.74), (-1.36, 0.04, 2.90), parent=b_torso, roll=0.0)
    b_farm_r = add_bone("Forearm.R", (-1.36, 0.04, 2.90), (-1.36, 0.0, 1.98), parent=b_uarm_r, connected=True, roll=0.0)

    b_uarm_l = add_bone("UpperArm.L", (1.34, 0.0, 3.74), (1.36, 0.04, 2.90), parent=b_torso, roll=0.0)
    b_farm_l = add_bone("Forearm.L", (1.36, 0.04, 2.90), (1.36, 0.0, 1.98), parent=b_uarm_l, connected=True, roll=0.0)

    b_thigh_r = add_bone("Thigh.R", (-0.46, 0, 2.0), (-0.46, 0, 1.0), parent=b_pelvis, roll=0.0)
    b_shin_r = add_bone("Shin.R", (-0.46, 0, 1.0), (-0.46, 0, 0.0), parent=b_thigh_r, connected=True, roll=0.0)

    b_thigh_l = add_bone("Thigh.L", (0.46, 0, 2.0), (0.46, 0, 1.0), parent=b_pelvis, roll=0.0)
    b_shin_l = add_bone("Shin.L", (0.46, 0, 1.0), (0.46, 0, 0.0), parent=b_thigh_l, connected=True, roll=0.0)

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    hand_ik = {}
    elbow_pole = {}
    if use_arm_ik:
        for side, sx in [("R", -1.0), ("L", 1.0)]:
            ik_t = bpy.data.objects.new(f"{name}_HandIK_{side}", None)
            ik_t.empty_display_size = 0.25
            ik_t.location = (sx * 1.36, -0.5, 2.5)
            ik_t.parent = arm_obj
            bpy.context.collection.objects.link(ik_t)
            hand_ik[side] = ik_t

            pole = bpy.data.objects.new(f"{name}_ElbowPole_{side}", None)
            pole.empty_display_size = 0.25
            pole.location = (sx * 3.0, 1.5, 2.8)
            pole.parent = arm_obj
            bpy.context.collection.objects.link(pole)
            elbow_pole[side] = pole

            pb_farm = arm_obj.pose.bones[f"Forearm.{side}"]
            pb_farm.lock_ik_y = True
            pb_farm.lock_ik_z = True
            pb_farm.use_ik_limit_x = True
            pb_farm.ik_min_x = math.radians(-128.0)
            pb_farm.ik_max_x = math.radians(-5.0)

            ik = pb_farm.constraints.new("IK")
            ik.target = ik_t
            ik.pole_target = pole
            ik.pole_angle = math.radians(90.0)
            ik.chain_count = 2
            ik.use_stretch = False

    # Sleeker Torso matching Capybluh's exact shoulder-to-head ratio (narrower -> reveals chevron pillow!)
    torso = _create_beveled_box(f"{name}_Torso", 1.74, 0.88, 1.92, Vector((0, 0, 2.96)), bevel_w=0.095, bevel_seg=5, z_cuts=4)
    torso.data.materials.append(mat_blue)
    _assign_rigid_weight(torso, "Torso")

    # Classic sleek rounded-dome Roblox pill head (narrower diameter + deeper dome bevel!)
    head_radius = 0.52
    head_height = 1.20
    head_center = Vector((0, 0, 4.50))
    head = _create_roblox_head(f"{name}_Head", head_radius, head_height, head_center)
    head.data.materials.append(mat_yellow)
    _assign_rigid_weight(head, "Head")

    face_decal = _create_curved_face_decal(f"{name}_FaceDecal", head_radius, head_center, arc_deg=114.0, patch_h=1.02)
    if face_seq_dir:
        mat_face = make_face_decal_material(f"{name}_FaceMat", face_seq_dir, total_frames=total_frames)
        face_decal.data.materials.append(mat_face)
    _assign_rigid_weight(face_decal, "Head")

    # Clean planar-sided soft-bend arms with tight smooth elbow transitions (zero diagonal fold creases!)
    arm_r = _create_beveled_box(f"{name}_ArmR", 0.90, 0.90, 1.96, Vector((-1.36, 0, 2.92)), bevel_w=0.095, bevel_seg=5, z_cuts=32)
    arm_r.data.materials.append(mat_yellow)
    _assign_soft_bend_weights(arm_r, "UpperArm.R", "Forearm.R", bend_z=2.90, blend_half_width=0.34)

    arm_l = _create_beveled_box(f"{name}_ArmL", 0.90, 0.90, 1.96, Vector((1.36, 0, 2.92)), bevel_w=0.095, bevel_seg=5, z_cuts=32)
    arm_l.data.materials.append(mat_yellow)
    _assign_soft_bend_weights(arm_l, "UpperArm.L", "Forearm.L", bend_z=2.90, blend_half_width=0.34)

    leg_r = _create_beveled_box(f"{name}_LegR", 0.88, 0.90, 2.0, Vector((-0.46, 0, 1.0)), bevel_w=0.09, bevel_seg=5, z_cuts=18)
    leg_r.data.materials.append(mat_green)
    _assign_soft_bend_weights(leg_r, "Thigh.R", "Shin.R", bend_z=1.0, blend_half_width=0.34)

    leg_l = _create_beveled_box(f"{name}_LegL", 0.88, 0.90, 2.0, Vector((0.46, 0, 1.0)), bevel_w=0.09, bevel_seg=5, z_cuts=18)
    leg_l.data.materials.append(mat_green)
    _assign_soft_bend_weights(leg_l, "Thigh.L", "Shin.L", bend_z=1.0, blend_half_width=0.34)

    parts = [torso, head, face_decal, arm_r, arm_l, leg_r, leg_l]
    bendable = {arm_r, arm_l, leg_r, leg_l}
    for p in parts:
        p.parent = arm_obj
        mod = p.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj
        mod.use_deform_preserve_volume = True
        if p in bendable:
            cs = p.modifiers.new(name="CorrectiveSmooth", type="CORRECTIVE_SMOOTH")
            cs.factor = 0.82
            cs.iterations = 14
            cs.smooth_type = "LENGTH_WEIGHTED"

    anchors = {}
    for side, bname in [("R", "Forearm.R"), ("L", "Forearm.L")]:
        emp = bpy.data.objects.new(f"{name}_HandAnchor_{side}", None)
        emp.empty_display_size = 0.25
        bpy.context.collection.objects.link(emp)
        emp.parent = arm_obj
        emp.parent_type = "BONE"
        emp.parent_bone = bname
        emp.location = (0.0, 0.0, 0.0)
        anchors[side] = emp

    return {
        "armature": arm_obj,
        "parts": parts,
        "head": head,
        "face_decal": face_decal,
        "anchors": anchors,
        "hand_ik": hand_ik,
        "elbow_pole": elbow_pole,
    }
