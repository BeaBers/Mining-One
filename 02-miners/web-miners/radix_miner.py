#!/usr/bin/env python3
import os, re, json, logging
from pathlib import Path
from datetime import datetime

BASE = Path("C:/Users/Administrator/Desktop/WebProject")
RADIX = BASE / "01-mines/web-mine/radix-ui/packages/react"
OUT = BASE / "03-gold-boxes/web-props"
LOG_DIR = BASE / "logs"
CKPT = BASE / "mining_checkpoint.json"
CP_FILE = str(CKPT)

logging.basicConfig(filename=str(LOG_DIR / "mining.log"), level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
err_logger = logging.getLogger("errors")
err_logger.addHandler(logging.FileHandler(str(LOG_DIR / "errors.log")))
err_logger.setLevel(logging.ERROR)

SEM = {"accordion":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"region"},"alert-dialog":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"alertdialog"},"arrow":{"tag":"svg","isContainer":False,"acceptsChildren":False,"role":"presentation"},"aspect-ratio":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"presentation"},"avatar":{"tag":"span","isContainer":True,"acceptsChildren":True,"role":"img"},"checkbox":{"tag":"button","isContainer":False,"acceptsChildren":True,"role":"checkbox"},"collapsible":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"region"},"context-menu":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"menu"},"dialog":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"dialog"},"dropdown-menu":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"menu"},"form":{"tag":"form","isContainer":True,"acceptsChildren":True,"role":"form"},"hover-card":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"region"},"label":{"tag":"label","isContainer":True,"acceptsChildren":True,"role":"label"},"menubar":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"menubar"},"navigation-menu":{"tag":"nav","isContainer":True,"acceptsChildren":True,"role":"navigation"},"one-time-password-field":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"group"},"password-toggle-field":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"group"},"popover":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"dialog"},"progress":{"tag":"div","isContainer":False,"acceptsChildren":False,"role":"progressbar"},"radio-group":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"radiogroup"},"scroll-area":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"region"},"select":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"listbox"},"separator":{"tag":"div","isContainer":False,"acceptsChildren":False,"role":"separator"},"slider":{"tag":"span","isContainer":False,"acceptsChildren":True,"role":"slider"},"switch":{"tag":"button","isContainer":False,"acceptsChildren":True,"role":"switch"},"tabs":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"tablist"},"toast":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"status"},"toggle":{"tag":"button","isContainer":False,"acceptsChildren":True,"role":"button"},"toggle-group":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"group"},"toolbar":{"tag":"div","isContainer":True,"acceptsChildren":True,"role":"toolbar"},"tooltip":{"tag":"span","isContainer":False,"acceptsChildren":True,"role":"tooltip"}}
UI = set(SEM.keys())

ARIA = {"checkbox":["aria-checked","aria-required","aria-disabled"],"button":["aria-pressed","aria-disabled"],"switch":["aria-checked"],"slider":["aria-valuenow","aria-valuemin","aria-valuemax","aria-orientation"],"dialog":["aria-labelledby","aria-describedby","aria-modal"],"menu":["aria-orientation"],"tablist":["aria-orientation"]}
KB = {"button":{"Enter":"Activate","Space":"Activate"},"checkbox":{"Space":"Toggle"},"switch":{"Enter":"Toggle"},"slider":{"ArrowLeft":"Decrease","ArrowRight":"Increase"},"menu":{"ArrowDown":"Next","ArrowUp":"Previous","Enter":"Activate","Escape":"Close"},"dialog":{"Escape":"Close"},"tablist":{"ArrowLeft":"Previous","ArrowRight":"Next"}}

def get_brace_body(content, after_pos):
    body, depth = "", 0
    i = after_pos
    while i < len(content):
        c = content[i]
        if c == '{': depth += 1
        elif c == '}':
            if depth == 0: return body
            depth -= 1
        body += c
        i += 1
    return None

def extract_all_ifaces(content):
    """Find ALL interface definitions that end with Props and extract their bodies."""
    results = []
    for m in re.finditer(r"(?:export\s+)?interface\s+(\w+Props)\s*(?:extends\s+([^{]+?))?\s*{", content):
        iname = m.group(1)
        ext = m.group(2).strip() if m.group(2) else None
        body = get_brace_body(content, m.end())
        if body is not None:
            results.append((iname, ext, body))
    return results

