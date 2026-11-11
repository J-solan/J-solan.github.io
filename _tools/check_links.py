#!/usr/bin/env python3
"""Comprueba que los enlaces internos del portfolio apuntan a archivos (y anclas) que existen.

Uso (desde la raíz del repo): python3 _tools/check_links.py
Sale con código 1 si algo falla. Jekyll no publica las carpetas que empiezan por "_".
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path.cwd()
EXTERNAL_OK = {"/zepp-dashboard/"}  # lo publica el repo J-solan/zepp-dashboard
SKIP = ("projects/unizar/haskell-rendering/docs/", "nuevo/", "_tools/", ".git/", ".claude/")
ATTR = re.compile(r'(?:href|src|poster)="([^"#?\'][^"\']*)"')  # sin ' = fuera cadenas JS inline
ROUTE = re.compile(r'(?:route|image|demo): "([^"]+)"')


def target(base: Path, url: str) -> Path | None:
    parts = urlsplit(url)
    if parts.scheme or parts.netloc or url.startswith(("data:", "mailto:")):
        return None
    path = unquote(parts.path)
    file = ROOT / path.lstrip("/") if path.startswith("/") else base / path
    return file / "index.html" if path.endswith("/") or file.is_dir() else file


errors = []
pages = [p for p in ROOT.rglob("*.html") if not p.relative_to(ROOT).as_posix().startswith(SKIP)]
checked = 0
for page in pages:
    for url in ATTR.findall(page.read_text(encoding="utf-8", errors="ignore")):
        if url in EXTERNAL_OK:
            continue
        file = target(page.parent, url)
        if file is None:
            continue
        checked += 1
        fragment = urlsplit(url).fragment
        if not file.exists():
            errors.append(f"{page.relative_to(ROOT)}: {url}")
        elif fragment and f'id="{fragment}"' not in file.read_text(encoding="utf-8", errors="ignore"):
            errors.append(f"{page.relative_to(ROOT)}: {url} (no existe el ancla)")

for url in ROUTE.findall((ROOT / "data/projects.js").read_text(encoding="utf-8")):
    if url in EXTERNAL_OK:
        continue
    checked += 1
    if not target(ROOT, url).exists():
        errors.append(f"data/projects.js: {url}")

print("\n".join(errors) or f"OK: {checked} enlaces internos en {len(pages)} páginas")
sys.exit(1 if errors else 0)
