"""纯代码生成「学习工作台」紫色书本图标、启动画面并写入 iOS Info.plist 权限说明。"""
from pathlib import Path
import json
import plistlib
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def draw_master():
    S = 2048
    im = Image.new("RGB", (S, S), "#6a48c8")
    d = ImageDraw.Draw(im)
    c0, c1 = (119, 86, 214), (95, 63, 184)
    for y in range(S):
        t = y / S
        col = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        d.line((0, y, S, y), fill=col, width=1)
    d.ellipse((S*0.18, S*0.12, S*0.95, S*0.86), fill=(116, 82, 206))
    d.rounded_rectangle((S*0.16, S*0.25, S*0.84, S*0.79), radius=S*0.06, fill=(70, 42, 150))
    d.polygon([(S*0.17, S*0.22), (S*0.48, S*0.28), (S*0.50, S*0.30), (S*0.50, S*0.74), (S*0.47, S*0.71), (S*0.17, S*0.68)], fill="#ffffff")
    d.polygon([(S*0.83, S*0.22), (S*0.52, S*0.28), (S*0.50, S*0.30), (S*0.50, S*0.74), (S*0.53, S*0.71), (S*0.83, S*0.68)], fill="#f6f3ff")
    for i in range(4):
        yy = S*(0.33 + i*0.078)
        d.rounded_rectangle((S*0.23, yy, S*0.44, yy + S*0.026), radius=S*0.013, fill="#d6c9fa")
    cx, cy, r = S*0.74, S*0.71, S*0.155
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill="#ffffff")
    d.ellipse((cx-r*0.86, cy-r*0.86, cx+r*0.86, cy+r*0.86), fill="#22b8a6")
    w = int(S*0.042)
    pts = [(cx - r*0.42, cy + r*0.02), (cx - r*0.10, cy + r*0.34), (cx + r*0.46, cy - r*0.28)]
    d.line(pts, fill="#ffffff", width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0]-w/2, p[1]-w/2, p[0]+w/2, p[1]+w/2), fill="#ffffff")
    return im.resize((1024, 1024), Image.LANCZOS)


def mode_web(master):
    icons = ROOT / "public" / "icons"
    icons.mkdir(parents=True, exist_ok=True)
    for sz, name in [(180, "icon-180.png"), (192, "icon-192.png"), (512, "icon-512.png")]:
        master.resize((sz, sz), Image.LANCZOS).save(icons / name, optimize=True)
    mask = Image.new("RGB", (1024, 1024), "#6344c4")
    inner = master.resize((780, 780), Image.LANCZOS)
    m = Image.new("L", (780, 780), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 780, 780), radius=140, fill=255)
    mask.paste(inner, (122, 122), m)
    mask.resize((512, 512), Image.LANCZOS).save(icons / "icon-512-maskable.png", optimize=True)
    manifest = {
        "name": "一品鲜", "short_name": "一品鲜", "lang": "zh-CN",
        "start_url": "./index.html", "scope": "./", "display": "standalone", "orientation": "any",
        "background_color": "#f5f7fc", "theme_color": "#5f3fb8",
        "icons": [
            {"src": "./icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "./icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "./icons/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (ROOT / "public" / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("web icons & manifest generated")


def mode_ios(master):
    app = ROOT / "ios" / "App" / "App"
    master.save(app / "Assets.xcassets" / "AppIcon.appiconset" / "AppIcon-512@2x.png", optimize=True)
    splash_bg = Image.new("RGB", (2732, 2732), "#f5f7fc")
    logo = master.resize((720, 720), Image.LANCZOS)
    mask = Image.new("L", (720, 720), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 720, 720), radius=162, fill=255)
    splash_bg.paste(logo, ((2732 - 720) // 2, (2732 - 720) // 2), mask)
    for name in ["splash-2732x2732.png", "splash-2732x2732-1.png", "splash-2732x2732-2.png"]:
        splash_bg.save(app / "Assets.xcassets" / "Splash.imageset" / name, optimize=True)
    pl_path = app / "Info.plist"
    pl = plistlib.loads(pl_path.read_bytes())
    pl["CFBundleDisplayName"] = "一品鲜"
    pl["CFBundleShortVersionString"] = "2.1.1"
    pl["CFBundleVersion"] = "211"
    pl["NSCameraUsageDescription"] = "需要调用摄像头拍摄错题和手写笔记，用于还原干净试题。"
    pl["NSPhotoLibraryUsageDescription"] = "需要读取相册中的错题、试卷和笔记照片进行整理。"
    pl["NSPhotoLibraryAddUsageDescription"] = "需要把整理后的题目图片保存到相册。"
    pl["UIApplicationSupportsIndirectInputEvents"] = True
    pl["ITSAppUsesNonExemptEncryption"] = False
    # 在 iPad「文件 App -> 我的 iPad -> 一品鲜」暴露 Documents 下的「备份」「导出」文件夹
    pl["UIFileSharingEnabled"] = True
    pl["LSSupportsOpeningDocumentsInPlace"] = True
    pl["LSApplicationCategoryType"] = "public.app-category.education"
    # 隐藏 iPad 顶部状态栏（左上角时钟、镜像/方向图标与右上角电量），原生沉浸观感
    pl["UIStatusBarHidden"] = True
    pl["UIViewControllerBasedStatusBarAppearance"] = False
    # 苹果 ATS 规范：默认全部 HTTPS，显式关闭任意明文 HTTP 请求
    pl["NSAppTransportSecurity"] = {"NSAllowsArbitraryLoads": False}
    # iPad 支持横屏左右与竖屏，配合内置自适应布局
    pl["UISupportedInterfaceOrientations"] = [
        "UIInterfaceOrientationPortrait",
        "UIInterfaceOrientationLandscapeLeft",
        "UIInterfaceOrientationLandscapeRight",
    ]
    pl_path.write_bytes(plistlib.dumps(pl, fmt=plistlib.FMT_XML, sort_keys=False))
    print("ios icons, splash, Info.plist updated")


if __name__ == "__main__":
    m = draw_master()
    mode = sys.argv[1] if len(sys.argv) > 1 else "web"
    if mode == "web":
        mode_web(m)
    else:
        mode_ios(m)
