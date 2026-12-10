"""Build multi-frame Gemini Naiwa (gemini-奶娃) animated GIF, chat, emoji, AVIF, and poster assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from build_gifs import DEFAULT_FONT, unique_run_directory


ROOT = Path(__file__).resolve().parents[1]
CATEGORY = "gemini-奶娃"

CHAT_SIZE = 640
FILE_SIZE = 360
PREVIEW_SIZE = 640
EMOJI_MAX_BYTES = 250_000  # strict repo/Google Chat limit is < 256,000 bytes
AVIF_MAX_BYTES = 248_000   # strict repo check is < 256,000 bytes
CHAT_MAX_BYTES = 8 * 1024 * 1024
FILE_MAX_BYTES = 2 * 1024 * 1024

INK = (38, 41, 46)
MINT = (76, 201, 157)
SKY = (74, 168, 240)
AMBER = (246, 169, 59)
CORAL = (244, 122, 96)

CAPTION_STYLES: dict[str, tuple[str, str, str, str, tuple[int, int, int]]] = {
    "收到，敬礼！": ("", "收到", "，敬礼！", "stamp", MINT),
    "帮你擦擦屏": ("帮你", "擦擦屏", "", "peek", SKY),
    "摸鱼待机中": ("", "摸鱼", "待机中", "waiting", AMBER),
}

DEFAULT_BATCH: list[dict[str, Any]] = [
    {
        "id": "gemini-naiwa-salute",
        "title": "收到，敬礼！",
        "category": CATEGORY,
        "tags": ["gemini-奶娃", "奶娃", "奶蛙", "Gemini", "收到", "敬礼", "好的", "回复", "职场"],
        "motion": "6 帧原生动作敬礼摇摆 + 漫画关键词字幕",
        "mode": "sheet_3x2",
        "frame_duration_ms": 130,
        "cycles_captioned": 2,
        "poster_frame": 7,
        "accent": "sparkles_mint",
    },
    {
        "id": "gemini-naiwa-wipe",
        "title": "帮你擦擦屏",
        "category": CATEGORY,
        "tags": ["gemini-奶娃", "奶娃", "奶蛙", "Gemini", "擦屏", "打扫", "刷子", "互动"],
        "motion": "6 帧原生动作挥刷擦屏 + 闪光漫画字幕",
        "mode": "sheet_3x2",
        "frame_duration_ms": 130,
        "cycles_captioned": 2,
        "poster_frame": 8,
        "accent": "sparkles_sky",
    },
    {
        "id": "gemini-naiwa-standby",
        "title": "摸鱼待机中",
        "category": CATEGORY,
        "tags": ["gemini-奶娃", "奶娃", "奶蛙", "Gemini", "摸鱼", "待机", "乖巧", "打工", "日常"],
        "motion": "眨眼呼吸摇摆待机 + 摸鱼气泡字幕",
        "mode": "idle_blink",
        "frame_duration_ms": 100,
        "frame_count": 16,
        "poster_frame": 10,
        "accent": "chill_dots",
    },
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def clean_white_background(rgb: np.ndarray, bg_thresh: int = 244) -> tuple[np.ndarray, np.ndarray]:
    """Return (cleaned_rgb, foreground_alpha_uint8) using edge-connected white floodfill."""
    h, w = rgb.shape[:2]
    # A pixel is candidate background if all channels are bright and low saturation.
    min_c = rgb.min(axis=2)
    max_c = rgb.max(axis=2)
    is_near_white = (min_c >= bg_thresh) & ((max_c - min_c) <= 14)

    # Floodfill from all border pixels on the near-white mask to avoid touching white belly interior.
    mask_u8 = is_near_white.astype(np.uint8) * 255
    ff_mask = np.zeros((h + 2, w + 2), dtype=np.uint8)
    visited = mask_u8.copy()

    for x in range(w):
        if visited[0, x] == 255:
            cv2.floodFill(visited, ff_mask, (x, 0), 128)
        if visited[h - 1, x] == 255:
            cv2.floodFill(visited, ff_mask, (x, h - 1), 128)
    for y in range(h):
        if visited[y, 0] == 255:
            cv2.floodFill(visited, ff_mask, (0, y), 128)
        if visited[y, w - 1] == 255:
            cv2.floodFill(visited, ff_mask, (w - 1, y), 128)

    bg_mask = visited == 128
    # Soft feather 1-2px around boundary so anti-aliasing stays silky against white.
    fg_u8 = (~bg_mask).astype(np.uint8) * 255
    # Remove isolated 1-2px dust outside main subject if any.
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_u8, connectivity=8)
    for idx in range(1, num_labels):
        if stats[idx, cv2.CC_STAT_AREA] < 18:
            fg_u8[labels == idx] = 0

    # Smooth boundary alpha slightly while keeping interior 255 and exterior 0.
    dist_out = cv2.distanceTransform(255 - fg_u8, cv2.DIST_L2, 3)
    soft_alpha = np.where(fg_u8 > 0, 255.0, np.clip((1.6 - dist_out) / 1.6, 0.0, 1.0) * 255.0)
    # Snap exterior pure white in RGB so multiply blend is spotless.
    cleaned = rgb.copy()
    cleaned[soft_alpha < 4] = 255
    # Blend thin 1px edge smoothly toward white.
    edge = (soft_alpha >= 4) & (soft_alpha < 255)
    if np.any(edge):
        a = (soft_alpha[edge, None] / 255.0).astype(np.float32)
        cleaned[edge] = np.clip(rgb[edge].astype(np.float32) * a + 255.0 * (1.0 - a), 0, 255).astype(np.uint8)
    return cleaned, soft_alpha.astype(np.uint8)


def extract_sheet_3x2_frames(source_path: Path) -> list[Image.Image]:
    """Slice a 3x2 sprite sheet into 6 RGBA frames with consistent floor registration."""
    im = Image.open(source_path).convert("RGB")
    w, h = im.size
    if w % 3 != 0 or h % 2 != 0:
        raise RuntimeError(f"3x2 sheet dimensions not divisible by 3x2: {source_path} ({w}x{h})")
    cw, ch = w // 3, h // 2
    cells: list[tuple[np.ndarray, np.ndarray]] = []
    feet_bottoms: list[int] = []

    for r in range(2):
        for c in range(3):
            crop = np.array(im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)))
            cleaned, alpha = clean_white_background(crop, bg_thresh=244)
            cells.append((cleaned, alpha))
            # Find floor baseline from dark webbed feet in bottom quarter.
            dark_feet = (np.arange(ch)[:, None] > int(ch * 0.78)) & (cleaned.mean(axis=2) < 145) & (alpha > 128)
            fy, _ = np.where(dark_feet)
            feet_bottoms.append(int(fy.max()) if len(fy) else int(ch * 0.92))

    target_floor = int(round(float(np.median(feet_bottoms))))
    aligned_rgba: list[Image.Image] = []
    union_box: list[int] | None = None

    for (cleaned, alpha), foot_y in zip(cells, feet_bottoms):
        dy = target_floor - foot_y
        # Clamp floor micro-alignment to +-3px to preserve genuine crouching/jumping.
        dy = max(-3, min(3, dy))
        canvas_rgb = np.full((ch, cw, 3), 255, dtype=np.uint8)
        canvas_a = np.zeros((ch, cw), dtype=np.uint8)
        src_y0 = max(0, -dy)
        src_y1 = min(ch, ch - dy)
        dst_y0 = max(0, dy)
        dst_y1 = dst_y0 + (src_y1 - src_y0)
        canvas_rgb[dst_y0:dst_y1] = cleaned[src_y0:src_y1]
        canvas_a[dst_y0:dst_y1] = alpha[src_y0:src_y1]

        rgba = np.dstack([canvas_rgb, canvas_a])
        ys, xs = np.where(canvas_a > 24)
        if len(xs) == 0:
            raise RuntimeError(f"Empty frame detected in {source_path}")
        box = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
        if union_box is None:
            union_box = box
        else:
            union_box = [
                min(union_box[0], box[0]),
                min(union_box[1], box[1]),
                max(union_box[2], box[2]),
                max(union_box[3], box[3]),
            ]
        aligned_rgba.append(Image.fromarray(rgba, mode="RGBA"))

    assert union_box is not None
    pad = 8
    x0 = max(0, union_box[0] - pad)
    y0 = max(0, union_box[1] - pad)
    x1 = min(cw, union_box[2] + pad)
    y1 = min(ch, union_box[3] + pad)
    return [frame.crop((x0, y0, x1, y1)) for frame in aligned_rgba]


def make_eyelid_variants(ref_rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Create lighting-matched half-blink and full-blink variants of the 1024x1024 master ref."""
    h, w = ref_rgb.shape[:2]
    # Detect both green-ringed eyes (including black pupils inside them).
    green = (
        (ref_rgb[:, :, 1].astype(np.int16) - ref_rgb[:, :, 0].astype(np.int16) > 10)
        & (ref_rgb[:, :, 1].astype(np.int16) - ref_rgb[:, :, 2].astype(np.int16) > 6)
        & (ref_rgb[:, :, 1] > 85)
    )
    # Build clean elliptical eye masks per side.
    eye_boxes: list[tuple[float, float, float, float]] = []
    full_mask = np.zeros((h, w), dtype=np.uint8)
    for is_right in (False, True):
        cond = (np.arange(w)[None, :] >= w // 2) if is_right else (np.arange(w)[None, :] < w // 2)
        ey, ex = np.where(green & cond)
        if len(ex) < 50:
            raise RuntimeError("Could not detect eyes on master reference image")
        cx = (ex.min() + ex.max()) / 2.0
        cy = (ey.min() + ey.max()) / 2.0
        rx = (ex.max() - ex.min()) / 2.0 + 5.0
        ry = (ey.max() - ey.min()) / 2.0 + 5.0
        eye_boxes.append((cx, cy, rx, ry))
        cv2.ellipse(full_mask, (round(cx), round(cy)), (round(rx), round(ry)), 0, 0, 360, 255, -1)

    # Inpaint eyes with matching 3D dome-head butter-yellow shading.
    bgr = cv2.cvtColor(ref_rgb, cv2.COLOR_RGB2BGR)
    inpainted_bgr = cv2.inpaint(bgr, full_mask, inpaintRadius=12, flags=cv2.INPAINT_TELEA)
    # Soft Gaussian smoothing strictly inside the eye mask for silky matte 3D gradient.
    smooth_bgr = cv2.GaussianBlur(inpainted_bgr, (21, 21), 6.0)
    feather = cv2.GaussianBlur(full_mask.astype(np.float32) / 255.0, (9, 9), 2.5)[:, :, None]
    skin_bgr = np.clip(smooth_bgr * feather + bgr * (1.0 - feather), 0, 255).astype(np.uint8)
    skin_rgb = cv2.cvtColor(skin_bgr, cv2.COLOR_BGR2RGB)

    # Full-blink frame: smooth butter-yellow skin + adorable curved soft brown blink arcs.
    closed_img = Image.fromarray(skin_rgb.copy())
    draw = ImageDraw.Draw(closed_img)
    for idx, (cx, cy, rx, ry) in enumerate(eye_boxes):
        # Gentle smiling/relaxed closed eyelid line matching the mouth style.
        arc_rx = rx * 0.78
        arc_ry = ry * 0.34
        y_center = cy + ry * 0.14
        pts = []
        for step in range(25):
            t = -1.0 + 2.0 * step / 24.0
            px = cx + t * arc_rx
            # Cute upward-curved happy/peaceful blink (⌒ ⌒)
            py = y_center - arc_ry * (1.0 - t * t)
            pts.append((px, py))
        # Subtle warm shadow under eyelid crease
        shadow_pts = [(px, py + 3.0) for px, py in pts]
        draw.line(shadow_pts, fill=(198, 146, 52), width=7, joint="curve")
        draw.line(pts, fill=(78, 56, 36), width=6, joint="curve")
    closed_rgb = np.array(closed_img)

    # Half-blink frame: upper 52% of each eye covered by upper eyelid + subtle lid crease.
    half_rgb = ref_rgb.copy()
    half_img = Image.fromarray(half_rgb)
    half_draw = ImageDraw.Draw(half_img)
    for cx, cy, rx, ry in eye_boxes:
        lid_mask = np.zeros((h, w), dtype=np.float32)
        yy, xx = np.ogrid[:h, :w]
        in_eye = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
        lid_y = cy + ry * 0.02
        above_lid = yy <= lid_y
        lid_mask[in_eye & above_lid] = 1.0
        lid_mask = cv2.GaussianBlur(lid_mask, (7, 7), 1.8)
        m3 = lid_mask[:, :, None]
        half_rgb = np.clip(skin_rgb * m3 + half_rgb * (1.0 - m3), 0, 255).astype(np.uint8)
        half_img = Image.fromarray(half_rgb)
        half_draw = ImageDraw.Draw(half_img)
        # Subtle upper eyelid line
        half_draw.line(
            [(cx - rx * 0.78, lid_y), (cx, lid_y + 2.5), (cx + rx * 0.78, lid_y)],
            fill=(115, 84, 46),
            width=4,
            joint="curve",
        )
        half_rgb = np.array(half_img)

    return half_rgb, closed_rgb


def warp_idle_character(
    rgb: np.ndarray,
    alpha: np.ndarray,
    foot_y: int,
    head_y: int,
    scale_y: float,
    scale_x: float,
    sway_px: float,
) -> Image.Image:
    """Apply floor-anchored Pixar squash-and-stretch + smooth body sway."""
    h, w = rgb.shape[:2]
    cx = w / 2.0
    body_h = max(1.0, float(foot_y - head_y))

    grid_y, grid_x = np.meshgrid(np.arange(h, dtype=np.float32), np.arange(w, dtype=np.float32), indexing="ij")
    # Normalized height above floor: 0 at feet, 1 at dome head.
    height_frac = np.clip((foot_y - grid_y) / body_h, 0.0, 1.25)
    # Inverse warp: dst -> src
    src_y = foot_y - (foot_y - grid_y) / scale_y
    bend_x = sway_px * (height_frac ** 1.6)
    src_x = cx + (grid_x - cx - bend_x) / scale_x

    warped_rgb = cv2.remap(
        rgb,
        src_x,
        src_y,
        interpolation=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255),
    )
    warped_a = cv2.remap(
        alpha,
        src_x,
        src_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0,
    )
    warped_rgb[warped_a < 6] = 255
    return Image.fromarray(np.dstack([warped_rgb, warped_a]), mode="RGBA")


