#!/usr/bin/env python3
"""Animation & Cinematography Helpers for Capybluh-style Blender Shorts."""
import math
import bpy
from mathutils import Vector


def set_key_interp(fcurve, frame, interp="BEZIER", handle_type="AUTO_CLAMPED"):
    for kp in fcurve.keyframe_points:
        if abs(kp.co.x - frame) < 0.01:
            kp.interpolation = interp
            if interp == "BEZIER":
                kp.handle_left_type = handle_type
                kp.handle_right_type = handle_type


def kf_bone(arm, bone_name: str, frame: int, rot_deg=None, loc=None, scale=None,
            interp: str = "BEZIER", handle_type: str = "AUTO_CLAMPED"):
    """Keyframe pose bone rotation (degrees XYZ), location, and/or scale cleanly."""
    pb = arm.pose.bones[bone_name]
    if rot_deg is not None:
        pb.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    if loc is not None:
        pb.location = Vector(loc)
        pb.keyframe_insert(data_path="location", frame=frame)
    if scale is not None:
        pb.scale = Vector(scale)
        pb.keyframe_insert(data_path="scale", frame=frame)

    if arm.animation_data and arm.animation_data.action:
        prefix = f'pose.bones["{bone_name}"]'
        for fc in arm.animation_data.action.fcurves:
            if fc.data_path.startswith(prefix):
                set_key_interp(fc, frame, interp=interp, handle_type=handle_type)


def kf_pose(arm, frame: int, pose_dict: dict, interp: str = "BEZIER"):
    """Keyframe multiple bones at once: pose_dict = {'Head': {'rot': (x,y,z), 'loc': ...}}."""
    for bname, vals in pose_dict.items():
        kf_bone(
            arm, bname, frame,
            rot_deg=vals.get("rot"),
            loc=vals.get("loc"),
            scale=vals.get("scale"),
            interp=interp,
        )


def kf_obj(obj, frame: int, loc=None, rot_deg=None, scale=None, interp: str = "BEZIER"):
    """Keyframe object transform cleanly."""
    if loc is not None:
        obj.location = Vector(loc)
        obj.keyframe_insert(data_path="location", frame=frame)
    if rot_deg is not None:
        obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = Vector(scale)
        obj.keyframe_insert(data_path="scale", frame=frame)

    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            set_key_interp(fc, frame, interp=interp)


def kf_visibility(obj, frame: int, visible: bool):
    """Instant visibility toggle (hide_viewport + hide_render) on a given frame."""
    obj.hide_viewport = not visible
    obj.hide_render = not visible
    obj.keyframe_insert(data_path="hide_viewport", frame=frame)
    obj.keyframe_insert(data_path="hide_render", frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path in ("hide_viewport", "hide_render"):
                set_key_interp(fc, frame, interp="CONSTANT")
    # Recurse into child meshes (e.g. Oreo wafers + cream under cookie root Empty)
    for child in obj.children:
        kf_visibility(child, frame, visible)


def kf_cam(cam, frame: int, loc=None, rot_deg=None, lens: float = None, interp: str = "BEZIER"):
    """Keyframe camera transform and focal length."""
    kf_obj(cam, frame, loc=loc, rot_deg=rot_deg, interp=interp)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert(data_path="lens", frame=frame)
        if cam.data.animation_data and cam.data.animation_data.action:
            for fc in cam.data.animation_data.action.fcurves:
                if fc.data_path == "lens":
                    set_key_interp(fc, frame, interp=interp)


def add_cam_shake(cam, start_frame: int, end_frame: int, base_loc, base_rot_deg,
                  amp_loc: float = 0.045, amp_rot: float = 0.65):
    """Add punchy decaying comedic impact camera shake over [start_frame, end_frame]."""
    dur = max(1, end_frame - start_frame)
    for f in range(start_frame, end_frame + 1):
        t = (f - start_frame) / dur
        decay = (1.0 - t) ** 1.4
        dx = math.sin(f * 2.7) * amp_loc * decay
        dz = math.cos(f * 3.4) * amp_loc * decay
        drz = math.sin(f * 3.1) * amp_rot * decay
        kf_obj(
            cam, f,
            loc=(base_loc[0] + dx, base_loc[1], base_loc[2] + dz),
            rot_deg=(base_rot_deg[0], base_rot_deg[1], base_rot_deg[2] + drz),
            interp="LINEAR",
        )


def add_chew_head_bob(arm, start_frame: int, end_frame: int, base_head_rot, base_torso_rot,
                      freq: float = 0.72, amp_pitch: float = 4.8, amp_scale: float = 0.045):
    """Add rhythmic lively head-bob & squash-stretch chewing motion synchronized with face_engine chew_phase."""
    for f in range(start_frame, end_frame + 1, 2):
        phase = (f - start_frame) * freq
        s = math.sin(phase)
        c = math.cos(phase)
        kf_bone(
            arm, "Head", f,
            rot_deg=(base_head_rot[0] + s * amp_pitch, base_head_rot[1] + c * 2.2, base_head_rot[2]),
            scale=(1.0 + s * amp_scale, 1.0 + s * amp_scale, 1.0 - s * amp_scale * 0.8),
            interp="BEZIER",
        )
        kf_bone(
            arm, "Torso", f,
            rot_deg=(base_torso_rot[0] + s * 1.4, base_torso_rot[1], base_torso_rot[2]),
            interp="BEZIER",
        )
    # Reset head scale cleanly right after chew ends
    kf_bone(arm, "Head", end_frame + 2, scale=(1.0, 1.0, 1.0), interp="BEZIER")
