"""Generate Youngin logo PNG for PDF header (when official file is unavailable)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "assets" / "youngin_logo.png"
FONT_DIR = Path(__file__).parent / "assets" / "fonts"
BLUE = (27, 79, 156)
GREEN = (141, 198, 63)
BLACK = (34, 34, 34)


def create_logo(width: int = 520, height: int = 140) -> Path:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (width, height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    # Symbol: blue bars + green dot
    draw.polygon([(20, 95), (48, 20), (62, 20), (34, 95)], fill=BLUE)
    draw.polygon([(58, 95), (86, 8), (100, 8), (72, 95)], fill=BLUE)
    draw.ellipse([108, 18, 138, 48], fill=GREEN)

    bold = ImageFont.truetype(str(FONT_DIR / "KoPubWorld-Dotum-Bold.otf"), 34)
    medium = ImageFont.truetype(str(FONT_DIR / "KoPubWorld-Dotum-Medium.otf"), 28)
    small = ImageFont.truetype(str(FONT_DIR / "KoPubWorld-Dotum-Medium.otf"), 14)

    draw.text((150, 28), "영인", font=bold, fill=BLACK)
    draw.text((228, 32), "에너지솔루션", font=medium, fill=BLACK)
    draw.text((150, 78), "ENERGY SOLUTIONS", font=small, fill=BLACK)

    img.save(OUT, "PNG")
    return OUT


if __name__ == "__main__":
    print(create_logo())
