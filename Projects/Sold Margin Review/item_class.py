"""
Accessory vs device classification for sold-review comps (added 2026-11-30).

Staff feedback on the 11/28 sold review: a Switch 2 screen protector ($17), a Switch 2 hard
case ($25) and a PowerA Switch 2 controller ($22) were each flagged "under typical price"
against $285-$380, because Bravo files the accessories under the console's own category
("Nintendo Switch 2 Handheld") and the comp pool was the console's. Fix: comps are split by
class. An accessory is compared only with accessories (same brand/category), a device only
with devices. Symmetric on purpose, so consoles are no longer dragged down by $7 accessories
either. "W/ CASE", "WITH CONTROLLER" etc. describe what came WITH a device and are ignored.
"""
import re

_WITH_RE = re.compile(r'(?:\s|^)(?:W/|W\\|WITH|INCL\.?|INCLUDES?|\+)(?:\s|$).*$', re.I)
_WITH_GLUED_RE = re.compile(r'\sW/\S.*$', re.I)

ACCESSORY_RE = re.compile(
    r'\b(?:CASE|SCREEN\s*PRO|SCREENPRO|SCREEN\s*PROTECTORS?|PROTECTORS?|TEMPERED\s*GLASS|'
    r'CONTROLLERS?|JOY-?\s?CONS?|GAMEPAD|CHARG(?:ER|ERS|ING)|CABLES?|DOCK|GRIPS?|SKINS?|'
    r'STRAP|ADAPTERS?|ADAPTOR|MOUNT|POUCH|SLEEVE|COVER|HEADSET|STYLUS|AMIIBO|'
    r'POWER\s*A|POWERA|PDP|HORI)\b', re.I)

# Never reclassify these: firearms are valued by their own engine, metals by melt.
_SKIP_RE = re.compile(r'\b(?:PISTOL|REVOLVER|RIFLE|SHOTGUN|FIREARM|HANDGUN|GOLD|SILVER|'
                      r'14K|10K|18K|STERLING|925|PLATINUM|BULLION|COIN)\b', re.I)


def is_accessory(desc: str, category: str = "", extra: str = "") -> bool:
    d = (desc or "").upper()
    if _SKIP_RE.search(d) or _SKIP_RE.search(category or ""):
        return False
    d = _WITH_GLUED_RE.sub("", _WITH_RE.sub("", d))
    x = _WITH_GLUED_RE.sub("", _WITH_RE.sub("", (extra or "").upper()))
    return bool(ACCESSORY_RE.search(d) or (x and ACCESSORY_RE.search(x)))


def cls_prefix(desc: str, category: str = "", extra: str = "") -> str:
    """Key prefix used by the comp indexes: 'ACC|' for accessories, '' for devices."""
    return "ACC|" if is_accessory(desc, category, extra) else ""
