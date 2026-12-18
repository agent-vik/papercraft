"""Render 3D unpainted white-paper preview (preview.webp) for christmas-tree.

Geometry mirrors gen.py exactly:
- Cone: slant L=160.0 mm, sector angle theta=130 deg -> R_base=57.78 mm, H=149.20 mm
- Spiral: 5 turns, inner disc r_in=8.0 mm, pitch=12.5 mm, outer radius=70.5 mm
  (Turns 1-4 hug the cone; Turn 5 rests neatly as a single base skirt ring)
- Star topper: r_outer=23.0 mm, r_inner=10.2 mm
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W_OUT, H_OUT = 1200, 900
SS = 2
W, H = W_OUT * SS, H_OUT * SS

L_SLANT = 160.0
THETA_DEG = 130.0
R_BASE = L_SLANT * THETA_DEG / 360.0  # 57.78 mm
H_CONE = math.sqrt(L_SLANT**2 - R_BASE**2)  # 149.20 mm
R_IN = 8.0
PITCH = 12.5
TURNS = 5.0


def main() -> None:
    elev = math.radians(22.0)
    azim = math.radians(-28.0)

    cam_dir = np.array([
        math.cos(elev) * math.sin(azim),
        -math.cos(elev) * math.cos(azim),
        math.sin(elev),
    ])
    cam_dist = 840.0
    target = np.array([0.0, 0.0, 86.0])
    cam_pos = target + cam_dir * cam_dist

    forward = target - cam_pos
    forward /= np.linalg.norm(forward)
    up_world = np.array([0.0, 0.0, 1.0])
    right = np.cross(forward, up_world)
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)

    fov_scale = 2.95 * H

    def project(pts: np.ndarray) -> np.ndarray:
        rel = pts - cam_pos
        z = rel @ forward
        x = rel @ right
        y = rel @ up
        sx = W * 0.5 + (x / z) * fov_scale
        sy = H * 0.50 - (y / z) * fov_scale
        return np.stack([sx, sy, z], axis=-1)

    light1 = np.array([-0.55, -0.55, 0.63])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([0.65, -0.25, 0.72])
    light2 /= np.linalg.norm(light2)

    tris = []
    edges = []

    def add_quad(p00, p10, p11, p01, base_rgb):
        tris.append((p00, p10, p11, base_rgb))
        tris.append((p00, p11, p01, base_rgb))

    # 1. Cone mesh
    n_u, n_v = 96, 24
    cone_rgb = np.array([250.0, 249.0, 246.0])
    for iv in range(n_v):
        t0, t1 = iv / n_v, (iv + 1) / n_v
        z0, z1 = H_CONE * (1.0 - t0), H_CONE * (1.0 - t1)
        r0, r1 = R_BASE * t0, R_BASE * t1
        for iu in range(n_u):
            a0 = 2 * math.pi * iu / n_u
            a1 = 2 * math.pi * (iu + 1) / n_u
            p00 = np.array([r0 * math.cos(a0), r0 * math.sin(a0), z0])
            p10 = np.array([r0 * math.cos(a1), r0 * math.sin(a1), z0])
            p11 = np.array([r1 * math.cos(a1), r1 * math.sin(a1), z1])
            p01 = np.array([r1 * math.cos(a0), r1 * math.sin(a0), z1])
            add_quad(p00, p10, p11, p01, cone_rgb)

    for iu in range(n_u):
        a0 = 2 * math.pi * iu / n_u
        a1 = 2 * math.pi * (iu + 1) / n_u
        edges.append((
            np.array([R_BASE * math.cos(a0), R_BASE * math.sin(a0), 0.3]),
            np.array([R_BASE * math.cos(a1), R_BASE * math.sin(a1), 0.3]),
            (95, 102, 112),
            1.5,
        ))

    v_xy = np.array([cam_dir[0], cam_dir[1]])
    v_xy /= np.linalg.norm(v_xy)
    perp = np.array([-v_xy[1], v_xy[0]])
    for sgn in (-1.0, 1.0):
        edges.append((
            np.array([0.0, 0.0, H_CONE]),
            np.array([sgn * perp[0] * R_BASE, sgn * perp[1] * R_BASE, 0.0]),
            (82, 90, 100),
            1.6,
        ))

    seam_ang = math.radians(-118.0)
    edges.append((
        np.array([0.0, 0.0, H_CONE]),
        np.array([R_BASE * math.cos(seam_ang), R_BASE * math.sin(seam_ang), 0.0]),
        (165, 170, 178),
        1.1,
    ))

    # 2. Draped 5-turn Archimedes spiral ribbon (Turns 1-4 hug cone; Turn 5 forms base skirt)
    n_s = 540
    spiral_rgb = np.array([253.0, 252.0, 249.0])
    phi_max = TURNS * 2.0 * math.pi
    z_start = H_CONE * (1.0 - R_IN / R_BASE)  # ~128.5 mm where cone radius matches r_in=8mm
    u_base = 0.80  # 4 of 5 turns wrap the cone; final 1 turn forms the skirt

    inner_pts, outer_pts = [], []
    for i in range(n_s + 1):
        u = i / n_s
        phi = u * phi_max
        w_scale = min(1.0, 0.38 + 0.62 * (u / 0.04))
        if u < u_base:
            t_drop = u / u_base
            z_in = z_start * (1.0 - t_drop**1.05) + 1.5
            cone_r_at_z = R_BASE * (1.0 - z_in / H_CONE)
            r_inner = max(cone_r_at_z + 1.2, R_IN)
            tilt_drop = 3.5 * (1.0 - 0.55 * t_drop)
            r_outer = r_inner + PITCH * 0.94 * w_scale
            z_out = max(0.8, z_in - tilt_drop)
        else:
            t_flat = (u - u_base) / (1.0 - u_base)
            r_inner = R_BASE + 1.4 + t_flat * (PITCH * 0.08)
            r_outer = r_inner + PITCH * 0.96
            z_in = 1.5 * (1.0 - 0.45 * t_flat)
            z_out = 0.8

        wave = 0.8 * math.sin(phi + 0.5) * (1.0 - 0.75 * max(0.0, (u - u_base) / (1.0 - u_base)))
        ang = phi + math.pi * 0.35
        pin = np.array([r_inner * math.cos(ang), r_inner * math.sin(ang), max(0.6, z_in + wave)])
        pout = np.array([r_outer * math.cos(ang), r_outer * math.sin(ang), max(0.5, z_out + wave * 0.8)])
        inner_pts.append(pin)
        outer_pts.append(pout)

    for i in range(n_s):
        add_quad(inner_pts[i], outer_pts[i], outer_pts[i + 1], inner_pts[i + 1], spiral_rgb)
        edges.append((inner_pts[i], inner_pts[i + 1], (78, 86, 98), 1.5))
        edges.append((outer_pts[i], outer_pts[i + 1], (60, 68, 80), 1.7))
    edges.append((inner_pts[-1], outer_pts[-1], (60, 68, 80), 1.7))

    dot_pts = [
        0.5 * (inner_pts[i] + outer_pts[i]) + np.array([0.0, 0.0, 0.35])
        for i in range(28, n_s - 4, 16)
    ]

    # 3. Upright 5-pointed star seated on cone tip
    r_so, r_si = 23.0, 10.2
    star_cy = H_CONE + r_si - 1.5
    star_ang_plane = math.radians(-16.0)
    ux_s = np.array([math.cos(star_ang_plane), math.sin(star_ang_plane), 0.0])
    uz_s = np.array([0.0, 0.0, 1.0])
    n_s_plane = np.cross(ux_s, uz_s)
    star_center = np.array([0.0, 0.0, star_cy])

    star_verts = [
        star_center + (rr * math.cos(a)) * ux_s + (rr * math.sin(a)) * uz_s
        for k in range(10)
        for a, rr in [(math.radians(90 + k * 36), r_so if k % 2 == 0 else r_si)]
    ]

    star_rgb = np.array([252.0, 251.0, 248.0])
    half_t = 0.7 * n_s_plane
    for side in (-1.0, 1.0):
        c_s = star_center + side * half_t
        sv = [p + side * half_t for p in star_verts]
        for k in range(10):
            v1, v2 = sv[k], sv[(k + 1) % 10]
            tris.append((c_s, v1, v2, star_rgb) if side > 0 else (c_s, v2, v1, star_rgb))

    sv_front = [p - half_t for p in star_verts]
    for k in range(10):
        edges.append((sv_front[k], sv_front[(k + 1) % 10], (58, 66, 78), 1.9))

    # Z-buffer rasterizer
    bg = np.zeros((H, W, 3), dtype=np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    bg[:, :, 0] = 247.0 - 9.0 * yy
    bg[:, :, 1] = 246.0 - 9.0 * yy
    bg[:, :, 2] = 242.0 - 10.0 * yy

    shadow_img = Image.new("L", (W, H), 0)
    sdraw = ImageDraw.Draw(shadow_img)
    c_g = project(np.array([[10.0, 6.0, 0.0]]))[0]
    rx_g = project(np.array([[10.0 + 73.0, 6.0, 0.0]]))[0][0] - c_g[0]
    ry_g = abs(project(np.array([[10.0, 6.0 + 73.0, 0.0]]))[0][1] - c_g[1])
    sdraw.ellipse([c_g[0] - rx_g, c_g[1] - ry_g, c_g[0] + rx_g, c_g[1] + ry_g], fill=40)
    c_b = project(np.array([[3.0, 2.0, 0.0]]))[0]
    sdraw.ellipse(
        [c_b[0] - rx_g * 0.78, c_b[1] - ry_g * 0.78, c_b[0] + rx_g * 0.78, c_b[1] + ry_g * 0.78],
        fill=70,
    )
    shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=26 * SS))
    shadow_arr = np.array(shadow_img, dtype=np.float32) / 255.0
    for ch in range(3):
        bg[:, :, ch] *= (1.0 - shadow_arr * 0.42)

    zbuf = np.full((H, W), np.inf, dtype=np.float32)
    fb = bg.copy()

    all_v = np.array([[t[0], t[1], t[2]] for t in tris], dtype=np.float64)
    M = len(tris)
    proj_v = project(all_v.reshape(-1, 3)).reshape(M, 3, 3)

    e1 = all_v[:, 1, :] - all_v[:, 0, :]
    e2 = all_v[:, 2, :] - all_v[:, 0, :]
    normals = np.cross(e1, e2)
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, np.maximum(norms, 1e-9))

    centroids = all_v.mean(axis=1)
    view_vecs = cam_pos - centroids
    view_vecs /= np.linalg.norm(view_vecs, axis=1, keepdims=True)
    flip = (np.sum(normals * view_vecs, axis=1) < 0)[:, None]
    normals = np.where(flip, -normals, normals)

    ndotl1 = np.clip(normals @ light1, 0.0, 1.0)
    ndotl2 = np.clip(normals @ light2, 0.0, 1.0)
    ao = 0.88 + 0.12 * np.clip(centroids[:, 2] / 60.0, 0.0, 1.0)
    shade = np.clip((0.64 + 0.28 * ndotl1 + 0.10 * ndotl2) * ao, 0.58, 1.02)

    base_cols = np.array([t[3] for t in tris], dtype=np.float32)
    tri_cols = np.clip(base_cols * shade[:, None], 0, 255)

    for idx in range(M):
        p0, p1, p2 = proj_v[idx]
        x0, y0, z0 = p0
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        minx = max(0, int(math.floor(min(x0, x1, x2))))
        maxx = min(W - 1, int(math.ceil(max(x0, x1, x2))))
        miny = max(0, int(math.floor(min(y0, y1, y2))))
        maxy = min(H - 1, int(math.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            continue
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if abs(area) < 1e-4:
            continue
        inv_area = 1.0 / area
        xs = np.arange(minx, maxx + 1, dtype=np.float32) + 0.5
        ys = np.arange(miny, maxy + 1, dtype=np.float32) + 0.5
        gx, gy = np.meshgrid(xs, ys)
        w0 = ((x1 - gx) * (y2 - gy) - (y1 - gy) * (x2 - gx)) * inv_area
        w1 = ((x2 - gx) * (y0 - gy) - (y2 - gy) * (x0 - gx)) * inv_area
        w2 = 1.0 - w0 - w1
        mask = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(mask):
            continue
        zz = w0 * z0 + w1 * z1 + w2 * z2
        sub_z = zbuf[miny : maxy + 1, minx : maxx + 1]
        upd = mask & (zz < sub_z)
        if np.any(upd):
            sub_z[upd] = zz[upd]
            fb[miny : maxy + 1, minx : maxx + 1][upd] = tri_cols[idx]

    for p0, p1, col, lw in edges:
        pr = project(np.array([p0, p1]))
        x0, y0, z0 = pr[0]
        x1, y1, z1 = pr[1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.2))
        ts = np.linspace(0.0, 1.0, steps)
        xs = np.round(x0 + (x1 - x0) * ts).astype(int)
        ys = np.round(y0 + (y1 - y0) * ts).astype(int)
        zs = z0 + (z1 - z0) * ts - 1.8
        rad = max(1, int(round(lw * SS * 0.55)))
        c_arr = np.array(col, dtype=np.float32)
        for x, y, z in zip(xs, ys, zs):
            if rad <= x < W - rad and rad <= y < H - rad and z <= zbuf[y, x] + 2.2:
                fb[y - rad : y + rad + 1, x - rad : x + rad + 1] = (
                    0.30 * fb[y - rad : y + rad + 1, x - rad : x + rad + 1] + 0.70 * c_arr
                )

    for pm in dot_pts:
        pr = project(np.array([pm]))[0]
        x, y, z = int(round(pr[0])), int(round(pr[1])), pr[2] - 2.0
        r_d = 3 * SS
        if r_d + 2 <= x < W - r_d - 2 and r_d + 2 <= y < H - r_d - 2 and z <= zbuf[y, x] + 2.5:
            for dy in range(-r_d, r_d + 1):
                for dx in range(-r_d, r_d + 1):
                    d = math.hypot(dx, dy)
                    if r_d - 1.4 <= d <= r_d + 0.4:
                        fb[y + dy, x + dx] = (
                            0.55 * fb[y + dy, x + dx] + 0.45 * np.array([150.0, 156.0, 165.0])
                        )

    out_path = Path(__file__).resolve().parent / "preview.webp"
    img = Image.fromarray(np.clip(fb, 0, 255).astype(np.uint8)).resize(
        (W_OUT, H_OUT), Image.Resampling.LANCZOS
    )
    img.save(out_path, format="WEBP", quality=90, method=6)
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
