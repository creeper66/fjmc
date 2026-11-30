# -*- coding: utf-8 -*-
"""整理 images/cos 与 images/scene：
1) 文件名统一成 cos-01.jpg / scene-01.jpg（小写英文，可安全挂 Cloudflare）
2) 长边超过 1600px 的缩到 1600，PNG 转 JPG，压到 400KB 上下
3) 为每张原图生成 720 宽的缩略图 xxx-sm.jpg（页面直接引用，点开看原图）
4) 重写 js/photos.js 清单（只含原图，不含 -sm 缩略图）

用法：python tools/organize_photos.py
"""
import io, os, re, json
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_EDGE = 1600
QUALITY = 82
SM_WIDTH = 720
SM_QUALITY = 86

def safe_target(dirpath, prefix, used, idx):
    while True:
        name = "%s-%02d.jpg" % (prefix, idx)
        if name not in used and not os.path.exists(os.path.join(dirpath, name)):
            used.add(name)
            return name, idx + 1
        idx += 1

def is_sm(n):
    """缩略图 scene-01-sm.jpg 不参与整理，也不写进 photos.js。"""
    return n.lower().endswith("-sm.jpg")

def make_sm(p):
    """按 720 宽生成同名 -sm 缩略图（原图更窄时保持原尺寸）。"""
    base, ext = os.path.splitext(p)
    smp = base + "-sm.jpg"
    im = ImageOps.exif_transpose(Image.open(p))
    if im.mode not in ("RGB", "L"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        im = im.convert("RGBA")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    w, h = im.size
    if w > SM_WIDTH:
        im = im.resize((SM_WIDTH, round(h * SM_WIDTH / w)), Image.LANCZOS)
    im.save(smp, "JPEG", quality=SM_QUALITY, optimize=True, progressive=True)

def process(sub, prefix):
    d = os.path.join(ROOT, "images", sub)
    os.makedirs(d, exist_ok=True)
    files = sorted([n for n in os.listdir(d) if os.path.splitext(n)[1].lower() in (".jpg", ".jpeg", ".png", ".webp") and not is_sm(n)])
    used = set(n for n in os.listdir(d) if re.match(r'^%s-\d+\.jpg$' % prefix, n))
    idx = 1
    for n in files:
        p = os.path.join(d, n)
        valid = re.match(r'^%s-\d+\.jpg$' % prefix, n) is not None
        try:
            im = Image.open(p)
        except Exception as e:
            print("跳过（打不开）", n, e)
            continue
        im = ImageOps.exif_transpose(im)
        need_resize = max(im.size) > MAX_EDGE
        need_convert = n.lower().endswith((".png", ".webp", ".jpeg")) or not valid
        need_weight = os.path.getsize(p) > 480 * 1024
        if valid and not need_resize and not need_weight and n.lower().endswith(".jpg"):
            print("保留", n)
            continue
        if need_convert or not valid:
            target, idx = safe_target(d, prefix, used, idx)
        else:
            target = n
        if im.mode not in ("RGB", "L"):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            im = im.convert("RGBA")
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        if need_resize:
            im.thumbnail((MAX_EDGE, MAX_EDGE), Image.LANCZOS)
        out = os.path.join(d, target)
        tmp = out + ".tmp.jpg"
        im.save(tmp, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        if os.path.exists(out) and target != n:
            os.remove(out)
        os.replace(tmp, out)
        if n != target:
            os.remove(p)
        print(n, "->", target, "%.0fKB" % (os.path.getsize(out) / 1024))
    keep = sorted([n for n in os.listdir(d) if n.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')) and not is_sm(n)])
    for n in keep:
        make_sm(os.path.join(d, n))
    return keep

cos = process("cos", "cos")
scene = process("scene", "scene")

js = '/* 自动生成：python tools/organize_photos.py */\nwindow.SITE_PHOTOS = {\n'
js += '  cos: ' + json.dumps(cos, ensure_ascii=False, indent=2).replace('\n', '\n  ') + ',\n'
js += '  scene: ' + json.dumps(scene, ensure_ascii=False, indent=2).replace('\n', '\n  ') + '\n};\n'
io.open(os.path.join(ROOT, "js", "photos.js"), "w", encoding="utf-8").write(js)
total = sum(os.path.getsize(os.path.join(ROOT, "images", s, n)) for s, lst in (("cos", cos), ("scene", scene)) for n in lst)
print("cos", len(cos), "scene", len(scene), "合计 %.1f MB" % (total / 1024 / 1024))

