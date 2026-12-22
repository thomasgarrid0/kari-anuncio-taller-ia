import json, os, sys, collections
d = os.path.expanduser("~/Documents/capcut proyect/CapCut Drafts/Kari Taller Viña IA v1")
j = json.load(open(os.path.join(d, "draft_content.json"), encoding="utf-8"))
print("duración", j["duration"]/1e6)
for t in j["tracks"]:
    s = sorted(t["segments"], key=lambda x: x["target_timerange"]["start"])
    sol = sum(1 for a, b in zip(s, s[1:]) if a["target_timerange"]["start"]+a["target_timerange"]["duration"] > b["target_timerange"]["start"])
    print(t["type"], t.get("name"), len(s), "solapes", sol, [x.get("volume") for x in s] if t["type"]=="audio" else "")
rutas = [m["path"] for k in ("videos","audios") for m in j["materials"].get(k, []) if m.get("path")]
print("archivos", len(rutas), "faltan", [r for r in rutas if not os.path.exists(r)])
def nombres(p): return sorted(x.get("draft_name") for x in json.load(open(p, encoding="utf-8"))["all_draft_store"])
a = nombres(sys.argv[1]); b = nombres(os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\root_meta_info.json"))
print("índice", len(a), "->", len(b), "nuevos", list((collections.Counter(b)-collections.Counter(a))), "perdidos", list((collections.Counter(a)-collections.Counter(b))))
