"""Deterministic pure-Python 1st-person 3D rasterizer matching evoroom/static/index.html.

Renders crisp 224x224 RGB PIL images of any EvoRoom Episode from the agent's eye
camera with zero browser or GPU dependency, making AutoResearch runs reproducible.
"""
import math
from PIL import Image

PALETTE = {
    "red": (0.92, 0.25, 0.22),
    "blue": (0.22, 0.50, 0.94),
    "yellow": (0.95, 0.78, 0.20),
    "green": (0.22, 0.76, 0.38),
}

# Unit cube faces: (normal, 4 corners in CCW order)
_FACES = (
    ((0.0, 0.0, 1.0), ((-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5))),
    ((0.0, 0.0, -1.0), ((.5, -.5, -.5), (-.5, -.5, -.5), (-.5, .5, -.5), (.5, .5, -.5))),
    ((1.0, 0.0, 0.0), ((.5, -.5, .5), (.5, -.5, -.5), (.5, .5, -.5), (.5, .5, .5))),
    ((-1.0, 0.0, 0.0), ((-.5, -.5, -.5), (-.5, -.5, .5), (-.5, .5, .5), (-.5, .5, -.5))),
    ((0.0, 1.0, 0.0), ((-.5, .5, .5), (.5, .5, .5), (.5, .5, -.5), (-.5, .5, -.5))),
    ((0.0, -1.0, 0.0), ((-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5))),
)

def _norm3(v):
    l = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2]) or 1.0
    return (v[0]/l, v[1]/l, v[2]/l)

def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def _dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]

_L1 = _norm3((0.45, 0.9, 0.55))
_L2 = _norm3((-0.6, 0.4, -0.5))


def _shade(color, normal, emissive=0.0):
    d = max(_dot(normal, _L1), 0.0) * 0.65 + max(_dot(normal, _L2), 0.0) * 0.22 + 0.30
    return (
        int(max(0.0, min(1.0, color[0] * d + color[0] * emissive)) * 255),
        int(max(0.0, min(1.0, color[1] * d + color[1] * emissive)) * 255),
        int(max(0.0, min(1.0, color[2] * d + color[2] * emissive)) * 255),
    )


def _scene_boxes(ep):
    R = 4.0
    boxes = []
    # Floor checkerboard (coarse 2x2 tiles for speed, 4x4 grid = 16 boxes)
    for gx in range(-4, 4, 2):
        for gz in range(-4, 4, 2):
            c = (0.78, 0.76, 0.72) if (((gx // 2) + (gz // 2)) & 1) == 0 else (0.64, 0.66, 0.70)
            boxes.append((gx + 1.0, -0.05, gz + 1.0, 2.0, 0.1, 2.0, c, 0.0))
    wh = 2.6
    # Walls + landmark stripes matching static/index.html
    boxes.append((0.0, wh/2, -R, R*2, wh, 0.2, (0.85, 0.88, 0.92), 0.0))
    boxes.append((0.0, 1.7, -R+0.11, R*1.6, 0.22, 0.04, (0.22, 0.52, 0.94), 0.08))
    boxes.append((R, wh/2, 0.0, 0.2, wh, R*2, (0.82, 0.86, 0.84), 0.0))
    boxes.append((R-0.11, 1.7, 0.0, 0.04, 0.22, R*1.6, (0.22, 0.76, 0.38), 0.08))
    boxes.append((0.0, wh/2, R, R*2, wh, 0.2, (0.88, 0.86, 0.80), 0.0))
    boxes.append((0.0, 1.7, R-0.11, R*1.6, 0.22, 0.04, (0.95, 0.72, 0.18), 0.08))
    boxes.append((-R, wh/2, 0.0, 0.2, wh, R*2, (0.88, 0.82, 0.82), 0.0))
    boxes.append((-R+0.11, 1.7, 0.0, 0.04, 0.22, R*1.6, (0.92, 0.34, 0.30), 0.08))
    for o in ep.objects:
        col = PALETTE.get(o.color, (0.7, 0.7, 0.7))
        if o.kind == "block":
            boxes.append((o.x, o.y, o.z, o.size, o.size, o.size, col, 0.15 if o.held else 0.0))
        elif o.kind == "bin":
            s, t, h = o.size, 0.09, 0.42
            boxes.append((o.x, 0.04, o.z, s, 0.08, s, col, 0.0))
            boxes.append((o.x, h/2, o.z - s/2 + t/2, s, h, t, col, 0.0))
            boxes.append((o.x, h/2, o.z + s/2 - t/2, s, h, t, col, 0.0))
            boxes.append((o.x - s/2 + t/2, h/2, o.z, t, h, s, col, 0.0))
            boxes.append((o.x + s/2 - t/2, h/2, o.z, t, h, s, col, 0.0))
        elif o.kind == "button":
            boxes.append((o.x, 0.28, o.z, 0.46, 0.56, 0.46, (0.35, 0.38, 0.44), 0.0))
            boxes.append((o.x, 0.62, o.z, 0.34, 0.14, 0.34,
                          (0.22, 0.92, 0.45) if o.pressed else (0.92, 0.30, 0.25),
                          0.55 if o.pressed else 0.18))
            boxes.append((o.x, 1.55, o.z, 0.22, 0.22, 0.22,
                          (0.28, 0.98, 0.52) if o.pressed else (0.55, 0.58, 0.65),
                          0.70 if o.pressed else 0.0))
        elif o.kind == "table":
            boxes.append((o.x, 0.60, o.z, 1.5, 0.08, 0.9, (0.68, 0.48, 0.28), 0.0))
            for lx in (-0.62, 0.62):
                for lz in (-0.34, 0.34):
                    boxes.append((o.x + lx, 0.30, o.z + lz, 0.1, 0.60, 0.1, (0.52, 0.36, 0.20), 0.0))
    return boxes


def _clip_near(poly, near=0.1):
    """Clip polygon in camera space (looking down -Z, so visible points have z <= -near)."""
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        a_in = a[2] <= -near
        b_in = b[2] <= -near
        if a_in:
            out.append(a)
        if a_in != b_in:
            t = (-near - a[2]) / (b[2] - a[2])
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), -near))
    return out


