"""Slice each STL with the user's OrcaSlicer presets (RatRig V-Minion, 0.20 mm, PLA) and report time + grams.
usage: python slice.py <parts_dir> <workdir>"""
import json, os, sys, glob, subprocess, re, zipfile

ORCA = "/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer"
ROOT = os.path.expanduser("~/Library/Application Support/OrcaSlicer")
idx = {}
for p in glob.glob(f"{ROOT}/system/**/*.json", recursive=True) + glob.glob(f"{ROOT}/user/default/**/*.json", recursive=True):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if isinstance(d, dict) and "name" in d:
        idx.setdefault(d["name"], d)
for p in glob.glob(f"{ROOT}/user/default/*/*.json"):
    d = json.load(open(p)); idx[d.get("name", os.path.basename(p)[:-5])] = d

def resolve(name):
    d = idx[name]
    base = resolve(d["inherits"]) if d.get("inherits") else {}
    out = dict(base); out.update(d); out.pop("inherits", None)
    return out

parts, work = sys.argv[1], sys.argv[2]
os.makedirs(work, exist_ok=True)
cfg = {}
for kind, name in (("machine", "RatRig V-Minion 0.4 nozzle -18062026"), ("process", "0.20mm Standard @RatRig - Copy"),
                   ("filament", "Esun_PLA_19062026")):
    d = resolve(name); d["from"] = "system"
    d.setdefault("type", kind)
    for k in [k for k in d if k.startswith("compatible_")]:
        d[k] = [] if isinstance(d[k], list) else ""
    if kind != "machine":
        d["compatible_printers"] = ["RatRig V-Minion 0.4 nozzle -18062026"]
    p = os.path.join(work, kind + ".json"); json.dump(d, open(p, "w")); cfg[kind] = p
tot_t = tot_g = 0
for stl in sorted(glob.glob(os.path.join(parts, "*.stl"))):
    out = os.path.join(work, os.path.basename(stl)[:-4] + ".3mf")
    r = subprocess.run([ORCA, "--arrange", "1", "--orient", "0", "--load-settings", f"{cfg['machine']};{cfg['process']}",
                        "--load-filaments", cfg["filament"], "--slice", "0", "--export-3mf", out, stl],
                       capture_output=True, text=True, timeout=600)
    t = g = None
    if os.path.exists(out):
        z = zipfile.ZipFile(out)
        for n in z.namelist():
            if n.endswith(".gcode"):
                head = z.read(n)[:20000].decode(errors="ignore")
                tail = z.read(n)[-20000:].decode(errors="ignore")
                txt = head + tail
                m = re.search(r"total estimated time: ([^\n;]+)", txt) or re.search(r"estimated printing time.*?= ([^\n]+)", txt)
                mg = re.search(r"total filament weight \[g\] : ([\d.]+)", txt) or re.search(r"filament used \[g\] = ([\d.]+)", txt)
                t = m.group(1).strip() if m else None; g = float(mg.group(1)) if mg else None
    def secs(s):
        if not s: return 0
        return sum(int(v) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[u] for v, u in re.findall(r"(\d+)([dhms])", s))
    name = os.path.basename(stl)
    print(f"{name:42s} {t or 'FAILED':>12s}  {g if g is not None else float('nan'):6.1f} g", flush=True)
    if t is None:
        print(r.stdout[-800:], r.stderr[-800:])
    tot_t += secs(t); tot_g += g or 0
print(f"{'TOTAL (one of each file)':42s} {tot_t//3600}h{(tot_t%3600)//60:02d}m  {tot_g:6.1f} g")
