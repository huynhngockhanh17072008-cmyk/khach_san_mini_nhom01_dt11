# DT11 - Website đặt phòng và quản lý khách sạn mini

## Tính năng
- Khách xem danh sách phòng, tìm phòng theo ngày nhận/trả và số khách.
- Khách gửi yêu cầu đặt phòng; hệ thống kiểm tra sức chứa, ngày hợp lệ và trùng lịch.
- Trang quản trị hiển thị danh sách phòng, phiếu đặt, trạng thái và công suất theo tháng.
- Hủy phiếu đặt và xem/in hóa đơn (phụ phí 5%, VAT 8%).
- Nghiệp vụ được tái sử dụng từ `SRC/main.py`; file này vẫn là Python thuần.

## Chạy thử trên máy
```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```
Mở http://127.0.0.1:8000

## Deploy Vercel
1. Đưa toàn bộ nội dung thư mục này vào thư mục gốc của GitHub repository.
2. Commit và push.
3. Trên Vercel, Import repository đó.
4. Root Directory: `./`; Framework/Application Preset: FastAPI (hoặc Python nếu Vercel nhận diện tương đương).
5. Không cần Build Command hoặc Output Directory tùy chỉnh; nhấn Deploy.

Vercel tự nhận diện FastAPI từ `app.py` và `requirements.txt`.

## Lưu ý dữ liệu quan trọng
Bản này là bản demo học tập. Khi chạy trên Vercel, dữ liệu ghi vào `/tmp` để tránh lỗi hệ thống tệp chỉ đọc. `/tmp` không phải kho dữ liệu bền vững: dữ liệu đặt phòng mới có thể mất khi instance khởi động lại hoặc không được chia sẻ giữa các instance. Trước khi dùng thật, cần chuyển lưu trữ sang PostgreSQL/Neon/Supabase hoặc cơ sở dữ liệu bền vững khác và thêm đăng nhập/phân quyền cho trang quản trị.
