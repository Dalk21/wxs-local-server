from PIL import Image, ImageDraw, ImageFont, ImageColor
import datetime
import math
import sys
from typing import Any, Optional
import requests
from zoneinfo import ZoneInfo
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None
apiKey = "e1f10a1e78da46f5b10a1e78da96f525"
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
DEFAULT_DIR = ASSETS_DIR / "default"
FONTS_DIR = ASSETS_DIR / "fonts"
ICONS_DIR = ASSETS_DIR / "icons"
COVERS_DIR = BASE_DIR / "covers"
OUT_DIR = BASE_DIR / "out"

OUT_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_COVER_PATH = COVERS_DIR / "cc_cover.png"
DEFAULT_BACKGROUND_PATH = DEFAULT_DIR / "cc.png"
DEFAULT_SCROLL_TEXT = ""
DEFAULT_PROVIDER_LOGO_PATH = DEFAULT_DIR / "ProviderLogo.png"
TWC_LOCATION_ENDPOINT = "https://api.weather.com/v3/location/point"
TWC_OBSERVATION_ENDPOINT = "https://api.weather.com/v3/wx/observations/current"


def font_path(filename: str) -> str:
    return str(FONTS_DIR / filename)
istarWhite = ImageColor.getrgb("#e8e8e8")
istarYellow = ImageColor.getrgb("#C0BB44")
istarBlue = ImageColor.getrgb("#C6C6C6")
valueWhite = ImageColor.getrgb("#E8E8E8")
icon_lookup = {
 400: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunderstorm'},
 401: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Light Rain with Thunder'},
 402: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Heavy Thunderstorm'},
 422: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunderstorm'},
 429: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunderstorm'},
 470: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunderstorm / Windy / Fog'},
 471: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Light Rain with Thunder'},
 472: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Heavy Thunderstorm / Fog'},
 480: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunderstorm / Fog'},
 481: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Light Rain with Thunder'},
 482: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Heavy Thunderstorm / Fog'},
 490: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunderstorm / Windy'},
 491: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Light Rain with Thunder'},
 492: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Heavy Thunderstorm / Windy'},
 500: {'iconFile': 'Rain & Snow.png', 'textModifier': 'Rain and Snow'},
 570: {'iconFile': 'Rain & Snow.png', 'textModifier': 'Rain and Snow / Windy / Fog'},
 580: {'iconFile': 'Rain & Snow.png', 'textModifier': 'Rain and Snow / Fog'},
 590: {'iconFile': 'Rain & Snow.png', 'textModifier': 'Rain and Snow / Windy'},
 600: {'iconFile': 'Rain & Sleet.png', 'textModifier': 'Rain and Sleet'},
 610: {'iconFile': 'Freezing Rain & Sleet.png', 'textModifier': 'Sleet and Freezing Rain'},
 640: {'iconFile': 'Freezing Rain & Sleet.png',
       'textModifier': 'Sleet / Freezing Rain / Windy'},
 650: {'iconFile': 'Rain & Sleet.png', 'textModifier': 'Rain and Sleet / Windy / Fog'},
 660: {'iconFile': 'Freezing Rain & Sleet.png',
       'textModifier': 'Sleet / Freezing Rain / Fog'},
 670: {'iconFile': 'Rain & Sleet.png', 'textModifier': 'Rain and Sleet / Fog'},
 680: {'iconFile': 'Freezing Rain & Sleet.png',
       'textModifier': 'Sleet / Freezing Rain / Windy'},
 690: {'iconFile': 'Rain & Sleet.png', 'textModifier': 'Rain and Sleet / Windy'},
 700: {'iconFile': 'Snow & Sleet.png', 'textModifier': 'Snow and Sleet'},
 701: {'iconFile': 'Snow & Sleet.png', 'textModifier': 'Light Snow and Sleet'},
 705: {'iconFile': 'Snow & Sleet.png', 'textModifier': 'Snow and Sleet / Windy'},
 706: {'iconFile': 'Snow & Sleet.png',
       'textModifier': 'Light Snow and Sleet / Windy'},
 710: {'iconFile': 'Freezing Rain & Snow.png', 'textModifier': 'Snow/ Freezing Rain'},
 711: {'iconFile': 'Freezing Rain & Snow.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 715: {'iconFile': 'Freezing Rain & Snow.png', 'textModifier': 'Snow/ Freezing Rain/ Windy'},
 716: {'iconFile': 'Freezing Rain & Snow.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 720: {'iconFile': 'Wintry Mix.png', 'textModifier': 'Wintry Mix'},
 725: {'iconFile': 'Wintry Mix.png', 'textModifier': 'Wintry Mix/ Windy'},
 730: {'iconFile': 'Wintry Mix & Thunder.png', 'textModifier': 'Thunder/ Wintry Mix'},
 735: {'iconFile': 'Wintry Mix & Thunder.png', 'textModifier': 'Thunder/ Wintry Mix/ Windy'},
 750: {'iconFile': 'Snow & Sleet.png', 'textModifier': 'Snow and Sleet/ Fog'},
 751: {'iconFile': 'Snow & Sleet.png', 'textModifier': 'Light Snow and Sleet/ Fog'},
 755: {'iconFile': 'Snow & Sleet.png', 'textModifier': 'Snow and Sleet/ Windy/ Fog'},
 756: {'iconFile': 'Snow & Sleet.png', 'textModifier': 'Light Snow and Sleet/ Fog'},
 760: {'iconFile': 'Freezing Rain & Snow.png', 'textModifier': 'Snow/ Freezing Rain/ Fog'},
 761: {'iconFile': 'Freezing Rain & Snow.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 765: {'iconFile': 'Freezing Rain & Snow.png', 'textModifier': 'Snow/ Freezing Rain/ Windy'},
 766: {'iconFile': 'Freezing Rain & Snow.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 770: {'iconFile': 'Wintry Mix.png', 'textModifier': 'Wintry Mix/ Fog'},
 775: {'iconFile': 'Wintry Mix.png', 'textModifier': 'Wintry Mix/ Windy/ Fog'},
 780: {'iconFile': 'Wintry Mix & Thunder.png', 'textModifier': 'Thunder/ Wintry Mix/ Fog'},
 785: {'iconFile': 'Wintry Mix & Thunder.png', 'textModifier': 'Thunder/ Wintry Mix/ Windy'},
 800: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Freezing Drizzle'},
 801: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Light Freezing Drizzle'},
 802: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Heavy Freezing Drizzle'},
 810: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 815: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 820: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 825: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 870: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Freezing Drizzle/ Fog'},
 871: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Light Freezing Drizzle/ Fog'},
 872: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Heavy Freezing Drizzle/ Fog'},
 880: {'iconFile': 'Freezing Drizzle.png',
       'textModifier': 'Freezing Drizzle/ Windy/ Fog'},
 881: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Light Freezing Drizzle/ Fog'},
 882: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Heavy Freezing Drizzle/ Fog'},
 890: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Freezing Drizzle/ Windy'},
 891: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Light Freezing Drizzle'},
 892: {'iconFile': 'Freezing Drizzle.png', 'textModifier': 'Heavy Freezing Drizzle'},
 900: {'iconFile': 'Drizzle.png', 'textModifier': 'Drizzle'},
 901: {'iconFile': 'Drizzle.png', 'textModifier': 'Light Drizzle'},
 902: {'iconFile': 'Drizzle.png', 'textModifier': 'Heavy Drizzle'},
 910: {'iconFile': 'Mist (Drizzle & Fog).png', 'textModifier': 'Drizzle and Fog'},
 980: {'iconFile': 'Mist (Drizzle & Fog).png', 'textModifier': 'Drizzle and Fog/ Windy'},
 990: {'iconFile': 'Drizzle.png', 'textModifier': 'Drizzle/Windy'},
 991: {'iconFile': 'Drizzle.png', 'textModifier': 'Light Drizzle/ Windy'},
 992: {'iconFile': 'Drizzle.png', 'textModifier': 'Heavy Drizzle/ Windy'},
 1000: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Freezing Rain'},
 1001: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Freezing Rain'},
 1002: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Freezing Rain'},
 1010: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Rain/ Freezing Rain'},
 1040: {'iconFile': 'Freezing Rain.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1050: {'iconFile': 'Freezing Rain.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1060: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Rain/ Freezing Rain/ Fog'},
 1070: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Freezing Rain/ Fog'},
 1071: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Freezing Rain/ Fog'},
 1072: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Freezing Rain/ Fog'},
 1080: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Freezing Rain/ Windy/ Fog'},
 1081: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Freezing Rain/ Fog'},
 1082: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Freezing Rain/ Fog'},
 1090: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Freezing Rain/ Windy'},
 1091: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Freezing Rain/ Windy'},
 1092: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Freezing Rain/ Windy'},
 1100: {'iconFile': 'Light Rain.png', 'textModifier': 'Rain Shower'},
 1101: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain Shower'},
 1102: {'iconFile': 'Rain.png', 'textModifier': 'Heavy Rain Shower'},
 1170: {'iconFile': 'Light Rain.png', 'textModifier': 'Rain Shower/ Windy/ Fog'},
 1171: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain Shower/ Windy'},
 1172: {'iconFile': 'Rain & Windy.png', 'textModifier': 'Heavy Rain Shower/ Windy'},
 1180: {'iconFile': 'Light Rain.png', 'textModifier': 'Rain Shower/ Fog'},
 1181: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain Shower/ Fog'},
 1182: {'iconFile': 'Rain.png', 'textModifier': 'Heavy Rain Shower/ Fog'},
 1190: {'iconFile': 'Light Rain.png', 'textModifier': 'Rain Shower/ Windy'},
 1191: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain Shower/ Windy'},
 1192: {'iconFile': 'Rain & Windy.png', 'textModifier': 'Heavy Rain Shower/ Windy'},
 1200: {'iconFile': 'Rain.png', 'textModifier': 'Rain'},
 1201: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain'},
 1202: {'iconFile': 'Heavy Rain.png', 'textModifier': 'Heavy Rain'},
 1210: {'iconFile': 'Freezing Rain & Sleet.png', 'textModifier': 'Freezing Rain/ Sleet'},
 1211: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1212: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1215: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Freezing Rain/ Sleet/ Fog'},
 1216: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1217: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1220: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Freezing Rain/ Sleet/ Windy'},
 1221: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1222: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1225: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Freezing Rain/ Sleet/ Windy'},
 1226: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1227: {'iconFile': 'Freezing Rain & Sleet.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1230: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Rain/ Freezing Rain'},
 1231: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1232: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1235: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Rain/ Freezing Rain/ Fog'},
 1236: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1237: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1240: {'iconFile': 'Freezing Rain.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1241: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1242: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1245: {'iconFile': 'Freezing Rain.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1246: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1247: {'iconFile': 'Freezing Rain.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1270: {'iconFile': 'Rain & Windy.png', 'textModifier': 'Rain/Windy/Fog'},
 1271: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain/ Windy/ Fog'},
 1272: {'iconFile': 'Rain & Windy.png', 'textModifier': 'Heavy Rain/ Windy/ Fog'},
 1280: {'iconFile': 'Rain.png', 'textModifier': 'Rain/Fog'},
 1281: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain/Fog'},
 1282: {'iconFile': 'Heavy Rain.png', 'textModifier': 'Heavy Rain/Fog'},
 1290: {'iconFile': 'Rain & Windy.png', 'textModifier': 'Rain/Windy'},
 1291: {'iconFile': 'Light Rain.png', 'textModifier': 'Light Rain/Windy'},
 1292: {'iconFile': 'Rain & Windy.png', 'textModifier': 'Heavy Rain/ Windy'},
 1310: {'iconFile': 'Flurries.png', 'textModifier': 'Snow Grains'},
 1311: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Grains'},
 1312: {'iconFile': 'Light Snow.png', 'textModifier': 'Heavy Snow Grains'},
 1370: {'iconFile': 'Flurries.png', 'textModifier': 'Snow Grains/ Windy/ Fog'},
 1371: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Grains/ Windy'},
 1372: {'iconFile': 'Light Snow.png', 'textModifier': 'Heavy Snow Grains/ Windy'},
 1380: {'iconFile': 'Flurries.png', 'textModifier': 'Snow Grains/Fog'},
 1381: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Grains/ Fog'},
 1382: {'iconFile': 'Light Snow.png', 'textModifier': 'Heavy Snow Grains/ Fog'},
 1390: {'iconFile': 'Flurries.png', 'textModifier': 'Snow Grains/ Windy'},
 1391: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Grains/ Windy'},
 1392: {'iconFile': 'Light Snow.png', 'textModifier': 'Heavy Snow Grains/ Windy'},
 1400: {'iconFile': 'Light Snow.png', 'textModifier': 'Snow Shower'},
 1401: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Shower'},
 1402: {'iconFile': 'Snow.png', 'textModifier': 'Heavy Snow Shower'},
 1470: {'iconFile': 'Light Snow.png', 'textModifier': 'Snow Shower/ Windy/ Fog'},
 1471: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Shower/ Windy'},
 1472: {'iconFile': 'Snow & Windy.png', 'textModifier': 'Heavy Snow Shower/ Windy'},
 1480: {'iconFile': 'Light Snow.png', 'textModifier': 'Snow Shower/ Fog'},
 1481: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Shower/ Fog'},
 1482: {'iconFile': 'Snow.png', 'textModifier': 'Heavy Snow Shower/ Fog'},
 1490: {'iconFile': 'Light Snow.png', 'textModifier': 'Snow Shower/ Windy'},
 1491: {'iconFile': 'Flurries.png', 'textModifier': 'Light Snow Shower/ Windy'},
 1492: {'iconFile': 'Snow & Windy.png', 'textModifier': 'Heavy Snow Shower/ Windy'},
 1500: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow'},
 1501: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Drifting Snow'},
 1509: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow Nearby'},
 1570: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow/ Windy/ Fog'},
 1571: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Drifting Snow/ Windy/ Fog'},
 1579: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow Nearby/ Windy'},
 1580: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow/ Fog'},
 1581: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Drifting Snow/ Fog'},
 1589: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow Nearby/ Fog'},
 1590: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow/ Windy'},
 1591: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Drifting Snow/ Windy'},
 1599: {'iconFile': 'Blowing Snow.png', 'textModifier': 'Blowing Snow Nearby/ Windy'},
 1600: {'iconFile': 'Snow.png', 'textModifier': 'Snow'},
 1601: {'iconFile': 'Light Snow.png', 'textModifier': 'Light Snow'},
 1602: {'iconFile': 'Heavy Snow.png', 'textModifier': 'Heavy Snow'},
 1630: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Snow and Thunder/ Windy/ Fog'},
 1631: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Light Snow with Thunder'},
 1632: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Heavy Snow with Thunder'},
 1640: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Snow and Thunder'},
 1641: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Light Snow with Thunder'},
 1642: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Heavy Snow with Thunder'},
 1650: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Snow and Thunder/ Windy'},
 1651: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Light Snow with Thunder'},
 1652: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Heavy Snow with Thunder'},
 1660: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Snow and Thunder/ Fog'},
 1661: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Light Snow with Thunder'},
 1662: {'iconFile': 'Thundersnow (CC).png', 'textModifier': 'Heavy Snow with Thunder'},
 1670: {'iconFile': 'Snow.png', 'textModifier': 'Snow/Fog'},
 1671: {'iconFile': 'Light Snow.png', 'textModifier': 'Light Snow/Fog'},
 1672: {'iconFile': 'Heavy Snow.png', 'textModifier': 'Heavy Snow/Fog'},
 1680: {'iconFile': 'Snow & Windy.png', 'textModifier': 'Snow/Windy/Fog'},
 1681: {'iconFile': 'Light Snow.png', 'textModifier': 'Light Snow/ Windy/ Fog'},
 1682: {'iconFile': 'Snow & Windy.png', 'textModifier': 'Heavy Snow/ Windy/ Fog'},
 1690: {'iconFile': 'Snow & Windy.png', 'textModifier': 'Snow/Windy'},
 1691: {'iconFile': 'Light Snow.png', 'textModifier': 'Light Snow/ Windy'},
 1692: {'iconFile': 'Snow & Windy.png', 'textModifier': 'Heavy Snow/ Windy'},
 1700: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Hail'},
 1701: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Small Hail'},
 1730: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Hail/ Windy'},
 1731: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Small Hail'},
 1740: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Hail'},
 1741: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Small Hail'},
 1750: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Hail/ Windy/ Fog'},
 1751: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Small Hail/ Fog'},
 1760: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Hail/ Fog'},
 1761: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Thunder and Small Hail/ Fog'},
 1770: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Hail/Fog'},
 1771: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Small Hail/Fog'},
 1780: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Hail/Windy/Fog'},
 1781: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Small Hail/ Windy/ Fog'},
 1790: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Hail/Windy'},
 1791: {'iconFile': 'Thunderstorms.png', 'textModifier': 'Small Hail/Windy'},
 1800: {'iconFile': 'Sleet.png', 'textModifier': 'Sleet'},
 1801: {'iconFile': 'Sleet.png', 'textModifier': 'Light Sleet'},
 1802: {'iconFile': 'Sleet.png', 'textModifier': 'Heavy Sleet'},
 1810: {'iconFile': 'Sleet.png', 'textModifier': 'Snow Pellets'},
 1811: {'iconFile': 'Thundersleet.png', 'textModifier': 'Thunder and Snow Pellets'},
 1816: {'iconFile': 'Thundersleet.png', 'textModifier': 'Thunder and Snow Pellets'},
 1821: {'iconFile': 'Thundersleet.png', 'textModifier': 'Thunder and Snow Pellets'},
 1826: {'iconFile': 'Thundersleet.png', 'textModifier': 'Thunder and Snow Pellets'},
 1830: {'iconFile': 'Thundersleet.png', 'textModifier': 'Sleet and Thunder/ Fog'},
 1831: {'iconFile': 'Thundersleet.png', 'textModifier': 'Light Sleet and Thunder'},
 1832: {'iconFile': 'Thundersleet.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1840: {'iconFile': 'Thundersleet.png', 'textModifier': 'Sleet and Thunder'},
 1841: {'iconFile': 'Thundersleet.png', 'textModifier': 'Light Sleet and Thunder'},
 1842: {'iconFile': 'Thundersleet.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1850: {'iconFile': 'Sleet.png', 'textModifier': 'Sleet/Fog'},
 1851: {'iconFile': 'Sleet.png', 'textModifier': 'Light Sleet/Fog'},
 1852: {'iconFile': 'Sleet.png', 'textModifier': 'Heavy Sleet/Fog'},
 1860: {'iconFile': 'Sleet.png', 'textModifier': 'Snow Pellets/ Fog'},
 1861: {'iconFile': 'Sleet.png', 'textModifier': 'Snow Pellets/ Windy/ Fog'},
 1870: {'iconFile': 'Sleet.png', 'textModifier': 'Snow Pellets/ Windy'},
 1880: {'iconFile': 'Thundersleet.png', 'textModifier': 'Sleet and Thunder/ Windy'},
 1881: {'iconFile': 'Thundersleet.png', 'textModifier': 'Light Sleet and Thunder'},
 1882: {'iconFile': 'Thundersleet.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1885: {'iconFile': 'Thundersleet.png', 'textModifier': 'Sleet and Thunder/ Windy'},
 1886: {'iconFile': 'Thundersleet.png', 'textModifier': 'Light Sleet and Thunder'},
 1887: {'iconFile': 'Thundersleet.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1890: {'iconFile': 'Sleet.png', 'textModifier': 'Sleet/Windy'},
 1891: {'iconFile': 'Sleet.png', 'textModifier': 'Light Sleet/Windy'},
 1892: {'iconFile': 'Sleet.png', 'textModifier': 'Heavy Sleet/ Windy'},
 1895: {'iconFile': 'Sleet.png', 'textModifier': 'Sleet/Windy/Fog'},
 1896: {'iconFile': 'Sleet.png', 'textModifier': 'Light Sleet/ Windy/ Fog'},
 1897: {'iconFile': 'Sleet.png', 'textModifier': 'Heavy Sleet/ Windy/ Fog'},
 1900: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Widespread Dust'},
 1901: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Low Drifting Dust'},
 1902: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Blowing Dust'},
 1910: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Sand'},
 1911: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Low Drifting Sand'},
 1912: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Blowing Sand'},
 1919: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Blowing Sand Nearby'},
 1920: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Sandstorm'},
 1922: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Heavy Sandstorm'},
 1929: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Sandstorm in the Vicinity'},
 1930: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Volcanic Ash'},
 1931: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Duststorm'},
 1932: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Heavy Duststorm'},
 1939: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Duststorm in the Vicinity'},
 1960: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Volcanic Ash/ Windy'},
 1961: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Duststorm/Windy'},
 1962: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Heavy Duststorm/ Windy'},
 1969: {'iconFile': 'Windy.png', 'textModifier': 'Duststorm in the Vicinity'},
 1970: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Sandstorm/Windy'},
 1972: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Heavy Sandstorm/ Windy'},
 1979: {'iconFile': 'Windy.png', 'textModifier': 'Sandstorm in the Vicinity'},
 1980: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Sand/Windy'},
 1981: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Low Drifting Sand/ Windy'},
 1982: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Blowing Sand/ Windy'},
 1989: {'iconFile': 'Windy.png', 'textModifier': 'Blowing Sand Nearby/ Windy'},
 1990: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Widespread Dust/ Windy'},
 1991: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Low Drifting Dust/ Windy'},
 1992: {'iconFile': 'Blowing Dust.png', 'textModifier': 'Blowing Dust/ Windy'},
 2000: {'iconFile': 'Foggy.png', 'textModifier': 'Fog'},
 2001: {'iconFile': 'Foggy.png', 'textModifier': 'Patches of Fog'},
 2002: {'iconFile': 'Cloudy.png', 'textModifier': 'Mist'},
 2021: {'iconFile': 'Foggy.png', 'textModifier': 'Shallow Fog'},
 2022: {'iconFile': 'Foggy.png', 'textModifier': 'Partial Fog'},
 2081: {'iconFile': 'Foggy.png', 'textModifier': 'Shallow Fog/ Windy'},
 2082: {'iconFile': 'Foggy.png', 'textModifier': 'Partial Fog/ Windy'},
 2090: {'iconFile': 'Foggy.png', 'textModifier': 'Fog/Windy'},
 2091: {'iconFile': 'Foggy.png', 'textModifier': 'Patches of Fog/ Windy'},
 2092: {'iconFile': 'Windy.png', 'textModifier': 'Mist/Windy'},
 2100: {'iconFile': 'Haze.png', 'textModifier': 'Haze'},
 2190: {'iconFile': 'Haze.png', 'textModifier': 'Haze/Windy'},
 2200: {'iconFile': 'Smoke.png', 'textModifier': 'Smoke'},
 2290: {'iconFile': 'Smoke.png', 'textModifier': 'Smoke/Windy'},
 2410: {'iconFile': 'Windy.png', 'textModifier': 'Blowing Spray'},
 2420: {'iconFile': 'Windy.png', 'textModifier': 'Sand/Dust Whirlwinds'},
 2429: {'iconFile': 'Windy.png', 'textModifier': 'Sand/Dust Whirls Nearby'},
 2430: {'iconFile': 'Windy.png', 'textModifier': 'Squalls'},
 2450: {'iconFile': 'Windy.png', 'textModifier': 'Squalls/ Windy/ Fog'},
 2460: {'iconFile': 'Windy.png', 'textModifier': 'Squalls/Fog'},
 2470: {'iconFile': 'Windy.png', 'textModifier': 'Squalls/Windy'},
 2480: {'iconFile': 'Windy.png', 'textModifier': 'Sand/ Dust Whirlwinds/ Windy'},
 2489: {'iconFile': 'Windy.png', 'textModifier': 'Sand/Dust Whirls Nearby'},
 2490: {'iconFile': 'Windy.png', 'textModifier': 'Blowing Spray/ Windy'},
 2510: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals'},
 2570: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals/ Windy/ Fog'},
 2580: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals/Fog'},
 2590: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals/ Windy'},
 2600: {'iconFile': 'Cloudy.png', 'textModifier': 'Cloudy'},
 2680: {'iconFile': 'Cloudy.png', 'textModifier': 'Showers in the Vicinity'},
 2681: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2685: {'iconFile': 'Cloudy & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 2686: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2690: {'iconFile': 'Cloudy & Windy.png', 'textModifier': 'Cloudy/Windy'},
 2700: {'iconFile': 'Mostly Cloudy (Night).png', 'textModifier': 'Mostly Cloudy'},
 2780: {'iconFile': 'Mostly Cloudy (Night).png', 'textModifier': 'Showers in the Vicinity'},
 2781: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2785: {'iconFile': 'Cloudy & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 2786: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2790: {'iconFile': 'Cloudy & Windy.png', 'textModifier': 'Mostly Cloudy/ Windy'},
 2800: {'iconFile': 'Mostly Cloudy (Day).png', 'textModifier': 'Mostly Cloudy'},
 2880: {'iconFile': 'Mostly Cloudy (Day).png', 'textModifier': 'Showers in the Vicinity'},
 2881: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2885: {'iconFile': 'Cloudy & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 2886: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2890: {'iconFile': 'Cloudy & Windy.png', 'textModifier': 'Mostly Cloudy/ Windy'},
 2900: {'iconFile': 'Partly Cloudy (Night).png', 'textModifier': 'Partly Cloudy'},
 2980: {'iconFile': 'Partly Cloudy (Night).png', 'textModifier': 'Showers in the Vicinity'},
 2981: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2985: {'iconFile': 'Partly Cloudy (Night) & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 2986: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 2990: {'iconFile': 'Partly Cloudy (Night) & Windy.png', 'textModifier': 'Partly Cloudy/ Windy'},
 3000: {'iconFile': 'Partly Cloudy (Day).png', 'textModifier': 'Partly Cloudy'},
 3080: {'iconFile': 'Partly Cloudy (Day).png', 'textModifier': 'Showers in the Vicinity'},
 3081: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3085: {'iconFile': 'Partly Cloudy (Day) & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 3086: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3090: {'iconFile': 'Partly Cloudy (Day) & Windy.png', 'textModifier': 'Partly Cloudy/ Windy'},
 3100: {'iconFile': 'Clear.png', 'textModifier': 'Clear'},
 3180: {'iconFile': 'Clear.png', 'textModifier': 'Showers in the Vicinity'},
 3181: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3185: {'iconFile': 'Clear & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 3186: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3190: {'iconFile': 'Clear & Windy.png', 'textModifier': 'Clear/Windy'},
 3200: {'iconFile': 'Sunny.png', 'textModifier': 'Sunny'},
 3280: {'iconFile': 'Sunny.png', 'textModifier': 'Showers in the Vicinity'},
 3281: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3285: {'iconFile': 'Sunny & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 3286: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3290: {'iconFile': 'Sunny & Windy.png', 'textModifier': 'Sunny/Windy'},
 3300: {'iconFile': 'Fair (Night).png', 'textModifier': 'Fair'},
 3380: {'iconFile': 'Fair (Night).png', 'textModifier': 'Showers in the Vicinity'},
 3381: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3385: {'iconFile': 'Partly Cloudy (Night) & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 3386: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3390: {'iconFile': 'Clear & Windy.png', 'textModifier': 'Fair/Windy'},
 3400: {'iconFile': 'Fair (Day).png', 'textModifier': 'Fair'},
 3480: {'iconFile': 'Fair (Day).png', 'textModifier': 'Showers in the Vicinity'},
 3481: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3485: {'iconFile': 'Partly Cloudy (Day) & Windy.png', 'textModifier': 'Showers in the Vicinity'},
 3486: {'iconFile': 'Foggy.png', 'textModifier': 'Showers in the Vicinity'},
 3490: {'iconFile': 'Sunny & Windy.png', 'textModifier': 'Fair/Windy'},
 3540: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder'},
 3549: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 3570: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder/ Windy/ Fog'},
 3579: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 3580: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder/Fog'},
 3589: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 3590: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder/Windy'},
 3599: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 3840: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder'},
 3849: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 3870: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder/ Windy/ Fog'},
 3879: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 3880: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder/Fog'},
 3889: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 3890: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder/Windy'},
 3899: {'iconFile': 'Thunder.png', 'textModifier': 'Thunder in the Vicinity'},
 4400: {'iconFile': 'Cloudy.png', 'textModifier': 'Unknown Precipitation'},
 4470: {'iconFile': 'Foggy.png', 'textModifier': 'Unknown Precipitation/ Fog'},
 4480: {'iconFile': 'Windy.png', 'textModifier': 'Unknown Precipitation'},
 4490: {'iconFile': 'Foggy.png', 'textModifier': 'Unknown Precipitation/ Fog'}
}

def resolve_image_path(path_candidate):
    candidate = Path(path_candidate)
    if not candidate.is_absolute():
        candidate = BASE_DIR / candidate
    if not candidate.exists():
        raise FileNotFoundError(f"Image not found at {candidate}")
    return candidate


def _resolve_optional_asset(path_candidate):
    if not path_candidate:
        return None
    candidate = Path(path_candidate)
    if not candidate.is_absolute():
        candidate = BASE_DIR / candidate
    return candidate if candidate.exists() else None


def _load_yaml_config(config_path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError("PyYAML is required to load configuration files")
    with config_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config at {config_path} is not a mapping")
    return data


def _resolve_output_path(path_candidate: Optional[str], headend_id: Optional[str]) -> Path:
    if not path_candidate:
        folder_name = headend_id or "default"
        return OUT_DIR / folder_name
    candidate = Path(path_candidate)
    if not candidate.is_absolute():
        candidate = BASE_DIR / candidate
    return candidate


def parse_cli_args(argv):
    args: dict[str, Any] = {
        "location": None,
        "scroll_text": DEFAULT_SCROLL_TEXT,
        "cover_path": DEFAULT_COVER_PATH,
        "background_path": DEFAULT_BACKGROUND_PATH,
        "provider_logo_path": DEFAULT_PROVIDER_LOGO_PATH,
        "output_dir": OUT_DIR,
        "resolution": "3:2",
        "headend_id": None,
    }

    positional_args: list[str] = []
    config_path: Optional[Path] = None

    index = 1
    while index < len(argv):
        arg = argv[index]
        if arg in {"--cover", "-c"}:
            if index + 1 >= len(argv):
                raise ValueError("--cover requires a file path")
            args["cover_path"] = argv[index + 1]
            index += 2
            continue
        if arg in {"--background", "-b"}:
            if index + 1 >= len(argv):
                raise ValueError("--background requires a file path")
            args["background_path"] = argv[index + 1]
            index += 2
            continue
        if arg in {"--scroll", "-s"}:
            if index + 1 >= len(argv):
                raise ValueError("--scroll requires text content")
            args["scroll_text"] = argv[index + 1]
            index += 2
            continue
        if arg in {"--config", "-f"}:
            if index + 1 >= len(argv):
                raise ValueError("--config requires a file path")
            config_path = Path(argv[index + 1])
            index += 2
            continue
        if arg == "--output-dir":
            if index + 1 >= len(argv):
                raise ValueError("--output-dir requires a path value")
            args["output_dir"] = Path(argv[index + 1])
            index += 2
            continue
        if arg == "--resolution":
            if index + 1 >= len(argv):
                raise ValueError("--resolution requires a value")
            args["resolution"] = argv[index + 1]
            index += 2
            continue
        positional_args.append(arg)
        index += 1

    if config_path:
        config_path = config_path if config_path.is_absolute() else (BASE_DIR / config_path)
        if not config_path.exists():
            raise FileNotFoundError(f"Config not found at {config_path}")
        config_data = _load_yaml_config(config_path)
        config_dir = config_path.parent

        args["headend_id"] = config_data.get("headend_id") or config_dir.name

        location_data = config_data.get("location") or {}
        location_candidate = (
            location_data.get("zip")
            or location_data.get("zip_code")
            or config_data.get("zip_code")
            or config_data.get("postal_code")
        )
        if location_candidate:
            args["location"] = str(location_candidate)

        scroll_candidate = config_data.get("scroll_text")
        if scroll_candidate:
            args["scroll_text"] = str(scroll_candidate)

        provider_logo_candidate = config_data.get("provider", {}).get("logo")
        provider_logo_path = _resolve_optional_asset(config_dir / provider_logo_candidate) if provider_logo_candidate else None
        if provider_logo_path:
            args["provider_logo_path"] = provider_logo_path

        custom_assets_cfg = config_data.get("custom_assets", {})
        if custom_assets_cfg.get("enabled"):
            backgrounds = custom_assets_cfg.get("backgrounds") or []
            if backgrounds:
                background_path = config_dir / backgrounds[0]
                if background_path.exists():
                    args["background_path"] = background_path
            cover_candidate = custom_assets_cfg.get("cover")
            if cover_candidate:
                cover_path = config_dir / cover_candidate
                if cover_path.exists():
                    args["cover_path"] = cover_path

        output_cfg = config_data.get("output", {})
        args["output_dir"] = _resolve_output_path(output_cfg.get("path"), args["headend_id"])
        if output_cfg.get("resolution"):
            args["resolution"] = output_cfg["resolution"]

    if positional_args and not args["location"]:
        args["location"] = positional_args[-1]

    if not args["location"]:
        raise ValueError("Location argument is required")

    args["cover_path"] = resolve_image_path(args["cover_path"])
    args["background_path"] = resolve_image_path(args["background_path"])
    provider_logo_final = _resolve_optional_asset(args["provider_logo_path"])
    args["provider_logo_path"] = provider_logo_final or DEFAULT_PROVIDER_LOGO_PATH
    if not Path(args["output_dir"]).is_absolute():
        args["output_dir"] = BASE_DIR / args["output_dir"]

    return args

def _first_or_default(value: Any, default: Optional[Any] = None) -> Optional[Any]:
    if isinstance(value, list):
        return value[0] if value else default
    return value if value is not None else default


def fetch_weather_data(location="55433"):
    params_base = {
        "language": "en-US",
        "format": "json",
        "apiKey": apiKey,
    }

    try:
        location_resp = requests.get(
            TWC_LOCATION_ENDPOINT,
            params={**params_base, "postalKey": f"{location}:US"},
            timeout=10,
        )
        location_resp.raise_for_status()
        location_payload = location_resp.json().get("location", {})

        latitude = _first_or_default(location_payload.get("latitude"))
        longitude = _first_or_default(location_payload.get("longitude"))
        if latitude is None or longitude is None:
            raise ValueError("Location lookup did not return coordinates")

        observation_resp = requests.get(
            TWC_OBSERVATION_ENDPOINT,
            params={
                **params_base,
                "geocode": f"{latitude},{longitude}",
                "units": "e",
            },
            timeout=10,
        )
        observation_resp.raise_for_status()
        obs = observation_resp.json()

    except (requests.RequestException, ValueError) as api_error:
        print(f"Weather API error: {api_error}", file=sys.stderr)
        return {
            "location": {
                "city": location,
                "timeZone": "UTC",
                "state": {"abbreviated": "", "name": ""},
                "display": location,
                "locId": location,
                "zipCode": f"{location}:US",
            },
            "iconExtended": 3200,
            "wxPhrase": {"long": "Data Unavailable", "med": "Data Unavailable", "short": "No Data"},
            "temperature": 0,
            "dewPoint": 0,
            "feelsLike": 0,
            "humidity": 0,
            "pressure": 0,
            "uv": {"text": "", "level": 0},
            "visibility": 0,
            "wind": {"speed": 0, "direction": "", "gust": 0},
        }

    city = _first_or_default(location_payload.get("city"), location)
    state_code = _first_or_default(location_payload.get("adminDistrictCode"), "")
    state_name = _first_or_default(location_payload.get("adminDistrict"), state_code)
    tz_name = _first_or_default(location_payload.get("ianaTimeZone"), "UTC")
    display_name = _first_or_default(location_payload.get("displayName"), city)
    postal_key = _first_or_default(location_payload.get("postalKey"), f"{location}:US")
    loc_id = _first_or_default(location_payload.get("placeId"), postal_key)

    icon_code_extended = obs.get("iconCodeExtend") or obs.get("iconCode")
    uv_level = obs.get("uvIndex")
    uv_text = obs.get("uvDescription") or obs.get("uvIndex")

    feels_like = obs.get("temperatureFeelsLike")
    if feels_like is None:
        feels_like = obs.get("temperatureHeatIndex") or obs.get("temperatureWindChill") or obs.get("temperature")

    wind_direction = obs.get("windDirectionCardinal")
    if wind_direction is None and obs.get("windDirection") is not None:
        wind_direction = str(obs.get("windDirection"))

    return {
        "location": {
            "city": city,
            "timeZone": tz_name,
            "state": {"abbreviated": state_code, "name": state_name},
            "display": display_name,
            "locId": loc_id,
            "zipCode": postal_key,
        },
        "iconExtended": icon_code_extended,
        "wxPhrase": {
            "long": obs.get("wxPhraseLong") or obs.get("wxPhraseShort") or "",
            "med": obs.get("wxPhraseShort") or obs.get("wxPhraseLong") or "",
            "short": obs.get("wxPhraseShort") or obs.get("wxPhraseLong") or "",
        },
        "temperature": obs.get("temperature"),
        "dewPoint": obs.get("temperatureDewPoint"),
        "feelsLike": feels_like,
        "humidity": obs.get("relativeHumidity"),
        "pressure": obs.get("pressureAltimeter") or obs.get("pressureMeanSeaLevel"),
        "uv": {"text": uv_text, "level": uv_level},
        "visibility": obs.get("visibility"),
        "wind": {
            "speed": obs.get("windSpeed"),
            "direction": wind_direction,
            "gust": obs.get("windGust"),
        },
    }

def create_text_image_with_outline(text, font, fill, outline_fill="black", outline_width=2, condense_factor=0.85, shadow=(0,0,0,255)):
    padding = outline_width + 5
    temp_img = Image.new("RGBA", (1000, 200), (0, 0, 0, 0))
    temp_draw = ImageDraw.Draw(temp_img)

    base_x, base_y = padding, padding

    temp_draw.text((base_x + 1, base_y + 1), text, font=font, fill=shadow)
    temp_draw.text((base_x, base_y), text, font=font, fill=fill)

    bbox = temp_img.getbbox()
    if bbox:
        left = max(bbox[0] - outline_width, 0)
        upper = max(bbox[1] - outline_width, 0)
        right = min(bbox[2] + outline_width, temp_img.width)
        lower = min(bbox[3] + outline_width, temp_img.height)
        temp_img = temp_img.crop((left, upper, right, lower))

    width, height = temp_img.size
    new_width = int(width * condense_factor)
    temp_img = temp_img.resize((new_width, height), Image.LANCZOS)

    return temp_img

def draw_condensed_text_with_shadow(draw, base_image, position, text, font, fill, outline_fill="black", outline_width=2, condense_factor=0.85, shadow=(0,0,0,255), align="left"):
    x, y = position
    padding = outline_width + 5

    temp_img = Image.new("RGBA", (1000, 200), (0, 0, 0, 0))
    temp_draw = ImageDraw.Draw(temp_img)

    base_x, base_y = padding, padding

    temp_draw.text((base_x + 1, base_y + 1), text, font=font, fill=shadow)
    temp_draw.text((base_x, base_y), text, font=font, fill=fill)

    bbox = temp_img.getbbox()
    if bbox:
        left = max(bbox[0] - outline_width, 0)
        upper = max(bbox[1] - outline_width, 0)
        right = min(bbox[2] + outline_width, temp_img.width)
        lower = min(bbox[3] + outline_width, temp_img.height)
        temp_img = temp_img.crop((left, upper, right, lower))

    width, height = temp_img.size
    new_width = int(width * condense_factor)
    temp_img = temp_img.resize((new_width, height), Image.LANCZOS)

    if align == "right":
        x = x - temp_img.width
    elif align == "center":
        x = x - temp_img.width // 2

    base_image.alpha_composite(temp_img, (x, y))

def draw_text_no_shadow(draw, base_image, position, text, font, fill, outline_fill="black", outline_width=2, condense_factor=0.85):
    x, y = position
    padding = outline_width + 5

    temp_img = Image.new("RGBA", (1000, 200), (0, 0, 0, 0))
    temp_draw = ImageDraw.Draw(temp_img)

    base_x, base_y = padding, padding

    #temp_draw.text((base_x + 1, base_y + 1), text, font=font, fill=(0, 0, 0, 255))
    temp_draw.text((base_x, base_y), text, font=font, fill=fill)

    bbox = temp_img.getbbox()
    if bbox:
        left = max(bbox[0] - outline_width, 0)
        upper = max(bbox[1] - outline_width, 0)
        right = min(bbox[2] + outline_width, temp_img.width)
        lower = min(bbox[3] + outline_width, temp_img.height)
        temp_img = temp_img.crop((left, upper, right, lower))

    width, height = temp_img.size
    new_width = int(width * condense_factor)
    temp_img = temp_img.resize((new_width, height), Image.LANCZOS)

    base_image.alpha_composite(temp_img, (x, y))


def render_conditions_image(data, scroll, background_path, cover_path, provider_logo_path=DEFAULT_PROVIDER_LOGO_PATH):
    background = Image.open(background_path).convert("RGBA")
    cover_image = Image.open(cover_path).convert("RGBA")
    if cover_image.size != background.size:
        raise ValueError(f"Cover image size {cover_image.size} does not match background size {background.size}.")
    background.alpha_composite(cover_image, (0, 0))

    provider_logo_candidate = Path(provider_logo_path)
    if provider_logo_candidate.exists():
        provider_logo = Image.open(provider_logo_candidate).convert("RGBA")
        logo_x = (background.width - provider_logo.width) // 2
        logo_y = (background.height - provider_logo.height) // 2
        background.alpha_composite(provider_logo, (logo_x, logo_y))

    draw = ImageDraw.Draw(background)

    font_title = ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 32)


    icon_fallback_phrase = data.get("wxPhrase", {}).get("long", "No Data")
    try:
        icon_code = int(str(data.get("iconExtended")))
    except (TypeError, ValueError):
        icon_code = 2600
    icon_file = icon_lookup.get(icon_code, {"iconFile": "Not Available.png", "textModifier": icon_fallback_phrase})
    icon_filename = icon_file.get('iconFile', 'Not Available.png')
    icon_path = ICONS_DIR / icon_filename
    if not icon_path.exists():
        icon_path = ICONS_DIR / "Not Available.png"
    wxPhrase = icon_file.get("textModifier", icon_fallback_phrase)
    icon = Image.open(icon_path).convert("RGBA")

    tz_name = data["location"]["timeZone"]
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = ZoneInfo("UTC")

    now = datetime.datetime.now(tz)

    time_str = now.strftime("%I:%M").lstrip("0")
    temp_font = ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Medium Condensed.otf"), 56)
    temp_value = data.get("temperature")
    temp_text = "--" if temp_value is None else f"{temp_value}"
    cond_font = ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 20)

    if len(wxPhrase) > 15:
        words = wxPhrase.split()
        split_index = len(words) // 2
        while split_index < len(words) - 1 and len(" ".join(words[split_index:])) < 5:
            split_index -= 1
        wxPhrase = " ".join(words[:split_index]) + "\n" + " ".join(words[split_index:])

    bbox = cond_font.getbbox(wxPhrase)
    text_height = bbox[3] - bbox[1]
    center_y = 250
    start_y = math.floor(center_y - (text_height / 2))

    icon = icon.resize((120, 120), Image.LANCZOS)
    icon_x = 430
    icon_y = 112
    icon_center_x = icon_x + icon.width // 2
    background.paste(icon, (icon_x, icon_y), icon)

    draw_condensed_text_with_shadow(draw, background, (icon_center_x, start_y), wxPhrase, cond_font, istarWhite, condense_factor=1, align="center")
    draw_condensed_text_with_shadow(draw, background, (icon_center_x, 328), temp_text, temp_font, istarWhite, condense_factor=1, align="center")
    draw_condensed_text_with_shadow(draw, background, (70, 90), str(data["location"]["city"]), ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 20), istarWhite, condense_factor=1.1)

    pressure_val = data.get("pressure")
    pressure_text = f"{pressure_val}" if pressure_val is not None else "--"
    gusts = data["wind"].get("gust")
    gust_text = "None" if not gusts else f"{gusts} mph"
    left_values = [
        f"{data['humidity']}%",
        pressure_text,
        f"{data['wind']['direction']} {data['wind']['speed']}",
        gust_text,
    ]

    value_font = ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 26)
    left_panel_right_edge = int(background.width * 0.59) - 15
    value_offsets = [
        int(background.height * 0.347),
        int(background.height * (496 / 1080)),
        int(background.height * 0.57),
        int(background.height * 0.678),
    ]

    for value_text, anchor_y in zip(left_values, value_offsets):
        bbox = value_font.getbbox(value_text)
        text_height = bbox[3] - bbox[1]
        value_y = anchor_y - (text_height // 2) + 10
        draw_condensed_text_with_shadow(
            draw,
            background,
            (left_panel_right_edge, value_y),
            value_text,
            value_font,
            valueWhite,
            condense_factor=.98,
            align="right",
        )

    #draw_condensed_text_with_shadow(draw, background, (82, 338), "INCHES", font_med, istarBlue, condense_factor=1)

    #draw_condensed_text_with_shadow(draw, background, (82, 300), f"Wind: {data['wind']['direction']}   {data['wind']['speed']}", font_med, istarBlue, condense_factor=1)
    #draw_condensed_text_with_shadow(draw, background, (82, 338), gust_text, font_med, istarBlue, condense_factor=1)

    draw_condensed_text_with_shadow(draw, background, (48, 426), scroll, ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 24), istarWhite, condense_factor=1)

    small_font = ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Regular.otf"), 30)
    #draw_condensed_text_with_shadow(draw, background, (430, 60), date_str, small_font, istarWhite, condense_factor=1)

    return background

try:
    cli_args = parse_cli_args(sys.argv)
except (ValueError, FileNotFoundError, RuntimeError) as cli_error:
    print(str(cli_error), file=sys.stderr)
    sys.exit(1)

data = fetch_weather_data(cli_args["location"])

image = render_conditions_image(
    data,
    cli_args["scroll_text"],
    cli_args["background_path"],
    cli_args["cover_path"],
    provider_logo_path=cli_args["provider_logo_path"],
)
timestamp = int(datetime.datetime.timestamp(datetime.datetime.now()))

output_dir = Path(cli_args["output_dir"])
output_dir.mkdir(parents=True, exist_ok=True)

filename_prefix = cli_args["headend_id"] or cli_args["location"]
filename = output_dir / f"{filename_prefix}-cc-{timestamp}.png"

target_size = (720, 480)
if str(cli_args["resolution"]).strip() == "4:3":
    target_size = (640, 480)

image.resize(target_size, Image.LANCZOS).save(str(filename), "PNG")

print(str(filename))