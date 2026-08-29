#!/usr/bin/env python3
"""Place the banner in a simulated X/Twitter profile to prove the avatar mechanic.

This is the single most important explanatory image for the concept: X overlays
the user's avatar on the lower-left corner of the banner, and this design makes
that avatar land squarely inside the empty first arch — personalisation with no
editing at all.

Usage:
    python3 build_mockup.py out/arc-tist-community-banner.png
"""

from __future__ import annotations

import argparse
import base64
import subprocess
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
PEOPLE_DIR = ROOT / "assets" / "people"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Mockup canvas: the banner is shown scaled to X's desktop proportions
CARD_W = 1200
BANNER_H = 400                       # 1500x500 scaled proportionally
AVATAR_D = round(1200 * 332 / 1500)  # X avatar diameter, about 266
AVATAR_LEFT = round(1200 * 40 / 1500)


def circular_avatar(img_path: Path, size: int, crop_head: bool = False) -> str:
    """Turn an image into a circular avatar and return it as a data URI.

    Args:
        img_path: source image path
        size: output edge length
        crop_head: True when passing a full-body illustration, which takes only
                   the head region at the top; False for a real avatar photo,
                   which is centre-cropped to a square
    """
    p = Image.open(img_path).convert("RGBA")
    if crop_head:
        # A full-body illustration keeps its head at the top of the frame
        side = round(p.width * 0.92)
        left = round((p.width - side) / 2)
        box = (left, 0, left + side, side)
    else:
        # Real avatar: centre-crop the largest square so nothing is stretched
        side = min(p.width, p.height)
        left = round((p.width - side) / 2)
        top = round((p.height - side) / 2)
        box = (left, top, left + side, top + side)
    head = p.crop(box).resize((size, size), Image.LANCZOS)

    canvas = Image.new("RGBA", (size, size), (27, 49, 88, 255))
    canvas.alpha_composite(head)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    canvas.putalpha(mask)

    buf = BytesIO()
    canvas.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def build_html(banner: Path, avatar_uri: str, display_name: str,
               handle: str, bio: str) -> str:
    """Assemble the simulated X profile page."""
    # Page background matches the card so a slightly oversized screenshot
    # window does not expose an abrupt band of colour at the bottom.
    return f"""<meta charset="utf-8">
<body style="margin:0;background:#15202b;
      font-family:'Helvetica Neue',Helvetica,Arial,sans-serif">
<div style="width:{CARD_W}px;background:#15202b;overflow:hidden">
  <div style="position:relative">
    <img src="{data_uri(banner)}" style="display:block;width:{CARD_W}px;height:{BANNER_H}px">
    <img src="{avatar_uri}" style="position:absolute;left:{AVATAR_LEFT}px;
      top:{BANNER_H - AVATAR_D // 2}px;width:{AVATAR_D}px;height:{AVATAR_D}px;
      border-radius:50%;border:5px solid #15202b;box-sizing:border-box">
  </div>
  <div style="padding:{AVATAR_D // 2 + 22}px 34px 40px;color:#e7e9ea">
    <div style="font-size:30px;font-weight:800;letter-spacing:-0.3px">{display_name}</div>
    <div style="font-size:20px;color:#8b98a5;margin-top:4px">{handle}</div>
    <div style="font-size:20px;margin-top:14px;line-height:1.45">{bio}</div>
  </div>
</div></body>"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Render the X profile mockup")
    ap.add_argument("banner", type=Path, help="path to the banner PNG")
    ap.add_argument("--avatar", type=Path,
                    help="real avatar image; falls back to an illustrated sample")
    ap.add_argument("--person", type=int, default=4,
                    help="figure index used as the sample avatar")
    ap.add_argument("--display-name", default="Ava Okonkwo", help="display name on X")
    ap.add_argument("--handle", default="@ava_builds", help="X handle")
    ap.add_argument("--bio", default="Building stablecoin rails on "
                    '<span style="color:#ACC6E9">@arc</span> · Arc-tist, Lagos chapter 🇳🇬',
                    help="profile bio; may contain HTML")
    ap.add_argument("--name", default="mockup-x-profile")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    if args.avatar:
        avatar = circular_avatar(args.avatar, AVATAR_D * 2, crop_head=False)
    else:
        avatar = circular_avatar(PEOPLE_DIR / f"p{args.person}.png", AVATAR_D * 2,
                                 crop_head=True)
    html = OUT / f"{args.name}.html"
    png = OUT / f"{args.name}.png"
    html.write_text(
        build_html(args.banner, avatar, args.display_name, args.handle, args.bio),
        encoding="utf-8",
    )
    subprocess.run(
        [CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
         f"--screenshot={png}", f"--window-size={CARD_W},{BANNER_H + AVATAR_D // 2 + 205}",
         str(html)],
        capture_output=True, check=False,
    )
    print(f"Generated: {png}")


if __name__ == "__main__":
    main()
