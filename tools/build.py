"""src/*.html -> _site/ : 홈 화면 앱용 head 태그를 넣어 배포 폴더를 만든다."""
import pathlib, shutil
root = pathlib.Path(__file__).resolve().parent.parent
out = root / "_site"
shutil.rmtree(out, ignore_errors=True)
out.mkdir()
HEAD = """
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="icon" type="image/svg+xml" href="icons/icon.svg">
<meta name="theme-color" content="#111214">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="모닝브리핑">
"""
def page(src, dst):
    html = (root / "src" / src).read_text(encoding="utf-8")
    html = html.replace('content="width=device-width, initial-scale=1"',
                        'content="width=device-width, initial-scale=1, viewport-fit=cover"', 1)
    html = html.replace("</head>", HEAD + "</head>", 1)
    (out / dst).write_text(html, encoding="utf-8")
page("mobile.html", "index.html")
page("desktop.html", "desktop.html")
for extra in (root / "src").iterdir():  # widget.json 등 HTML 외 파일은 그대로 공개
    if extra.is_file() and extra.suffix != ".html":
        shutil.copy(extra, out / extra.name)
shutil.copy(root / "manifest.webmanifest", out)
if (root / "src" / "widget.json").exists():
    shutil.copy(root / "src" / "widget.json", out)  # 아이폰 위젯 데이터
shutil.copytree(root / "icons", out / "icons")
(out / ".nojekyll").write_text("")
print("built", sorted(p.name for p in out.iterdir()))
