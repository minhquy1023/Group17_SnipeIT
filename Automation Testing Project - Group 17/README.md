# Automation Testing Project - Group 17

Project automation test hệ thống **Snipe-IT** (https://demo.snipeitapp.com, phiên bản v8.8.6) của Nhóm 17, môn Kiểm thử phần mềm – Trường ĐH Nông Lâm TP.HCM. Project tích hợp script của 5 thành viên thành một Test Suite chạy được bằng một lệnh.

Công cụ: Python 3.12 + pytest + Playwright (trình duyệt Chromium).

## Cấu trúc

```
Automation Testing Project - Group 17/
├── README.md            hướng dẫn này
├── requirements.txt     thư viện cần cài
├── pytest.ini           cấu hình pytest (thư mục test, đường dẫn import)
├── conftest.py          fixture dùng chung: đăng nhập trước mỗi test, thời gian chờ
├── helpers.py           cấu hình môi trường (BASE_URL, tài khoản) và hàm dùng chung
└── test-scripts/        mỗi thành viên một thư mục MaSV_HoTen_TestScripts
```

| Thư mục trong `test-scripts/` | Thành viên | Chức năng |
|---|---|---|
| `21130507_TrinhMinhQuy_TestScripts` | Trịnh Minh Quý | Category, Manufacturer, Supplier |
| `23130056_PhamHuuDat_TestScripts` | Phạm Hữu Đạt | License, Kit, Field |
| `23130303_NguyenHuuThanh_TestScripts` | Nguyễn Hữu Thanh | Asset, Checkout, Model |
| `23130138_TaVanHuy_TestScripts` | Tạ Văn Huy | Accessory, Consumable, Component |
| `21130420_BuiTrongLinh_TestScripts` | Bùi Trọng Linh | User, Department, Location |

`pytest.ini` tìm test trong thư mục `test-scripts/`. Thư mục `tests/` cũ đã được xóa sau khi mọi thành viên chuyển file sang `test-scripts/`.

## Cài đặt (làm một lần)

Yêu cầu: Python 3.12 trở lên, Git. Mở PowerShell tại thư mục gốc của repo:

```powershell
cd "Automation Testing Project - Group 17"
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

Mỗi lần mở Terminal mới, kích hoạt lại môi trường bằng `.venv\Scripts\Activate.ps1` (dòng lệnh phải hiện `(.venv)`). Tên thư mục có khoảng trắng nên luôn đặt trong ngoặc kép.

## Cấu hình

Cấu hình nằm ở `helpers.py`: địa chỉ website `BASE_URL` và tài khoản `admin` / `password` (tài khoản công khai của demo). Thời gian chờ nằm ở `conftest.py`: mỗi bước kiểm tra chờ tối đa 10 giây, mỗi thao tác chờ tối đa 15 giây.

## Chạy test

```powershell
# Toàn bộ Test Suite của nhóm
python -m pytest -v

# Toàn bộ, kèm báo cáo HTML, ảnh và trace khi test hỏng
python -m pytest -v --html=TestReport_Group17.html --self-contained-html --junitxml=TestReport_Group17.xml --screenshot only-on-failure --tracing retain-on-failure

# Riêng phần của một thành viên
python -m pytest test-scripts/21130507_TrinhMinhQuy_TestScripts -v

# Riêng một chức năng hoặc một test case
python -m pytest -k manufacturer -v
python -m pytest -k supplier_03 -v
python -m pytest -k License_001 -v       # Test của Đạt

# Xem trình duyệt thao tác (chậm lại 0,5 giây mỗi bước)
python -m pytest -k category_03 --headed --slowmo 500 -v

# Chỉ chạy lại các test hỏng ở lần trước (tìm test không ổn định)
python -m pytest --lf -v
```

Mở trace của test hỏng: `python -m playwright show-trace test-results/<tên test>/trace.zip`.

## Quy ước

- Tên hàm test gắn với mã test case trong Google Sheets Test Cases: `test_category_03_...` là `21130507-CAT-03`.
- Phần lớn test dùng dữ liệu riêng và tự dọn. 60 test của Đạt dùng tên gắn với `RUN`, chia sẻ một số dữ liệu/trạng thái và phải chạy tuần tự theo danh sách; một số dữ liệu có thể còn lại trên demo. Không chạy song song.
- Test case giao diện ([...-1], [...-2]) kiểm tra bằng mắt, thực hiện thủ công, không có trong script.
- Test Failed do hệ thống khác Expected Result được giữ nguyên (không sửa kỳ vọng để test Passed) và ghi mã Defect trong Google Sheets `Group17_Defects`.

## Lưu ý về môi trường demo

- Demo reset dữ liệu nhiều lần mỗi ngày ("Resetting the database") và đôi khi báo 503. Nếu mọi test lỗi ở bước đăng nhập, chờ 3–5 phút rồi chạy lại.
- Nhiều người dùng chung demo, nên số bản ghi thay đổi liên tục; một số test thỉnh thoảng không ổn định (flaky). Dùng `--lf` để chạy lại và xác định.
- Chạy toàn bộ Test Suite mất nhiều thời gian (riêng phần của Quý khoảng 30 phút).