def build_idle_blink_frames(source_path: Path, frame_count: int = 16) -> list[Image.Image]:
    """Build 16 smooth breathing + swaying + blinking RGBA frames from the 1024x1024 master ref."""
    raw = np.array(Image.open(source_path).convert("RGB"))
    cleaned, alpha = clean_white_background(raw, bg_thresh=244)
    half_blink, full_blink = make_eyelid_variants(cleaned)

    ys, xs = np.where(alpha > 24)
    head_y = int(ys.min())
    foot_y = int(ys.max())
    # Pad canvas generously so squash/sway never clips.
    pad_x = 90
    pad_top = 80
    pad_bot = 30
    x0 = max(0, int(xs.min()) - pad_x)
    x1 = min(raw.shape[1], int(xs.max()) + pad_x)
    y0 = max(0, head_y - pad_top)
    y1 = min(raw.shape[0], foot_y + pad_bot)

    def crop_arr(arr: np.ndarray) -> np.ndarray:
        return arr[y0:y1, x0:x1]

    open_c = crop_arr(cleaned)
    half_c = crop_arr(half_blink)
    closed_c = crop_arr(full_blink)
    alpha_c = crop_arr(alpha)
    rel_head = head_y - y0
    rel_foot = foot_y - y0

    # Blink schedule over 16 frames (natural cheerful blink near frames 4-6).
    blink_map = {4: "half", 5: "closed", 6: "closed", 7: "half"}
    frames: list[Image.Image] = []
    for idx in range(frame_count):
        phase = 2.0 * math.pi * idx / frame_count
        # Two gentle breaths + one smooth left-right sway per loop.
        breath = math.sin(2.0 * phase)
        sway = math.sin(phase)
        scale_y = 1.0 + 0.036 * breath
        scale_x = 1.0 / math.sqrt(scale_y)
        sway_px = 24.0 * sway
        state = blink_map.get(idx, "open")
        src_rgb = open_c if state == "open" else (half_c if state == "half" else closed_c)
        frames.append(warp_idle_character(src_rgb, alpha_c, rel_foot, rel_head, scale_y, scale_x, sway_px))
    return frames


