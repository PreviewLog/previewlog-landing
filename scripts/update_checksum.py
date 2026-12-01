#!/usr/bin/env python3
"""공개 중인 macOS DMG 의 SHA-256 을 구해 install.html 의 표기를 갱신한다.

릴리스할 때마다 손으로 적으면 값이 옛 버전에 머무르기 쉽다. 이 스크립트는
운영에 실제로 서빙되는 파일을 기준으로 버전과 해시를 함께 맞춘다.

  python3 scripts/update_checksum.py                 # 내려받아 계산하고 갱신
  python3 scripts/update_checksum.py --dmg <경로>     # 이미 받아 둔 파일을 쓴다
  python3 scripts/update_checksum.py --check         # 쓰지 않고 최신인지만 본다
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALL = ROOT / "site" / "install.html"
DOWNLOAD_URL = "https://previewlog.bldnex.com/download/mac"
LATEST_JSON = "https://previewlog.bldnex.com/updates/latest.json"

BLOCK = re.compile(
    r'(<div class="notice-box" id="checksum">.*?</div>)', re.S
)


def _curl(*args: str) -> str:
    """curl 로 가져온다. 이 환경의 python 은 인증서 번들이 없어 urllib 이 막힌다."""
    out = subprocess.run(
        ["curl", "-sS", "--fail", "--max-time", "60", *args],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        raise RuntimeError(f"curl 실패: {' '.join(args)}\n{out.stderr.strip()}")
    return out.stdout.strip()


def current_version() -> str:
    return json.loads(_curl(LATEST_JSON))["version"]


def resolve_dmg_url() -> str:
    url = _curl("-o", "/dev/null", "-w", "%{redirect_url}", DOWNLOAD_URL)
    if not url:
        raise RuntimeError(f"{DOWNLOAD_URL} 이 리다이렉트하지 않는다")
    return url


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_to(tmp: Path) -> Path:
    url = resolve_dmg_url()
    dest = tmp / url.rsplit("/", 1)[-1]
    print(f"내려받는 중: {url}", file=sys.stderr)
    subprocess.run(["curl", "-sSL", "--fail", "-o", str(dest), url], check=True)
    return dest


def render(version: str, digest: str, filename: str) -> str:
    return f"""<div class="notice-box" id="checksum">
          <b>설치 파일 무결성 확인 (v{version})</b>
          <p>
            받은 파일이 배포본과 같은지 확인하려면 터미널에서 아래를 실행해
            값이 일치하는지 보세요.
          </p>
          <p><code>shasum -a 256 {filename}</code></p>
          <p><code class="checksum-value">{digest}</code></p>
          <p class="fine">
            값이 다르면 내려받다 손상되었거나 배포본이 아닙니다. 다시 받아도
            같다면 <a href="mailto:support@bldnex.com">support@bldnex.com</a>
            으로 알려주세요.
          </p>
        </div>"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dmg", type=Path, help="이미 받아 둔 DMG 경로")
    ap.add_argument("--check", action="store_true", help="쓰지 않고 최신인지만 본다")
    args = ap.parse_args()

    version = current_version()
    filename = resolve_dmg_url().rsplit("/", 1)[-1]

    if args.dmg:
        if not args.dmg.exists():
            print(f"파일이 없다: {args.dmg}", file=sys.stderr)
            return 1
        digest = sha256_of(args.dmg)
    else:
        with tempfile.TemporaryDirectory() as td:
            digest = sha256_of(download_to(Path(td)))

    html = INSTALL.read_text(encoding="utf-8")
    block = render(version, digest, filename)

    if BLOCK.search(html):
        new = BLOCK.sub(lambda _: block, html, count=1)
    else:
        anchor = '        <div class="notice-box">\n          <b>Windows 버전 출시 예정</b>'
        if anchor not in html:
            print("install.html 에서 삽입 위치를 찾지 못했다.", file=sys.stderr)
            return 1
        new = html.replace(anchor, "        " + block + "\n\n" + anchor, 1)

    if args.check:
        if new == html:
            print(f"install.html 의 체크섬은 최신이다 (v{version}).")
            return 0
        print(f"install.html 의 체크섬이 현재 배포본과 다르다 (v{version}).", file=sys.stderr)
        return 1

    if new == html:
        print(f"변경 없음 (v{version}, {digest[:16]}…).")
        return 0

    INSTALL.write_text(new, encoding="utf-8")
    print(f"install.html 을 갱신했다.\n  버전: v{version}\n  파일: {filename}\n  SHA-256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
