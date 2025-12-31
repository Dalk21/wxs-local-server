from pathlib import Path
from typing import Optional
import os
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageColor

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets" / "wxscanxl"
BACKGROUND_PATH = ASSETS_DIR / "splash.png"
FONT_PATH = ASSETS_DIR / "font" / "Berthold Akzidenz Grotesk BE Medium Condensed.otf"
NOLOGO_PATH = ASSETS_DIR / "nologo.png"
MAX_LOGO_SIZE = (184, 78)

def _load_splash_text(config_path: Optional[str]) -> Optional[str]:
    if not config_path:
        return None
    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}
        text = str(config.get("splash-loc", "")).strip()
        return text or None
    except Exception as exc:
        print(f"Warning: Could not load splash-loc from {config_path}: {exc}")
        return None

def _draw_text_with_shadow(base_img: Image.Image, text: str, center: tuple[int, int], font: ImageFont.FreeTypeFont, color: tuple[int, int, int], opacity: int) -> None:
    layer = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    rgba = (*color, opacity)
    shadow_rgba = (0, 0, 0, opacity)
    x, y = center
    draw.text((x + 2, y + 2), text, font=font, fill=shadow_rgba, anchor="mm")
    draw.text((x, y), text, font=font, fill=rgba, anchor="mm")
    base_img.alpha_composite(layer)

def generate_splash_slide(headend_id: str, provider_logo_file: str, width: int = 720, height: int = 480, config_path: Optional[str] = None) -> str:
    if not BACKGROUND_PATH.exists():
        raise FileNotFoundError(f"Splash background missing: {BACKGROUND_PATH}")

    splash_text = _load_splash_text(config_path)

    base = Image.open(BACKGROUND_PATH).convert("RGBA")
    base = base.resize((640, 480), Image.LANCZOS)

    if not splash_text:
        # Even without text, still place provider logo.
        provider_logo_path = Path(provider_logo_file)
        if not provider_logo_path.exists():
            provider_logo_path = NOLOGO_PATH
        provider_logo = Image.open(provider_logo_path).convert("RGBA")
        provider_logo.thumbnail(MAX_LOGO_SIZE, Image.LANCZOS)
        base.alpha_composite(provider_logo, (58, 402))

        output_path = f"./out/{headend_id}/splash.png"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        base.resize((width, height), Image.LANCZOS).save(output_path, "PNG")
        return output_path

    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Splash font missing: {FONT_PATH}")

    font = ImageFont.truetype(str(FONT_PATH), 50)
    text_color = ImageColor.getrgb("#e8e8e8")
    origin_x, origin_y = 428, 257
    bbox = font.getbbox(splash_text)
    text_width = bbox[2] - bbox[0]
    step = text_width + 15  # keep 15px gap from the end of the string

    _draw_text_with_shadow(base, splash_text, (origin_x, origin_y), font, text_color, opacity=255)

    for i in range(1, 11):
        offset_x = origin_x + int(step * i)
        _draw_text_with_shadow(base, splash_text, (offset_x, origin_y), font, text_color, opacity=128)

    for i in range(1, 11):
        offset_x = origin_x - int(step * i)
        _draw_text_with_shadow(base, splash_text, (offset_x, origin_y), font, text_color, opacity=128)

    provider_logo_path = Path(provider_logo_file)
    if not provider_logo_path.exists():
        provider_logo_path = NOLOGO_PATH

    provider_logo = Image.open(provider_logo_path).convert("RGBA")
    provider_logo.thumbnail(MAX_LOGO_SIZE, Image.LANCZOS)
    base.alpha_composite(provider_logo, (58, 402))

    output_path = f"./out/{headend_id}/splash.png"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    base.resize((width, height), Image.LANCZOS).save(output_path, "PNG")
    return output_path

if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2:
        headend_id = sys.argv[1]
        provider_logo = sys.argv[2] if len(sys.argv) >= 3 else str(NOLOGO_PATH)
        cfg = sys.argv[3] if len(sys.argv) >= 4 else None
        result = generate_splash_slide(headend_id=headend_id, provider_logo_file=provider_logo, config_path=cfg)
        print(f"Splash slide saved to: {result}")
    else:
        print("Usage: python splash.py <headend_id> [provider_logo] [config_path]")
