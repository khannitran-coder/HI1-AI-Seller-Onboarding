"""Gop bo hop dong Hi1 theo THU TU CHUAN (Bee chot 10/12/2026):

  1. Hop dong chinh (den het trang chu ky, truoc "PHU LUC I")
  2. Giay uy quyen 12.2025/UQ-Hi1
  3. Phu luc I - Phi dich vu trung gian thanh toan
  4. Phu luc II - Phi van chuyen Viettel Post (3 trang)
  5. Bang gia & chiet khau Affiliate (trang ngang)
  6. Phu luc hop dong Affiliate

Cach goi:
  python gop-hd.py <out.pdf> --hd <HD chinh.pdf> --uq <Uy quyen.pdf> --gia <Bang gia.pdf> --aff <PL Affiliate.pdf> [--vtp <VTP.pdf>]
  python gop-hd.py <out.pdf> --bo <bo da gop cu.pdf>     (xep lai mot bo da gop theo thu tu khac)

--hd: PDF xuat tu Word HD chinh. Neu file da goi san PL I + PL II (mau 01, 26/12/2026) thi
      script tu cat tai trang co "PHU LUC I". --vtp chi dung khi HD chinh KHONG goi san VTP.
--bo: tu nhan dien tung phan trong bo cu bang chu tren trang (Uy quyen la anh scan:
      nhan theo trang lien sau 3 trang VTP neu khong co chu).
Trang trang (khong chu, khong anh) bi bo.
"""
import sys, argparse, unicodedata
from pypdf import PdfReader, PdfWriter


def norm(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D").upper()


def is_blank(page):
    if norm(page.extract_text()).strip():
        return False
    res = page.get("/Resources") or {}
    xo = res.get("/XObject") if hasattr(res, "get") else None
    return not xo


def pages(path):
    return list(PdfReader(path).pages)


def split_hd(pgs):
    for i, p in enumerate(pgs):
        if i and "PHU LUC I" in norm(p.extract_text())[:300]:
            return pgs[:i], pgs[i:]
    return pgs, []


def from_bo(path):
    pgs = [p for p in pages(path) if not is_blank(p)]
    t = [norm(p.extract_text()) for p in pgs]
    hd, pl1, vtp, uq, aff, gia = [], [], [], [], [], []
    sec = "hd"
    for p, s in zip(pgs, t):
        head = s[:300]
        w, h = float(p.mediabox.width), float(p.mediabox.height)
        if w > h or ("STT" in s and "TEN SAN PHAM" in s and "AFFILIATE" in s):
            gia.append(p)  # bang gia: trang ngang, khong doi muc dang doc
            continue
        if "PHU LUC HOP DONG SO" in head:
            sec = "aff"
        elif "PHU LUC I:" in head or "PHI DICH VU TRUNG GIAN THANH TOAN" in head:
            sec = "pl1"
        elif "GIAY UY QUYEN" in head:
            sec = "uq"
        elif sec == "pl1":
            sec = "vtp"  # trang sau PL I la VTP (anh scan)
        elif sec == "vtp" and len(vtp) >= 3:
            sec = "uq"  # sau 3 trang VTP la uy quyen scan
        {"hd": hd, "pl1": pl1, "vtp": vtp, "uq": uq, "aff": aff}[sec].append(p)
    return hd, uq, pl1 + vtp, gia, aff


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--bo")
    ap.add_argument("--hd"); ap.add_argument("--uq"); ap.add_argument("--gia")
    ap.add_argument("--aff"); ap.add_argument("--vtp")
    a = ap.parse_args()
    if a.bo:
        hd, uq, pl12, gia, aff = from_bo(a.bo)
    else:
        hd, pl12 = split_hd(pages(a.hd))
        if a.vtp:
            pl12 += pages(a.vtp)
        uq, gia, aff = pages(a.uq), pages(a.gia), pages(a.aff)
    parts = [("1 HD chinh", hd), ("2 Uy quyen", uq), ("3-4 PL I + PL II VTP", pl12),
             ("5 Bang gia Affiliate", gia), ("6 PL Affiliate", aff)]
    w = PdfWriter()
    for name, pg in parts:
        pg = [p for p in pg if not is_blank(p)]
        print(f"{name}: {len(pg)} trang")
        if not pg:
            sys.exit(f"THIEU phan: {name}")
        for p in pg:
            w.add_page(p)
    with open(a.out, "wb") as f:
        w.write(f)
    print("tong", len(w.pages), "trang ->", a.out)


if __name__ == "__main__":
    main()
