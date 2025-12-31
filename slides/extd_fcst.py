from PIL import Image, ImageDraw, ImageFont, ImageColor
import datetime
import math
import requests
import yaml
from pathlib import Path
from zoneinfo import ZoneInfo

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "wxscanxl" / "font"
MAX_LOGO_SIZE = (184, 78)

def font_path(filename: str) -> str:
    return str(FONTS_DIR / filename)

icon_lookup = {
 400: {'iconFile': 'Ts.png', 'textModifier': 'Thunderstorm'},
 401: {'iconFile': 'Ts.png', 'textModifier': 'Light Rain with Thunder'},
 402: {'iconFile': 'Ts.png', 'textModifier': 'Heavy Thunderstorm'},
 422: {'iconFile': 'Ts.png', 'textModifier': 'Thunderstorm'},
 429: {'iconFile': 'Ts.png', 'textModifier': 'Thunderstorm'},
 470: {'iconFile': 'Ts.png', 'textModifier': 'Thunderstorm / Windy / Fog'},
 471: {'iconFile': 'Ts.png', 'textModifier': 'Light Rain with Thunder'},
 472: {'iconFile': 'Ts.png', 'textModifier': 'Heavy Thunderstorm / Fog'},
 480: {'iconFile': 'Ts.png', 'textModifier': 'Thunderstorm / Fog'},
 481: {'iconFile': 'Ts.png', 'textModifier': 'Light Rain with Thunder'},
 482: {'iconFile': 'Ts.png', 'textModifier': 'Heavy Thunderstorm / Fog'},
 490: {'iconFile': 'Ts.png', 'textModifier': 'Thunderstorm / Windy'},
 491: {'iconFile': 'Ts.png', 'textModifier': 'Light Rain with Thunder'},
 492: {'iconFile': 'Ts.png', 'textModifier': 'Heavy Thunderstorm / Windy'},
 500: {'iconFile': 'RaSn.png', 'textModifier': 'Rain and Snow'},
 570: {'iconFile': 'RaSn.png', 'textModifier': 'Rain and Snow / Windy / Fog'},
 580: {'iconFile': 'RaSn.png', 'textModifier': 'Rain and Snow / Fog'},
 590: {'iconFile': 'RaSn.png', 'textModifier': 'Rain and Snow / Windy'},
 600: {'iconFile': 'RaSlt.png', 'textModifier': 'Rain and Sleet'},
 610: {'iconFile': 'SltFrzRa.png', 'textModifier': 'Sleet and Freezing Rain'},
 640: {'iconFile': 'SltFrzRa.png',
       'textModifier': 'Sleet / Freezing Rain / Windy'},
 650: {'iconFile': 'RaSlt.png', 'textModifier': 'Rain and Sleet / Windy / Fog'},
 660: {'iconFile': 'SltFrzRa.png',
       'textModifier': 'Sleet / Freezing Rain / Fog'},
 670: {'iconFile': 'RaSlt.png', 'textModifier': 'Rain and Sleet / Fog'},
 680: {'iconFile': 'SltFrzRa.png',
       'textModifier': 'Sleet / Freezing Rain / Windy'},
 690: {'iconFile': 'RaSlt.png', 'textModifier': 'Rain and Sleet / Windy'},
 700: {'iconFile': 'SnSlt.png', 'textModifier': 'Snow and Sleet'},
 701: {'iconFile': 'LtSnSlt.png', 'textModifier': 'Light Snow and Sleet'},
 705: {'iconFile': 'SnSlt.png', 'textModifier': 'Snow and Sleet / Windy'},
 706: {'iconFile': 'LtSnSlt.png',
       'textModifier': 'Light Snow and Sleet / Windy'},
 710: {'iconFile': 'SnFrzRa.png', 'textModifier': 'Snow/ Freezing Rain'},
 711: {'iconFile': 'LtSnFrzRa.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 715: {'iconFile': 'SnFrzRa.png', 'textModifier': 'Snow/ Freezing Rain/ Windy'},
 716: {'iconFile': 'LtSnFrzRa.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 720: {'iconFile': 'Mix.png', 'textModifier': 'Wintry Mix'},
 725: {'iconFile': 'Mix.png', 'textModifier': 'Wintry Mix/ Windy'},
 730: {'iconFile': 'TsMix.png', 'textModifier': 'Thunder/ Wintry Mix'},
 735: {'iconFile': 'TsMix.png', 'textModifier': 'Thunder/ Wintry Mix/ Windy'},
 750: {'iconFile': 'SnSlt.png', 'textModifier': 'Snow and Sleet/ Fog'},
 751: {'iconFile': 'LtSnSlt.png', 'textModifier': 'Light Snow and Sleet/ Fog'},
 755: {'iconFile': 'SnSlt.png', 'textModifier': 'Snow and Sleet/ Windy/ Fog'},
 756: {'iconFile': 'LtSnSlt.png', 'textModifier': 'Light Snow and Sleet/ Fog'},
 760: {'iconFile': 'SnFrzRa.png', 'textModifier': 'Snow/ Freezing Rain/ Fog'},
 761: {'iconFile': 'LtSnFrzRa.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 765: {'iconFile': 'SnFrzRa.png', 'textModifier': 'Snow/ Freezing Rain/ Windy'},
 766: {'iconFile': 'LtSnFrzRa.png',
       'textModifier': 'Light Snow/ Freezing Rain'},
 770: {'iconFile': 'Mix.png', 'textModifier': 'Wintry Mix/ Fog'},
 775: {'iconFile': 'Mix.png', 'textModifier': 'Wintry Mix/ Windy/ Fog'},
 780: {'iconFile': 'TsMix.png', 'textModifier': 'Thunder/ Wintry Mix/ Fog'},
 785: {'iconFile': 'TsMix.png', 'textModifier': 'Thunder/ Wintry Mix/ Windy'},
 800: {'iconFile': 'FrzDrz.png', 'textModifier': 'Freezing Drizzle'},
 801: {'iconFile': 'FrzDrz.png', 'textModifier': 'Light Freezing Drizzle'},
 802: {'iconFile': 'FrzDrz.png', 'textModifier': 'Heavy Freezing Drizzle'},
 810: {'iconFile': 'FrzDrz.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 815: {'iconFile': 'FrzDrz.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 820: {'iconFile': 'FrzDrz.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 825: {'iconFile': 'FrzDrz.png', 'textModifier': 'Drizzle/ Freezing Drizzle'},
 870: {'iconFile': 'FrzDrz.png', 'textModifier': 'Freezing Drizzle/ Fog'},
 871: {'iconFile': 'FrzDrz.png', 'textModifier': 'Light Freezing Drizzle/ Fog'},
 872: {'iconFile': 'FrzDrz.png', 'textModifier': 'Heavy Freezing Drizzle/ Fog'},
 880: {'iconFile': 'FrzDrz.png',
       'textModifier': 'Freezing Drizzle/ Windy/ Fog'},
 881: {'iconFile': 'FrzDrz.png', 'textModifier': 'Light Freezing Drizzle/ Fog'},
 882: {'iconFile': 'FrzDrz.png', 'textModifier': 'Heavy Freezing Drizzle/ Fog'},
 890: {'iconFile': 'FrzDrz.png', 'textModifier': 'Freezing Drizzle/ Windy'},
 891: {'iconFile': 'FrzDrz.png', 'textModifier': 'Light Freezing Drizzle'},
 892: {'iconFile': 'FrzDrz.png', 'textModifier': 'Heavy Freezing Drizzle'},
 900: {'iconFile': 'Drz.png', 'textModifier': 'Drizzle'},
 901: {'iconFile': 'Drz.png', 'textModifier': 'Light Drizzle'},
 902: {'iconFile': 'Drz.png', 'textModifier': 'Heavy Drizzle'},
 910: {'iconFile': 'DrzFog.png', 'textModifier': 'Drizzle and Fog'},
 980: {'iconFile': 'DrzFog.png', 'textModifier': 'Drizzle and Fog/ Windy'},
 990: {'iconFile': 'Drz.png', 'textModifier': 'Drizzle/Windy'},
 991: {'iconFile': 'Drz.png', 'textModifier': 'Light Drizzle/ Windy'},
 992: {'iconFile': 'Drz.png', 'textModifier': 'Heavy Drizzle/ Windy'},
 1000: {'iconFile': 'FrzRa.png', 'textModifier': 'Freezing Rain'},
 1001: {'iconFile': 'FrzRa.png', 'textModifier': 'Light Freezing Rain'},
 1002: {'iconFile': 'FrzRa.png', 'textModifier': 'Heavy Freezing Rain'},
 1010: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Rain/ Freezing Rain'},
 1040: {'iconFile': 'RaFrzRa.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1050: {'iconFile': 'RaFrzRa.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1060: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Rain/ Freezing Rain/ Fog'},
 1070: {'iconFile': 'FrzRa.png', 'textModifier': 'Freezing Rain/ Fog'},
 1071: {'iconFile': 'FrzRa.png', 'textModifier': 'Light Freezing Rain/ Fog'},
 1072: {'iconFile': 'FrzRa.png', 'textModifier': 'Heavy Freezing Rain/ Fog'},
 1080: {'iconFile': 'FrzRa.png', 'textModifier': 'Freezing Rain/ Windy/ Fog'},
 1081: {'iconFile': 'FrzRa.png', 'textModifier': 'Light Freezing Rain/ Fog'},
 1082: {'iconFile': 'FrzRa.png', 'textModifier': 'Heavy Freezing Rain/ Fog'},
 1090: {'iconFile': 'FrzRa.png', 'textModifier': 'Freezing Rain/ Windy'},
 1091: {'iconFile': 'FrzRa.png', 'textModifier': 'Light Freezing Rain/ Windy'},
 1092: {'iconFile': 'FrzRa.png', 'textModifier': 'Heavy Freezing Rain/ Windy'},
 1100: {'iconFile': 'LtRa.png', 'textModifier': 'Rain Shower'},
 1101: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain Shower'},
 1102: {'iconFile': 'Ra.png', 'textModifier': 'Heavy Rain Shower'},
 1170: {'iconFile': 'LtRa.png', 'textModifier': 'Rain Shower/ Windy/ Fog'},
 1171: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain Shower/ Windy'},
 1172: {'iconFile': 'WndRa.png', 'textModifier': 'Heavy Rain Shower/ Windy'},
 1180: {'iconFile': 'LtRa.png', 'textModifier': 'Rain Shower/ Fog'},
 1181: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain Shower/ Fog'},
 1182: {'iconFile': 'Ra.png', 'textModifier': 'Heavy Rain Shower/ Fog'},
 1190: {'iconFile': 'LtRa.png', 'textModifier': 'Rain Shower/ Windy'},
 1191: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain Shower/ Windy'},
 1192: {'iconFile': 'WndRa.png', 'textModifier': 'Heavy Rain Shower/ Windy'},
 1200: {'iconFile': 'Ra.png', 'textModifier': 'Rain'},
 1201: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain'},
 1202: {'iconFile': 'HvyRa.png', 'textModifier': 'Heavy Rain'},
 1210: {'iconFile': 'SltFrzRa.png', 'textModifier': 'Freezing Rain/ Sleet'},
 1211: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1212: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1215: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Freezing Rain/ Sleet/ Fog'},
 1216: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1217: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1220: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Freezing Rain/ Sleet/ Windy'},
 1221: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1222: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1225: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Freezing Rain/ Sleet/ Windy'},
 1226: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Light Freezing Rain/ Sleet'},
 1227: {'iconFile': 'SltFrzRa.png',
        'textModifier': 'Heavy Freezing Rain/ Sleet'},
 1230: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Rain/ Freezing Rain'},
 1231: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1232: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1235: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Rain/ Freezing Rain/ Fog'},
 1236: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1237: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1240: {'iconFile': 'RaFrzRa.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1241: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1242: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1245: {'iconFile': 'RaFrzRa.png',
        'textModifier': 'Rain/ Freezing Rain/ Windy'},
 1246: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Light Rain/ Freezing Rain'},
 1247: {'iconFile': 'RaFrzRa.png', 'textModifier': 'Heavy Rain/ Freezing Rain'},
 1270: {'iconFile': 'WndRa.png', 'textModifier': 'Rain/Windy/Fog'},
 1271: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain/ Windy/ Fog'},
 1272: {'iconFile': 'WndRa.png', 'textModifier': 'Heavy Rain/ Windy/ Fog'},
 1280: {'iconFile': 'Ra.png', 'textModifier': 'Rain/Fog'},
 1281: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain/Fog'},
 1282: {'iconFile': 'HvyRa.png', 'textModifier': 'Heavy Rain/Fog'},
 1290: {'iconFile': 'WndRa.png', 'textModifier': 'Rain/Windy'},
 1291: {'iconFile': 'LtRa.png', 'textModifier': 'Light Rain/Windy'},
 1292: {'iconFile': 'WndRa.png', 'textModifier': 'Heavy Rain/ Windy'},
 1310: {'iconFile': 'SnFl.png', 'textModifier': 'Snow Grains'},
 1311: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Grains'},
 1312: {'iconFile': 'LtSn.png', 'textModifier': 'Heavy Snow Grains'},
 1370: {'iconFile': 'SnFl.png', 'textModifier': 'Snow Grains/ Windy/ Fog'},
 1371: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Grains/ Windy'},
 1372: {'iconFile': 'LtSn.png', 'textModifier': 'Heavy Snow Grains/ Windy'},
 1380: {'iconFile': 'SnFl.png', 'textModifier': 'Snow Grains/Fog'},
 1381: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Grains/ Fog'},
 1382: {'iconFile': 'LtSn.png', 'textModifier': 'Heavy Snow Grains/ Fog'},
 1390: {'iconFile': 'SnFl.png', 'textModifier': 'Snow Grains/ Windy'},
 1391: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Grains/ Windy'},
 1392: {'iconFile': 'LtSn.png', 'textModifier': 'Heavy Snow Grains/ Windy'},
 1400: {'iconFile': 'LtSn.png', 'textModifier': 'Snow Shower'},
 1401: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Shower'},
 1402: {'iconFile': 'Sn.png', 'textModifier': 'Heavy Snow Shower'},
 1470: {'iconFile': 'LtSn.png', 'textModifier': 'Snow Shower/ Windy/ Fog'},
 1471: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Shower/ Windy'},
 1472: {'iconFile': 'WndSn.png', 'textModifier': 'Heavy Snow Shower/ Windy'},
 1480: {'iconFile': 'LtSn.png', 'textModifier': 'Snow Shower/ Fog'},
 1481: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Shower/ Fog'},
 1482: {'iconFile': 'Sn.png', 'textModifier': 'Heavy Snow Shower/ Fog'},
 1490: {'iconFile': 'LtSn.png', 'textModifier': 'Snow Shower/ Windy'},
 1491: {'iconFile': 'SnFl.png', 'textModifier': 'Light Snow Shower/ Windy'},
 1492: {'iconFile': 'WndSn.png', 'textModifier': 'Heavy Snow Shower/ Windy'},
 1500: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow'},
 1501: {'iconFile': 'BlowSn.png', 'textModifier': 'Drifting Snow'},
 1509: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow Nearby'},
 1570: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow/ Windy/ Fog'},
 1571: {'iconFile': 'BlowSn.png', 'textModifier': 'Drifting Snow/ Windy/ Fog'},
 1579: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow Nearby/ Windy'},
 1580: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow/ Fog'},
 1581: {'iconFile': 'BlowSn.png', 'textModifier': 'Drifting Snow/ Fog'},
 1589: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow Nearby/ Fog'},
 1590: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow/ Windy'},
 1591: {'iconFile': 'BlowSn.png', 'textModifier': 'Drifting Snow/ Windy'},
 1599: {'iconFile': 'BlowSn.png', 'textModifier': 'Blowing Snow Nearby/ Windy'},
 1600: {'iconFile': 'Sn.png', 'textModifier': 'Snow'},
 1601: {'iconFile': 'LtSn.png', 'textModifier': 'Light Snow'},
 1602: {'iconFile': 'HvySn.png', 'textModifier': 'Heavy Snow'},
 1630: {'iconFile': 'TsSn.png', 'textModifier': 'Snow and Thunder/ Windy/ Fog'},
 1631: {'iconFile': 'TsSn.png', 'textModifier': 'Light Snow with Thunder'},
 1632: {'iconFile': 'TsSn.png', 'textModifier': 'Heavy Snow with Thunder'},
 1640: {'iconFile': 'TsSn.png', 'textModifier': 'Snow and Thunder'},
 1641: {'iconFile': 'TsSn.png', 'textModifier': 'Light Snow with Thunder'},
 1642: {'iconFile': 'TsSn.png', 'textModifier': 'Heavy Snow with Thunder'},
 1650: {'iconFile': 'TsSn.png', 'textModifier': 'Snow and Thunder/ Windy'},
 1651: {'iconFile': 'TsSn.png', 'textModifier': 'Light Snow with Thunder'},
 1652: {'iconFile': 'TsSn.png', 'textModifier': 'Heavy Snow with Thunder'},
 1660: {'iconFile': 'TsSn.png', 'textModifier': 'Snow and Thunder/ Fog'},
 1661: {'iconFile': 'TsSn.png', 'textModifier': 'Light Snow with Thunder'},
 1662: {'iconFile': 'TsSn.png', 'textModifier': 'Heavy Snow with Thunder'},
 1670: {'iconFile': 'Sn.png', 'textModifier': 'Snow/Fog'},
 1671: {'iconFile': 'LtSn.png', 'textModifier': 'Light Snow/Fog'},
 1672: {'iconFile': 'HvySn.png', 'textModifier': 'Heavy Snow/Fog'},
 1680: {'iconFile': 'WndSn.png', 'textModifier': 'Snow/Windy/Fog'},
 1681: {'iconFile': 'LtSn.png', 'textModifier': 'Light Snow/ Windy/ Fog'},
 1682: {'iconFile': 'WndSn.png', 'textModifier': 'Heavy Snow/ Windy/ Fog'},
 1690: {'iconFile': 'WndSn.png', 'textModifier': 'Snow/Windy'},
 1691: {'iconFile': 'LtSn.png', 'textModifier': 'Light Snow/ Windy'},
 1692: {'iconFile': 'WndSn.png', 'textModifier': 'Heavy Snow/ Windy'},
 1700: {'iconFile': 'Ts.png', 'textModifier': 'Hail'},
 1701: {'iconFile': 'Ts.png', 'textModifier': 'Small Hail'},
 1730: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Hail/ Windy'},
 1731: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Small Hail'},
 1740: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Hail'},
 1741: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Small Hail'},
 1750: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Hail/ Windy/ Fog'},
 1751: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Small Hail/ Fog'},
 1760: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Hail/ Fog'},
 1761: {'iconFile': 'Ts.png', 'textModifier': 'Thunder and Small Hail/ Fog'},
 1770: {'iconFile': 'Ts.png', 'textModifier': 'Hail/Fog'},
 1771: {'iconFile': 'Ts.png', 'textModifier': 'Small Hail/Fog'},
 1780: {'iconFile': 'Ts.png', 'textModifier': 'Hail/Windy/Fog'},
 1781: {'iconFile': 'Ts.png', 'textModifier': 'Small Hail/ Windy/ Fog'},
 1790: {'iconFile': 'Ts.png', 'textModifier': 'Hail/Windy'},
 1791: {'iconFile': 'Ts.png', 'textModifier': 'Small Hail/Windy'},
 1800: {'iconFile': 'Slt.png', 'textModifier': 'Sleet'},
 1801: {'iconFile': 'Slt.png', 'textModifier': 'Light Sleet'},
 1802: {'iconFile': 'Slt.png', 'textModifier': 'Heavy Sleet'},
 1810: {'iconFile': 'Slt.png', 'textModifier': 'Snow Pellets'},
 1811: {'iconFile': 'TsSlt.png', 'textModifier': 'Thunder and Snow Pellets'},
 1816: {'iconFile': 'TsSlt.png', 'textModifier': 'Thunder and Snow Pellets'},
 1821: {'iconFile': 'TsSlt.png', 'textModifier': 'Thunder and Snow Pellets'},
 1826: {'iconFile': 'TsSlt.png', 'textModifier': 'Thunder and Snow Pellets'},
 1830: {'iconFile': 'TsSlt.png', 'textModifier': 'Sleet and Thunder/ Fog'},
 1831: {'iconFile': 'TsSlt.png', 'textModifier': 'Light Sleet and Thunder'},
 1832: {'iconFile': 'TsSlt.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1840: {'iconFile': 'TsSlt.png', 'textModifier': 'Sleet and Thunder'},
 1841: {'iconFile': 'TsSlt.png', 'textModifier': 'Light Sleet and Thunder'},
 1842: {'iconFile': 'TsSlt.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1850: {'iconFile': 'Slt.png', 'textModifier': 'Sleet/Fog'},
 1851: {'iconFile': 'Slt.png', 'textModifier': 'Light Sleet/Fog'},
 1852: {'iconFile': 'Slt.png', 'textModifier': 'Heavy Sleet/Fog'},
 1860: {'iconFile': 'Slt.png', 'textModifier': 'Snow Pellets/ Fog'},
 1861: {'iconFile': 'Slt.png', 'textModifier': 'Snow Pellets/ Windy/ Fog'},
 1870: {'iconFile': 'Slt.png', 'textModifier': 'Snow Pellets/ Windy'},
 1880: {'iconFile': 'TsSlt.png', 'textModifier': 'Sleet and Thunder/ Windy'},
 1881: {'iconFile': 'TsSlt.png', 'textModifier': 'Light Sleet and Thunder'},
 1882: {'iconFile': 'TsSlt.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1885: {'iconFile': 'TsSlt.png', 'textModifier': 'Sleet and Thunder/ Windy'},
 1886: {'iconFile': 'TsSlt.png', 'textModifier': 'Light Sleet and Thunder'},
 1887: {'iconFile': 'TsSlt.png', 'textModifier': 'Heavy Sleet and Thunder'},
 1890: {'iconFile': 'Slt.png', 'textModifier': 'Sleet/Windy'},
 1891: {'iconFile': 'Slt.png', 'textModifier': 'Light Sleet/Windy'},
 1892: {'iconFile': 'Slt.png', 'textModifier': 'Heavy Sleet/ Windy'},
 1895: {'iconFile': 'Slt.png', 'textModifier': 'Sleet/Windy/Fog'},
 1896: {'iconFile': 'Slt.png', 'textModifier': 'Light Sleet/ Windy/ Fog'},
 1897: {'iconFile': 'Slt.png', 'textModifier': 'Heavy Sleet/ Windy/ Fog'},
 1900: {'iconFile': 'Dust.png', 'textModifier': 'Widespread Dust'},
 1901: {'iconFile': 'Dust.png', 'textModifier': 'Low Drifting Dust'},
 1902: {'iconFile': 'Dust.png', 'textModifier': 'Blowing Dust'},
 1910: {'iconFile': 'Dust.png', 'textModifier': 'Sand'},
 1911: {'iconFile': 'Dust.png', 'textModifier': 'Low Drifting Sand'},
 1912: {'iconFile': 'Dust.png', 'textModifier': 'Blowing Sand'},
 1919: {'iconFile': 'Dust.png', 'textModifier': 'Blowing Sand Nearby'},
 1920: {'iconFile': 'Dust.png', 'textModifier': 'Sandstorm'},
 1922: {'iconFile': 'Dust.png', 'textModifier': 'Heavy Sandstorm'},
 1929: {'iconFile': 'Dust.png', 'textModifier': 'Sandstorm in the Vicinity'},
 1930: {'iconFile': 'Dust.png', 'textModifier': 'Volcanic Ash'},
 1931: {'iconFile': 'Dust.png', 'textModifier': 'Duststorm'},
 1932: {'iconFile': 'Dust.png', 'textModifier': 'Heavy Duststorm'},
 1939: {'iconFile': 'Dust.png', 'textModifier': 'Duststorm in the Vicinity'},
 1960: {'iconFile': 'Dust.png', 'textModifier': 'Volcanic Ash/ Windy'},
 1961: {'iconFile': 'Dust.png', 'textModifier': 'Duststorm/Windy'},
 1962: {'iconFile': 'Dust.png', 'textModifier': 'Heavy Duststorm/ Windy'},
 1969: {'iconFile': 'Wnd.png', 'textModifier': 'Duststorm in the Vicinity'},
 1970: {'iconFile': 'Dust.png', 'textModifier': 'Sandstorm/Windy'},
 1972: {'iconFile': 'Dust.png', 'textModifier': 'Heavy Sandstorm/ Windy'},
 1979: {'iconFile': 'Wnd.png', 'textModifier': 'Sandstorm in the Vicinity'},
 1980: {'iconFile': 'Dust.png', 'textModifier': 'Sand/Windy'},
 1981: {'iconFile': 'Dust.png', 'textModifier': 'Low Drifting Sand/ Windy'},
 1982: {'iconFile': 'Dust.png', 'textModifier': 'Blowing Sand/ Windy'},
 1989: {'iconFile': 'Wnd.png', 'textModifier': 'Blowing Sand Nearby/ Windy'},
 1990: {'iconFile': 'Dust.png', 'textModifier': 'Widespread Dust/ Windy'},
 1991: {'iconFile': 'Dust.png', 'textModifier': 'Low Drifting Dust/ Windy'},
 1992: {'iconFile': 'Dust.png', 'textModifier': 'Blowing Dust/ Windy'},
 2000: {'iconFile': 'Fog.png', 'textModifier': 'Fog'},
 2001: {'iconFile': 'Fog.png', 'textModifier': 'Patches of Fog'},
 2002: {'iconFile': 'Cld.png', 'textModifier': 'Mist'},
 2021: {'iconFile': 'Fog.png', 'textModifier': 'Shallow Fog'},
 2022: {'iconFile': 'Fog.png', 'textModifier': 'Partial Fog'},
 2081: {'iconFile': 'Fog.png', 'textModifier': 'Shallow Fog/ Windy'},
 2082: {'iconFile': 'Fog.png', 'textModifier': 'Partial Fog/ Windy'},
 2090: {'iconFile': 'Fog.png', 'textModifier': 'Fog/Windy'},
 2091: {'iconFile': 'Fog.png', 'textModifier': 'Patches of Fog/ Windy'},
 2092: {'iconFile': 'Wnd.png', 'textModifier': 'Mist/Windy'},
 2100: {'iconFile': 'Haze.png', 'textModifier': 'Haze'},
 2190: {'iconFile': 'Haze.png', 'textModifier': 'Haze/Windy'},
 2200: {'iconFile': 'Smoke.png', 'textModifier': 'Smoke'},
 2290: {'iconFile': 'Smoke.png', 'textModifier': 'Smoke/Windy'},
 2410: {'iconFile': 'Wnd.png', 'textModifier': 'Blowing Spray'},
 2420: {'iconFile': 'Wnd.png', 'textModifier': 'Sand/Dust Whirlwinds'},
 2429: {'iconFile': 'Wnd.png', 'textModifier': 'Sand/Dust Whirls Nearby'},
 2430: {'iconFile': 'Wnd.png', 'textModifier': 'Squalls'},
 2450: {'iconFile': 'Wnd.png', 'textModifier': 'Squalls/ Windy/ Fog'},
 2460: {'iconFile': 'Wnd.png', 'textModifier': 'Squalls/Fog'},
 2470: {'iconFile': 'Wnd.png', 'textModifier': 'Squalls/Windy'},
 2480: {'iconFile': 'Wnd.png', 'textModifier': 'Sand/ Dust Whirlwinds/ Windy'},
 2489: {'iconFile': 'Wnd.png', 'textModifier': 'Sand/Dust Whirls Nearby'},
 2490: {'iconFile': 'Wnd.png', 'textModifier': 'Blowing Spray/ Windy'},
 2510: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals'},
 2570: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals/ Windy/ Fog'},
 2580: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals/Fog'},
 2590: {'iconFile': 'Frigid.png', 'textModifier': 'Ice Crystals/ Windy'},
 2600: {'iconFile': 'Cld.png', 'textModifier': 'Cloudy'},
 2680: {'iconFile': 'Cld.png', 'textModifier': 'Showers in the Vicinity'},
 2681: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2685: {'iconFile': 'CldWnd.png', 'textModifier': 'Showers in the Vicinity'},
 2686: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2690: {'iconFile': 'CldWnd.png', 'textModifier': 'Cloudy/Windy'},
 2700: {'iconFile': 'NMc.png', 'textModifier': 'Mostly Cloudy'},
 2780: {'iconFile': 'NMc.png', 'textModifier': 'Showers in the Vicinity'},
 2781: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2785: {'iconFile': 'CldWnd.png', 'textModifier': 'Showers in the Vicinity'},
 2786: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2790: {'iconFile': 'CldWnd.png', 'textModifier': 'Mostly Cloudy/ Windy'},
 2800: {'iconFile': 'DMc.png', 'textModifier': 'Mostly Cloudy'},
 2880: {'iconFile': 'DMc.png', 'textModifier': 'Showers in the Vicinity'},
 2881: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2885: {'iconFile': 'CldWnd.png', 'textModifier': 'Showers in the Vicinity'},
 2886: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2890: {'iconFile': 'CldWnd.png', 'textModifier': 'Mostly Cloudy/ Windy'},
 2900: {'iconFile': 'NPc.png', 'textModifier': 'Partly Cloudy'},
 2980: {'iconFile': 'NPc.png', 'textModifier': 'Showers in the Vicinity'},
 2981: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2985: {'iconFile': 'NPcWnd.png', 'textModifier': 'Showers in the Vicinity'},
 2986: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 2990: {'iconFile': 'NPcWnd.png', 'textModifier': 'Partly Cloudy/ Windy'},
 3000: {'iconFile': 'DPc.png', 'textModifier': 'Partly Cloudy'},
 3080: {'iconFile': 'DPc.png', 'textModifier': 'Showers in the Vicinity'},
 3081: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3085: {'iconFile': 'PcWnd.png', 'textModifier': 'Showers in the Vicinity'},
 3086: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3090: {'iconFile': 'PcWnd.png', 'textModifier': 'Partly Cloudy/ Windy'},
 3100: {'iconFile': 'NClr.png', 'textModifier': 'Clear'},
 3180: {'iconFile': 'NClr.png', 'textModifier': 'Showers in the Vicinity'},
 3181: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3185: {'iconFile': 'NClrWnd.png', 'textModifier': 'Showers in the Vicinity'},
 3186: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3190: {'iconFile': 'NClrWnd.png', 'textModifier': 'Clear/Windy'},
 3200: {'iconFile': 'Sun.png', 'textModifier': 'Sunny'},
 3280: {'iconFile': 'Sun.png', 'textModifier': 'Showers in the Vicinity'},
 3281: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3285: {'iconFile': 'SunWnd.png', 'textModifier': 'Showers in the Vicinity'},
 3286: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3290: {'iconFile': 'SunWnd.png', 'textModifier': 'Sunny/Windy'},
 3300: {'iconFile': 'NClrB12.png', 'textModifier': 'Fair'},
 3380: {'iconFile': 'NClrB12.png', 'textModifier': 'Showers in the Vicinity'},
 3381: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3385: {'iconFile': 'NPcWnd.png', 'textModifier': 'Showers in the Vicinity'},
 3386: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3390: {'iconFile': 'NClrWnd.png', 'textModifier': 'Fair/Windy'},
 3400: {'iconFile': 'DClrB12.png', 'textModifier': 'Fair'},
 3480: {'iconFile': 'DClrB12.png', 'textModifier': 'Showers in the Vicinity'},
 3481: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3485: {'iconFile': 'PcWnd.png', 'textModifier': 'Showers in the Vicinity'},
 3486: {'iconFile': 'Fog.png', 'textModifier': 'Showers in the Vicinity'},
 3490: {'iconFile': 'SunWnd.png', 'textModifier': 'Fair/Windy'},
 3540: {'iconFile': 'Thun.png', 'textModifier': 'Thunder'},
 3549: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 3570: {'iconFile': 'Thun.png', 'textModifier': 'Thunder/ Windy/ Fog'},
 3579: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 3580: {'iconFile': 'Thun.png', 'textModifier': 'Thunder/Fog'},
 3589: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 3590: {'iconFile': 'Thun.png', 'textModifier': 'Thunder/Windy'},
 3599: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 3840: {'iconFile': 'Thun.png', 'textModifier': 'Thunder'},
 3849: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 3870: {'iconFile': 'Thun.png', 'textModifier': 'Thunder/ Windy/ Fog'},
 3879: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 3880: {'iconFile': 'Thun.png', 'textModifier': 'Thunder/Fog'},
 3889: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 3890: {'iconFile': 'Thun.png', 'textModifier': 'Thunder/Windy'},
 3899: {'iconFile': 'Thun.png', 'textModifier': 'Thunder in the Vicinity'},
 4400: {'iconFile': 'Cld.png', 'textModifier': 'Unknown Precipitation'},
 4470: {'iconFile': 'Fog.png', 'textModifier': 'Unknown Precipitation/ Fog'},
 4480: {'iconFile': 'Wnd.png', 'textModifier': 'Unknown Precipitation'},
 4490: {'iconFile': 'Fog.png', 'textModifier': 'Unknown Precipitation/ Fog'},
 6803: {'iconFile': 'LtSn.png', 'textModifier': 'AM Snow'},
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
    temp_img = create_text_image_with_outline(text, font, fill, outline_fill, outline_width, condense_factor, shadow)

    if align == "right":
        x = x - temp_img.width
    elif align == "center":
        x = x - temp_img.width // 2

    base_image.alpha_composite(temp_img, (x, y))

def fetch_weather_data(location="55433"):
    url = f"https://rnwtr.minnwx.com/api/weather/daily?apiKey=ffceedd2d76153109a6648d57eccd1bd&location={location}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

def generate_weather_image(location, provider_logo_file, background_file, width=720, height=480, headend_id=000000, config_path=None):
    """
    Generate a weather conditions image.
    
    Args:
        location: Location identifier (zip code or city name)
        provider_logo_file: Path to provider logo image (will be overlaid on top)
        background_file: Path to background image (will be behind everything)
        width: Image width (default 720)
        height: Image height (default 480)
        headend_id: Headend identifier (default 000000)
        config_path: Path to config.yaml for custom backgrounds
        output_path: Optional output path for saved image. If None, returns timestamp-based filename
    
    Returns:
        Path to saved image file
    """
    overlay_default = Path("./assets/wxscanxl/extended_cover.png")
    overlay_no_logo = Path("./assets/wxscanxl/logo-section_no/extended_cover.png")
    overlay_path = overlay_default
    istarWhite = ImageColor.getrgb("#e8e8e8")
    istarBlue = ImageColor.getrgb("#e8e8e8")
    yeller = ImageColor.getrgb("#ddc879")
    
    res = fetch_weather_data(location)
    
    config_data = None
    actual_background_file = background_file
    if config_path:
        try:
            with open(config_path, 'r') as f:
                config_data = yaml.safe_load(f) or {}

            custom_bg = config_data.get('custom_assets', {}).get('backgrounds', {}).get('cc')
            if custom_bg:
                config_dir = Path(config_path).parent
                custom_bg_path = config_dir / custom_bg
                if custom_bg_path.exists():
                    actual_background_file = str(custom_bg_path)

            output_cfg = config_data.get('output', {})
            if output_cfg.get('logo-section') is False:
                overlay_path = overlay_no_logo
        except Exception as e:
            print(f"Warning: Could not load config from {config_path}: {e}")

    background_path = Path(actual_background_file)
    background_exists = background_path.exists()
    if not background_exists:
        raise FileNotFoundError(f"Background file not found: {background_path}")

    overlay_exists = overlay_path.exists()
    if not overlay_exists:
        raise FileNotFoundError(f"Overlay file not found: {overlay_path}")

    print(f"CC background selected: {background_path} (exists={background_exists})")
    print(f"CC overlay selected: {overlay_path} (exists={overlay_exists})")

    background = Image.open(background_path).convert("RGBA")
    
    # Compose at base 640x480 (overlay grid coordinates are tuned for this size)
    base_w, base_h = 640, 480
    background = background.resize((base_w, base_h), Image.LANCZOS)
    overlay = Image.open(overlay_path).convert("RGBA")

    overlay = overlay.resize((640, 480), Image.LANCZOS)

    # Layer order: background (bottom) -> skeleton overlay (middle) -> data drawn next
    background.alpha_composite(overlay, (0, 0))
    
    draw = ImageDraw.Draw(background)
    draw_condensed_text_with_shadow(draw, background, (70, 90), str(res[0]["location"]["city"]), ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 20), istarWhite, condense_factor=1.1)
    i = 0
    for data in res:
        if i > 4 or data['day'] == 0:
            print("Not doing today")
        else:
            icon_code = data.get("iconExtended") or data.get("iconCode") or data.get("icon") or 0
            try:
                icon_code = int(str(icon_code))
            except Exception:
                icon_code = 0

            fallback_phrase = (
                data.get("wxPhraseLong")
                or data.get("wxPhraseShort")
                or data.get("wxPhrase")
                or data.get("wxPhrase", {}).get("day") if isinstance(data.get("wxPhrase"), dict) else None
                or "No Data"
            )

            icon_file = icon_lookup.get(icon_code, {'iconFile': 'BlankIcon.png', 'textModifier': fallback_phrase})
            icon_filename = icon_file.get('iconFile', 'BlankIcon.png').replace('.png', '.apng')
            icon_path = f"./assets/wxscanxl/icons/{icon_filename}"
            wxPhrase = icon_file.get("textModifier", fallback_phrase)
            icon = Image.open(icon_path).convert("RGBA")
            
            # Calculate icon position and center early since it's used for temperature positioning
            icon = icon.resize((96, 96), Image.LANCZOS)
            icon_x = 60 + (i * 105)
            icon_y = 140
            icon_center_x = icon_x + icon.width // 2
            
            tz_name = data["location"]["timeZone"]
            try:
                tz = ZoneInfo(tz_name)
            except Exception:
                tz = ZoneInfo("UTC")
            now = datetime.datetime.now(tz)
            time_str = now.strftime("%I:%M").lstrip("0")
            

            
            draw_condensed_text_with_shadow(
                draw, background, (icon_center_x - ((len(str(data['temperatureLow'])) * 8)) - 5, 328), 
                f"{data['temperatureHigh']} ", 
                ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Medium Condensed.otf"), 42), 
                yeller, condense_factor=1, align="center"
            )

            draw_condensed_text_with_shadow(
                draw, background, (icon_center_x + 15, 328), 
                f"/{data['temperatureLow']}", 
                ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Medium Condensed.otf"), 42), 
                istarBlue, condense_factor=1, align="center"
            )
            
            cond_font = ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 16)
            wxPhrase_display = wxPhrase or "No Data"
            if len(wxPhrase_display) > 15:
                words = wxPhrase_display.split()
                split_index = len(words) // 2
                while split_index < len(words) - 1 and len(" ".join(words[split_index:])) < 5:
                    split_index -= 1
                wxPhrase_display = " ".join(words[:split_index]) + "\n" + " ".join(words[split_index:])

            bbox = cond_font.getbbox(wxPhrase_display)
            text_height = bbox[3] - bbox[1]
            center_y = 250
            start_y = math.floor(center_y - (text_height / 2))
            
            draw_condensed_text_with_shadow(draw, background, (icon_center_x, start_y), wxPhrase_display.upper().replace('AM', ''), cond_font, istarBlue, condense_factor=.9, align="center")
            draw_condensed_text_with_shadow(draw, background, (icon_center_x, 130), str(data['weekday'][:3]).upper(), cond_font, istarBlue, condense_factor=1, align="center")
            
            background.paste(icon, (icon_x, icon_y), icon)
            
            
            #pressure_val = data.get("pressure")
            ##pressure_text = f"{pressure_val}" if pressure_val != None else "--"
            #gusts = data["wind"].get("gust")
            #gust_text = "None" if not gusts else f"{gusts} mph"
            
            details = [
                #("HUMIDITY  ", f"{data['humidity']}%"),
                #("PRESSURE", pressure_text),
                #("WIND", f"{data['wind']['direction']} {data['wind']['speed']}"),
                #("GUSTS", gust_text),
            ]
            
            value_font = ImageFont.truetype(font_path("Berthold Akzidenz Grotesk BE Bold.otf"), 26)
            left_panel_right_edge = int(background.width * 0.59) - 15
            value_offsets = [
                int(background.height * 0.347),
                int(background.height * (496 / 1080)),
                int(background.height * 0.57),
                int(background.height * 0.678),
            ]

            for value_text, anchor_y in zip([val for _, val in details], value_offsets):
                bbox = value_font.getbbox(value_text)
                text_height = bbox[3] - bbox[1]
                value_y = anchor_y - (text_height // 2) + 10
                draw_condensed_text_with_shadow(
                    draw,
                    background,
                    (left_panel_right_edge, value_y),
                    value_text,
                    value_font,
                    istarBlue,
                    condense_factor=.98,
                    align="right",
                )
            i = i+1
    
    provider_logo = Image.open(provider_logo_file).convert("RGBA")
    provider_logo.thumbnail(MAX_LOGO_SIZE, Image.LANCZOS)
    logo_x = background.width - provider_logo.width - 20
    logo_y = background.height - provider_logo.height - 20
    background.alpha_composite(provider_logo, (58, 402))
    
    output_path = f"./out/{headend_id}/xl_extended.png"

    import os
    if not os.path.exists(output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    background.resize((width, height), Image.LANCZOS).save(output_path, "PNG")
    return output_path

if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 4:
        location = sys.argv[1]
        provider_logo = sys.argv[2]
        background = sys.argv[3]
        headend_id = sys.argv[4]
        output = generate_weather_image(location, provider_logo, background)
        print(f"Image saved to: {output}")
    else:
        print("Usage: python script.py <location> <provider_logo_file> <background_file>")