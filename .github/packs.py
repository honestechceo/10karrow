#!/usr/bin/env python3
"""Sets up the socket packs in App Store Connect: name, description, price, countries and the picture for Apple's reviewer.
Looks first and only adds what is missing, so it is safe to run again. It never submits anything or changes a price that is set.
Env: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_PATH, BUNDLE_ID"""
import base64, hashlib, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.request
E = os.environ
API = "https://api.appstoreconnect.apple.com"
SHOT = pathlib.Path(__file__).with_name("shop-review.jpg")
NOTE = "Open the app and tap the Shop button next to the mechanic on the main menu. Sockets are the game's currency, spent on hints, hearts, fuses, drills and styles. They can also be earned by playing."
PACKS = [  # id, type, name (30 max), description (45 max), US price
    ("sockets200", "CONSUMABLE", "Handful of Sockets", "200 sockets to spend in the shop", "0.99"),
    ("sockets1200", "CONSUMABLE", "Toolbox of Sockets", "1,200 sockets to spend in the shop", "4.99"),
    ("sockets3000", "CONSUMABLE", "Tool Chest of Sockets", "3,000 sockets to spend in the shop", "9.99"),
    ("starter", "NON_CONSUMABLE", "Starter Pack", "300 sockets, 3 drills and Royal screws", "1.99"),
]
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
bad = 0


def jwt():
    now = int(time.time())
    msg = b64(json.dumps({"alg": "ES256", "kid": E["ASC_KEY_ID"], "typ": "JWT"}).encode()) + "." + b64(json.dumps({"iss": E["ASC_ISSUER_ID"], "iat": now, "exp": now + 900, "aud": "appstoreconnect-v1"}).encode())
    s = subprocess.run(["openssl", "dgst", "-sha256", "-sign", E["ASC_KEY_PATH"]], input=msg.encode(), capture_output=True, check=True).stdout
    i, out = 2, b""
    for _ in range(2):
        n = s[i + 1]; out += s[i + 2:i + 2 + n].lstrip(b"\0").rjust(32, b"\0"); i += 2 + n
    return msg + "." + b64(out)


def call(method, path, data=None, quiet=False):
    """the answer, or None if Apple said no"""
    global bad
    r = urllib.request.Request(path if path.startswith("http") else API + path, method=method, data=json.dumps(data).encode() if data else None,
                               headers={"Authorization": "Bearer " + jwt(), "Content-Type": "application/json"})
    try:
        body = urllib.request.urlopen(r, timeout=90).read()
        return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        if quiet and e.code == 404: return None
        bad += 1
        try: text = "; ".join(x.get("detail", "") for x in json.loads(text)["errors"])
        except Exception: pass
        print(f"::error::{method} {path.split('?')[0]}: {e.code} {text[:500]}")
        return None


def every(path):
    out = []
    while path:
        r = call("GET", path)
        if r is None: return out
        out += r["data"]; path = (r.get("links") or {}).get("next")
    return out


rel = lambda kind, i: {"data": {"type": kind, "id": i}}
apps = [a for a in every(f"/v1/apps?filter[bundleId]={E['BUNDLE_ID']}") if a["attributes"]["bundleId"] == E["BUNDLE_ID"]]
if not apps: sys.exit("app not found")
app, locale = apps[0]["id"], apps[0]["attributes"]["primaryLocale"]
have = {p["attributes"]["productId"]: p for p in every(f"/v1/apps/{app}/inAppPurchasesV2?limit=200")}
print("already there:", sorted(have) or "nothing", "| language", locale)
lands = [{"type": "territories", "id": t["id"]} for t in every("/v1/territories?limit=200")]