def render_eye(ep, size: int = 224) -> Image.Image:
    """Render first-person RGB frame matching EvoRoom WebGL camera (FOV 68 deg)."""
    a = ep.agent
    yaw = math.radians(a.yaw_deg)
    pit = math.radians(a.pitch_deg)
    fx = -math.sin(yaw) * math.cos(pit)
    fy = math.sin(pit)
    fz = -math.cos(yaw) * math.cos(pit)
    eye = (a.x, a.y + 0.12, a.z)
    # Camera basis: z_axis points opposite forward
    zc = _norm3((-fx, -fy, -fz))
    xc = _norm3(_cross((0.0, 1.0, 0.0), zc))
    yc = _cross(zc, xc)
    focal = (size * 0.5) / math.tan(math.radians(68.0 * 0.5))
    half = size * 0.5

    bg = (28, 36, 48)
    rgb = [bg] * (size * size)
    zbuf = [1e9] * (size * size)

    def to_cam(px, py, pz):
        dx, dy, dz = px - eye[0], py - eye[1], pz - eye[2]
        return (
            dx * xc[0] + dy * xc[1] + dz * xc[2],
            dx * yc[0] + dy * yc[1] + dz * yc[2],
            dx * zc[0] + dy * zc[1] + dz * zc[2],
        )

    def raster_tri(v0, v1, v2, col):
        x0, y0, d0 = v0
        x1, y1, d1 = v1
        x2, y2, d2 = v2
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if area <= 0.0:
            return
        minx = max(0, int(math.floor(min(x0, x1, x2))))
        maxx = min(size - 1, int(math.ceil(max(x0, x1, x2))))
        miny = max(0, int(math.floor(min(y0, y1, y2))))
        maxy = min(size - 1, int(math.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            return
        inv_area = 1.0 / area
        # Use centroid inverse depth for fast clean painter/Z-buffer on flat boxes
        avg_z = (d0 + d1 + d2) / 3.0
        e0x, e0y = x1 - x0, y1 - y0
        e1x, e1y = x2 - x1, y2 - y1
        e2x, e2y = x0 - x2, y0 - y2
        for py in range(miny, maxy + 1):
            row_off = py * size
            cy = py + 0.5
            for px in range(minx, maxx + 1):
                cx = px + 0.5
                w0 = (e1x * (cy - y1) - e1y * (cx - x1)) * inv_area
                w1 = (e2x * (cy - y2) - e2y * (cx - x2)) * inv_area
                w2 = (e0x * (cy - y0) - e0y * (cx - x0)) * inv_area
                if w0 >= 0.0 and w1 >= 0.0 and w2 >= 0.0:
                    depth = w0 * d0 + w1 * d1 + w2 * d2
                    idx = row_off + px
                    if depth < zbuf[idx]:
                        zbuf[idx] = depth
                        rgb[idx] = col

    for tx, ty, tz, sx, sy, sz, color, emis in _scene_boxes(ep):
        for normal, corners in _FACES:
            # Back-face cull in world space against eye vector
            cx0 = tx + normal[0] * sx * 0.5
            cy0 = ty + normal[1] * sy * 0.5
            cz0 = tz + normal[2] * sz * 0.5
            if _dot(normal, (eye[0] - cx0, eye[1] - cy0, eye[2] - cz0)) <= 0.0:
                continue
            cam_poly = [to_cam(tx + vx * sx, ty + vy * sy, tz + vz * sz) for vx, vy, vz in corners]
            clipped = _clip_near(cam_poly, near=0.12)
            if len(clipped) < 3:
                continue
            proj = []
            for vx, vy, vz in clipped:
                d = -vz
                proj.append((half + (vx / d) * focal, half - (vy / d) * focal, d))
            col = _shade(color, normal, emis)
            # Note screen Y flips downward, so ensure positive screen area
            for i in range(1, len(proj) - 1):
                a0, a1, a2 = proj[0], proj[i], proj[i + 1]
                if (a1[0] - a0[0]) * (a2[1] - a0[1]) - (a1[1] - a0[1]) * (a2[0] - a0[0]) < 0:
                    raster_tri(a0, a2, a1, col)
                else:
                    raster_tri(a0, a1, a2, col)

    img = Image.new("RGB", (size, size))
    img.putdata(rgb)
    return img
