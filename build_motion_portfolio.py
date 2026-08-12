#!/usr/bin/env python3
"""Build two original, deterministic motion-design portfolio clips."""

from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
FPS = 24
FONT_BOLD = "/System/Library/Fonts/SFNS.ttf"
FONT_REGULAR = "/System/Library/Fonts/SFNS.ttf"


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def smooth(value: float) -> float:
    value = clamp(value)
    return value * value * (3 - 2 * value)


def ease_out(value: float) -> float:
    value = clamp(value)
    return 1 - (1 - value) ** 3


def fade_window(t: float, start: float, end: float, edge: float = 0.22) -> float:
    return smooth((t - start) / edge) * smooth((end - t) / edge)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size=size)


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    value = hex_color.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def centered_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    face: ImageFont.FreeTypeFont,
    color: tuple[int, int, int, int],
    anchor: str = "mm",
) -> None:
    draw.text(xy, text, font=face, fill=color, anchor=anchor)


def glow_circle(
    canvas: Image.Image,
    center: tuple[int, int],
    radius: int,
    color: str,
    alpha: int,
) -> None:
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    x, y = center
    d.ellipse((x - radius, y - radius, x + radius, y + radius), fill=rgba(color, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(max(8, radius // 2)))
    canvas.alpha_composite(glow)


def render_logo(kind: str, size: int, color: str, alpha: int) -> Image.Image:
    art = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    c = size / 2
    stroke = max(5, size // 26)
    ink = rgba(color, alpha)
    pale = rgba("#FFFFFF", max(40, int(alpha * 0.38)))

    if kind == "ORBIT":
        for ratio, width in ((0.32, stroke), (0.46, max(3, stroke // 2))):
            r = size * ratio
            d.ellipse((c - r, c - r, c + r, c + r), outline=ink, width=width)
        r = size * 0.075
        d.ellipse((c + size * 0.28 - r, c - r, c + size * 0.28 + r, c + r), fill=pale)
    elif kind == "AXIS":
        arm = size * 0.37
        d.line((c - arm, c, c + arm, c), fill=ink, width=stroke)
        d.line((c, c - arm, c, c + arm), fill=ink, width=stroke)
        for dx, dy in ((-arm, 0), (arm, 0), (0, -arm), (0, arm)):
            r = size * 0.055
            d.ellipse((c + dx - r, c + dy - r, c + dx + r, c + dy + r), fill=pale)
    elif kind == "PULSE":
        pts = []
        for i in range(80):
            x = size * (0.12 + 0.76 * i / 79)
            envelope = math.sin(math.pi * i / 79) ** 1.4
            y = c + math.sin(i / 79 * math.pi * 5) * size * 0.15 * envelope
            pts.append((x, y))
        d.line(pts, fill=ink, width=stroke, joint="curve")
        d.ellipse((c - size * 0.08, c - size * 0.08, c + size * 0.08, c + size * 0.08), outline=pale, width=max(3, stroke // 2))
    elif kind == "FORGE":
        top = (c, size * 0.12)
        left = (size * 0.16, size * 0.79)
        right = (size * 0.84, size * 0.79)
        d.line((top, right, left, top), fill=ink, width=stroke, joint="curve")
        inset = size * 0.16
        d.polygon(((c, size * 0.12 + inset), (size * 0.16 + inset, size * 0.79 - inset / 2), (size * 0.84 - inset, size * 0.79 - inset / 2)), fill=pale)
    elif kind == "LOOM":
        cell = size * 0.18
        gap = size * 0.045
        origin = c - (cell * 1.5 + gap)
        for row in range(3):
            for col in range(3):
                x0 = origin + col * (cell + gap)
                y0 = origin + row * (cell + gap)
                fill = ink if (row + col) % 2 == 0 else pale
                d.rounded_rectangle((x0, y0, x0 + cell, y0 + cell), radius=size * 0.035, fill=fill)
    return art


def logo_frame(t: float, width: int, height: int) -> Image.Image:
    bg = Image.new("RGBA", (width, height), rgba("#07090F"))
    d = ImageDraw.Draw(bg)
    # Deterministic editorial grid and depth accents.
    for x in range(0, width, 80):
        d.line((x, 0, x, height), fill=rgba("#FFFFFF", 8), width=1)
    for y in range(0, height, 80):
        d.line((0, y, width, y), fill=rgba("#FFFFFF", 8), width=1)
    glow_circle(bg, (int(width * (0.15 + 0.7 * t / 9.2)), int(height * 0.45)), 170, "#7C5CFC", 26)

    if t < 1.25:
        p = ease_out(t / 0.9)
        centered_text(d, (width / 2, height / 2 - 22 + 28 * (1 - p)), "SYSTEMS", font(76, True), rgba("#F6F3FF", int(255 * p)))
        centered_text(d, (width / 2, height / 2 + 54 + 20 * (1 - p)), "IN MOTION", font(27, False), rgba("#A99CF8", int(245 * p)))
        d.rounded_rectangle((width / 2 - 92, height / 2 + 94, width / 2 + 92, height / 2 + 98), radius=2, fill=rgba("#7C5CFC", int(220 * p)))

    segments = [
        (1.15, 2.65, "ORBIT", "#7C5CFC", "CONNECTED INTELLIGENCE"),
        (2.55, 4.05, "AXIS", "#00D1B2", "PRECISION / CONTROL"),
        (3.95, 5.45, "PULSE", "#FF5C8A", "SIGNAL / RESPONSE"),
        (5.35, 6.85, "FORGE", "#F4D35E", "BUILT TO ENDURE"),
        (6.75, 8.15, "LOOM", "#66A8FF", "MODULAR BY DESIGN"),
    ]
    for start, end, label, color, sub in segments:
        opacity = fade_window(t, start, end, 0.2)
        if opacity <= 0:
            continue
        local = clamp((t - start) / (end - start))
        size = int(330 * (0.90 + 0.10 * ease_out(local)))
        art = render_logo(label, size, color, int(255 * opacity))
        y = int(height * 0.43 + 18 * (1 - ease_out(local)))
        bg.alpha_composite(art, (width // 2 - size // 2, y - size // 2))
        centered_text(d, (width / 2, height * 0.77), label, font(40, True), rgba("#FFFFFF", int(250 * opacity)))
        centered_text(d, (width / 2, height * 0.83), sub, font(17), rgba(color, int(235 * opacity)))

    if t >= 8.0:
        p = smooth((t - 8.0) / 0.6)
        d.rectangle((0, 0, width, height), fill=rgba("#07090F", int(230 * p)))
        labels = [("ORBIT", "#7C5CFC"), ("AXIS", "#00D1B2"), ("PULSE", "#FF5C8A"), ("FORGE", "#F4D35E"), ("LOOM", "#66A8FF")]
        total = len(labels)
        for i, (label, color) in enumerate(labels):
            art = render_logo(label, 112, color, int(255 * p))
            x = int(width * (0.18 + i * 0.64 / (total - 1))) - 56
            bg.alpha_composite(art, (x, int(height * 0.34) - 56))
        centered_text(d, (width / 2, height * 0.65), "ORIGINAL LOGO REEL", font(44, True), rgba("#F6F3FF", int(255 * p)))
        centered_text(d, (width / 2, height * 0.72), "SPEC MOTION STUDY • NO CLIENT CLAIM", font(16), rgba("#9DA4B5", int(245 * p)))

    d.text((26, 24), "MIKHAIL / MOTION 01", font=font(13), fill=rgba("#FFFFFF", 105))
    output = Image.new("RGB", (width, height), "#07090F")
    output.paste(bg, (0, 0), bg)
    return output


def vertical_frame(t: float, width: int, height: int) -> Image.Image:
    phases = ["#2F146A", "#0A6A72", "#A51E59", "#EA6A21"]
    phase = min(len(phases) - 1, int(t // 2.1))
    bg = Image.new("RGBA", (width, height), rgba(phases[phase]))
    d = ImageDraw.Draw(bg)
    glow_circle(bg, (int(width * 0.75), int(height * 0.20)), int(width * 0.38), "#FFFFFF", 22)
    glow_circle(bg, (int(width * 0.18), int(height * 0.78)), int(width * 0.42), "#FFDB4D", 26)

    # Animated original lollipop illustration.
    local = (t % 2.1) / 2.1
    bounce = math.sin(local * math.pi) * 26
    cx = width * (0.52 + 0.07 * math.sin(t * 1.4))
    cy = height * 0.46 - bounce
    candy_r = width * 0.19
    d.rounded_rectangle((cx - 11, cy + candy_r * 0.68, cx + 11, cy + candy_r * 2.35), radius=10, fill=rgba("#F5E7D0", 245))
    glow = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((cx - candy_r - 20, cy - candy_r - 20, cx + candy_r + 20, cy + candy_r + 20), fill=rgba("#FF7AB8", 80))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(34)))
    d = ImageDraw.Draw(bg)
    d.ellipse((cx - candy_r, cy - candy_r, cx + candy_r, cy + candy_r), fill=rgba("#FFDA4A"), outline=rgba("#FFFFFF", 220), width=8)
    d.arc((cx - candy_r * 0.68, cy - candy_r * 0.68, cx + candy_r * 0.68, cy + candy_r * 0.68), 205, 325, fill=rgba("#FF6D8E"), width=20)
    d.arc((cx - candy_r * 0.48, cy - candy_r * 0.48, cx + candy_r * 0.48, cy + candy_r * 0.48), 25, 150, fill=rgba("#7C5CFC"), width=18)

    phrases = [(0.0, 2.1, "POP."), (2.1, 4.2, "SIP."), (4.2, 6.3, "GO.")]
    for start, end, phrase in phrases:
        op = fade_window(t, start, end, 0.18)
        if op > 0:
            p = ease_out((t - start) / 0.55)
            centered_text(d, (width / 2, height * 0.16 + 52 * (1 - p)), phrase, font(112, True), rgba("#FFFFFF", int(255 * op)))

    if t >= 6.15:
        p = smooth((t - 6.15) / 0.55)
        d.rectangle((0, 0, width, height), fill=rgba("#15131B", int(210 * p)))
        centered_text(d, (width / 2, height * 0.22), "LILT POP", font(90, True), rgba("#FFFFFF", int(255 * p)))
        centered_text(d, (width / 2, height * 0.30), "POP. SIP. GO.", font(28), rgba("#FFDA4A", int(250 * p)))
        final_cx, final_cy, final_r = width / 2, height * 0.51, width * 0.12
        d.rounded_rectangle(
            (final_cx - 8, final_cy + final_r * 0.70, final_cx + 8, final_cy + final_r * 2.35),
            radius=8,
            fill=rgba("#F5E7D0", int(245 * p)),
        )
        d.ellipse(
            (final_cx - final_r, final_cy - final_r, final_cx + final_r, final_cy + final_r),
            fill=rgba("#FFDA4A", int(255 * p)),
            outline=rgba("#FFFFFF", int(225 * p)),
            width=6,
        )
        d.arc(
            (final_cx - final_r * 0.68, final_cy - final_r * 0.68, final_cx + final_r * 0.68, final_cy + final_r * 0.68),
            205,
            325,
            fill=rgba("#FF6D8E", int(255 * p)),
            width=12,
        )
        d.arc(
            (final_cx - final_r * 0.48, final_cy - final_r * 0.48, final_cx + final_r * 0.48, final_cy + final_r * 0.48),
            25,
            150,
            fill=rgba("#7C5CFC", int(255 * p)),
            width=11,
        )
        centered_text(d, (width / 2, height * 0.79), "FICTIONAL PRODUCT", font(20, True), rgba("#FFFFFF", int(235 * p)))
        centered_text(d, (width / 2, height * 0.835), "ORIGINAL SPEC AD • NOT A REAL BRAND", font(14), rgba("#B8B3C5", int(235 * p)))

    d.rounded_rectangle((24, 25, 257, 62), radius=18, fill=rgba("#100D18", 115))
    d.text((42, 34), "VERTICAL MOTION STUDY", font=font(15, True), fill=rgba("#FFFFFF", 230))
    output = Image.new("RGB", (width, height), "#15131B")
    output.paste(bg, (0, 0), bg)
    return output


def synth_audio(path: Path, duration: float, accent_times: list[float]) -> None:
    sample_rate = 44_100
    total = int(duration * sample_rate)
    frames = bytearray()
    for i in range(total):
        t = i / sample_rate
        sample = 0.0
        sample += 0.045 * math.sin(2 * math.pi * 58 * t)
        for index, start in enumerate(accent_times):
            dt = t - start
            if 0 <= dt < 0.14:
                env = math.exp(-dt * 28)
                freq = 180 + (index % 4) * 55
                sample += 0.24 * env * math.sin(2 * math.pi * freq * dt)
        value = int(max(-1.0, min(1.0, sample)) * 32767)
        frames.extend(value.to_bytes(2, "little", signed=True) * 2)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(frames)


def encode_video(
    name: str,
    width: int,
    height: int,
    duration: float,
    renderer,
    accent_times: list[float],
) -> None:
    silent = ROOT / f"{name}.silent.mp4"
    audio = ROOT / f"{name}.wav"
    final = ROOT / f"{name}.mp4"
    synth_audio(audio, duration, accent_times)
    command = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        str(silent),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    assert process.stdin is not None
    total_frames = int(duration * FPS)
    for frame_index in range(total_frames):
        frame = renderer(frame_index / FPS, width, height)
        process.stdin.write(frame.tobytes())
        if frame_index == int(total_frames * 0.60):
            frame.save(ROOT / f"{name}-poster.png")
    process.stdin.close()
    if process.wait() != 0:
        raise RuntimeError(f"ffmpeg frame encoding failed for {name}")
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(silent),
            "-i",
            str(audio),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(final),
        ],
        check=True,
    )
    silent.unlink()
    audio.unlink()


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    encode_video(
        "original-logo-reel",
        1280,
        720,
        9.2,
        logo_frame,
        [0.0, 1.15, 2.55, 3.95, 5.35, 6.75, 8.0],
    )
    encode_video(
        "fictional-vertical-social-ad",
        720,
        1280,
        8.4,
        vertical_frame,
        [0.0, 2.1, 4.2, 6.3, 7.6],
    )


if __name__ == "__main__":
    main()
