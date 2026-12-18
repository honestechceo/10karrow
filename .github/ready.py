#!/usr/bin/env python3
"""Lists what App Store Connect has and what is still missing before the app can be submitted. Read only.
Env: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_PATH, BUNDLE_ID"""
import base64, hashlib, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.request
E = os.environ
API = "https://api.appstoreconnect.apple.com"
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

def one(path):
    r = call("GET", path, quiet=True)
    return (r or {}).get("data") or None


def has(a, *keys):  # the log can be read by others, so only say what is filled in, never the text
    return ", ".join(f"{k}: {'yes' if a.get(k) not in (None, '') else 'MISSING'}" for k in keys)


a = apps[0]["attributes"]
print("APP", a["name"], "|", a["primaryLocale"], "| content rights:", a.get("contentRightsDeclaration"))
for i in every(f"/v1/apps/{app}/appInfos"):
    print("INFO", i["attributes"].get("state") or i["attributes"].get("appStoreState"), "| age rating", i["attributes"].get("appStoreAgeRating"))
    for c in ("primaryCategory", "secondaryCategory"): print("  ", c, (one(f"/v1/appInfos/{i['id']}/{c}") or {}).get("id"))
    for l in every(f"/v1/appInfos/{i['id']}/appInfoLocalizations"): print("  ", l["attributes"]["locale"], "|", l["attributes"]["name"], "|", l["attributes"].get("subtitle"), "|", has(l["attributes"], "privacyPolicyUrl"))
    print("   age answers", (one(f"/v1/appInfos/{i['id']}/ageRatingDeclaration") or {}).get("attributes"))
for v in every(f"/v1/apps/{app}/appStoreVersions"):
    t = v["attributes"]; n = v["id"]
    print("VERSION", t["versionString"], t["platform"], t.get("appVersionState") or t.get("appStoreState"), "| release", t.get("releaseType"), "|", has(t, "copyright"))
    b = one(f"/v1/appStoreVersions/{n}/build"); print("   build", b and b["attributes"]["version"])
    for l in every(f"/v1/appStoreVersions/{n}/appStoreVersionLocalizations"):
        print("  ", l["attributes"]["locale"], "|", has(l["attributes"], "description", "keywords", "supportUrl", "marketingUrl", "promotionalText"), "| description mentions sockets:", "socket" in (l["attributes"].get("description") or "").lower())
        for s in every(f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets"): print("     ", s["attributes"]["screenshotDisplayType"], len(every(f"/v1/appScreenshotSets/{s['id']}/appScreenshots")), "screenshots")
    r = one(f"/v1/appStoreVersions/{n}/appStoreReviewDetail"); print("   review contact |", has(r["attributes"], "contactFirstName", "contactLastName", "contactPhone", "contactEmail", "notes") + f" | sign-in required: {r['attributes'].get('demoAccountRequired')}" if r else "MISSING")
s = one(f"/v1/apps/{app}/appPriceSchedule"); print("PRICE", [(p.get("relationships") and p["id"][:0]) or p["attributes"] for p in every(f"/v1/appPriceSchedules/{s['id']}/manualPrices")] if s else "MISSING")
for p in (every(f"/v1/appPriceSchedules/{s['id']}/manualPrices?include=appPricePoint") if s else []): pass
v = one(f"/v1/apps/{app}/appAvailabilityV2"); print("COUNTRIES", "set" if v else "MISSING")
for b in every(f"/v1/builds?filter[app]={app}&sort=-uploadedDate&limit=200")[:3]: print("BUILD", b["attributes"]["version"], b["attributes"]["processingState"])
for p in every(f"/v1/apps/{app}/inAppPurchasesV2?limit=200"): print("PACK", p["attributes"]["name"], p["attributes"]["state"])
