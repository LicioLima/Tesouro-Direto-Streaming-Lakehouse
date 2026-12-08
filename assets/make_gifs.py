# -*- coding: utf-8 -*-
"""Gera os GIFs animados do projeto (README + LinkedIn) com Pillow.

    python assets/make_gifs.py

Saidas:
    assets/img/00-arquitetura.gif   -> cabecalho do README (920x300)
    assets/img/linkedin.gif         -> post do LinkedIn (1080x1080)
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
FONTS = r"C:\Windows\Fonts"

BG = (13, 17, 23)
PANEL = (22, 27, 34)
BORDER = (48, 54, 61)
TEXT = (230, 237, 243)
MUTED = (139, 148, 158)

BRONZE = (205, 127, 50)
SILVER = (192, 192, 192)
GOLD = (255, 199, 44)

# nome, subtitulo, cor de destaque
NODES = [
    ("CSV", "Tesouro Direto", (139, 148, 158)),
    ("PostgreSQL", "fonte", (65, 105, 225)),
    ("Kafka", "streaming", (222, 226, 230)),
    ("S3", "data lake", (86, 154, 49)),
    ("Spark", "processamento", (226, 90, 28)),
    ("BI", "métricas", (255, 199, 44)),
]


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def rrect(draw, box, r, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def glow(img, box, r, color, strength):
    """Halo suave em volta de uma caixa arredondada."""
    if strength <= 0.01:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(6, 0, -1):
        a = int(26 * strength * (i / 6.0) ** 2.2)
        d.rounded_rectangle(
            [box[0] - i * 2, box[1] - i * 2, box[2] + i * 2, box[3] + i * 2],
            radius=r + i * 2,
            outline=color + (a,),
            width=2,
        )
    img.alpha_composite(layer)


def wave(t, center, width=0.10):
    """Pulso periodico: 1 quando t ~ center (no circulo unitario)."""
    d = abs((t - center + 0.5) % 1.0 - 0.5)
    return math.exp(-((d / width) ** 2))


# --------------------------------------------------------------------------
# GIF 1 - cabecalho do README
# --------------------------------------------------------------------------
def build_header(frames=72, w=920, h=300):
    f_title = font("segoeuib.ttf", 21)
    f_sub = font("segoeui.ttf", 13)
    f_node = font("segoeuib.ttf", 16)
    f_small = font("segoeui.ttf", 11)
    f_pill = font("segoeuib.ttf", 13)

    n = len(NODES)
    margin, nw, nh = 26, 124, 66
    gap = (w - 2 * margin - n * nw) / (n - 1)
    xs = [margin + i * (nw + gap) for i in range(n)]
    cy = 176
    top, bot = cy - nh // 2, cy + nh // 2

    imgs = []
    for fi in range(frames):
        t = fi / frames
        img = Image.new("RGBA", (w, h), BG + (255,))
        d = ImageDraw.Draw(img)

        d.text((margin, 30), "Pipeline de Engenharia de Dados", font=f_title, fill=TEXT)
        d.text(
            (margin, 58),
            "Tesouro Direto  ·  arquitetura medalhão  ·  Bronze → Silver → Gold",
            font=f_sub,
            fill=MUTED,
        )

        # trilhos + particulas entre os nos
        for i in range(n - 1):
            x0, x1 = xs[i] + nw, xs[i + 1]
            d.line([x0, cy, x1, cy], fill=BORDER, width=2)
            d.polygon([(x1 - 7, cy - 4), (x1 - 7, cy + 4), (x1, cy)], fill=BORDER)
            for k in range(3):
                tp = (t * (n - 1) + k * 0.34) % (n - 1)
                if i <= tp < i + 1:
                    px = x0 + (x1 - x0) * (tp - i)
                    col = lerp(NODES[i][2], NODES[i + 1][2], tp - i)
                    for rad, al in ((5, 60), (3, 150), (1.6, 255)):
                        d.ellipse([px - rad, cy - rad, px + rad, cy + rad], fill=col + (al,))

        # nos
        for i, (name, sub, col) in enumerate(NODES):
            x = xs[i]
            box = [x, top, x + nw, bot]
            act = wave(t, (i + 0.35) / n, 0.075)
            glow(img, box, 10, col, act)
            d = ImageDraw.Draw(img)
            rrect(
                d,
                box,
                10,
                fill=lerp(PANEL, col, 0.10 * act) + (255,),
                outline=lerp(BORDER, col, 0.15 + 0.85 * act) + (255,),
                width=2,
            )
            d.rounded_rectangle(
                [x + 14, top + 7, x + nw - 14, top + 10],
                radius=2,
                fill=col + (int(90 + 165 * act),),
            )
            d.text((x + nw / 2, cy - 4), name, font=f_node, fill=TEXT, anchor="mm")
            d.text((x + nw / 2, cy + 16), sub, font=f_small, fill=MUTED, anchor="mm")

        # pilulas das camadas
        pills = [("BRONZE", BRONZE), ("SILVER", SILVER), ("GOLD", GOLD)]
        pw, pgap = 104, 16
        total = len(pills) * pw + (len(pills) - 1) * pgap
        px0 = (w - total) / 2
        for i, (lab, col) in enumerate(pills):
            x = px0 + i * (pw + pgap)
            act = wave(t, (i + 0.5) / 3 * 0.72 + 0.28, 0.085)
            box = [x, 240, x + pw, 268]
            rrect(
                d,
                box,
                14,
                fill=lerp(PANEL, col, 0.16 * act) + (255,),
                outline=lerp(BORDER, col, 0.25 + 0.75 * act) + (255,),
                width=2,
            )
            d.text(
                (x + pw / 2, 254),
                lab,
                font=f_pill,
                fill=lerp(MUTED, col, act) + (255,),
                anchor="mm",
            )

        imgs.append(img.convert("RGB"))
    return imgs


# --------------------------------------------------------------------------
# GIF 2 - post do LinkedIn (quadrado)
# --------------------------------------------------------------------------
def build_linkedin(frames=72, s=1080):
    f_kick = font("segoeuib.ttf", 22)
    f_title = font("segoeuib.ttf", 58)
    f_sub = font("segoeui.ttf", 27)
    f_node = font("segoeuib.ttf", 27)
    f_small = font("segoeui.ttf", 18)
    f_pill = font("segoeuib.ttf", 24)
    f_desc = font("segoeui.ttf", 20)
    f_foot = font("segoeui.ttf", 21)

    rows = [
        ("CSV público", "Tesouro Direto", (139, 148, 158)),
        ("PostgreSQL", "banco de origem", (65, 105, 225)),
        ("Apache Kafka", "ingestão em streaming", (222, 226, 230)),
        ("Amazon S3", "data lake  ·  Bronze", (86, 154, 49)),
        ("Apache Spark", "Silver  ·  Gold", (226, 90, 28)),
        ("Métricas", "prontas para BI", (255, 199, 44)),
    ]
    n = len(rows)
    x0, x1 = 96, s - 96
    y_top, rh, rgap = 262, 86, 26

    imgs = []
    for fi in range(frames):
        t = fi / frames
        img = Image.new("RGBA", (s, s), BG + (255,))
        d = ImageDraw.Draw(img)

        d.text((x0, 96), "ENGENHARIA DE DADOS  ·  PROJETO PRÁTICO", font=f_kick, fill=(88, 166, 255))
        d.text((x0, 136), "Do CSV bruto ao dado pronto", font=f_title, fill=TEXT)
        d.text(
            (x0, 208),
            "Arquitetura medalhão ponta a ponta, orquestrada com Docker",
            font=f_sub,
            fill=MUTED,
        )

        for i, (name, sub, col) in enumerate(rows):
            y = y_top + i * (rh + rgap)
            box = [x0, y, x1, y + rh]
            act = wave(t, (i + 0.35) / n, 0.072)
            glow(img, box, 14, col, act)
            d = ImageDraw.Draw(img)
            rrect(
                d,
                box,
                14,
                fill=lerp(PANEL, col, 0.11 * act) + (255,),
                outline=lerp(BORDER, col, 0.18 + 0.82 * act) + (255,),
                width=3,
            )
            d.rounded_rectangle(
                [x0 + 3, y + 14, x0 + 10, y + rh - 14],
                radius=4,
                fill=col + (int(110 + 145 * act),),
            )
            d.text((x0 + 38, y + 28), name, font=f_node, fill=TEXT)
            d.text((x0 + 38, y + 55), sub, font=f_small, fill=MUTED)
            d.text(
                (x1 - 26, y + rh / 2),
                "0%d" % (i + 1),
                font=f_node,
                fill=lerp((60, 66, 74), col, act) + (255,),
                anchor="rm",
            )

            # conector + particula descendo
            if i < n - 1:
                ly0, ly1 = y + rh, y + rh + rgap
                lx = x1 - 60
                d.line([lx, ly0 + 4, lx, ly1 - 4], fill=BORDER, width=3)
                for k in range(3):
                    tp = (t * (n - 1) + k * 0.34) % (n - 1)
                    if i <= tp < i + 1:
                        py = ly0 + (ly1 - ly0) * (tp - i)
                        c2 = lerp(col, rows[i + 1][2], tp - i)
                        for rad, al in ((7, 55), (4.5, 140), (2.4, 255)):
                            d.ellipse([lx - rad, py - rad, lx + rad, py + rad], fill=c2 + (al,))

        pills = [
            ("BRONZE", BRONZE, "dado cru"),
            ("SILVER", SILVER, "limpo"),
            ("GOLD", GOLD, "agregado"),
        ]
        pw, pgap = 268, 24
        total = len(pills) * pw + (len(pills) - 1) * pgap
        px0 = (s - total) / 2
        py = 932
        for i, (lab, col, desc) in enumerate(pills):
            x = px0 + i * (pw + pgap)
            act = wave(t, (i + 0.5) / 3 * 0.72 + 0.28, 0.085)
            box = [x, py, x + pw, py + 68]
            rrect(
                d,
                box,
                16,
                fill=lerp(PANEL, col, 0.15 * act) + (255,),
                outline=lerp(BORDER, col, 0.25 + 0.75 * act) + (255,),
                width=3,
            )
            d.text(
                (x + pw / 2, py + 24),
                lab,
                font=f_pill,
                fill=lerp(MUTED, col, act) + (255,),
                anchor="mm",
            )
            d.text((x + pw / 2, py + 49), desc, font=f_desc, fill=MUTED, anchor="mm")

        d.text(
            (s / 2, s - 42),
            "Docker  ·  Kafka Connect  ·  Spark  ·  S3  ·  PostgreSQL  ·  Python",
            font=f_foot,
            fill=(110, 118, 129),
            anchor="mm",
        )

        imgs.append(img.convert("RGB"))
    return imgs


def save(frames, path, duration, colors=96):
    q = [f.convert("P", palette=Image.ADAPTIVE, colors=colors) for f in frames]
    q[0].save(
        path,
        save_all=True,
        append_images=q[1:],
        duration=duration,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(
        "  %-26s %5.2f MB  %d frames"
        % (os.path.basename(path), os.path.getsize(path) / 1e6, len(frames))
    )


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("Gerando GIFs...")
    save(build_header(), os.path.join(OUT, "00-arquitetura.gif"), 60)
    save(build_linkedin(), os.path.join(OUT, "linkedin.gif"), 60, colors=64)
    print("Concluido.")
