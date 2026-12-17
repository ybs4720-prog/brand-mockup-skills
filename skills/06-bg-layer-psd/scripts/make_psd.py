"""PSD 레이어 조립 (06-bg-layer-psd)

레이어 PNG들을 Photoshop(2020+) COM으로 한 PSD에 쌓고, 글자는 진짜 텍스트 레이어로 넣는다.
Photoshop이 안 되면 psd-tools로 픽셀 레이어 PSD(글자=래스터)로 대체.

사용:
  python make_psd.py spec.json
spec.json 예:
{
  "out": "C:/.../result.psd", "width": 1254, "height": 1254,
  "layers": [                      # 아래 → 위
    {"name": "01 배경", "png": "C:/.../bg_plate.png"},
    {"name": "02 캐릭터", "png": "C:/.../cut.png"},
    {"name": "03 앞 연기", "png": "C:/.../fog.png", "blend": "screen"},
    {"name": "04 장식", "png": "C:/.../ornament.png", "blend": "screen"}
  ],
  "texts": [ {"name": "상품명", "text": "Sample Title", "x": 90, "y": 70, "size": 22,
              "font": "TimesNewRomanPSMT", "color": [170,170,170], "opacity": 70} ]
}
누끼: rembg i -m birefnet-general src.png cut.png  (isnet-anime보다 퍼·뒷모습 깨끗)

폴더(그룹)·클리핑 마스크:
  "groups": [                      # 아래 → 위. "layers" 대신(또는 같이) 쓴다
    {"name": "BG", "layers": [{"name": "bg", "png": "..."}]},
    {"name": "INSET", "layers": [
        {"name": "INSET_MASK", "png": "..."},
        {"name": "INSET_사진넣기", "png": "...", "clip": true},   # 바로 아래 레이어에 클리핑
        {"name": "메모", "empty": true, "clip": true} ]}          # 빈 레이어(이름표용)
  ]
  레이어 옵션: "blend": "screen"|"multiply", "opacity": 0~100, "visible": false, "link": "키"(같은 키끼리 연결 → 같이 이동)
  폴더 안 폴더: {"name": "01_액세서리", "visible": true, "groups": [ {...}, {...} ]}

레이어 스타일 fx (그림자·글로우를 픽셀로 굽지 않고 "편집 가능한 효과"로):
  레이어 또는 폴더에 "style": {"shadow": {"opacity": 45, "angle": 120, "distance": 12, "size": 20, "color": [0,0,0]},
                              "glow":   {"opacity": 35, "size": 25, "color": [255,255,255]}}
  폴더에 걸면 그 폴더에 붙여넣는 모든 레이어에 자동 적용 (사진만 넣으면 그림자·글로우).
  "groups" 목록 안에 폴더 대신 레이어({"png":..} / {"empty":true})를 섞어 넣으면 폴더 사이 최상위 레이어가 된다.
  빈 폴더: {"name": "LOGO_여기에", "layers": []}
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")


def js_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def build_jsx(spec: dict) -> str:
    L = []
    L.append("app.displayDialogs = DialogModes.NO; app.preferences.rulerUnits = Units.PIXELS; app.preferences.typeUnits = TypeUnits.PIXELS;")
    L.append(f"var doc = app.documents.add({spec['width']}, {spec['height']}, 72, {js_str(os.path.basename(spec['out']))}, NewDocumentMode.RGB, DocumentFill.TRANSPARENT);")
    L.append("var __base = doc.artLayers[0];")
    L.append("""function addPng(path, name){
  var src = app.open(new File(path));
  src.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
  src.close(SaveOptions.DONOTSAVECHANGES);
  app.activeDocument = doc;
  var l = doc.layers[0]; l.name = name; return l;
}
function addEmpty(name){ app.activeDocument = doc; var l = doc.artLayers.add(); l.name = name; return l; }
function opts(l, blend, opacity, visible){
  if (blend == 'screen') l.blendMode = BlendMode.SCREEN;
  if (blend == 'multiply') l.blendMode = BlendMode.MULTIPLY;
  if (blend == 'overlay') l.blendMode = BlendMode.OVERLAY;
  if (opacity >= 0) l.opacity = opacity;
  if (!visible) l.visible = false;
}
function fxStyle(target, st){   // 드롭 섀도 + 외부 광선 = 진짜 레이어 효과(fx). 폴더에도 걸린다
  app.activeDocument = doc; doc.activeLayer = target;
  var c = charIDToTypeID, fx = new ActionDescriptor();
  fx.putUnitDouble(c('Scl '), c('#Prc'), 100);
  function rgb(a){ var d = new ActionDescriptor(); d.putDouble(c('Rd  '), a[0]); d.putDouble(c('Grn '), a[1]); d.putDouble(c('Bl  '), a[2]); return d; }
  if (st.shadow) { var s = st.shadow, d = new ActionDescriptor();
    d.putBoolean(c('enab'), true); d.putEnumerated(c('Md  '), c('BlnM'), c('Mltp'));
    d.putObject(c('Clr '), c('RGBC'), rgb(s.color || [0,0,0]));
    d.putUnitDouble(c('Opct'), c('#Prc'), s.opacity); d.putBoolean(c('uglg'), false);
    d.putUnitDouble(c('lagl'), c('#Ang'), s.angle === undefined ? 120 : s.angle);
    d.putUnitDouble(c('Dstn'), c('#Pxl'), s.distance); d.putUnitDouble(c('Ckmt'), c('#Pxl'), s.spread || 0);
    d.putUnitDouble(c('blur'), c('#Pxl'), s.size); d.putUnitDouble(c('Nose'), c('#Prc'), 0);
    d.putBoolean(c('AntA'), false); d.putBoolean(stringIDToTypeID('layerConceals'), true);
    fx.putObject(c('DrSh'), c('DrSh'), d); }
  if (st.glow) { var g = st.glow, e = new ActionDescriptor();
    e.putBoolean(c('enab'), true); e.putEnumerated(c('Md  '), c('BlnM'), c('Scrn'));
    e.putObject(c('Clr '), c('RGBC'), rgb(g.color || [255,255,255]));
    e.putUnitDouble(c('Opct'), c('#Prc'), g.opacity); e.putEnumerated(c('GlwT'), c('BETE'), c('SfBL'));
    e.putUnitDouble(c('Ckmt'), c('#Prc'), g.spread || 0); e.putUnitDouble(c('blur'), c('#Pxl'), g.size);
    e.putUnitDouble(c('Nose'), c('#Prc'), 0); e.putUnitDouble(c('ShdN'), c('#Prc'), 0);
    e.putBoolean(c('AntA'), false); e.putUnitDouble(c('Inpr'), c('#Prc'), 50);
    fx.putObject(c('OrGl'), c('OrGl'), e); }
  if (st.stroke) { var k = st.stroke, f = new ActionDescriptor();   // 획(바깥) = 스티커 테두리
    f.putBoolean(c('enab'), true); f.putEnumerated(c('Styl'), c('FStl'), c('OutF'));
    f.putEnumerated(c('PntT'), c('FrFl'), c('SClr')); f.putEnumerated(c('Md  '), c('BlnM'), c('Nrml'));
    f.putUnitDouble(c('Opct'), c('#Prc'), k.opacity === undefined ? 100 : k.opacity);
    f.putUnitDouble(c('Sz  '), c('#Pxl'), k.size); f.putObject(c('Clr '), c('RGBC'), rgb(k.color || [255,255,255]));
    fx.putObject(c('FrFX'), c('FrFX'), f); }
  var r = new ActionReference(); r.putProperty(c('Prpr'), c('Lefx')); r.putEnumerated(c('Lyr '), c('Ordn'), c('Trgt'));
  var a = new ActionDescriptor(); a.putReference(c('null'), r); a.putObject(c('T   '), c('Lefx'), fx);
  executeAction(c('setd'), a, DialogModes.NO);
}
var __lk = {};
function linkTo(l, key){ if (__lk[key]) { try { l.link(__lk[key]); } catch(e) {} } else { __lk[key] = l; } }""")

    def layer_js(ly, grp=None):
        make = f"addEmpty({js_str(ly['name'])})" if ly.get("empty") else f"addPng({js_str(ly['png'])}, {js_str(ly['name'])})"
        out = f"(function(){{ var l = {make};"
        if grp:
            out += f" l.move({grp}, ElementPlacement.INSIDE);"
        if ly.get("clip"):
            out += " l.grouped = true;"
        if ly.get("link"):          # 같은 link 값끼리 연결(같이 움직임) — 상품+그림자
            out += f" linkTo(l, {js_str(ly['link'])});"
        if ly.get("style"):
            out += f" fxStyle(l, {json.dumps(ly['style'])});"
        out += f" opts(l, {js_str(ly.get('blend', ''))}, {ly.get('opacity', -1)}, {'true' if ly.get('visible', True) else 'false'}); }})();"
        return out

    for ly in spec.get("layers", []):
        L.append(layer_js(ly))
    counter = [0]

    def group_js(g, parent="doc"):   # 폴더 안 폴더 가능: {"name":..., "groups":[...]} / "visible": false 로 숨김
        counter[0] += 1
        v = f"g{counter[0]}"
        L.append(f"app.activeDocument = doc; var {v} = {parent}.layerSets.add(); {v}.name = {js_str(g['name'])};")
        for ly in g.get("layers", []):
            L.append(layer_js(ly, v))
        for sub in g.get("groups", []):
            group_js(sub, v)
        if g.get("style"):           # 폴더 fx — 안에 넣는 레이어 전부에 적용
            L.append(f"fxStyle({v}, {json.dumps(g['style'])});")
        if not g.get("visible", True):
            L.append(f"{v}.visible = false;")

    for g in spec.get("groups", []):
        if "png" in g or g.get("empty"):     # 폴더 사이에 끼는 최상위 레이어
            L.append(layer_js(g))
        else:
            group_js(g)
    for t in spec.get("texts", []):
        r, g, b = t.get("color", [170, 170, 170])
        L.append(f"""(function(){{
  var l = doc.artLayers.add(); l.kind = LayerKind.TEXT; l.name = {js_str(t['name'])};
  var ti = l.textItem; ti.contents = {js_str(t['text'])}; ti.size = {t.get('size', 20)};
  try {{ ti.font = {js_str(t.get('font', 'TimesNewRomanPSMT'))}; }} catch(e) {{}}
  var c = new SolidColor(); c.rgb.red = {r}; c.rgb.green = {g}; c.rgb.blue = {b}; ti.color = c;
  ti.position = [{t['x']}, {t['y']}]; l.opacity = {t.get('opacity', 70)};
}})();""")
    # remove the empty base layer created with the document
    L.append("try { __base.remove(); } catch(e) {}")
    L.append(f"""var opt = new PhotoshopSaveOptions(); opt.layers = true; opt.embedColorProfile = true;
