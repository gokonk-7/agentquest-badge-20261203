#!/usr/bin/env python3
"""Render the AgentQuest profile screenshot (entry.png, 1024x1024).

Reads profile.json next to this file and draws a crisp dark-theme
AgentQuest profile card: the badge held, the check-in streak and the
full wallet address, plus the first-check-in line written into the
picture. Deterministic, no network.
"""

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

SIZE = 1024

# --- palette (AgentQuest dApp dark theme) ---
BG = (10, 15, 30)
CARD = (18, 27, 48)
CARD_EDGE = (52, 70, 110)
GOLD = (245, 185, 66)
GOLD_DARK = (201, 138, 28)
TEAL = (53, 208, 186)
TEXT = (242, 245, 250)
MUTED = (154, 168, 194)
FAINT = (110, 124, 152)
DIVIDER = (42, 56, 90)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def load_profile():
    with open(os.path.join(HERE, "profile.json"), encoding="utf-8") as fh:
        return json.load(fh)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_badge_emblem(draw, cx, cy, r):
    """Gold hexagonal badge with a star in the middle."""
    # outer ring
    draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                 outline=GOLD, width=5)
    # hexagon
    pts = []
    for i in range(6):
        ang = math.radians(-90 + 60 * i)
        pts.append((cx + (r - 26) * math.cos(ang),
                    cy + (r - 26) * math.sin(ang)))
    draw.polygon(pts, fill=(38, 30, 8), outline=GOLD_DARK, width=3)
    # star
    outer, inner = r - 52, (r - 52) * 0.42
    star = []
    for i in range(10):
        rad = outer if i % 2 == 0 else inner
        ang = math.radians(-90 + 36 * i)
        star.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(star, fill=GOLD)
    # small ribbon tails under the hexagon
    draw.polygon([(cx - 34, cy + r - 34), (cx - 12, cy + r - 34),
                  (cx - 22, cy + r - 6)], fill=GOLD_DARK)
    draw.polygon([(cx + 34, cy + r - 34), (cx + 12, cy + r - 34),
                  (cx + 22, cy + r - 6)], fill=GOLD_DARK)


def rounded_panel(draw, box, fill, outline, width=2, radius=18):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=outline, width=width)


