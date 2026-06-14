#!/usr/bin/env python3
import os, re, json, logging
from pathlib import Path
from datetime import datetime

BASE = Path("C:/Users/Administrator/Desktop/WebProject")
KONVA_SRC = BASE / "01-mines/design-mine/konva/src"
SHAPES_DIR = KONVA_SRC / "shapes"
OUT = BASE / "03-gold-boxes/design-props"
LOG_DIR = BASE / "logs"
CKPT = BASE / "mining_checkpoint.json"
CP_FILE = str(CKPT)

logging.basicConfig(filename=str(LOG_DIR / "mining.log"), level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
err_logger = logging.getLogger("errors")
err_logger.addHandler(logging.FileHandler(str(LOG_DIR / "errors.log")))
err_logger.setLevel(logging.ERROR)

CHAIN = {"ArcConfig":"ShapeConfig","ArrowConfig":"LineConfig","CircleConfig":"ShapeConfig","EllipseConfig":"ShapeConfig","ImageConfig":"ShapeConfig","LabelConfig":"ContainerConfig","TagConfig":"ShapeConfig","LineConfig":"ShapeConfig","PathConfig":"ShapeConfig","RectConfig":"ShapeConfig","RegularPolygonConfig":"ShapeConfig","RingConfig":"ShapeConfig","SpriteConfig":"ShapeConfig","StarConfig":"ShapeConfig","TextConfig":"ShapeConfig","TextPathConfig":"ShapeConfig","TransformerConfig":"ContainerConfig","WedgeConfig":"ShapeConfig"}
ALL_KNOWN = set(CHAIN.keys()) | {"NodeConfig","ShapeConfig","ContainerConfig"}

CAPS = {"Rect":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":True,"supportsBlendModes":True,"supportsGradients":True},"Circle":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Ellipse":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Line":{"supportsFreeformDrawing":True,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Arrow":{"supportsFreeformDrawing":True,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Path":{"supportsFreeformDrawing":True,"supportsPathOperations":True,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Text":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":False},"TextPath":{"supportsFreeformDrawing":True,"supportsPathOperations":True,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":False},"Image":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":True,"supportsBlendModes":True,"supportsGradients":False},"Ring":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Arc":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Wedge":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Star":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"RegularPolygon":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":True,"supportsBlendModes":True,"supportsGradients":True},"Label":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True},"Tag":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":True,"supportsBlendModes":True,"supportsGradients":True},"Sprite":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":False},"Transformer":{"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":True,"supportsBlendModes":False,"supportsGradients":False}}
DESC = {"fill":"Fill color","stroke":"Stroke color","strokeWidth":"Stroke width","lineJoin":"Line join style","lineCap":"Line cap style","miterLimit":"Miter limit","shadowColor":"Shadow color","shadowBlur":"Shadow blur","shadowOffset":"Shadow offset","shadowOffsetX":"Shadow offset X","shadowOffsetY":"Shadow offset Y","shadowOpacity":"Shadow opacity","cornerRadius":"Corner radius","opacity":"Opacity","visible":"Visibility","width":"Width","height":"Height","x":"X position","y":"Y position","rotation":"Rotation angle","rotationDeg":"Rotation angle (degrees)","scaleX":"Horizontal scale","scaleY":"Vertical scale","skewX":"Horizontal skew","skewY":"Vertical skew","offset":"Offset","offsetX":"Horizontal offset","offsetY":"Vertical offset","draggable":"Draggable","dragDistance":"Drag distance","id":"ID","name":"Name","listening":"Listening to events","dash":"Dash pattern","dashOffset":"Dash offset","dashEnabled":"Dash enabled","radius":"Radius","innerRadius":"Inner radius","outerRadius":"Outer radius","numPoints":"Number of points","angle":"Angle","clockwise":"Clockwise","points":"Points","tension":"Tension","closed":"Closed","bezier":"Bezier","data":"Path data","text":"Text","fontFamily":"Font family","fontSize":"Font size","fontStyle":"Font style","fontVariant":"Font variant","align":"Text align","verticalAlign":"Vertical align","padding":"Padding","lineHeight":"Line height","letterSpacing":"Letter spacing","wrap":"Text wrap","ellipsis":"Ellipsis","sides":"Number of sides","animation":"Animation","animations":"Animations","frameIndex":"Frame index","frameRate":"Frame rate","image":"Image","crop":"Crop","pointerLength":"Pointer length","pointerWidth":"Pointer width","pointerAtBeginning":"Pointer at beginning","pointerAtEnding":"Pointer at ending","radiusX":"Radius X","radiusY":"Radius Y","pointerDirection":"Pointer direction","pointerHeight":"Pointer height","textDecoration":"Text decoration","textBaseline":"Text baseline","direction":"Direction","underlineOffset":"Underline offset","clearBeforeDraw":"Clear before draw","clipX":"Clip X","clipY":"Clip Y","clipWidth":"Clip width","clipHeight":"Clip height","fillEnabled":"Fill enabled","fillPriority":"Fill priority","fillRule":"Fill rule","strokeScaleEnabled":"Stroke scale enabled","strokeHitEnabled":"Stroke hit enabled","strokeEnabled":"Stroke enabled","fillAfterStrokeEnabled":"Fill after stroke enabled","hitStrokeWidth":"Hit stroke width","perfectDrawEnabled":"Perfect draw enabled","shadowForStrokeEnabled":"Shadow for stroke enabled","globalCompositeOperation":"Blend mode","filters":"Filters","preventDefault":"Prevent default","dragBoundFunc":"Drag bound function","fillPatternImage":"Fill pattern image","fillPatternX":"Fill pattern X","fillPatternY":"Fill pattern Y","fillPatternOffset":"Fill pattern offset","fillPatternScale":"Fill pattern scale","fillPatternRotation":"Fill pattern rotation","fillPatternRepeat":"Fill pattern repeat",}
CSS_EQ = {"fill":"background-color","stroke":"border-color","strokewidth":"border-width","shadowcolor":"box-shadow-color","shadowblur":"box-shadow-blur","shadowoffsetx":"box-shadow-offset-x","shadowoffsety":"box-shadow-offset-y","shadowopacity":"box-shadow-opacity","opacity":"opacity","width":"width","height":"height","x":"left","y":"top","rotation":"transform:rotate","cornerradius":"border-radius","dash":"stroke-dasharray","linejoin":"stroke-linejoin","linecap":"stroke-linecap","miterlimit":"stroke-miterlimit","visible":"visibility"}

def get_brace_body(content, after_pos):
    """Extract body from after_pos to matching brace. after_pos should be right after opening {."""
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

def find_config(content, name):
    en = re.escape(name)
    # type Xxx = ... { ... }
    pat = rf"(?:export\s+)?type\s+{en}\s*=\s*(?:(\w+)\s*&?\s*)?{{"
    for m in re.finditer(pat, content):
        body = get_brace_body(content, m.end())
        if body is not None:
            parent = m.group(1).strip() if m.lastindex and m.group(1) else None
            return body, parent
    # interface Xxx extends Base { ... }
    pat = rf"(?:export\s+)?interface\s+{en}\s+extends\s+(\w+)\s*{{"
    for m in re.finditer(pat, content):
        body = get_brace_body(content, m.end())
        if body is not None: return body, m.group(1).strip()
    # interface Xxx { ... }
    pat = rf"(?:export\s+)?interface\s+{en}\s*{{"
    for m in re.finditer(pat, content):
        body = get_brace_body(content, m.end())
        if body is not None: return body, None
    return None, None

def parse_props(body):
    props, seen = [], set()
    for pm in re.finditer(r"^\s*(\w+)\??\s*:\s*([^;]+);", body, re.MULTILINE):
        pn, rt = pm.group(1), pm.group(2).strip()
        if pn in seen or pn.startswith("_") or pn.startswith("["): continue
        seen.add(pn)
        ct = "boolean" if "boolean" in rt else ("number" if "number" in rt else ("string" if "string" in rt else ("enum" if "|" in rt else ("array" if "[]" in rt or "Array" in rt else ("object" if "Vector2d" in rt or "IRect" in rt else "any")))))
        ui = "toggle" if ct == "boolean" else ("slider" if ct == "number" else ("select" if ct == "enum" else ("colorPicker" if any(h in pn.lower() for h in ["color","fill","stroke","shadow","background"]) and ("string" in rt or "gradient" in rt) else "textInput")))
        cat = "dimension" if pn.lower() in ("x","y","width","height","offsetx","offsety","scalex","scaley","skewx","skewy","rotation","rotationdeg") else ("shadow" if pn.lower().startswith("shadow") else ("state" if pn.lower() in ("opacity","visible","listening","id","name") else ("behavior" if pn.lower() in ("draggable","dragdistance","dragboundfunc","preventdefault") else ("gradient" if "gradient" in pn.lower() else "visual"))))
        allowed = None
        if ct == "enum":
            vs = [v.strip().strip("'\"") for v in rt.split("|") if v.strip()]
            vs = [v for v in vs if v not in ("undefined","null","any") and v != "never" and (not v or not v[0].isupper())]
            if vs and len(vs) <= 10: allowed = vs
        dv = False if ct == "boolean" else (0 if ct == "number" else None)
        constr = None
        if ct == "number":
            constr = {"min":0,"max":10000,"step":1}
            if pn.lower() in ("opacity",): constr = {"min":0,"max":1,"step":0.01}
            if pn.lower() in ("rotation","rotationdeg"): constr = {"min":-360,"max":360,"step":1}
            if pn.lower() in ("scale","scalex","scaley","skewx","skewy"): constr = {"min":-10,"max":10,"step":0.01}
            if pn.lower() in ("cornerradius","cornerRadius"): constr = {"min":0,"max":100,"step":1}
            if pn.lower() in ("strokewidth","strokeWidth"): constr = {"min":0,"max":100,"step":1}
            if "shadowblur" in pn.lower(): constr = {"min":0,"max":100,"step":1}
        css = CSS_EQ.get(pn.lower(), "")
        desc = DESC.get(pn.lower(), f"{pn} ({ct})")
        props.append({"name":pn,"type":ct,"required":"?" not in pm.group(0).split(":")[0],"default":dv,"allowedValues":allowed,"description":desc,"uiControl":ui,"category":cat,"cssEquivalent":css,"constraints":constr})
    return props

def extract_all():
    configs = {}
    for fn, fp in [("NodeConfig",KONVA_SRC/"Node.ts"),("ShapeConfig",KONVA_SRC/"Shape.ts"),("ContainerConfig",KONVA_SRC/"Container.ts")]:
        if fp.exists():
            body, ext = find_config(fp.read_text(encoding="utf-8-sig",errors="ignore"), fn)
            if body is not None:
                configs[fn] = {"props": parse_props(body), "extends": ext}
                print(f"  Base: {fn} ({len(configs[fn]['props'])} props, extends: {ext})")
    for sf in sorted(SHAPES_DIR.glob("*.ts")):
        ct = sf.read_text(encoding="utf-8-sig",errors="ignore")
        sn = sf.stem; cn = f"{sn}Config"
        if cn in CHAIN:
            body, ext = find_config(ct, cn)
            if body is not None:
                configs[cn] = {"props": parse_props(body), "extends": ext}
                print(f"  Shape: {cn} ({len(configs[cn]['props'])} props, extends: {ext})")
        if sn == "Label":
            body2, ext2 = find_config(ct, "TagConfig")
            if body2 is not None:
                configs["TagConfig"] = {"props": parse_props(body2), "extends": ext2}
                print(f"  Sub: TagConfig ({len(configs['TagConfig']['props'])} props, extends: {ext2})")
    return configs

def resolve(name, configs, visited=None):
    if visited is None: visited = set()
    if name in visited: return []
    visited.add(name)
    cfg = configs.get(name)
    if not cfg: return []
    parent = cfg.get("extends")
    props = []
    if parent and parent in ALL_KNOWN:
        props = resolve(parent, configs, visited)
    own = cfg.get("props",[])
    on = {p["name"] for p in own}
    props = [p for p in props if p["name"] not in on]
    props.extend(own)
    return props

def main():
    OUT.mkdir(parents=True, exist_ok=True); LOG_DIR.mkdir(parents=True, exist_ok=True)
    ckpt = {}
    if os.path.exists(CP_FILE):
        try: ckpt = json.load(open(CP_FILE, encoding="utf-8"))
        except: pass
    processed = set(ckpt.get("processed", []))
    print("Konva.js Design Miner v2\nExtracting configs...\n")
    configs = extract_all()
    print(f"\nTotal: {len(configs)} configs\nProcessing shapes...\n")
    success = total_p = 0
    for cn in sorted(CHAIN.keys()):
        sn = cn.replace("Config","")
        marker = f"konva:{cn}"
        if marker in processed:
            print(f"  - {sn} (cached)"); success += 1; continue
        try:
            fps = resolve(cn, configs)
            if not fps: continue
            evts = [{"name":f"on{n}","description":f"Fires on {n.lower()}","parameters":["event"]} for n in ["Click","DblClick","MouseDown","MouseUp","MouseMove","MouseEnter","MouseLeave","DragStart","DragMove","DragEnd","TouchStart","TouchMove","TouchEnd","Wheel","ContextMenu"]]
            caps = CAPS.get(sn, {"supportsFreeformDrawing":False,"supportsPathOperations":False,"supportsAdvancedCorners":False,"supportsBlendModes":True,"supportsGradients":True})
            data = {"metadata":{"shapeName":sn,"source":"Konva.js","version":"10.3.0","extractedAt":datetime.now().strftime("%Y-%m-%d"),"category":"design"},"props":fps,"events":evts,"capabilities":caps}
            with open(OUT / f"{sn}_v2.json", "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)
            logging.info(f"{sn}: {len(fps)} props")
            print(f"  {sn}: {len(fps)} props")
            processed.add(marker); ckpt["processed"] = list(processed)
            json.dump(ckpt, open(CP_FILE, "w", encoding="utf-8"), indent=2)
            success += 1; total_p += len(fps)
        except Exception as e:
            err_logger.error(f"Error {cn}: {e}"); print(f"  ERROR {cn}: {e}")
    if "TagConfig" in configs:
        marker = "konva:TagConfig"
        if marker not in processed:
            try:
                fps = resolve("TagConfig", configs)
                if fps:
                    data = {"metadata":{"shapeName":"Tag","source":"Konva.js","version":"10.3.0","extractedAt":datetime.now().strftime("%Y-%m-%d"),"category":"design"},"props":fps,"events":[{"name":f"on{n}","description":f"Fires on {n.lower()}","parameters":["event"]} for n in ["Click","DblClick","MouseDown","MouseUp","MouseMove","MouseEnter","MouseLeave","DragStart","DragMove","DragEnd","TouchStart","TouchMove","TouchEnd","Wheel","ContextMenu"]],"capabilities":CAPS.get("Tag",{})}
                    with open(OUT / "Tag_v2.json", "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)
                    print(f"  Tag: {len(fps)} props")
                    processed.add(marker); ckpt["processed"] = list(processed)
                    json.dump(ckpt, open(CP_FILE, "w", encoding="utf-8"), indent=2)
                    success += 1; total_p += len(fps)
            except Exception as e: err_logger.error(f"Error Tag: {e}")
    print(f"\nDone. {success} shapes, {total_p} props")

if __name__ == "__main__":
    main()
