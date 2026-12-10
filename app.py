"""Meme Generator - Flask + Pillow.

Tok obdelave:
1. prejem datoteke (HTML obrazec -> POST /generate),
2. obdelava s Pillow (zgornji in spodnji napis, beli z črnim robom),
3. vrnitev slike (PNG, prikazan v brskalniku).
"""
import base64
import io
import os
import socket

from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # največ 10 MB

ALLOWED_FORMATS = {"JPEG", "PNG", "GIF", "WEBP", "BMP"}
MAX_SIDE = 1600  # večje slike pomanjšamo

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
]


def load_font(size):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def wrap_text(draw, text, font, max_width):
    """Razdeli besedilo v vrstice, ki se ujemajo v max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if draw.textlength(candidate, font=font) <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def fit_font(draw, text, max_width, max_height, start_size):
    """Poišče največjo pisavo, pri kateri se besedilo ujema v polje."""
    size = start_size
    while size > 12:
        font = load_font(size)
        lines = wrap_text(draw, text, font, max_width)
        line_h = font.getbbox("Ag")[3] + 4
        if len(lines) * line_h <= max_height:
            return font, lines, line_h
        size -= 2
    font = load_font(12)
    return font, wrap_text(draw, text, font, max_width), 16


def draw_caption(draw, img_w, img_h, text, position):
    text = text.strip().upper()
    if not text:
        return
    margin = int(img_w * 0.04)
    max_w = img_w - 2 * margin
    max_h = int(img_h * 0.28)
    font, lines, line_h = fit_font(draw, text, max_w, max_h, int(img_h * 0.12))
    stroke = max(2, font.size // 12)
    block_h = len(lines) * line_h

    y = margin if position == "top" else img_h - margin - block_h
    for line in lines:
        w = draw.textlength(line, font=font)
        x = (img_w - w) / 2
        draw.text(
            (x, y),
            line,
            font=font,
            fill="white",
            stroke_width=stroke,
            stroke_fill="black",
        )
        y += line_h


def make_meme(file_storage, top_text, bottom_text):
    img = Image.open(file_storage.stream)
    if img.format not in ALLOWED_FORMATS:
        raise ValueError("Nepodprt format slike.")
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))

    draw = ImageDraw.Draw(img)
    draw_caption(draw, img.width, img.height, top_text, "top")
    draw_caption(draw, img.width, img.height, bottom_text, "bottom")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", container=socket.gethostname())


@app.route("/generate", methods=["POST"])
def generate():
    file = request.files.get("image")
    top_text = request.form.get("top_text", "")[:200]
    bottom_text = request.form.get("bottom_text", "")[:200]

    if file is None or file.filename == "":
        return render_template(
            "index.html", error="Izberite sliko.", container=socket.gethostname()
        ), 400
    try:
        png = make_meme(file, top_text, bottom_text)
    except (UnidentifiedImageError, ValueError, OSError):
        return render_template(
            "index.html",
            error="Datoteke ni mogoče prebrati kot slike (JPEG, PNG, GIF, WEBP, BMP).",
            container=socket.gethostname(),
        ), 400

    meme_b64 = base64.b64encode(png).decode("ascii")
    return render_template(
        "index.html",
        meme=meme_b64,
        top_text=top_text,
        bottom_text=bottom_text,
        container=socket.gethostname(),
    )


@app.errorhandler(413)
def too_large(_):
    return render_template(
        "index.html",
        error="Slika je prevelika (največ 10 MB).",
        container=socket.gethostname(),
    ), 413


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
