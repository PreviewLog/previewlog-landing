#!/usr/bin/env python3
"""site/ 의 HTML에서 sitemap.xml 을 생성한다.

색인 대상 판정은 페이지 자신이 선언한 내용만 믿는다.
  - <meta name="robots" ... noindex ...> 가 있으면 제외한다.
  - _redirects 의 리다이렉트 출발지는 제외한다.
  - URL 은 <link rel="canonical"> 값을 그대로 쓴다. 같은 canonical 이
    여러 번 나오면 한 번만 싣는다.
lastmod 는 git 의 마지막 커밋 날짜를 쓰고, 커밋되지 않은 변경이 있으면
파일의 수정 날짜를 쓴다.

사용법:  python3 scripts/generate_sitemap.py [--check]
  --check 를 주면 파일을 쓰지 않고 현재 sitemap.xml 과 다른지만 알린다.
"""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SITEMAP = SITE / "sitemap.xml"

# 경로별 색인 우선순위와 갱신 주기. 여기에 없는 페이지는 기본값을 쓴다.
HINTS: dict[str, tuple[str, str]] = {
    "/": ("1.0", "weekly"),
    "/requirements": ("0.8", "monthly"),
    "/install": ("0.8", "monthly"),
    "/changelog": ("0.7", "weekly"),
    "/business": ("0.7", "monthly"),
    "/refund": ("0.7", "monthly"),
    "/terms": ("0.5", "monthly"),
    "/privacy": ("0.5", "monthly"),
}
DEFAULT_HINT = ("0.5", "monthly")

CANONICAL = re.compile(r'<link\s+rel="canonical"\s+href="([^"]+)"\s*/?>', re.S)
ROBOTS = re.compile(r'<meta\s+name="robots"\s+content="([^"]*)"', re.I | re.S)


def redirect_sources() -> set[str]:
    """_redirects 의 출발지 경로 집합. 그 경로의 파일은 직접 서빙되지 않는다."""
    path = SITE / "_redirects"
    if not path.exists():
        return set()
    sources: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        src = line.split()[0]
        sources.add(src)
        if src.endswith(".html"):
            sources.add(src[: -len(".html")])
        else:
            sources.add(src + ".html")
    return sources


def last_modified(path: Path) -> str:
    """git 기준 마지막 커밋 날짜. 커밋되지 않은 변경이 있으면 파일 수정 날짜."""
    rel = path.relative_to(ROOT).as_posix()
    try:
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", rel],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
        if not dirty:
            out = subprocess.run(
                ["git", "log", "-1", "--format=%cs", "--", rel],
                cwd=ROOT, capture_output=True, text=True, check=True,
            ).stdout.strip()
            if out:
                return out
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).date().isoformat()


def collect() -> list[tuple[str, str, str, str]]:
    skip = redirect_sources()
    seen: set[str] = set()
    rows: list[tuple[str, str, str, str]] = []

    for html in sorted(SITE.glob("*.html")):
        route = "/" + html.name
        if route in skip or route[: -len(".html")] in skip:
            continue

        text = html.read_text(encoding="utf-8")

        robots = ROBOTS.search(text)
        if robots and "noindex" in robots.group(1).lower():
            continue

        canonical = CANONICAL.search(text)
        if not canonical:
            print(f"  건너뜀: {html.name} — canonical 이 없다", file=sys.stderr)
            continue

        loc = canonical.group(1)
        if loc in seen:
            continue
        seen.add(loc)

        path = "/" + loc.split("://", 1)[-1].split("/", 1)[-1] if "://" in loc else loc
        path = path.rstrip("/") or "/"
        priority, changefreq = HINTS.get(path, DEFAULT_HINT)
        rows.append((loc, last_modified(html), changefreq, priority))

    rows.sort(key=lambda r: (-float(r[3]), r[0]))
    return rows


def render(rows: list[tuple[str, str, str, str]]) -> str:
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, changefreq, priority in rows:
        out += ["  <url>",
                f"    <loc>{loc}</loc>",
                f"    <lastmod>{lastmod}</lastmod>",
                f"    <changefreq>{changefreq}</changefreq>",
                f"    <priority>{priority}</priority>",
                "  </url>"]
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def main() -> int:
    check = "--check" in sys.argv[1:]
    rows = collect()
    if not rows:
        print("색인할 페이지를 찾지 못했다.", file=sys.stderr)
        return 1

    new = render(rows)
    old = SITEMAP.read_text(encoding="utf-8") if SITEMAP.exists() else ""

    if check:
        if new == old:
            print(f"sitemap.xml 은 최신이다 ({len(rows)}개 URL).")
            return 0
        print("sitemap.xml 이 현재 페이지와 다르다. 인자 없이 다시 실행하면 갱신된다.", file=sys.stderr)
        return 1

    if new == old:
        print(f"변경 없음 ({len(rows)}개 URL).")
        return 0

    SITEMAP.write_text(new, encoding="utf-8")
    print(f"sitemap.xml 을 갱신했다 ({len(rows)}개 URL, 기준일 {date.today().isoformat()}).")
    for loc, lastmod, _, priority in rows:
        print(f"  {priority}  {lastmod}  {loc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
