"""
DT11 - HE THONG QUAN LY DAT PHONG KHACH SAN MINI
Hoc phan: Lap trinh Python co ban
Chay: python main.py
Tac gia: Nhom DT11 (dien ten thanh vien trong bao cao)
"""
from __future__ import annotations
import json
import os
from datetime import datetime, date
from abc import ABC, abstractmethod
from typing import List, Dict, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
ROOMS_FILE = os.path.join(DATA_DIR, "rooms.json")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.json")


def parse_date(value: str) -> date:
    """Chuyen chuoi YYYY-MM-DD thanh date; nem ValueError neu sai."""
    return datetime.strptime(value.strip(), "%Y-%m-%d").date()


class Phong(ABC):
    """Lop cha mo ta thong tin chung cua mot phong."""
    def __init__(self, ma_phong: str, so_phong: str, suc_chua: int, gia_dem: float, trang_thai: str = "san_sang"):
        self._ma_phong = str(ma_phong)
        self._so_phong = str(so_phong)
        self._suc_chua = int(suc_chua)
        self._gia_dem = float(gia_dem)
        self._trang_thai = trang_thai

    @property
    def ma_phong(self): return self._ma_phong
    @property
    def so_phong(self): return self._so_phong
    @property
    def suc_chua(self): return self._suc_chua
    @property
    def gia_dem(self): return self._gia_dem
    @property
    def trang_thai(self): return self._trang_thai

    @abstractmethod
    def tinh_gia(self, so_dem: int) -> float:
        """Tinh tien phong theo so dem."""
        raise NotImplementedError

    @abstractmethod
    def loai_phong(self) -> str:
        raise NotImplementedError

    def to_dict(self) -> dict:
        return {
            "ma_phong": self.ma_phong, "so_phong": self.so_phong,
            "loai": self.loai_phong(), "suc_chua": self.suc_chua,
            "gia_dem": self.gia_dem, "trang_thai": self.trang_thai
        }


class PhongDon(Phong):
    def loai_phong(self): return "don"
    def tinh_gia(self, so_dem: int) -> float:
        return self.gia_dem * so_dem


class PhongDoi(Phong):
    def loai_phong(self): return "doi"
    def tinh_gia(self, so_dem: int) -> float:
        return self.gia_dem * so_dem * 1.05  # phu phi 5%


class PhongVIP(Phong):
    def loai_phong(self): return "vip"
    def tinh_gia(self, so_dem: int) -> float:
        return self.gia_dem * so_dem * 1.20  # phu phi 20%


def tao_phong(record: dict) -> Phong:
    """Factory tao dung lop con tu du lieu JSON."""
    loai = record["loai"].lower()
    cls = {"don": PhongDon, "doi": PhongDoi, "vip": PhongVIP}.get(loai)
    if cls is None:
        raise ValueError(f"Loai phong khong hop le: {loai}")
    return cls(record["ma_phong"], record["so_phong"], record["suc_chua"],
               record["gia_dem"], record.get("trang_thai", "san_sang"))


class DatPhong:
    """Mot phieu dat phong; ngay tra phong khong tinh vao so dem."""
    def __init__(self, ma_dat: str, ma_phong: str, ten_khach: str, sdt: str,
                 ngay_nhan: str, ngay_tra: str, so_khach: int, trang_thai: str = "da_dat"):
        self.ma_dat = ma_dat
        self.ma_phong = ma_phong
        self.ten_khach = ten_khach.strip()
        self.sdt = sdt.strip()
        self.ngay_nhan = parse_date(ngay_nhan)
        self.ngay_tra = parse_date(ngay_tra)
        self.so_khach = int(so_khach)
        self.trang_thai = trang_thai
        if not self.ten_khach:
            raise ValueError("Ten khach khong duoc de trong.")
        if self.ngay_tra <= self.ngay_nhan:
            raise ValueError("Ngay tra phai sau ngay nhan.")
        if self.so_khach < 1:
            raise ValueError("So khach phai lon hon 0.")

    @property
    def so_dem(self): return (self.ngay_tra - self.ngay_nhan).days

    def to_dict(self):
        return {
            "ma_dat": self.ma_dat, "ma_phong": self.ma_phong,
            "ten_khach": self.ten_khach, "sdt": self.sdt,
            "ngay_nhan": self.ngay_nhan.isoformat(),
            "ngay_tra": self.ngay_tra.isoformat(),
            "so_khach": self.so_khach, "trang_thai": self.trang_thai
        }


