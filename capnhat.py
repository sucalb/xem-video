#!/usr/bin/env python3
"""
Cập nhật trang web sau khi sửa danh sách học viên hoặc thêm/bớt video.

    python3 capnhat.py

- Đọc students.txt  -> mã hoá (SHA-256) họ tên, ghi vào data.js (không lộ tên thật lên mạng).
- Đọc video-goc/    -> cắt mỗi video thành các phần < 90MB (giữ nguyên chất lượng, dùng avconvert
                       có sẵn trên macOS) vào thư mục videos/, vì GitHub không nhận file > 100MB.
Video đã cắt rồi thì lần sau bỏ qua, chỉ xử lý video mới hoặc đã thay đổi.
"""
import hashlib, json, math, os, re, secrets, shutil, struct, subprocess, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC_DIR = ROOT / "video-goc"
OUT_DIR = ROOT / "videos"
STUDENTS = ROOT / "students.txt"
MAX_PART = 90 * 1024 * 1024
VIDEO_EXT = {".mp4", ".mov", ".m4v"}


def normalize(name):
    # Phải giống normalizeName() trong common.js
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", name).strip()).lower()


def slugify(text):
    text = unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "video"


def duration_of(path):
    """Đọc thời lượng (giây) từ hộp 'mvhd' của file .mov/.mp4."""
    with open(path, "rb") as f:
        def find(end, target):
            while f.tell() < end:
                start = f.tell()
                head = f.read(8)
                if len(head) < 8:
                    return None
                size, kind = struct.unpack(">I4s", head)
                if size == 1:
                    size = struct.unpack(">Q", f.read(8))[0]
                elif size == 0:
                    size = end - start
                if kind == target:
                    return start, size
                f.seek(start + size)
            return None
        f.seek(0, 2); file_end = f.tell(); f.seek(0)
        moov = find(file_end, b"moov")
        if not moov:
            raise RuntimeError("không đọc được thời lượng")
        f.seek(moov[0] + 8)
        mvhd = find(moov[0] + moov[1], b"mvhd")
        f.seek(mvhd[0] + 8)
        version = f.read(1)[0]
        f.read(3)
        if version == 1:
            _, _, scale, dur = struct.unpack(">QQIQ", f.read(28))
        else:
            _, _, scale, dur = struct.unpack(">IIII", f.read(16))
        return dur / scale


def avconvert(src, dst, start, length):
    cmd = ["avconvert", "-s", str(src), "-p", "PresetPassthrough", "-o", str(dst),
           "--start", f"{start:.3f}", "--replace"]
    if length is not None:
        cmd += ["--duration", f"{length:.3f}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not dst.exists():
        raise RuntimeError(r.stdout + r.stderr)


def build_video(src):
    title = src.stem
    out = OUT_DIR / slugify(title)
    marker = out / "nguon.json"
    sig = {"file": src.name, "size": src.stat().st_size, "mtime": int(src.stat().st_mtime)}
    if marker.exists():
        saved = json.loads(marker.read_text())
        if saved.get("sig") == sig:
            print(f"  = {title} (đã có, bỏ qua)")
            return {"title": title, "parts": saved["parts"]}

    print(f"  + {title}: đang cắt...", flush=True)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    total = duration_of(src)
    n = max(1, math.ceil(src.stat().st_size / MAX_PART))
    parts = []
    for i in range(n):
        start = total * i / n
        length = None if i == n - 1 else total / n
        dst = out / f"phan{i + 1}.mp4"
        avconvert(src, dst, start, length)
        if dst.stat().st_size > 95 * 1024 * 1024:
            raise RuntimeError(f"{dst.name} vẫn quá lớn")
        parts.append({"src": f"videos/{out.name}/{dst.name}", "duration": round(duration_of(dst), 3)})
        print(f"      phần {i + 1}/{n}: {dst.stat().st_size / 1048576:.0f}MB", flush=True)
    marker.write_text(json.dumps({"sig": sig, "parts": parts}, ensure_ascii=False, indent=1))
    return {"title": title, "parts": parts}


def main():
    if not STUDENTS.exists():
        sys.exit("Không thấy students.txt")
    names = {normalize(l) for l in STUDENTS.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.strip().startswith("#")}
    salt = secrets.token_hex(16)
    hashes = sorted(hashlib.sha256((salt + n).encode()).hexdigest() for n in names)
    print(f"Học viên: {len(hashes)} người")

    SRC_DIR.mkdir(exist_ok=True)
    OUT_DIR.mkdir(exist_ok=True)
    sources = sorted((p for p in SRC_DIR.iterdir() if p.suffix.lower() in VIDEO_EXT and not p.name.startswith(".")),
                     key=lambda p: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.name.lower())])
    print(f"Video: {len(sources)} file")
    videos = [build_video(p) for p in sources]

    keep = {slugify(p.stem) for p in sources}
    for d in OUT_DIR.iterdir():
        if d.is_dir() and d.name not in keep:
            shutil.rmtree(d)
            print(f"  - đã xoá {d.name} (không còn trong video-goc)")

    data = {"salt": salt, "students": hashes, "videos": videos}
    (ROOT / "data.js").write_text("// File tự sinh bởi capnhat.py — đừng sửa tay.\nwindow.APP_DATA = "
                                  + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    print("Xong! Đã ghi data.js.")


if __name__ == "__main__":
    main()