for short, kind, name, about, price in PACKS:
    pid = f"{E['BUNDLE_ID']}.{short}"; print("==", pid)
    if pid not in have:
        r = call("POST", "/v2/inAppPurchases", {"data": {"type": "inAppPurchases", "attributes": {"name": name, "productId": pid, "inAppPurchaseType": kind, "reviewNote": NOTE}, "relationships": {"app": rel("apps", app)}}})
        if not r: continue
        have[pid] = r["data"]; print("   created")
    i = have[pid]["id"]; me = {"inAppPurchaseV2": rel("inAppPurchases", i)}
    if have[pid]["attributes"]["inAppPurchaseType"] != kind: print("::error::wrong type:", have[pid]["attributes"]["inAppPurchaseType"]); bad += 1; continue
    if not every(f"/v2/inAppPurchases/{i}/inAppPurchaseLocalizations"):
        if call("POST", "/v1/inAppPurchaseLocalizations", {"data": {"type": "inAppPurchaseLocalizations", "attributes": {"locale": locale, "name": name, "description": about}, "relationships": me}}): print("   name and description")
    s = call("GET", f"/v2/inAppPurchases/{i}/iapPriceSchedule", quiet=True)
    if not (s and s.get("data") and every(f"/v1/inAppPurchasePriceSchedules/{s['data']['id']}/manualPrices")):
        pts = [p for p in every(f"/v2/inAppPurchases/{i}/pricePoints?filter[territory]=USA&limit=8000") if float(p["attributes"]["customerPrice"]) == float(price)]
        if not pts: print("::error::no price point for", price); bad += 1
        elif call("POST", "/v1/inAppPurchasePriceSchedules", {"data": {"type": "inAppPurchasePriceSchedules", "relationships": {"inAppPurchase": rel("inAppPurchases", i), "baseTerritory": rel("territories", "USA"), "manualPrices": {"data": [{"type": "inAppPurchasePrices", "id": "${p}"}]}}},
                "included": [{"type": "inAppPurchasePrices", "id": "${p}", "attributes": {"startDate": None}, "relationships": {"inAppPurchaseV2": rel("inAppPurchases", i), "inAppPurchasePricePoint": rel("inAppPurchasePricePoints", pts[0]["id"])}}]}): print("   price $" + price)
    a = call("GET", f"/v2/inAppPurchases/{i}/inAppPurchaseAvailability", quiet=True)
    if not (a and a.get("data")):
        if call("POST", "/v1/inAppPurchaseAvailabilities", {"data": {"type": "inAppPurchaseAvailabilities", "attributes": {"availableInNewTerritories": True}, "relationships": {"inAppPurchase": rel("inAppPurchases", i), "availableTerritories": {"data": lands}}}}): print(f"   {len(lands)} countries")
    p = call("GET", f"/v2/inAppPurchases/{i}/appStoreReviewScreenshot", quiet=True)
    if not (p and p.get("data")):
        d = SHOT.read_bytes()
        p = call("POST", "/v1/inAppPurchaseAppStoreReviewScreenshots", {"data": {"type": "inAppPurchaseAppStoreReviewScreenshots", "attributes": {"fileName": SHOT.name, "fileSize": len(d)}, "relationships": me}})
        if p:
            for o in p["data"]["attributes"]["uploadOperations"]:
                urllib.request.urlopen(urllib.request.Request(o["url"], method=o["method"], data=d[o["offset"]:o["offset"] + o["length"]], headers={h["name"]: h["value"] for h in o["requestHeaders"]}), timeout=120)
            if call("PATCH", f"/v1/inAppPurchaseAppStoreReviewScreenshots/{p['data']['id']}", {"data": {"type": "inAppPurchaseAppStoreReviewScreenshots", "id": p["data"]["id"], "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(d).hexdigest()}}}): print("   review picture")

time.sleep(25)
print("\nWhat Apple says now:")
for p in every(f"/v1/apps/{app}/inAppPurchasesV2?limit=200"):
    a = p["attributes"]; print(f"::notice::{a['productId']} | {a['name']} | {a['inAppPurchaseType']} | {a['state']}")
sys.exit(1 if bad else 0)