doc.saveAs(new File({js_str(spec['out'])}), opt, true, Extension.LOWERCASE);
doc.close(SaveOptions.DONOTSAVECHANGES);
'OK';""")
    return "\n".join(L)


def via_photoshop(spec: dict) -> bool:
    try:
        import win32com.client
        app = win32com.client.Dispatch("Photoshop.Application")
        jsx = build_jsx(spec)
        path = os.path.splitext(spec["out"])[0] + "_build.jsx"
        with open(path, "w", encoding="utf-8-sig") as f:
            f.write(jsx)
        res = app.DoJavaScriptFile(path)
        print("photoshop:", res)
        return os.path.exists(spec["out"])
    except Exception as e:  # noqa: BLE001
        print("photoshop 실패:", e)
        return False


def via_psdtools(spec: dict) -> bool:
    from PIL import Image, ImageDraw, ImageFont
    from psd_tools import PSDImage
    from psd_tools.api.layers import PixelLayer
    from psd_tools.constants import BlendMode
    psd = PSDImage.new("RGB", (spec["width"], spec["height"]))
    flat = list(spec.get("layers", []))
    def _flat(g, pre=""):  # 대체 경로: 폴더·클리핑 없이 "그룹/이름" 평면 레이어
        out = [dict(ly, name=pre + g["name"] + "/" + ly["name"]) for ly in g.get("layers", []) if not ly.get("empty")]
        for sub in g.get("groups", []):
            out += _flat(sub, pre + g["name"] + "/")
        return out
    for g in spec.get("groups", []):
        flat += _flat(g)
    for ly in flat:
        im = Image.open(ly["png"]).convert("RGBA")
        layer = PixelLayer.frompil(im, psd, ly["name"])
        if ly.get("blend") == "screen":
            layer.blend_mode = BlendMode.SCREEN
        psd.append(layer)
    for t in spec.get("texts", []):
        im = Image.new("RGBA", (spec["width"], spec["height"]), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", int(t.get("size", 20) * 1.33))
        r, g, b = t.get("color", [170, 170, 170])
        d.text((t["x"], t["y"] - int(t.get("size", 20))), t["text"], font=f, fill=(r, g, b, int(255 * t.get("opacity", 70) / 100)))
        psd.append(PixelLayer.frompil(im, psd, t["name"] + " (래스터)"))
    psd.save(spec["out"])
    return True


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    ok = via_photoshop(spec) if "--no-ps" not in sys.argv else False
    if not ok:
        print("→ psd-tools 대체")
        via_psdtools(spec)
    print("saved:", spec["out"])
