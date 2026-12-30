"""Compose the weekly social image (1080x1350, 4:5) from product photos."""
import io
import os
import re
import urllib.request

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .http import USER_AGENT

W, H = 1080, 1350
# Brand book (NA Beer Club design system, Mark + Tyler 2026-12-30: every post follows it):
# nabc-red, sand ground, Market navy ink, Oswald caps for headlines/labels,
# Libre Franklin for text, footer = website + logo only (no CTA, no "link in bio").
RED = (178, 26, 25)        # #B21A19 nabc-red
CREAM = (239, 228, 208)    # #EFE4D0 sand ground
PANEL = (255, 255, 255)
INK = (13, 25, 49)         # #0D1931 market-navy (Market pieces)
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
LOGO = os.path.join(ASSETS, "logo-market-transparent.png")
FONTS = {
    "display": os.path.join(ASSETS, "fonts", "Oswald-SemiBold.ttf"),
    "display_bold": os.path.join(ASSETS, "fonts", "Oswald-Bold.ttf"),
    "text": os.path.join(ASSETS, "fonts", "LibreFranklin-SemiBold.ttf"),
}


def _font(size, kind="display"):
    path = FONTS.get(kind, FONTS["display"])
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def _site(footer):
    """Footer text is just the website, in caps (brand rule): 'Shop at x.com' -> 'X.COM'."""
    return re.sub(r"^\s*shop at\s+", "", footer or "", flags=re.I).strip().upper()


def _footer(img, d, footer, side=60, logo_box=(190, 110)):
    """Brand footer: website (Oswald caps) left, Market logo right, on the sand ground."""
    y_base = H - 70
    d.text((side, y_base - 34), _site(footer), font=_font(34), fill=INK)
    try:
        logo = ImageOps.contain(Image.open(LOGO).convert("RGBA"), logo_box)
        img.paste(logo, (W - side - logo.width, y_base - logo.height + 6), logo)
    except OSError:
        pass


def _origin_url(url):
    """Jetpack Photon URL (i0.wp.com/<host>/<path>?...) -> the original file URL."""
    m = re.match(r"https?://i\d\.wp\.com/([^?]+)", url or "")
    return "https://" + m.group(1) if m else None


def _fetch(url):
    urls = [url]
    origin = _origin_url(url)
    if origin:
        urls.append(origin)  # the CDN can be unreachable from the routine's network
    last = None
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as r:
                return Image.open(io.BytesIO(r.read())).convert("RGB")
        except Exception as e:  # try the next URL
            last = e
    raise last


def _wrap(draw, text, font, width):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=font) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    lines = lines + [line] if line else lines
    if len(lines) == 2:  # balance two lines so one word isn't left alone
        words = text.split()
        best = min(range(1, len(words)), key=lambda i: max(
            draw.textlength(" ".join(words[:i]), font=font),
            draw.textlength(" ".join(words[i:]), font=font)))
        lines = [" ".join(words[:best]), " ".join(words[best:])]
    return lines


def compose(headline, image_urls, out_path, footer="Shop at nabeermarket.com",
            fetch=_fetch):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # Eyebrow + headline (Oswald caps, ink on sand)
    d.text((60, 70), "NA BEER MARKET · THIS WEEK'S PICKS", font=_font(28), fill=RED)
    headline = headline.upper()
    size = 84
    while size > 44:
        font = _font(size)
        lines = _wrap(d, headline, font, W - 120)
        if len(lines) <= 2:
            break
        size -= 6
    y = 118
    for ln in lines:
        d.text((60, y), ln, font=font, fill=INK)
        y += size + 8
    band_h = y + 10

    # Product grid: 3 on top, the rest below, centred
    urls = image_urls[:6]
    rows = [urls[:3], urls[3:]] if len(urls) > 3 else [urls]
    top, bottom, gap = band_h + 30, H - 210, 24
    row_h = (bottom - top - gap * (len(rows) - 1)) // len(rows)
    cell_w = (W - 80 - gap * 2) // 3
    for r, row in enumerate(rows):
        row_w = len(row) * cell_w + (len(row) - 1) * gap
        x = (W - row_w) // 2
        ry = top + r * (row_h + gap)
        for url in row:
            mask = Image.new("L", (cell_w, row_h), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, cell_w - 1, row_h - 1], radius=16, fill=255)
            try:
                photo = ImageOps.fit(fetch(url), (cell_w, row_h), centering=(0.5, 0.5))
            except Exception as e:  # a missing photo shouldn't sink the week
                print(f"warning: could not load {url}: {e}")
                photo = Image.new("RGB", (cell_w, row_h), "white")
            img.paste(photo, (x, ry), mask)
            d.rounded_rectangle([x, ry, x + cell_w - 1, ry + row_h - 1], radius=16, outline=INK, width=2)
            x += cell_w + gap

    _footer(img, d, footer)

    img.save(out_path, "PNG", optimize=True)
    return out_path


def beer_slide(beer, index, total, out_path, footer="Shop at nabeermarket.com", fetch=_fetch):
    """One carousel slide per beer: big photo, name and style. No price (Tyler 2026-12-17: no prices in social posts)."""
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # Photo panel
    top, side, panel_h = 60, 60, 780
    mask = Image.new("L", (W - 2 * side, panel_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 2 * side - 1, panel_h - 1], radius=16, fill=255)
    try:
        photo = ImageOps.fit(fetch(beer["image"]), (W - 2 * side, panel_h), centering=(0.5, 0.5))
    except Exception as e:
        print(f"warning: could not load {beer['image']}: {e}")
        photo = Image.new("RGB", (W - 2 * side, panel_h), "white")
    img.paste(photo, (side, top), mask)
    d.rounded_rectangle([side, top, W - side - 1, top + panel_h - 1], radius=16, outline=INK, width=2)

    # Counter chip
    chip = _font(30)
    label = f"{index}/{total}"
    cw = d.textlength(label, font=chip) + 36
    d.rounded_rectangle([W - side - cw - 20, top + 20, W - side - 20, top + 74], radius=27, fill=RED)
    d.text((W - side - cw - 2, top + 30), label, font=chip, fill="white")

    # Name (up to two lines), then style (no price on social, Tyler 2026-12-17)
    y = top + panel_h + 36
    size = 58
    while size > 36:
        nf = _font(size)
        lines = _wrap(d, beer["name"].upper(), nf, W - 2 * side)
        if len(lines) <= 2:
            break
        size -= 4
    for ln in lines[:2]:
        d.text((side, y), ln, font=nf, fill=INK)
        y += size + 10
    meta = ", ".join(beer.get("styles", [])[:2]) or "NA beer"
    d.text((side, y + 8), meta.upper(), font=_font(30, "text"), fill=RED)

    _footer(img, d, footer, side=side)
    img.save(out_path, "PNG", optimize=True)
    return out_path