def parse_props(body):
    props, seen = [], set()
    for pm in re.finditer(r"^\s+(\w+)\??\s*:\s*([^;]+);", body, re.MULTILINE):
        pn, rt = pm.group(1), pm.group(2).strip()
        if pn.startswith("_") or pn in seen: continue
        seen.add(pn)
        req = "?" not in pm.group(0).split(":")[0]
        ct = "boolean" if "boolean" in rt else ("number" if "number" in rt else ("string" if "string" in rt else ("enum" if "|" in rt else ("array" if "[]" in rt or "Array" in rt else "any"))))
        ui = "toggle" if ct == "boolean" else ("slider" if ct == "number" else ("select" if ct == "enum" else ("colorPicker" if any(h in pn.lower() for h in ["color","background","fill","stroke","border"]) and ("string" in rt or "gradient" in rt) else "textInput")))
        n = pn.lower()
        cat = "state" if n in ("disabled","readonly","required","hidden","visible","checked","selected","pressed","expanded") else ("content" if n in ("children","text","label","title","placeholder","description","value","defaultvalue") else ("events" if n.startswith("on") else ("dimension" if n in ("width","height","minwidth","maxwidth","minheight","maxheight","size") else ("visual" if any(x in n for x in ["color","background","border","margin","padding"]) else ("behavior" if n in ("type","role","href","target","rel","form","action","method","dir","orientation","modal") else ("accessibility" if "aria" in n else "behavior"))))))
        dv = False if ct == "boolean" else (0 if ct == "number" else ("" if ct == "string" else None))
        allowed = None
        if ct == "enum":
            vs = [v.strip().strip("'\"") for v in rt.split("|") if v.strip()]
            vs = [v for v in vs if v not in ("undefined","null","true","false","any") and (not v or not v[0].isupper())]
            if vs and len(vs) <= 10: allowed = vs
        constr = {"min":0,"max":10000,"step":1} if ct == "number" else None
        props.append({"name":pn,"type":ct,"required":req,"default":dv,"allowedValues":allowed,"description":"","uiControl":ui,"category":cat,"constraints":constr})
    return props

def extract_events(body):
    events, seen = [], set()
    for m in re.finditer(r"on(\w+)\??\s*:\s*\(([^)]*)\)\s*=>\s*(void|React\.\w+|JSX\.\w+)[^;]*;", body):
        en, ps = m.group(1), m.group(2).strip()
        if en in seen: continue
        seen.add(en)
        pars = [x.strip().split(":")[0].strip() for x in ps.split(",") if x.strip()]
        events.append({"name":f"on{en}","description":"","parameters":pars or ["event"]})
    for m in re.finditer(r"on(\w+)\??\s*:\s*\(([^)]*)\)\s*:\s*\w+", body):
        en, ps = m.group(1), m.group(2).strip()
        if en in seen: continue
        seen.add(en)
        pars = [x.strip().split(":")[0].strip() for x in ps.split(",") if x.strip()]
        events.append({"name":f"on{en}","description":"","parameters":pars or ["event"]})
    return events

def process(comp_dir, cn):
    src = comp_dir / "src"
    if not src.exists(): return False, 0, 0
    for f in sorted(src.glob("*.tsx")) + sorted(src.glob("*.ts")):
        if f.name.endswith(".test.tsx") or f.name.endswith(".test.ts"): continue
        try:
            content = f.read_text(encoding="utf-8-sig", errors="ignore")
            ifaces = extract_all_ifaces(content)
            if not ifaces: continue
            all_props, all_events, seen_p = [], [], set()
            for iname, ext, body in ifaces:
                for p in parse_props(body):
                    if p["name"] not in seen_p:
                        seen_p.add(p["name"])
                        all_props.append(p)
                for e in extract_events(body):
                    if not any(x["name"] == e["name"] for x in all_events):
                        all_events.append(e)
            if not all_props: continue
            sem = SEM.get(cn, {"tag":"div","isContainer":False,"acceptsChildren":True,"role":"region"})
            role = sem.get("role","")
            aria = ARIA.get(role, ["aria-label","aria-describedby"])
            kb = KB.get(role, {})
            data = {"metadata":{"elementName":cn.replace("-"," ").title().replace(" ",""),"source":"Radix UI","version":"1.0.0","extractedAt":datetime.now().strftime("%Y-%m-%d"),"category":"web"},"semantic":sem,"props":all_props,"events":all_events,"accessibility":{"ariaAttributes":aria,"keyboardNavigation":kb}}
            on = "-".join(p.capitalize() for p in cn.split("-"))
            with open(OUT / f"{on}_v2.json", "w", encoding="utf-8") as fo: json.dump(data, fo, indent=2, ensure_ascii=False)
            logging.info(f"{cn}: {len(all_props)}p {len(all_events)}e")
            print(f"  {cn}: {len(all_props)} props, {len(all_events)} events")
            return True, len(all_props), len(all_events)
        except Exception as e:
            err_logger.error(f"Error {cn}/{f.name}: {e}")
            continue
    return False, 0, 0

def main():
    OUT.mkdir(parents=True, exist_ok=True); LOG_DIR.mkdir(parents=True, exist_ok=True)
    ckpt = {}
    if os.path.exists(CP_FILE):
        try: ckpt = json.load(open(CP_FILE, encoding="utf-8"))
        except: pass
    processed = set(ckpt.get("processed", []))
    success = total_p = total_e = 0
    print("Radix UI Web Miner v2\nTarget:", len(UI), "UI components\n")
    for comp in sorted(RADIX.iterdir()):
        if not comp.is_dir(): continue
        cn = comp.name
        if cn not in UI: continue
        if str(comp) in processed:
            print(f"  - {cn} (cached)"); success += 1; continue
        ok, np, ne = process(comp, cn)
        if ok:
            processed.add(str(comp))
            ckpt["processed"] = list(processed)
            json.dump(ckpt, open(CP_FILE, "w", encoding="utf-8"), indent=2)
            success += 1; total_p += np; total_e += ne
    print(f"\nDone. {success} components, {total_p} props, {total_e} events")

if __name__ == "__main__":
    main()