class KhachSan:
    def __init__(self):
        self.phong: List[Phong] = []
        self.dat_phong: List[DatPhong] = []
        self.tai_du_lieu()

    def _doc_json(self, path, default):
        try:
            if not os.path.exists(path):
                return default
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"[CANH BAO] Khong doc duoc {os.path.basename(path)}: {exc}")
            return default

    def _ghi_json(self, path, records):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        temp = path + ".tmp"
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=4)
        os.replace(temp, path)

    def tai_du_lieu(self):
        room_records = self._doc_json(ROOMS_FILE, [])
        booking_records = self._doc_json(BOOKINGS_FILE, [])
        try:
            self.phong = [tao_phong(x) for x in room_records]
            self.dat_phong = [DatPhong(**x) for x in booking_records]
        except (KeyError, TypeError, ValueError) as exc:
            print(f"[CANH BAO] Du lieu JSON co ban ghi khong hop le: {exc}")

    def luu_du_lieu(self):
        self._ghi_json(ROOMS_FILE, [p.to_dict() for p in self.phong])
        self._ghi_json(BOOKINGS_FILE, [b.to_dict() for b in self.dat_phong])

    def tim_phong(self, ma_phong: str) -> Optional[Phong]:
        return next((p for p in self.phong if p.ma_phong.lower() == ma_phong.lower()), None)

    def tim_dat_phong(self, ma_dat: str) -> Optional[DatPhong]:
        return next((b for b in self.dat_phong if b.ma_dat.lower() == ma_dat.lower()), None)

    def sap_xep_phong_theo_gia(self):
        return sorted(self.phong, key=lambda p: p.gia_dem)

    def thong_ke_loai_phong(self) -> Dict[str, int]:
        result = {"don": 0, "doi": 0, "vip": 0}
        for p in self.phong:
            result[p.loai_phong()] = result.get(p.loai_phong(), 0) + 1
        return result

    def khoang_thoi_gian_trung(self, ma_phong: str, nhan: date, tra: date,
                               bo_qua_ma_dat: Optional[str] = None) -> Optional[DatPhong]:
        """Hai khoang [nhan, tra) trung nhau neu nhan < tra_cu va nhan_cu < tra."""
        for b in self.dat_phong:
            if b.ma_phong == ma_phong and b.trang_thai == "da_dat" and b.ma_dat != bo_qua_ma_dat:
                if nhan < b.ngay_tra and b.ngay_nhan < tra:
                    return b
        return None

    def dat_phong_moi(self, ma_phong, ten_khach, sdt, ngay_nhan, ngay_tra, so_khach):
        p = self.tim_phong(ma_phong)
        if not p:
            raise ValueError("Khong tim thay ma phong.")
        nhan, tra = parse_date(ngay_nhan), parse_date(ngay_tra)
        if tra <= nhan:
            raise ValueError("Ngay tra phai sau ngay nhan.")
        if int(so_khach) > p.suc_chua:
            raise ValueError(f"Phong chi chua toi da {p.suc_chua} khach.")
        if self.khoang_thoi_gian_trung(ma_phong, nhan, tra):
            raise ValueError("Phong da co nguoi dat trong khoang thoi gian nay.")
        stt = 1
        while self.tim_dat_phong(f"DP{stt:03d}"): stt += 1
        booking = DatPhong(f"DP{stt:03d}", ma_phong, ten_khach, sdt,
                           ngay_nhan.isoformat(), tra.isoformat(), so_khach)
        self.dat_phong.append(booking)
        self.luu_du_lieu()
        return booking

    def huy_dat_phong(self, ma_dat):
        b = self.tim_dat_phong(ma_dat)
        if not b: raise ValueError("Khong tim thay ma dat phong.")
        if b.trang_thai == "da_huy": raise ValueError("Phieu dat nay da duoc huy.")
        b.trang_thai = "da_huy"
        self.luu_du_lieu()
        return b

    def tinh_hoa_don(self, ma_dat):
        b = self.tim_dat_phong(ma_dat)
        if not b: raise ValueError("Khong tim thay ma dat phong.")
        p = self.tim_phong(b.ma_phong)
        if not p: raise ValueError("Phong cua phieu dat khong ton tai.")
        tien_phong = p.tinh_gia(b.so_dem)
        phu_phi = tien_phong * 0.05
        thue = (tien_phong + phu_phi) * 0.08
        tong = tien_phong + phu_phi + thue
        return {"dat_phong": b, "phong": p, "tien_phong": tien_phong,
                "phu_phi": phu_phi, "thue": thue, "tong": tong}

    def cong_suat_theo_thang(self, nam: int, thang: int):
        if thang < 1 or thang > 12: raise ValueError("Thang phai tu 1 den 12.")
        dau_thang = date(nam, thang, 1)
        cuoi_thang = date(nam + (thang == 12), 1 if thang == 12 else thang + 1, 1)
        tong_dem = 0
        for b in self.dat_phong:
            if b.trang_thai != "da_dat": continue
            start, end = max(b.ngay_nhan, dau_thang), min(b.ngay_tra, cuoi_thang)
            if start < end: tong_dem += (end - start).days
        tong_kha_dung = len(self.phong) * (cuoi_thang - dau_thang).days
        return {"so_dem_da_dat": tong_dem, "so_dem_kha_dung": tong_kha_dung,
                "phan_tram": (tong_dem / tong_kha_dung * 100) if tong_kha_dung else 0}

    def danh_sach_dat_phong(self):
        return sorted(self.dat_phong, key=lambda b: (b.ngay_nhan, b.ma_phong))

    def phong_trong_khoang(self, nhan, tra):
        nhan, tra = parse_date(nhan), parse_date(tra)
        if tra <= nhan: raise ValueError("Ngay tra phai sau ngay nhan.")
        return [p for p in self.phong if not self.khoang_thoi_gian_trung(p.ma_phong, nhan, tra)]


