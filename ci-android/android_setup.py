"""Finishes the Android project that `npx cap add android` makes (run from the repo root, after `npx cap sync android`).
Kept out of ci/ on purpose: ci/ is part of the iPhone app's live-update fingerprint.
  - version name/code, portrait only
  - release signing from the ANDROID_* secrets (falls back to a throwaway key so a build still comes out)
  - app icon (normal + adaptive) from assets/icon-only.png, launch screen from assets/splash.png
  - Android-only Capacitor settings (dark system bars, safe-area CSS variables)
Usage: python3 ci-android/android_setup.py VERSION CODE
"""
import json, re, sys
from pathlib import Path
from PIL import Image

ver, code = sys.argv[1], sys.argv[2]
ROOT = Path(".")
APP = ROOT / "android/app"
RES = APP / "src/main/res"

# --- build.gradle: version + signing
g = APP / "build.gradle"
s = g.read_text()
s = re.sub(r"versionCode \d+", f"versionCode {code}", s)
s = re.sub(r'versionName "[^"]*"', f'versionName "{ver}"', s)
if "signingConfigs" not in s:
    sign = '''    signingConfigs {
        release {
            storeFile file(System.getenv("KS_PATH"))
            storePassword System.getenv("KS_PASS")
            keyAlias System.getenv("KS_ALIAS")
            keyPassword System.getenv("KS_PASS")
        }
    }
    buildTypes {'''
    s = s.replace("    buildTypes {", sign, 1)
    s = re.sub(r"(buildTypes \{\s*release \{)", r"\1\n            signingConfig signingConfigs.release", s, count=1)
g.write_text(s)

# --- manifest: portrait
m = APP / "src/main/AndroidManifest.xml"
s = m.read_text()
if "screenOrientation" not in s:
    s = s.replace('android:name=".MainActivity"', 'android:name=".MainActivity"\n            android:screenOrientation="portrait"', 1)
m.write_text(s)

# --- icons
icon = Image.open(ROOT / "assets/icon-only.png").convert("RGBA")
BG = "#6fc0f2"
SIZES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
for d, k in SIZES.items():
    folder = RES / f"mipmap-{d}"; folder.mkdir(parents=True, exist_ok=True)
    n = round(48 * k)
    sq = icon.resize((n, n), Image.LANCZOS)
    sq.save(folder / "ic_launcher.png")
    # round launcher icon: circle crop
    mask = Image.new("L", (n * 4, n * 4), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).ellipse((0, 0, n * 4 - 1, n * 4 - 1), fill=255)
    rnd = Image.new("RGBA", (n, n)); rnd.paste(sq, (0, 0), mask.resize((n, n), Image.LANCZOS)); rnd.save(folder / "ic_launcher_round.png")
    # adaptive foreground: 108dp canvas, art inside the 72dp middle so launcher masks don't cut it
    c = round(108 * k); a = round(76 * k)
    fg = Image.new("RGBA", (c, c), (0, 0, 0, 0)); fg.paste(icon.resize((a, a), Image.LANCZOS), ((c - a) // 2, (c - a) // 2))
    fg.save(folder / "ic_launcher_foreground.png")
any_dir = RES / "mipmap-anydpi-v26"; any_dir.mkdir(exist_ok=True)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (any_dir / name).write_text('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
''')
(RES / "values/ic_launcher_background.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">{BG}</color>
</resources>
''')

# --- launch screen: every splash.png the template ships, cover-cropped to its own size
splash = Image.open(ROOT / "assets/splash.png").convert("RGB")
for f in RES.glob("drawable*/splash.png"):
    w, h = Image.open(f).size
    sw, sh = splash.size
    r = max(w / sw, h / sh)
    im = splash.resize((round(sw * r), round(sh * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    im.crop((l, t, l + w, t + h)).save(f)

# --- Android-only Capacitor settings
cp = APP / "src/main/assets/capacitor.config.json"
c = json.loads(cp.read_text())
c["backgroundColor"] = BG
c.setdefault("android", {})["backgroundColor"] = BG
c.setdefault("plugins", {})["SystemBars"] = {"insetsHandling": "css", "style": "LIGHT", "hidden": False}
cp.write_text(json.dumps(c, indent=2))
print("android setup done:", ver, code, "| icons + splash + signing")
