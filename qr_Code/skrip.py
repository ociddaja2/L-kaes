import zipfile, os, sys, re
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps, ImageEnhance


try:
    from pyzbar.pyzbar import decode as _pyzbar
    def qr_scan(img): return [o.data.decode('utf-8', errors='replace') for o in _pyzbar(img)]
except ImportError:
    try:
        import cv2, numpy as np
        def qr_scan(img):
            bgr = np.array(img.convert('RGB'))[:, :, ::-1]
            data, _, _ = cv2.QRCodeDetector().detectAndDecode(bgr)
            return [data] if data else []
    except ImportError:
        print("ERROR: install pyzbar atau opencv-python"); sys.exit(1)


ZIP_FILE   = "Absensi_Pagi.zip" 
OUTPUT_DIR = "extracted_images"
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
FLAG_RE    = re.compile(
    r'([A-Z0-9_]{2,10}\{[^}]{3,60}\})', re.IGNORECASE
)

found = []   # list hasil QR yang berhasil terbaca

def log(msg):
    print(msg, flush=True)

def report(source, text):
    entry = f"[QR] {source} → {text}"
    if entry not in found:
        found.append(entry)
        print(f"\033[92m{entry}\033[0m", flush=True)

# ── Preprocessing variants ────────────────────────────────────────────────────
def variants(img):
    g = img.convert('L')
    w, h = g.size
    v = [
        ("ori",        img),
        ("gray",       g),
        ("invert",     ImageOps.invert(g)),
        ("autocon",    ImageOps.autocontrast(g)),
        ("thresh80",   g.point(lambda p: 255 if p > 80  else 0)),
        ("thresh128",  g.point(lambda p: 255 if p > 128 else 0)),
        ("thresh180",  g.point(lambda p: 255 if p > 180 else 0)),
        ("sharpen",    g.filter(ImageFilter.SHARPEN)),
        ("contrast3x", ImageEnhance.Contrast(g).enhance(3.0)),
        ("rot90",      g.rotate(90,  expand=True)),
        ("rot180",     g.rotate(180, expand=True)),
        ("rot270",     g.rotate(270, expand=True)),
    ]
    if w < 300 or h < 300:
        v += [
            ("up2x", g.resize((w*2, h*2), Image.NEAREST)),
            ("up4x", g.resize((w*4, h*4), Image.NEAREST)),
        ]
    return v


def scan_image(img_path, source):
    try:
        img = Image.open(img_path)
    except Exception:
        return

    seen = set()
    for label, v in variants(img):
        try:
            for text in qr_scan(v):
                text = text.strip()
                if text and text not in seen:
                    seen.add(text)
                    log(f"  \033[96m[{label}]\033[0m {source}: {text!r}")
                    report(source, text)
        except Exception:
            pass

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    if not os.path.exists(ZIP_FILE):
        print(f"ERROR: '{ZIP_FILE}' tidak ditemukan."); sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    log(f"[*] ZIP     : {ZIP_FILE}")

    with zipfile.ZipFile(ZIP_FILE) as zf:
        names = zf.namelist()
        images = [n for n in names if Path(n).suffix.lower() in IMAGE_EXTS]
        log(f"[*] Total   : {len(names)} file | {len(images)} gambar\n")

        for i, name in enumerate(images, 1):
            log(f"[{i}/{len(images)}] {name}")
            try:
                data = zf.read(name)
            except Exception as e:
                log(f"  [!] Gagal baca: {e}"); continue

            out = os.path.join(OUTPUT_DIR, os.path.basename(name))
            with open(out, 'wb') as f:
                f.write(data)

            scan_image(out, name)


    print("\n" + "=" * 60)
    if found:
        print(f"✅ {len(found)} QR terbaca:\n")
        for i, f in enumerate(found, 1):
            # Highlight jika mengandung flag
            flag = FLAG_RE.search(f)
            marker = " 🚩 FLAG!" if flag else ""
            print(f"  {i}. {f}{marker}")
    else:
        print("❌ Tidak ada QR code yang berhasil terbaca.")
        print(f"   Gambar tersimpan di: {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()