def tien(v): return f"{v:,.0f} VND".replace(",", ".")


def in_hoa_don(ks: KhachSan, ma_dat: str):
    hd = ks.tinh_hoa_don(ma_dat); b, p = hd["dat_phong"], hd["phong"]
    print("\n" + "=" * 48)
    print("             HOA DON DAT PHONG")
    print("=" * 48)
    print(f"Ma phieu: {b.ma_dat} | Phong: {p.so_phong} ({p.loai_phong().upper()})")
    print(f"Khach hang: {b.ten_khach} | SDT: {b.sdt}")
    print(f"Thoi gian: {b.ngay_nhan} den {b.ngay_tra} ({b.so_dem} dem)")
    print(f"Tien phong: {tien(hd['tien_phong'])}")
    print(f"Phu phi dich vu (5%): {tien(hd['phu_phi'])}")
    print(f"Thue VAT (8%): {tien(hd['thue'])}")
    print("-" * 48)
    print(f"TONG THANH TOAN: {tien(hd['tong'])}")
    print("=" * 48)


def menu():
    ks = KhachSan()
    while True:
        print("""
========== QUAN LY DAT PHONG KHACH SAN MINI ==========
1. Xem danh sach phong
2. Tim phong trong theo ngay
3. Dat phong
4. Xem danh sach phieu dat
5. Huy dat phong
6. Lap hoa don
7. Thong ke cong suat phong theo thang
8. Sap xep phong theo gia
9. Thong ke so luong theo loai phong
0. Luu va thoat
======================================================
""")
        chon = input("Chon chuc nang: ").strip()
        try:
            if chon == "1":
                for p in ks.phong:
                    print(f"{p.ma_phong} | {p.so_phong} | {p.loai_phong()} | {p.suc_chua} khach | {tien(p.gia_dem)}/dem")
            elif chon == "2":
                a, b = input("Ngay nhan (YYYY-MM-DD): "), input("Ngay tra (YYYY-MM-DD): ")
                ds = ks.phong_trong_khoang(a, b)
                print("Phong trong:", ", ".join(p.so_phong for p in ds) if ds else "Khong co")
            elif chon == "3":
                ma = input("Ma phong: "); ten_khach = input("Ten khach: ")
                sdt = input("So dien thoai: "); a = input("Ngay nhan YYYY-MM-DD: ")
                b = input("Ngay tra YYYY-MM-DD: "); so = input("So khach: ")
                booking = ks.dat_phong_moi(ma, ten_khach, sdt, a, b, int(so))
                print(f"Dat phong thanh cong. Ma phieu: {booking.ma_dat}")
            elif chon == "4":
                for b in ks.danh_sach_dat_phong():
                    print(f"{b.ma_dat} | {b.ten_khach} | {b.ma_phong} | {b.ngay_nhan} -> {b.ngay_tra} | {b.trang_thai}")
            elif chon == "5":
                b = ks.huy_dat_phong(input("Nhap ma phieu can huy: "))
                print("Da huy phieu", b.ma_dat)
            elif chon == "6":
                in_hoa_don(ks, input("Nhap ma phieu: "))
            elif chon == "7":
                nam, thang = int(input("Nam: ")), int(input("Thang (1-12): "))
                kq = ks.cong_suat_theo_thang(nam, thang)
                print(f"So dem da dat: {kq['so_dem_da_dat']} / {kq['so_dem_kha_dung']}")
                print(f"Cong suat: {kq['phan_tram']:.2f}%")
            elif chon == "8":
                for p in ks.sap_xep_phong_theo_gia():
                    print(f"{p.so_phong} - {p.loai_phong()} - {tien(p.gia_dem)}")
            elif chon == "9":
                print(ks.thong_ke_loai_phong())
            elif chon == "0":
                ks.luu_du_lieu(); print("Da luu du lieu. Tam biet!"); break
            else:
                print("Lua chon khong hop le.")
        except (ValueError, TypeError) as exc:
            print(f"[LOI DU LIEU] {exc}")
        except OSError as exc:
            print(f"[LOI TEP] Khong the ghi/doc du lieu: {exc}")
        except Exception as exc:
            print(f"[LOI KHONG MONG DOI] {exc}")


if __name__ == "__main__":
    menu()
