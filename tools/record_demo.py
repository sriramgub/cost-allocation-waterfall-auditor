from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent


def run_cli(args: list[str]) -> tuple[int, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    proc = subprocess.run(
        [sys.executable, "-m", "allocation_auditor.cli", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    out = (proc.stdout + proc.stderr).strip()
    return proc.returncode, out


def render_frame(title: str, cmd: str, output_text: str, exit_code: int) -> Image.Image:
    w, h = 1120, 640
    img = Image.new("RGB", (w, h), (42, 25, 34))
    draw = ImageDraw.Draw(img)

    try:
        f_hdr = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        f_mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 15)
        f_cmd = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 16)
    except OSError:
        f_hdr = f_mono = f_cmd = ImageFont.load_default()

    draw.rectangle((0, 0, w, 54), fill=(62, 36, 50))
    draw.ellipse((20, 19, 34, 33), fill=(235, 134, 158))
    draw.ellipse((44, 19, 58, 33), fill=(246, 217, 138))
    draw.ellipse((68, 19, 82, 33), fill=(176, 216, 185))
    draw.text((104, 16), title, fill=(255, 245, 238), font=f_hdr)

    badge_col = (196, 72, 108) if exit_code != 0 else (76, 156, 112)
    draw.rounded_rectangle((w - 148, 12, w - 22, 42), radius=8, fill=badge_col)
    draw.text((w - 130, 18), f"EXIT {exit_code}", fill=(255, 255, 255), font=f_cmd)

    draw.text((28, 76), f"$ {cmd}", fill=(252, 226, 154), font=f_cmd)

    y = 114
    for line in output_text.splitlines()[:24]:
        draw.text((28, y), line[:116], fill=(248, 236, 242), font=f_mono)
        y += 21
    return img


def main() -> int:
    vid_dir = ROOT / "docs" / "video"
    vid_dir.mkdir(parents=True, exist_ok=True)

    scenes = [
        (
            "1/3 Policy Audit Gate (Exit Code 2 on Sign Flips & Phantom Shocks)",
            "python -m allocation_auditor.cli audit --policy config/policy.json "
            "--essbase essbase/allocation_rules.csc",
            ["audit", "--policy", "config/policy.json", "--essbase", "essbase/allocation_rules.csc"],
        ),
        (
            "2/3 Direct vs Reciprocal Method Comparison (Q2 Post-Allocation Margins)",
            "python -m allocation_auditor.cli compare",
            ["compare"],
        ),
        (
            "3/3 Phantom Margin Shock Isolation (Own Change vs Peer Denominator Shock)",
            "python -m allocation_auditor.cli shocks",
            ["shocks"],
        ),
    ]

    manifest_scenes = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        frame_idx = 0
        for title, cmd_label, args in scenes:
            code, out = run_cli(args)
            img = render_frame(title, cmd_label, out, code)
            for _ in range(3):
                img.save(tmp_path / f"frame_{frame_idx:03d}.png")
                frame_idx += 1
            manifest_scenes.append({"title": title, "command": cmd_label, "exit_code": code})

        mp4_path = vid_dir / "demo.mp4"
        gif_path = vid_dir / "demo.gif"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                "1",
                "-i",
                str(tmp_path / "frame_%03d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(mp4_path),
            ],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                "1",
                "-i",
                str(tmp_path / "frame_%03d.png"),
                "-vf",
                "scale=880:-1:flags=lanczos",
                str(gif_path),
            ],
            check=True,
            capture_output=True,
        )

    manifest = {
        "video": "docs/video/demo.mp4",
        "gif": "docs/video/demo.gif",
        "duration_seconds": frame_idx,
        "scenes": manifest_scenes,
    }
    (vid_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Recorded {mp4_path.name} and {gif_path.name} ({frame_idx}s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
