"""Giao dien web cho de tai DT11 - quan ly va dat phong khach san mini."""
from __future__ import annotations
import os, sys, shutil
from pathlib import Path
from datetime import date
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "SRC"))
import main as core

# Vercel chi cho phep ghi vao /tmp. Du lieu JSON o day chi phuc vu demo;
# muon luu du lieu ben vung can ket noi database ben ngoai.
if os.getenv("VERCEL"):
    DATA_DIR = Path("/tmp/dt11-data")
else:
    DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
for filename in ("rooms.json", "bookings.json"):
    target = DATA_DIR / filename
    seed = ROOT / "data" / filename
    if not target.exists() and seed.exists():
        shutil.copy2(seed, target)
core.DATA_DIR = str(DATA_DIR)
core.ROOMS_FILE = str(DATA_DIR / "rooms.json")
core.BOOKINGS_FILE = str(DATA_DIR / "bookings.json")

app = FastAPI(title="DT11 - Khách sạn Mini", description="Website đặt phòng và quản lý khách sạn")
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))


def hotel():
    return core.KhachSan()


def money(value):
    return f"{value:,.0f}".replace(",", ".") + " đ"


def page(request, name, **context):
    context.update({"request": request, "money": money, "today": date.today().isoformat()})
    return templates.TemplateResponse(name, context)


@app.get("/", response_class=HTMLResponse)
def home(request: Request, nhan: str = "", tra: str = "", khach: int = 1):
    ks = hotel()
    rooms = ks.phong
    error = None
    if nhan and tra:
        try:
            free = {p.ma_phong for p in ks.phong_trong_khoang(nhan, tra)}
            rooms = [p for p in rooms if p.ma_phong in free and p.suc_chua >= khach]
        except ValueError as exc:
            error = str(exc)
    stats = ks.thong_ke_loai_phong()
    return page(request, "home.html", rooms=rooms, nhan=nhan, tra=tra, khach=khach,
                error=error, total=len(ks.phong), stats=stats)


@app.post("/dat-phong")
def book_room(ma_phong: str = Form(...), ten_khach: str = Form(...), sdt: str = Form(...),
              ngay_nhan: str = Form(...), ngay_tra: str = Form(...), so_khach: int = Form(...)):
    try:
        booking = hotel().dat_phong_moi(ma_phong, ten_khach, sdt, ngay_nhan, ngay_tra, so_khach)
        return RedirectResponse(f"/ket-qua/{booking.ma_dat}", status_code=303)
    except (ValueError, TypeError) as exc:
        return RedirectResponse("/?error=" + str(exc).replace(" ", "%20"), status_code=303)


@app.get("/ket-qua/{ma_dat}", response_class=HTMLResponse)
def result(request: Request, ma_dat: str):
    ks = hotel(); booking = ks.tim_dat_phong(ma_dat)
    if not booking:
        return RedirectResponse("/", status_code=303)
    room = ks.tim_phong(booking.ma_phong)
    return page(request, "result.html", booking=booking, room=room)


@app.get("/quan-tri", response_class=HTMLResponse)
def admin(request: Request, nam: int | None = None, thang: int | None = None):
    ks = hotel(); now = date.today(); nam = nam or now.year; thang = thang or now.month
    try:
        occupancy = ks.cong_suat_theo_thang(nam, thang)
    except ValueError:
        occupancy = {"so_dem_da_dat": 0, "so_dem_kha_dung": 0, "phan_tram": 0}
    bookings = ks.danh_sach_dat_phong()
    return page(request, "admin.html", rooms=ks.phong, bookings=bookings,
                stats=ks.thong_ke_loai_phong(), occupancy=occupancy, nam=nam, thang=thang,
                active_count=sum(1 for b in bookings if b.trang_thai == "da_dat"))


@app.post("/huy-dat")
def cancel_booking(ma_dat: str = Form(...)):
    try:
        hotel().huy_dat_phong(ma_dat)
    except ValueError:
        pass
    return RedirectResponse("/quan-tri", status_code=303)


@app.get("/hoa-don/{ma_dat}", response_class=HTMLResponse)
def invoice(request: Request, ma_dat: str):
    ks = hotel()
    try:
        invoice_data = ks.tinh_hoa_don(ma_dat)
    except ValueError:
        return RedirectResponse("/quan-tri", status_code=303)
    return page(request, "invoice.html", hd=invoice_data)


@app.get("/api/health")
def health():
    return {"status": "ok", "project": "DT11"}
