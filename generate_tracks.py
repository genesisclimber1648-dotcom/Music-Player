#!/usr/bin/env python3
"""
media/ フォルダ内の MP4（および M4A / MP3）を自動スキャンし、
同じファイル名のジャケット画像（images/）と歌詞（lyrics/）を紐づけて
tracks.js を自動生成するスクリプトです。

・genres.json で複数ジャンルを設定可能。未分類曲は「その他」
・media/ジャンル名/ に置いた曲 → フォルダ名がそのままジャンル名になります
"""

import json
import re
from pathlib import Path
from urllib.parse import quote

MEDIA_DIR = Path("media")
IMAGES_DIR = Path("images")
LYRICS_DIR = Path("lyrics")
OUTPUT_FILE = Path("tracks.js")

AUDIO_EXTS = {".mp4", ".m4a", ".mp3"}
IMAGE_EXTS = [".jpg", ".jpeg", ".png", ".webp"]


# 表示と並べ替えにだけ使い、音源や関連ファイルの参照先は維持する。
DISPLAY_TITLES = {
    "01_Solitary_Flight_FC.mp3": "Solitary_Fight_FC",
    "Shura_FC.mp3": "Shura_no_Mon_01_FC",
}


def display_title(path: Path) -> str:
    return DISPLAY_TITLES.get(path.relative_to(MEDIA_DIR).as_posix(), path.stem)


def natural_sort_key(path: Path):
    # 曲名の先頭の The だけを並べ替え時に除外。ファイル名では空白の代わりに _ も使う。
    title = re.sub(r"^the[\s_]+", "", display_title(path), flags=re.IGNORECASE)
    sort_path = path.with_name(title + path.suffix) if title else path
    parts = re.split(r"(\d+)", str(sort_path).lower())
    return [int(p) if p.isdigit() else p for p in parts], str(path)


def find_cover(stem: str) -> str:
    if not IMAGES_DIR.exists():
        return ""
    for ext in IMAGE_EXTS:
        for candidate in IMAGES_DIR.iterdir():
            if candidate.is_file() and candidate.stem == stem and candidate.suffix.lower() == ext:
                rel = candidate.as_posix()
                return "./" + quote(rel, safe="/")
    return ""


def read_lyrics(stem: str) -> str:
    if not LYRICS_DIR.exists():
        return ""
    for candidate in LYRICS_DIR.iterdir():
        if candidate.is_file() and candidate.stem == stem and candidate.suffix.lower() == ".txt":
            for enc in ("utf-8-sig", "utf-8", "cp932"):
                try:
                    return candidate.read_text(encoding=enc).strip()
                except UnicodeDecodeError:
                    continue
    return ""


def main():
    tracks = []
    config = Path("genres.json")
    groups = json.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
    memberships = {}
    for name, paths in groups.items():
        if not name.strip() or name in ("すべて", "お気に入り", "その他") or not isinstance(paths, list):
            raise ValueError(f"genres.json のジャンル設定を確認してください（{name}）")
        for path in paths:
            memberships.setdefault(path, []).append(name)

    if MEDIA_DIR.exists():
        media_files = [
            p for p in MEDIA_DIR.rglob("*")
            if p.is_file() and p.suffix.lower() in AUDIO_EXTS
        ]
        # 同じフォルダに同名のMP4があれば、他形式は一覧から除外する。
        mp4_stems = {p.with_suffix("") for p in media_files if p.suffix.lower() == ".mp4"}
        media_files = [
            p for p in media_files
            if p.suffix.lower() == ".mp4" or p.with_suffix("") not in mp4_stems
        ]
        media_files.sort(key=natural_sort_key)

        for idx, file_path in enumerate(media_files, start=1):
            rel_from_media = file_path.relative_to(MEDIA_DIR)
            labels = list(memberships.get(rel_from_media.as_posix(), []))
            if len(rel_from_media.parts) > 1:
                labels.append(rel_from_media.parts[0])
            labels = list(dict.fromkeys(labels)) or ["その他"]

            stem = file_path.stem
            rel_posix = file_path.as_posix()
            tracks.append({
                "id": f"track_{idx:04d}",
                "title": display_title(file_path),
                "genres": labels,
                "genre": " / ".join(labels),
                "src": "./" + quote(rel_posix, safe="/"),
                "cover": find_cover(stem),
                "lyrics": read_lyrics(stem),
            })

    js_content = (
        "// このファイルは generate_tracks.py（および GitHub Actions）により自動生成されます。\n"
        f"window.GENRES = {json.dumps(list(groups), ensure_ascii=False)};\n"
        f"window.TRACKS = {json.dumps(tracks, ensure_ascii=False, indent=2)};\n"
    )
    OUTPUT_FILE.write_text(js_content, encoding="utf-8")
    print(f"Generated {OUTPUT_FILE} with {len(tracks)} track(s).")


if __name__ == "__main__":
    main()
