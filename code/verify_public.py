#!/usr/bin/env python
"""Check this repository's numbers. Standard library only. Exit 1 on any failure.

    python code/verify_public.py                  # offline: file fingerprints + the arithmetic in data/headline.csv
    python code/verify_public.py --fetch          # also download every source query (UN Comtrade, JODI) to
                                                  #   ./source_cache/ on YOUR machine and recompute every number
    python code/verify_public.py --from-dir DIR   # the same, from responses you already saved in DIR

Why --fetch exists: the UN Comtrade responses and the JODI file are not redistributed here (permission to
redistribute was requested on 2026-12-08). data/comtrade_queries.csv lists every query address and the SHA-256
fingerprint of each response as retrieved on 2026-08-27, and data/jodi_source.csv does the same for the JODI file.
A fresh download may differ: both sources revise past data, and Comtrade can return the same rows in a different
order. The script therefore compares parsed totals with the published figures, and reports fingerprint matches
for information only.
"""
import csv, hashlib, json, pathlib, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data"
FAIL = []


def check(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAIL.append(label)


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- offline
print("[1] fingerprints")
listed = {}
for ln in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    h, rel = ln.split("  ", 1)
    listed[rel] = h
bad = [r for r, h in listed.items() if not (ROOT / r).is_file() or sha((ROOT / r).read_bytes()) != h]
check(not bad, f"{len(listed)} files match SHA256SUMS.txt", ", ".join(bad[:5]))

print("[2] the arithmetic in data/headline.csv")
H = {r["metric"]: float(r["value"]) for r in csv.DictReader(open(D / "headline.csv", encoding="utf-8"))}
a, b, w = H["cn_from_my_2024_mt"], H["my_to_cn_2024_mt"], H["my_to_world_2024_mt"]
check(abs(a / b - H["bilateral_ratio_2024"]) < 0.3, "70.157 / 0.410 = 171x", f"{a / b:.1f}")
check(abs(a / w - H["world_ratio_2024"]) < 0.01, "70.157 / 9.491 = 7.39x", f"{a / w:.2f}")
check(abs(a / H["my_production_2024_mt"] - H["cn_from_my_over_production"]) < 0.01, "70.157 / 22.97 = 3.05x")
check(abs((a - b) * 1e6 * 7.33 / 365 / 1000 - H["gap_bpd_at_7_33"]) < 1, "gap at 7.33 bbl/t = 1,401 thousand b/d")
Q = list(csv.DictReader(open(D / "comtrade_queries.csv", encoding="utf-8")))
check(len(Q) > 100 and all(q["query_url"].startswith("https://comtradeapi.un.org/public/v1/preview/") for q in Q),
      f"{len(Q)} query addresses listed", f"{len({q['query_url'] for q in Q})} distinct")

mode = "--fetch" if "--fetch" in sys.argv else ("--from-dir" if "--from-dir" in sys.argv else None)
if not mode:
    print("\n  NOTE  offline check only. Run with --fetch to download the source data and recompute every number.")
else:
    cache = pathlib.Path(sys.argv[sys.argv.index("--from-dir") + 1]) if mode == "--from-dir" else ROOT / "source_cache"
    cache.mkdir(exist_ok=True)
    key = lambda url: "q_" + hashlib.sha1(url.encode()).hexdigest()[:16] + ".json"

    def get(url, fname):
        p = cache / fname
        if not p.exists():
            if mode == "--from-dir":
                return None
            for attempt in range(4):
                try:
                    p.write_bytes(urllib.request.urlopen(url, timeout=120).read())
                    break
                except OSError as e:
                    if attempt == 3:
                        print(f"  FAIL  download {url[:90]}: {e}")
                        return None
                    time.sleep(5 * (attempt + 1))        # rate limits are transient
            time.sleep(1)
        return p.read_bytes()

    print(f"[3] source data ({mode}, cache {cache})")
    by, same_bytes = {}, 0
    for q in Q:
        raw = get(q["query_url"], key(q["query_url"]))
        if raw is None:
            continue
        same_bytes += sha(raw) == q["raw_sha256"]
        rows = json.loads(raw).get("data") or []
        t = [r for r in rows if str(r.get("motCode")) == "0" and str(r.get("partner2Code")) == "0" and r.get("customsCode") in ("C00", None)]
        by[(int(q["reporter_code"]), int(q["partner_code"]), q["hs"], q["flow"], int(q["year"]))] = t[0] if t else None
    print(f"  NOTE  {same_bytes} of {len(Q)} responses are byte-identical to the 2026-08-27 retrieval (information only)")
    check(len(by) == len({q["query_url"] for q in Q}), "every query answered", f"{len(by)}")

    def wt(*k):
        r = by.get(k)
        return r["netWgt"] / 1e9 if r and r.get("netWgt") is not None else None

    def val(*k):
        r = by.get(k)
        return r.get("primaryValue") if r else None

    A, B, W = wt(156, 458, "2709", "M", 2024), wt(458, 156, "2709", "X", 2024), wt(458, 0, "2709", "X", 2024)
    check(f"{A:.3f}" == f"{a:.3f}" and f"{B:.3f}" == f"{b:.3f}" and f"{W:.3f}" == f"{w:.3f}",
          "2024: China <- Malaysia 70.157, Malaysia -> China 0.410, Malaysia -> World 9.491 Mt", f"{A:.3f} / {B:.3f} / {W:.3f}")
    vr = val(156, 458, "2709", "M", 2024) / val(458, 156, "2709", "X", 2024)
    check(abs(vr - H["value_ratio_2024"]) < 1, "the gap holds by declared value too", f"{vr:.0f}x")
    series = [round(wt(156, 458, "2709", "M", y) / wt(458, 0, "2709", "X", y), 2) for y in range(2019, 2025)]
    check(series == [0.88, 0.91, 1.8, 3.62, 4.53, 7.39], "2019-2024 ratio series", str(series))
    g = wt(156, 458, "2711", "M", 2024) / wt(458, 156, "2711", "X", 2024)
    check(abs(g - H["hs2711_ratio_2024"]) < 0.01, "KNOWN-ANSWER control: petroleum gases mirror at 1.00x", f"{g:.3f}")
    check(all(wt(156, 458, "2709", "M", y) / wt(458, 156, "2709", "X", y) > 100 for y in (2022, 2023, 2024)), "crude >100x, 2022-24")
    check(wt(156, 364, "2709", "M", 2024) is None and wt(156, 0, "2709", "M", 2024) > 500, "declared nil: no Iran line, World line >500 Mt")
    check(wt(392, 458, "2709", "M", 2024) is None, "NONSENSE control: Japan <- Malaysia 2024 returns nothing")
    coh = {}
    for rep in (156, 36, 96, 702, 410, 608, 699, 360, 764):
        pw, pv = wt(rep, 458, "2709", "M", 2024), val(rep, 458, "2709", "M", 2024)
        ww, wv = wt(rep, 0, "2709", "M", 2024), val(rep, 0, "2709", "M", 2024)
        if (ww is None or pw <= ww) and (wv is None or pv <= wv) and 300 <= pv / (pw * 1e6) <= 1000:
            coh[rep] = pw
    share = 100 * coh[156] / sum(coh.values())
    check(abs(share - H["china_share_coherent_2024"]) < 0.05 and 764 not in coh and 699 in coh,
          "China = 90.1% of coherent reporters (Thailand excluded on unit value)", f"{share:.2f}%")
    J = list(csv.DictReader(open(D / "jodi_source.csv", encoding="utf-8")))[0]
    raw = get(J["file_url"], "jodi_primary_2024.csv")
    if raw is None:
        check(False, "JODI 2024 file available")
    else:
        print(f"  NOTE  JODI file byte-identical to 2026-08-27: {sha(raw) == J['sha256_as_retrieved']} (information only)")
        s = {}
        for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
            if r["REF_AREA"] == "MY" and r["ENERGY_PRODUCT"] == "CRUDEOIL":
                try:
                    s[(r["FLOW_BREAKDOWN"], r["UNIT_MEASURE"])] = s.get((r["FLOW_BREAKDOWN"], r["UNIT_MEASURE"]), 0) + float(r["OBS_VALUE"])
                except ValueError:
                    pass                                 # '-', '..', 'x' are null markers
        prod = s[("INDPROD", "KTONS")] / 1000
        check(abs(prod - H["my_production_2024_mt"]) < 0.005, "Malaysia 2024 crude production 22.97 Mt (JODI tonnes)", f"{prod:.3f}")
        check(abs(s[("TOTEXPSB", "KTONS")] / 1000 - H["my_exports_jodi_2024_mt"]) < 0.005, "Malaysia 2024 crude exports 10.43 Mt")
        check(7.3 < s[("INDPROD", "KBBL")] / s[("INDPROD", "KTONS")] < 7.9, "JODI's own barrels per tonne is a crude density")

print()
if FAIL:
    print(f"VERIFY FAILED: {len(FAIL)} check(s)")
    sys.exit(1)
print("VERIFY OK")
