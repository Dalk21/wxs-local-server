from pathlib import Path
from typing import Optional
import os
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageColor

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets" / "wxscanxl"
BACKGROUND_PATH = ASSETS_DIR / "provider.png"
FONT_PATH = ASSETS_DIR / "font" / "Berthold Akzidenz Grotesk BE Medium Extended.otf"
NOLOGO_PATH = ASSETS_DIR / "nologo.png"
MAX_LOGO_SIZE = (184, 78)

_TEXT_COLOR = ImageColor.getrgb("#e8e8e8")
_SHADOW_COLOR = (0, 0, 0, 255)
_TEXT_POS = (67, 137)
_LOGO_POS = (58, 402)
_FONT_SIZE = 20
_TRACKING = -0.3  # negative letter spacing
_LINE_HEIGHT_FACTOR = 1.5


def _load_config(config_path: Optional[str]) -> dict:
    if not config_path:
        return {}
    try:
        with open(config_path, "r") as f:
            return yaml.safe_load(f) or {}
    except Exception as exc:
        print(f"Warning: Could not load provider config from {config_path}: {exc}")
        return {}


def _get_provider_name(config: dict) -> str:
    return str(config.get("provider", {}).get("name", "Provider")).strip() or "Provider"


def _draw_text_with_tracking(base_img: Image.Image, text: str, position: tuple[int, int], font: ImageFont.FreeTypeFont, color: tuple[int, int, int], tracking: float, line_height_factor: float) -> None:
    layer = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x0, y0 = position
    line_height = font.getbbox("Ag")[3] - font.getbbox("Ag")[1]
    line_advance = int(line_height * line_height_factor)

    for line_index, line in enumerate(text.split("\n")):
        x = x0
        y = y0 + line_index * line_advance
        for ch in line:
            # Shadow first
            draw.text((x + 2, y + 2), ch, font=font, fill=_SHADOW_COLOR)
            # Then foreground
            draw.text((x, y), ch, font=font, fill=color)
            char_width = font.getbbox(ch)[2] - font.getbbox(ch)[0]
            x += char_width + tracking

    base_img.alpha_composite(layer)


def generate_provider_slide(headend_id: str, provider_logo_file: str, width: int = 720, height: int = 480, config_path: Optional[str] = None) -> str:
    if not BACKGROUND_PATH.exists():
        raise FileNotFoundError(f"Provider background missing: {BACKGROUND_PATH}")
    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Provider font missing: {FONT_PATH}")

    config = _load_config(config_path)
    provider_name = _get_provider_name(config)

    background = Image.open(BACKGROUND_PATH).convert("RGBA")
    background = background.resize((640, 480), Image.LANCZOS)

    text = f"{provider_name}\nYour Source for Weatherscan Local"
    font = ImageFont.truetype(str(FONT_PATH), _FONT_SIZE)
    _draw_text_with_tracking(background, text, _TEXT_POS, font, _TEXT_COLOR, _TRACKING, _LINE_HEIGHT_FACTOR)

    logo_path = Path(provider_logo_file)
    if not logo_path.exists():
        logo_path = NOLOGO_PATH
    provider_logo = Image.open(logo_path).convert("RGBA")
    provider_logo.thumbnail(MAX_LOGO_SIZE, Image.LANCZOS)
    background.alpha_composite(provider_logo, _LOGO_POS)

    output_path = f"./out/{headend_id}/provider.png"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    background.resize((width, height), Image.LANCZOS).save(output_path, "PNG")
    return output_path


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2:
        headend_id = sys.argv[1]
        provider_logo = sys.argv[2] if len(sys.argv) >= 3 else str(NOLOGO_PATH)
        cfg = sys.argv[3] if len(sys.argv) >= 4 else None
        result = generate_provider_slide(headend_id=headend_id, provider_logo_file=provider_logo, config_path=cfg)
        print(f"Provider slide saved to: {result}")
    else:
        print("Usage: python provider.py <headend_id> [provider_logo] [config_path]")