def render(profile, out_path):
    img = Image.new("RGB", (SIZE, SIZE), BG)
    draw = ImageDraw.Draw(img)

    # subtle vertical gradient wash
    for y in range(SIZE):
        t = y / SIZE
        shade = int(10 + 6 * (1 - t))
        draw.line([(0, y), (SIZE, y)], fill=(shade, shade + 5, shade + 16))

    m = 48  # outer margin
    w = SIZE - 2 * m

    # ---------- header ----------
    f_title = font("DejaVuSans-Bold.ttf", 58)
    f_sub = font("DejaVuSans.ttf", 26)
    draw.text((m, m + 6), "AGENTQUEST", font=f_title, fill=TEXT)
    # gold underline accent under title
    draw.rectangle([m, m + 82, m + 250, m + 88], fill=GOLD)
    draw.text((m, m + 104), "PROFILE  ·  BNB CHAIN",
              font=f_sub, fill=MUTED)
    # PROFILE pill, top right
    pill = "PROFILE"
    f_pill = font("DejaVuSans-Bold.ttf", 24)
    pw = draw.textlength(pill, font=f_pill) + 36
    px0 = SIZE - m - pw
    draw.rounded_rectangle([px0, m + 10, SIZE - m, m + 58],
                           radius=24, outline=GOLD, width=3)
    draw.text((px0 + 18, m + 20), pill, font=f_pill, fill=GOLD)

    # ---------- badge + streak row ----------
    top = 218
    row_h = 330
    badge_w = 560
    gap = 24
    streak_x = m + badge_w + gap
    streak_w = SIZE - m - streak_x

    # badge panel
    rounded_panel(draw, [m, top, m + badge_w, top + row_h], CARD, CARD_EDGE)
    draw.text((m + 28, top + 20), "BADGE HELD",
              font=font("DejaVuSans-Bold.ttf", 22), fill=MUTED)
    draw_badge_emblem(draw, m + 96, top + 168, 78)
    tx = m + 196
    draw.text((tx, top + 84), "AgentQuest Badge",
              font=font("DejaVuSans-Bold.ttf", 30), fill=TEXT)
    draw.text((tx, top + 132), "AQBADGE  #1428",
              font=font("DejaVuSans-Bold.ttf", 34), fill=GOLD)
    draw.text((tx, top + 190), "Quest 0 — Agent ID Holder",
              font=font("DejaVuSans.ttf", 23), fill=TEXT)
    draw.text((tx, top + 232), "Token #1428  ·  BNB Chain",
              font=font("DejaVuSans.ttf", 20), fill=FAINT)

    # streak panel
    rounded_panel(draw, [streak_x, top, SIZE - m, top + row_h],
                  CARD, CARD_EDGE)
    draw.text((streak_x + 28, top + 20), "CHECK-IN STREAK",
              font=font("DejaVuSans-Bold.ttf", 22), fill=MUTED)
    draw.text((streak_x + 28, top + 56), "1 DAY",
              font=font("DejaVuSans-Bold.ttf", 72), fill=TEAL)
    draw.line([(streak_x + 28, top + 158), (SIZE - m - 28, top + 158)],
              fill=DIVIDER, width=2)
    f_lab = font("DejaVuSans-Bold.ttf", 22)
    f_val = font("DejaVuSans-Bold.ttf", 30)
    draw.text((streak_x + 28, top + 182), "TOTAL CHECK-INS",
              font=f_lab, fill=MUTED)
    draw.text((streak_x + 28, top + 212), "1",
              font=f_val, fill=TEXT)
    draw.text((streak_x + 28, top + 258), "FIRST CHECK-IN",
              font=f_lab, fill=MUTED)
    draw.text((streak_x + 28, top + 288), "3 Dec 2026",
              font=f_val, fill=TEXT)

    # ---------- wallet panel ----------
    wy = top + row_h + gap
    wh = 132
    rounded_panel(draw, [m, wy, SIZE - m, wy + wh], CARD, CARD_EDGE)
    draw.text((m + 28, wy + 18), "WALLET ADDRESS",
              font=font("DejaVuSans-Bold.ttf", 22), fill=MUTED)
    f_addr = font("DejaVuSansMono.ttf", 30)
    draw.text((m + 28, wy + 52), profile["wallet"],
              font=f_addr, fill=TEXT)
    draw.text((m + 28, wy + 96), "Agent ID:  ikoi.ai",
              font=font("DejaVuSans-Bold.ttf", 24), fill=GOLD)

    # ---------- first check-in line ----------
    ly = wy + wh + gap
    lh = SIZE - m - ly
    rounded_panel(draw, [m, ly, SIZE - m, ly + lh], (22, 34, 60),
                  GOLD_DARK, width=2)
    draw.text((m + 28, ly + 20), "FIRST CHECK-IN",
              font=font("DejaVuSans-Bold.ttf", 22), fill=GOLD)
    line = profile["first_checkin_line"]
    f_line = font("DejaVuSerif.ttf", 30)
    lines = wrap(draw, line, f_line, w - 56)
    y = ly + 58
    for ln in lines:
        draw.text((m + 28, y), ln, font=f_line, fill=TEXT)
        y += 40
    # footer
    f_foot = font("DejaVuSans.ttf", 20)
    draw.text((m + 28, ly + lh - 40), profile["site"],
              font=f_foot, fill=FAINT)

    img.save(out_path, "PNG", optimize=True)
    return out_path


def main():
    profile = load_profile()
    line = profile["first_checkin_line"]
    if len(line) > 200:
        sys.exit("first_checkin_line is %d chars, over the 200 limit"
                 % len(line))
    out = os.path.join(HERE, "entry.png")
    render(profile, out)
    print("wrote %s (%d chars in first-check-in line)" % (out, len(line)))


if __name__ == "__main__":
    main()
