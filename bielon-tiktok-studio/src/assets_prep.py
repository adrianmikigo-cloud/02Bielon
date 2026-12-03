"""Asset preparation & 2.5D depth-parallax segmentation for BielonIMG 1–9.

Reads original photos directly from `multimedia bielon/zdjecia/BielonIMG/`
without duplicating source files. Applies artifact-free upscaling, gentle
de-blocking + unsharp mask clarity, and GrabCut-based foreground masks +
inpainted backgrounds for genuine 2.5D parallax and behind-subject typography.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
BIELON_IMG_DIR = REPO_ROOT / "multimedia bielon" / "zdjecia" / "BielonIMG"
FONTS_DIR = REPO_ROOT / "bielon-tiktok-studio" / "assets" / "fonts"
SFX_DIR = REPO_ROOT / ".agents" / "skills" / "media-use" / "audio" / "assets" / "sfx"


@dataclass
class PhotoAsset:
    idx: int
    img: np.ndarray           # BGR uint8 enhanced high-res photo
    fg_mask: np.ndarray       # float32 [0..1] foreground alpha mask (H, W)
    bg_clean: np.ndarray      # BGR uint8 background with subject softly inpainted
    focus: dict[str, tuple[float, float]]  # normalized (x, y) focal points


# Hand-verified focal coordinates (normalized 0..1) on BielonIMG 1..9
# and GrabCut bounding boxes (x, y, w, h) for hero parallax shots.
PHOTO_META: dict[int, dict] = {
    1: {
        "crop": (0.0, 0.0, 1.0, 0.93),  # cleanly crop bottom FORTUNA bar
        "focus": {
            "face": (0.55, 0.30),
            "eyes": (0.55, 0.25),
            "mouth": (0.53, 0.34),
            "fists": (0.50, 0.65),
            "tattoo": (0.87, 0.80),
            "full": (0.50, 0.48),
        },
        "grabcut_rect": (0.02, 0.11, 0.96, 0.87),
        "needs_parallax": True,
    },
    2: {
        "crop": (0.0, 0.0, 1.0, 0.72),  # upper hero area above white/blue banner
        "focus": {
            "face": (0.49, 0.38),
            "eyes": (0.49, 0.35),
            "fists": (0.45, 0.76),
            "tattoo": (0.76, 0.84),
            "full": (0.50, 0.50),
        },
        "grabcut_rect": (0.14, 0.14, 0.74, 0.85),
        "needs_parallax": True,
    },
    3: {
        "crop": (0.0, 0.0, 1.0, 0.90),  # keep dramatic dark arena & LUKAS
        "focus": {
            "face": (0.49, 0.31),
            "eyes": (0.49, 0.26),
            "hands": (0.34, 0.64),
            "tattoo": (0.76, 0.70),
            "full": (0.50, 0.48),
        },
        "grabcut_rect": (0.05, 0.13, 0.85, 0.72),
        "needs_parallax": True,
    },
    4: {
        "crop": (0.0, 0.0, 1.0, 1.0),
        "focus": {
            "face": (0.47, 0.26),
            "eyes": (0.47, 0.23),
            "neck": (0.47, 0.37),
            "chest": (0.47, 0.55),
            "tattoo": (0.72, 0.65),
            "full": (0.49, 0.50),
        },
        "grabcut_rect": (0.04, 0.11, 0.92, 0.88),
        "needs_parallax": True,
    },
    5: {
        "crop": (0.0, 0.07, 1.0, 1.0),  # trim ceiling strip, frame neon + Łukasz
        "focus": {
            "neon": (0.50, 0.27),
            "face": (0.51, 0.50),
            "eyes": (0.51, 0.47),
            "hand": (0.31, 0.82),
            "full": (0.50, 0.52),
        },
        "grabcut_rect": (0.02, 0.39, 0.96, 0.60),
        "needs_parallax": False,
    },
    6: {
        "crop": (0.0, 0.0, 1.0, 0.90),  # dark arena + #TEAM LUKAS, trim ticket footer
        "focus": {
            "face": (0.48, 0.30),
            "eyes": (0.48, 0.27),
            "fists": (0.42, 0.62),
            "arena": (0.50, 0.22),
            "full": (0.49, 0.48),
        },
        "grabcut_rect": (0.14, 0.13, 0.74, 0.62),
        "needs_parallax": True,
    },
    7: {
        "crop": (0.0, 0.195, 1.0, 1.0),  # cleanly remove old IG story text bar
        "focus": {
            "face": (0.44, 0.26),
            "eyes": (0.44, 0.19),
            "neck": (0.44, 0.49),
            "full": (0.48, 0.48),
        },
        "grabcut_rect": (0.02, 0.01, 0.96, 0.98),
        "needs_parallax": False,
    },
    8: {
        "crop": (0.0, 0.0, 1.0, 1.0),
        "focus": {
            "face": (0.43, 0.49),
            "eyes": (0.43, 0.45),
            "cap": (0.43, 0.36),
            "neck": (0.43, 0.68),
            "full": (0.48, 0.50),
        },
        "grabcut_rect": (0.01, 0.30, 0.98, 0.69),
        "needs_parallax": False,
    },
    9: {
        "crop": (0.0, 0.08, 1.0, 1.0),
        "focus": {
            "face": (0.45, 0.49),
            "eyes": (0.45, 0.43),
            "neck": (0.44, 0.70),
            "full": (0.48, 0.52),
        },
        "grabcut_rect": (0.01, 0.33, 0.98, 0.66),
        "needs_parallax": False,
    },
}


def enhance_photo(bgr: np.ndarray, target_min_height: int = 1500) -> np.ndarray:
    """Cleanly upscale and enhance clarity while preserving 100% authentic likeness."""
    h, w = bgr.shape[:2]
    scale = max(1.0, target_min_height / float(h))
    nh, nw = int(round(h * scale)), int(round(w * scale))

    clean = cv2.bilateralFilter(bgr, d=5, sigmaColor=16, sigmaSpace=16)
    up = cv2.resize(clean, (nw, nh), interpolation=cv2.INTER_LANCZOS4)

    blur = cv2.GaussianBlur(up, (0, 0), sigmaX=2.2)
    sharp = cv2.addWeighted(up, 1.28, blur, -0.28, 0)

    lab = cv2.cvtColor(sharp, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=1.35, tileGridSize=(8, 8))
    l_eq = clahe.apply(l)
    l_blend = cv2.addWeighted(l, 0.72, l_eq, 0.28, 0)
    out = cv2.cvtColor(cv2.merge([l_blend, a, b]), cv2.COLOR_LAB2BGR)
    return out


def build_parallax_mask(bgr: np.ndarray, rect_norm: tuple[float, float, float, float],
                        face_norm: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
    """Segment Łukasz from background via GrabCut + face/torso prior for 2.5D parallax."""
    h, w = bgr.shape[:2]
    work_scale = min(1.0, 400.0 / max(h, w))
    sw, sh = max(40, int(w * work_scale)), max(40, int(h * work_scale))
    small = cv2.resize(bgr, (sw, sh), interpolation=cv2.INTER_AREA)

    rx, ry, rw, rh = rect_norm
    rect = (
        max(1, int(rx * sw)),
        max(1, int(ry * sh)),
        max(10, min(sw - 2, int(rw * sw))),
        max(10, min(sh - 2, int(rh * sh))),
    )
    rect = (rect[0], rect[1], min(rect[2], sw - rect[0] - 1), min(rect[3], sh - rect[1] - 1))

    mask = np.zeros((sh, sw), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)

    try:
        cv2.grabCut(small, mask, rect, bgd_model, fgd_model, 4, cv2.GC_INIT_WITH_RECT)
        fx, fy = int(face_norm[0] * sw), int(face_norm[1] * sh)
        cv2.ellipse(mask, (fx, fy), (int(sw * 0.11), int(sh * 0.11)), 0, 0, 360, cv2.GC_FGD, -1)
        cv2.ellipse(mask, (fx, min(sh - 1, fy + int(sh * 0.22))),
                    (int(sw * 0.20), int(sh * 0.14)), 0, 0, 360, cv2.GC_PR_FGD, -1)
        mask[:max(2, int(sh * 0.08)), :] = cv2.GC_BGD
        cv2.grabCut(small, mask, None, bgd_model, fgd_model, 3, cv2.GC_INIT_WITH_MASK)
        fg_small = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    except Exception:
        fg_small = np.zeros((sh, sw), np.uint8)
        cv2.ellipse(fg_small, (int(face_norm[0] * sw), int(sh * 0.55)),
                    (int(sw * 0.34), int(sh * 0.42)), 0, 0, 360, 255, -1)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_small, connectivity=8)
    if num_labels > 1:
        fx = min(sw - 1, max(0, int(face_norm[0] * sw)))
        fy = min(sh - 1, max(0, int(face_norm[1] * sh)))
        face_lbl = labels[fy, fx]
        if face_lbl == 0:
            areas = stats[1:, cv2.CC_STAT_AREA]
            face_lbl = 1 + int(np.argmax(areas))
        fg_small = np.where(labels == face_lbl, 255, 0).astype(np.uint8)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    fg_small = cv2.morphologyEx(fg_small, cv2.MORPH_CLOSE, kernel, iterations=2)
    fg_small = cv2.morphologyEx(fg_small, cv2.MORPH_OPEN,
                                cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))

    inpaint_mask = cv2.dilate(fg_small, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    bg_small = cv2.inpaint(small, inpaint_mask, 9, cv2.INPAINT_TELEA)
    bg_small = cv2.GaussianBlur(bg_small, (11, 11), 0)
    bg_clean = cv2.resize(bg_small, (w, h), interpolation=cv2.INTER_CUBIC)

    fg_up = cv2.resize(fg_small, (w, h), interpolation=cv2.INTER_LINEAR)
    fg_up = cv2.GaussianBlur(fg_up, (17, 17), 0)
    fg_alpha = np.clip(fg_up.astype(np.float32) / 255.0, 0.0, 1.0)
    return fg_alpha, bg_clean


def load_all_photos(verbose: bool = True) -> dict[int, PhotoAsset]:
    """Load, enhance, and prepare BielonIMG 1–9 directly from repository originals."""
    assets: dict[int, PhotoAsset] = {}
    for idx in range(1, 10):
        path = BIELON_IMG_DIR / f"{idx}.jpg"
        raw = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if raw is None:
            raise FileNotFoundError(f"Missing source photo: {path}")

        meta = PHOTO_META[idx]
        x0, y0, x1, y1 = meta["crop"]
        rh, rw = raw.shape[:2]
        cropped = raw[int(y0 * rh):int(y1 * rh), int(x0 * rw):int(x1 * rw)]
        enhanced = enhance_photo(cropped, target_min_height=1500)

        if meta["needs_parallax"]:
            fg_mask, bg_clean = build_parallax_mask(enhanced, meta["grabcut_rect"], meta["focus"]["face"])
            if idx == 6:
                # Smoothly fade fg_mask below chest (above #TEAM LUKAS text) for ultra-clean 2.5D parallax
                hh = fg_mask.shape[0]
                fade_y0, fade_y1 = int(hh * 0.67), int(hh * 0.74)
                fg_mask[fade_y0:fade_y1, :] *= np.linspace(1.0, 0.0, fade_y1 - fade_y0, dtype=np.float32)[:, None]
                fg_mask[fade_y1:, :] = 0.0
        else:
            h, w = enhanced.shape[:2]
            fg_mask = np.ones((h, w), dtype=np.float32)
            bg_clean = cv2.GaussianBlur(enhanced, (25, 25), 0)

        assets[idx] = PhotoAsset(
            idx=idx,
            img=enhanced,
            fg_mask=fg_mask,
            bg_clean=bg_clean,
            focus=meta["focus"],
        )
        if verbose:
            fg_pct = 100.0 * float(np.mean(fg_mask > 0.5))
            print(f"  [Photo {idx}] {raw.shape[1]}x{raw.shape[0]} -> {enhanced.shape[1]}x{enhanced.shape[0]} | parallax={meta['needs_parallax']} ({fg_pct:.0f}% fg)")
    return assets