def draw_four_point_star(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    inner = r * 0.34
    pts = [
        (cx, cy - r),
        (cx + inner, cy - inner),
        (cx + r, cy),
        (cx + inner, cy + inner),
        (cx, cy + r),
        (cx - inner, cy + inner),
        (cx - r, cy),
        (cx - inner, cy - inner),
    ]
    draw.polygon(pts, fill=fill, outline=outline)


def draw_accent_overlay(
    canvas: Image.Image,
    accent: str,
    frame_index: int,
    frame_count: int,
    char_box: tuple[int, int, int, int],
) -> None:
    """Draw supersampled, anti-aliased 3D-compatible sparkles / chill dots scaled to canvas size."""
    w, h = canvas.size
    ss = 2
    s = (w * ss) / 640.0
    left, top, right, bottom = (v * ss for v in char_box)
    overlay = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    t = frame_index / frame_count
    pulse = 0.5 + 0.5 * math.sin(2.0 * math.pi * 2.0 * t)
    pulse2 = 0.5 + 0.5 * math.cos(2.0 * math.pi * 2.0 * t)

    if accent == "sparkles_mint":
        r1 = (11 + 6 * pulse) * s
        r2 = (8 + 5 * pulse2) * s
        draw_four_point_star(draw, min(w * ss - 28 * s, right + 22 * s), max(32 * s, top + 34 * s), r1, (255, 206, 58, 240))
        draw_four_point_star(draw, min(w * ss - 18 * s, right + 46 * s), max(60 * s, top + 74 * s), r2, (76, 201, 157, 230))
        draw_four_point_star(draw, max(24 * s, left - 20 * s), max(54 * s, top + 58 * s), r2 * 0.9, (255, 198, 66, 225))
    elif accent == "sparkles_sky":
        r1 = (12 + 5 * pulse) * s
        r2 = (8 + 4 * pulse2) * s
        draw_four_point_star(draw, min(w * ss - 26 * s, right + 14 * s), max(28 * s, top + 28 * s), r1, (90, 188, 250, 235))
        draw_four_point_star(draw, max(26 * s, left - 16 * s), max(64 * s, top + 66 * s), r2, (255, 208, 68, 230))
    elif accent == "chill_dots":
        # Soft floating pastel chill speech bubble with animated loading dots tucked neatly near head.
        bx = min(w * ss - 134 * s, right - 68 * s)
        by = max(24 * s, top + 14 * s + round(7 * s * math.sin(2.0 * math.pi * t)))
        bw, bh = 104 * s, 52 * s
        draw.rounded_rectangle(
            (bx, by, bx + bw, by + bh),
            radius=22 * s,
            fill=(255, 250, 236, 245),
            outline=(232, 185, 92, 235),
            width=max(2, round(3.5 * s)),
        )
        # Cute tail dot pointing toward head
        draw.ellipse((bx - 9 * s, by + bh - 6 * s, bx + 7 * s, by + bh + 10 * s), fill=(255, 250, 236, 245), outline=(232, 185, 92, 235), width=max(2, round(3.0 * s)))
        active = int(frame_index // 2) % 4
        for i in range(3):
            dx = bx + (26 + i * 26) * s
            dy = by + bh * 0.5 + ((-4.5 * s) if i == active else 0)
            r = (6.6 if i == active else 5.0) * s
            col = (246, 169, 59, 245) if i <= active else (216, 198, 166, 200)
            draw.ellipse((dx - r, dy - r, dx + r, dy + r), fill=col)

    canvas.alpha_composite(overlay.resize((w, h), Image.Resampling.LANCZOS))


def sample_keyframes(progress: float, keyframes: tuple[tuple[float, ...], ...]) -> tuple[float, ...]:
    for previous, following in zip(keyframes, keyframes[1:]):
        if progress <= following[0]:
            fraction = max(0.0, (progress - previous[0]) / (following[0] - previous[0]))
            fraction = fraction * fraction * (3.0 - 2.0 * fraction)
            return tuple(start + (finish - start) * fraction for start, finish in zip(previous[1:], following[1:]))
    return keyframes[-1][1:]


def keyword_transform(style: str, phase: float) -> tuple[float, ...]:
    rest = (1.0, 1.0, 0.0, 0.0, 0.0)
    if style == "stamp":
        return sample_keyframes(phase, (
            (0.0, *rest),
            (0.10, 1.12, 1.14, 0, -9, -3),
            (0.22, 1.10, 0.84, 0, 5, 0),
            (0.35, 0.98, 1.05, 0, -2, 0),
            (0.48, *rest),
        ))
    if style == "peek":
        return sample_keyframes(phase, (
            (0.0, *rest),
            (0.18, 1.08, 1.08, 5, -6, -4),
            (0.34, 1.06, 1.06, 8, -3, 3),
            (0.50, *rest),
        ))
    if style == "waiting":
        return sample_keyframes(phase, (
            (0.0, *rest),
            (0.22, 1.08, 1.06, 0, -6, -2),
            (0.38, 1.0, 0.94, 0, 3, 0),
            (0.50, *rest),
        ))
    return rest


def render_text_sprite(text: str, font_path: Path, font_size: int, color: tuple[int, int, int], ss: int) -> Image.Image:
    font = ImageFont.truetype(str(font_path), font_size * ss, index=0)
    bounds = font.getbbox(text, anchor="lt")
    pad = 8 * ss
    sprite = Image.new("RGBA", (bounds[2] - bounds[0] + 2 * pad, bounds[3] - bounds[1] + 2 * pad), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sprite)
    origin = (pad - bounds[0], pad - bounds[1])
    draw.text((origin[0] + 3 * ss, origin[1] + 4 * ss), text, font=font, anchor="lt", fill=(208, 212, 218, 220), stroke_width=2 * ss)
    draw.text(origin, text, font=font, anchor="lt", fill=color, stroke_width=5 * ss, stroke_fill=(255, 255, 255, 255))
    draw.text(
        origin,
        text,
        font=font,
        anchor="lt",
        fill=color,
        stroke_width=(2 * ss) if color != INK else 0,
        stroke_fill=INK,
    )
    return sprite


def draw_comic_caption(
    frame: Image.Image,
    title: str,
    font_path: Path,
    frame_index: int,
    frame_count: int,
    top: int,
) -> None:
    """Draw supersampled comic keyword caption at bottom of 640x640 canvas with reading hold."""
    w, h = frame.size
    region_h = h - top
    ss = 2
    prefix, keyword, suffix, style, accent = CAPTION_STYLES.get(title, ("", title, "", "stamp", MINT))
    phase = frame_index / frame_count

    font_size = 76
    while font_size > 34:
        font = ImageFont.truetype(str(font_path), font_size, index=0)
        total_w = sum(font.getlength(p) for p in (prefix, keyword, suffix))
        if total_w + font.getlength(keyword) * 0.16 <= w - 72:
            break
        font_size -= 2

    font = ImageFont.truetype(str(font_path), font_size, index=0)
    parts = (prefix, keyword, suffix)
    widths = [font.getlength(p) for p in parts]
    total_w = sum(widths)

    canvas = Image.new("RGBA", (w * ss, region_h * ss), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    cursor = (w - total_w) / 2.0
    transform = keyword_transform(style, phase)
    focus_box = None

    for pos, (part, pw) in enumerate(zip(parts, widths)):
        if not part:
            continue
        is_focus = pos == 1
        sprite = render_text_sprite(part, font_path, font_size, accent if is_focus else INK, ss)
        sx, sy, ox, oy, angle = transform if is_focus else (1.0, 1.0, 0.0, 0.0, 0.0)
        if sx != 1.0 or sy != 1.0:
            sprite = sprite.resize((max(1, round(sprite.width * sx)), max(1, round(sprite.height * sy))), Image.Resampling.LANCZOS)
        if angle:
            sprite = sprite.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        cx = (cursor + pw / 2.0 + ox) * ss
        cy = (region_h * 0.46 + oy) * ss
        lx = max(ss, min(canvas.width - sprite.width - ss, round(cx - sprite.width / 2.0)))
        uy = max(ss, min(canvas.height - sprite.height - ss, round(cy - sprite.height / 2.0)))
        if is_focus:
            focus_box = (cursor, cursor + pw, cy / ss)
            bar_y = min(region_h - 18, cy / ss + font_size * 0.48)
            pastel = tuple(round(c * 0.42 + 255 * 0.58) for c in accent) + (255,)
            draw.rounded_rectangle(
                (round((cursor - 4) * ss), round(bar_y * ss), round((cursor + pw + 4) * ss), round((bar_y + 11) * ss)),
                radius=5 * ss,
                fill=pastel,
            )
        canvas.alpha_composite(sprite, (lx, uy))
        cursor += pw

    if focus_box is not None and style == "stamp" and 0.10 <= phase <= 0.40:
        f_left, _, f_cy = focus_box
        for i in range(2):
            ly = f_cy - 28 + i * 14
            sx_pos = max(14, f_left - 28 - i * 6)
            draw.line((round(sx_pos * ss), round(ly * ss), round((f_left - 8) * ss), round((ly - 4) * ss)), fill=accent, width=4 * ss)

    region = canvas.convert("RGB").resize((w, region_h), Image.Resampling.LANCZOS)
    frame.paste(region, (0, top))


def compose_captioned_frames(
    char_frames: list[Image.Image],
    title: str,
    accent: str,
    font_path: Path,
    cycles: int = 1,
) -> list[Image.Image]:
    """Compose crisp 640x640 captioned RGB frames."""
    sequence = char_frames * cycles
    total = len(sequence)
    char_area_h = 492
    max_w, max_h = 540, 456

    # Uniform scale across all frames so character size never fluctuates.
    ref_w, ref_h = char_frames[0].size
    scale = min(max_w / ref_w, max_h / ref_h)
    target_w = max(1, round(ref_w * scale))
    target_h = max(1, round(ref_h * scale))

    frames: list[Image.Image] = []
    for idx, char in enumerate(sequence):
        resized = char.resize((target_w, target_h), Image.Resampling.LANCZOS)
        top_canvas = Image.new("RGBA", (CHAT_SIZE, char_area_h), (255, 255, 255, 255))
        x = (CHAT_SIZE - target_w) // 2
        y = (char_area_h - target_h) // 2 + 8
        top_canvas.alpha_composite(resized, (x, y))
        draw_accent_overlay(top_canvas, accent, idx, total, (x, y, x + target_w, y + target_h))

        frame = Image.new("RGB", (CHAT_SIZE, CHAT_SIZE), (255, 255, 255))
        frame.paste(top_canvas.convert("RGB"), (0, 0))
        draw_comic_caption(frame, title, font_path, idx, total, char_area_h)
        frames.append(frame)
    return frames


def compose_emoji_frames(char_frames: list[Image.Image], size: int) -> list[Image.Image]:
    """Compose tightly-cropped character-only square RGB frames for Google Chat custom emoji."""
    ref_w, ref_h = char_frames[0].size
    pad = max(3, round(size * 0.035))
    avail = size - 2 * pad
    scale = min(avail / ref_w, avail / ref_h)
    tw = max(1, round(ref_w * scale))
    th = max(1, round(ref_h * scale))
    ox = (size - tw) // 2
    oy = (size - th) // 2

    out: list[Image.Image] = []
    for char in char_frames:
        resized = char.resize((tw, th), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (size, size), (255, 255, 255, 255))
        canvas.alpha_composite(resized, (ox, oy))
        out.append(canvas.convert("RGB"))
    return out


def quantize_with_pure_white(frames: list[Image.Image], colors: int = 256, dither: bool = True) -> list[Image.Image]:
    """Quantize frames with a shared palette preserving exact (255,255,255) and vivid minority colors (mint eyes!)."""
    w, h = frames[0].size
    sample_h = min(160, h)
    sample_w = max(1, round(w * sample_h / h))
    # Collect vivid/high-saturation minority pixels (like mint-green eye rings & sky-blue sparkles)
    # so MEDIANCUT allocates rich palette slots to them instead of graying them out!
    vivid_rows: list[np.ndarray] = []
    for frame in frames:
        arr = np.array(frame.resize((sample_w, sample_h), Image.Resampling.LANCZOS))
        sat = arr.max(axis=2).astype(np.int16) - arr.min(axis=2).astype(np.int16)
        # Prioritize green/blue/teal/mint hues where G or B exceeds R, plus vivid accents
        cool_vivid = ((arr[:, :, 1].astype(np.int16) - arr[:, :, 0].astype(np.int16) > 8) | (arr[:, :, 2].astype(np.int16) - arr[:, :, 0].astype(np.int16) > 8)) & (sat > 18)
        if np.any(cool_vivid):
            vivid_rows.append(arr[cool_vivid])

    extra_h = 48 if vivid_rows else 0
    strip = Image.new("RGB", (sample_w, sample_h * len(frames) + extra_h), (255, 255, 255))
    for i, frame in enumerate(frames):
        strip.paste(frame.resize((sample_w, sample_h), Image.Resampling.LANCZOS), (0, i * sample_h))
    if vivid_rows:
        all_vivid = np.concatenate(vivid_rows, axis=0)
        needed = sample_w * extra_h
        idx = np.linspace(0, len(all_vivid) - 1, needed).astype(int)
        swatch = all_vivid[idx].reshape((extra_h, sample_w, 3))
        strip.paste(Image.fromarray(swatch, mode="RGB"), (0, sample_h * len(frames)))

    # Reserve 1 palette slot for exact pure white so multiply-blend background has zero noise.
    palette_img = strip.quantize(colors=colors - 1, method=Image.Quantize.MEDIANCUT)
    raw_pal = palette_img.getpalette()[: (colors - 1) * 3]
    full_pal = [255, 255, 255] + raw_pal
    if len(full_pal) < 768:
        full_pal += [0] * (768 - len(full_pal))
    master_pal = Image.new("P", (1, 1))
    master_pal.putpalette(full_pal)

    dither_mode = Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE
    quantized: list[Image.Image] = []
    for frame in frames:
        arr = np.array(frame)
        pure_white = (arr[:, :, 0] >= 253) & (arr[:, :, 1] >= 253) & (arr[:, :, 2] >= 253)
        q = frame.quantize(palette=master_pal, dither=dither_mode)
        q_arr = np.array(q)
        q_arr[pure_white] = 0
        fixed = Image.fromarray(q_arr, mode="P")
        fixed.putpalette(full_pal)
        quantized.append(fixed)
    return quantized


def save_gif(frames: list[Image.Image], destination: Path, duration_ms: int, colors: int = 256, dither: bool = True) -> int:
    destination.parent.mkdir(parents=True, exist_ok=True)
    q_frames = quantize_with_pure_white(frames, colors=colors, dither=dither)
    q_frames[0].save(
        destination,
        format="GIF",
        save_all=True,
        append_images=q_frames[1:],
        duration=duration_ms,
        loop=0,
        disposal=2,
        optimize=True,
    )
    return destination.stat().st_size


def save_emoji_gif_under_limit(char_frames: list[Image.Image], destination: Path, duration_ms: int) -> tuple[int, int, int]:
    """Find highest-resolution, richest-color square emoji GIF strictly under EMOJI_MAX_BYTES."""
    # Prefer ultra-crisp 256 -> 224 -> 192 -> 160 -> 128px with rich palettes; fallback smoothly if needed.
    candidates = [
        (256, 256, False),
        (256, 192, False),
        (224, 256, False),
        (224, 192, False),
        (192, 256, False),
        (192, 192, False),
        (160, 256, False),
        (160, 192, False),
        (128, 256, False),
        (128, 160, False),
        (128, 128, False),
    ]
    # Keep smooth cadence: for 16-frame idle animation, subsampling to 8 frames at 200ms keeps 256px crisp and compact!
    emoji_source = char_frames
    eff_duration = duration_ms
    if len(char_frames) > 10:
        emoji_source = char_frames[::2]
        eff_duration = duration_ms * 2

    for size, colors, dither in candidates:
        frames = compose_emoji_frames(emoji_source, size)
        byte_size = save_gif(frames, destination, eff_duration, colors=colors, dither=dither)
        if byte_size < EMOJI_MAX_BYTES:
            return size, colors, byte_size
    raise RuntimeError(f"Unable to compress emoji GIF below {EMOJI_MAX_BYTES} bytes: {destination}")


def save_preview_avif(frames_640: list[Image.Image], destination: Path, duration_ms: int) -> tuple[int, int]:
    """Save crisp 640x640 full-24-bit animated AVIF strictly under AVIF_MAX_BYTES."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    frames = [f if f.size == (PREVIEW_SIZE, PREVIEW_SIZE) else f.resize((PREVIEW_SIZE, PREVIEW_SIZE), Image.Resampling.LANCZOS) for f in frames_640]
    for quality in (86, 80, 74, 66, 58, 50):
        frames[0].save(
            destination,
            format="AVIF",
            save_all=True,
            append_images=frames[1:],
            duration=duration_ms,
            loop=0,
            quality=quality,
            speed=6,
        )
        size = destination.stat().st_size
        if size < AVIF_MAX_BYTES:
            return quality, size
    raise RuntimeError(f"Unable to compress AVIF preview below {AVIF_MAX_BYTES} bytes: {destination}")


def save_contact_sheet(frames: list[Image.Image], destination: Path, cols: int = 4, thumb: int = 200) -> None:
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGB", (cols * thumb, rows * thumb), (242, 244, 246))
    for i, f in enumerate(frames):
        r, c = divmod(i, cols)
        sheet.paste(f.resize((thumb, thumb), Image.Resampling.LANCZOS), (c * thumb, r * thumb))
    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination, format="PNG")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources-map", type=Path, required=True, help="JSON mapping item id -> source image path")
    parser.add_argument("--font", type=Path, default=DEFAULT_FONT)
    parser.add_argument("--originals-root", type=Path, default=Path.home() / "Pictures" / "AI")
    parser.add_argument("--qa-dir", type=Path, default=None, help="Optional directory to save frame contact sheets")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    sources_map: dict[str, str] = json.loads(args.sources_map.read_text(encoding="utf-8"))
    run_dir = unique_run_directory(args.originals_root)
    (run_dir / "assets" / "source").mkdir(parents=True, exist_ok=True)
    (run_dir / "assets" / "chat").mkdir(parents=True, exist_ok=True)
    (run_dir / "assets" / "emojis").mkdir(parents=True, exist_ok=True)
    (run_dir / "assets" / "previews").mkdir(parents=True, exist_ok=True)

    batch_records: list[dict[str, Any]] = []
    generation_assets: list[dict[str, Any]] = []

    for spec in DEFAULT_BATCH:
        identifier = spec["id"]
        incoming = Path(sources_map[identifier])
        if not incoming.is_file():
            raise FileNotFoundError(incoming)

        # Save lossless PNG archive into run_dir and repo assets/source/
        source_rel = f"assets/source/{identifier}.png"
        run_source = run_dir / source_rel
        with Image.open(incoming) as im:
            rgb_im = im.convert("RGB")
            rgb_im.save(run_source, format="PNG", optimize=True)
            src_w, src_h = rgb_im.size

        repo_source = ROOT / source_rel
        repo_source.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(run_source, repo_source)

        # Extract character animation frames
        if spec["mode"] == "sheet_3x2":
            char_frames = extract_sheet_3x2_frames(run_source)
            cycles = spec.get("cycles_captioned", 2)
        elif spec["mode"] == "idle_blink":
            char_frames = build_idle_blink_frames(run_source, frame_count=spec.get("frame_count", 16))
            cycles = 1
        else:
            raise RuntimeError(f"Unsupported mode: {spec['mode']}")

        duration_ms = spec["frame_duration_ms"]
        frames_640 = compose_captioned_frames(char_frames, spec["title"], spec["accent"], args.font, cycles=cycles)
        frames_360 = [f.resize((FILE_SIZE, FILE_SIZE), Image.Resampling.LANCZOS) for f in frames_640]

        file_rel = f"assets/gifs/{identifier}.gif"
        chat_rel = f"assets/chat/{identifier}.gif"
        emoji_rel = f"assets/emojis/{identifier}.gif"
        preview_rel = f"assets/previews/{identifier}.avif"
        poster_rel = f"assets/posters/{identifier}.webp"

        # Build into immutable run_dir first
        chat_bytes = save_gif(frames_640, run_dir / chat_rel, duration_ms, colors=256, dither=True)
        if chat_bytes >= CHAT_MAX_BYTES:
            chat_bytes = save_gif(frames_640, run_dir / chat_rel, duration_ms, colors=192, dither=False)
        file_bytes = save_gif(frames_360, run_dir / file_rel, duration_ms, colors=256, dither=True)
        if file_bytes >= FILE_MAX_BYTES:
            file_bytes = save_gif(frames_360, run_dir / file_rel, duration_ms, colors=160, dither=False)

        emoji_dim, emoji_colors, emoji_bytes = save_emoji_gif_under_limit(char_frames, run_dir / emoji_rel, duration_ms)
        avif_q, avif_bytes = save_preview_avif(frames_640, run_dir / preview_rel, duration_ms)

        poster_idx = min(len(frames_640) - 1, spec["poster_frame"])
        frames_640[poster_idx].save(run_dir / poster_rel, format="WEBP", quality=90, method=6)
        poster_bytes = (run_dir / poster_rel).stat().st_size

        # Copy all validated outputs into repository
        for rel in (file_rel, chat_rel, emoji_rel, preview_rel, poster_rel):
            dst = ROOT / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(run_dir / rel, dst)

        if args.qa_dir is not None:
            save_contact_sheet(frames_640, args.qa_dir / f"{identifier}-captioned-sheet.png", cols=4, thumb=220)
            with Image.open(ROOT / emoji_rel) as eim:
                eframes = []
                for fi in range(eim.n_frames):
                    eim.seek(fi)
                    eframes.append(eim.convert("RGB"))
            save_contact_sheet(eframes, args.qa_dir / f"{identifier}-emoji-sheet.png", cols=4, thumb=192)

        record = {
            "id": identifier,
            "title": spec["title"],
            "category": spec["category"],
            "tags": spec["tags"],
            "file": file_rel,
            "poster": poster_rel,
            "motion": spec["motion"],
            "chat": chat_rel,
            "emoji": emoji_rel,
            "preview": preview_rel,
        }
        batch_records.append(record)
        generation_assets.append(
            {
                "id": identifier,
                "mode": spec["mode"],
                "source": {
                    "filename": source_rel,
                    "sha256": sha256_file(repo_source),
                    "actual_dimensions": {"width": src_w, "height": src_h},
                    "mode": "RGB",
                },
                "outputs": {
                    "file": {"path": file_rel, "size": f"{FILE_SIZE}x{FILE_SIZE}", "bytes": file_bytes, "frames": len(frames_360), "sha256": sha256_file(ROOT / file_rel)},
                    "chat": {"path": chat_rel, "size": f"{CHAT_SIZE}x{CHAT_SIZE}", "bytes": chat_bytes, "frames": len(frames_640), "sha256": sha256_file(ROOT / chat_rel)},
                    "emoji": {"path": emoji_rel, "size": f"{emoji_dim}x{emoji_dim}", "colors": emoji_colors, "bytes": emoji_bytes, "sha256": sha256_file(ROOT / emoji_rel)},
                    "preview": {"path": preview_rel, "size": f"{PREVIEW_SIZE}x{PREVIEW_SIZE}", "quality": avif_q, "bytes": avif_bytes, "sha256": sha256_file(ROOT / preview_rel)},
                    "poster": {"path": poster_rel, "size": f"{CHAT_SIZE}x{CHAT_SIZE}", "bytes": poster_bytes, "sha256": sha256_file(ROOT / poster_rel)},
                },
            }
        )
        print(
            f"[OK] {identifier:22s} | gif={file_bytes/1024:5.1f}KB | chat={chat_bytes/1024:6.1f}KB "
            f"| emoji={emoji_dim}px {emoji_colors}c {emoji_bytes/1024:5.1f}KB | avif=q{avif_q} {avif_bytes/1024:5.1f}KB"
        )

    # Write batch manifest and generation metadata under content/
    (ROOT / "content" / "gemini-naiwa-01.json").write_text(
        json.dumps(batch_records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    generation_meta = {
        "status": "wave-1-completed",
        "generation_local_date": datetime.now().strftime("%Y-%m-%d"),
        "tool": "Gemini Image Generator (Nano Banana)",
        "category": CATEGORY,
        "notes": "First wave of 3 Gemini Naiwa stickers (2 native 3x2 6-frame pose sprite sheets + 1 canonical 1024x1024 reference animated locally with floor-anchored breathing, sway, and blinking). Remaining 9 planned scenes queued for next wave after image quota reset.",
        "postprocessing": "scripts/build_gemini_naiwa.py extracts floor-registered pure-white-background frames, renders supersampled comic keyword captions with reading hold, and exports 360px GIF, 640px chat GIF, tightly-cropped character-only <256KB Google Chat emoji GIF (up to 256px), 640px <256KB full-color AVIF preview, and 640px WebP poster.",
        "assets": generation_assets,
    }
    (ROOT / "content" / "gemini-naiwa-01-generation.json").write_text(
        json.dumps(generation_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Originals saved to: {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
