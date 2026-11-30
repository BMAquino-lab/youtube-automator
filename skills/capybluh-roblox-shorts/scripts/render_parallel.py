#!/usr/bin/env python3
"""Parallel Blender EEVEE Frame Renderer (uses 2 independent xvfb-run workers pinned 1 thread/core).

Usage:
  # Render specific storyboard QA keyframes quickly:
  python3 render_parallel.py scene.blend /out/dir --frames 1,30,60,90 --res 540x960 --samples 6

  # Render full 30fps native 1080x1920 production sequence across 2 parallel workers:
  python3 render_parallel.py scene.blend /out/dir --start 1 --end 480 --res 1080x1920 --samples 4 --shadow 1024 --workers 2
"""
import argparse
import os
import subprocess
import sys
import time


WORKER_SCRIPT = """
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
out_dir = argv[0]
w, h = map(int, argv[1].split("x"))
samples = int(argv[2])
shadow = argv[3]
resume = argv[4] == "1"
frames = [int(x) for x in argv[5].split(",") if x.strip()]

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = samples
scene.eevee.shadow_cube_size = shadow
scene.eevee.shadow_cascade_size = shadow
scene.render.resolution_x = w
scene.render.resolution_y = h
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.compression = 15

os.makedirs(out_dir, exist_ok=True)
for idx, f in enumerate(frames):
    fp = os.path.join(out_dir, f"frame_{f:04d}.png")
    if resume and os.path.exists(fp) and os.path.getsize(fp) > 10000:
        continue
    scene.frame_set(f)
    scene.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    if (idx + 1) % 20 == 0 or (idx + 1) == len(frames):
        print(f"[WORKER] Done {idx+1}/{len(frames)} (last frame={f})", flush=True)
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blend_file")
    ap.add_argument("out_dir")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=1)
    ap.add_argument("--frames", type=str, default="")
    ap.add_argument("--res", type=str, default="1080x1920")
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--shadow", type=str, default="1024")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    if args.frames:
        all_frames = [int(x) for x in args.frames.split(",") if x.strip()]
    else:
        all_frames = list(range(args.start, args.end + 1))

    os.makedirs(args.out_dir, exist_ok=True)
    worker_py = os.path.join(args.out_dir, "_render_worker.py")
    with open(worker_py, "w") as f:
        f.write(WORKER_SCRIPT)

    # Interleave frames across workers for balanced load
    n_workers = max(1, min(args.workers, len(all_frames)))
    chunks = [all_frames[i::n_workers] for i in range(n_workers)]

    # Pin 1 llvmpipe thread per worker when running 2 workers on a 2-core CPU to eliminate thread contention!
    env = os.environ.copy()
    if n_workers >= 2:
        env["LP_NUM_THREADS"] = "1"
        env["OMP_NUM_THREADS"] = "1"

    t0 = time.time()
    procs = []
    for wi, chunk in enumerate(chunks):
        flist = ",".join(str(x) for x in chunk)
        cmd = [
            "xvfb-run", "-a", "-s", "-screen 0 1080x1920x24",
            "blender", "--background", args.blend_file,
            "--python", worker_py, "--",
            args.out_dir, args.res, str(args.samples), args.shadow, "1" if args.resume else "0", flist,
        ]
        log_path = os.path.join(args.out_dir, f"_worker_{wi}.log")
        lf = open(log_path, "w")
        p = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, env=env)
        procs.append((wi, p, lf, log_path))
        print(f"Launched worker {wi} ({len(chunk)} frames) -> {log_path}", flush=True)

    failed = False
    for wi, p, lf, log_path in procs:
        rc = p.wait()
        lf.close()
        if rc != 0:
            failed = True
            print(f"ERROR: Worker {wi} exited with code {rc}! Tail of {log_path}:")
            with open(log_path) as rf:
                print("".join(rf.readlines()[-30:]))

    elapsed = time.time() - t0
    print(f"Rendered {len(all_frames)} frames in {elapsed:.1f}s ({elapsed/max(1,len(all_frames)):.2f}s/frame effective)")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
