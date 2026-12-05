# Group 17 – Software Testing Final Project: Snipe-IT

Đồ án cuối kỳ môn Kiểm thử phần mềm (Software Testing 2027) – Trường ĐH Nông Lâm TP.HCM – GVHD: cô Trần Thị Thanh Nga.

Toàn bộ đường dẫn tài liệu của nhóm (Test Cases, Task Assignment, Defect List, Slides, Test Report & Evidence) nằm trong file [`group17.txt`](group17.txt).

## 1. Project Overview

Nhóm kiểm thử website quản lý tài sản CNTT **Snipe-IT** theo quy trình đầy đủ:

1. **Function Analysis**: mỗi thành viên phân tích 3 chức năng (mục đích, luồng xử lý, input/output, business rules, ngoại lệ).
2. **Test Design / Test Scenarios**: 8 loại tình huống (Positive, Negative, Boundary Value, Input Validation, Business Logic, Exception Handling, State Management, Authentication & Authorization).
3. **Test Cases**: kiểm thử thủ công, ghi Actual Result, Status và Evidence.
4. **Automation Test Plan và Automation Test Scripts**: Python, pytest, Playwright.
5. **Integration & Test Execution**: tích hợp script của 5 thành viên thành một Test Suite, chạy được theo từng thành viên hoặc toàn bộ.
6. **Defect Identification & Reporting**: mỗi thành viên tối thiểu 10 Defect thực tế, tái hiện được, có bằng chứng.

## 2. Website được kiểm thử

| Thông tin | Chi tiết |
|---|---|
| Hệ thống | Snipe-IT – phần mềm mã nguồn mở quản lý tài sản CNTT |
| Website | https://demo.snipeitapp.com |
| Phiên bản | v8.8.6 build 27220 (kiểm tra 04/12/2026); trước đó v8.8.4-pre build 26409 |
| Tài khoản | `admin` / `password` (Super Admin), `testuser` / `password` (người dùng thường) – tài khoản công khai của bản demo |
| Tài liệu | https://snipe-it.readme.io |

Bản demo được nhiều người dùng chung và **tự reset dữ liệu nhiều lần mỗi ngày**. Phần lớn test dùng dữ liệu riêng và tự dọn sau khi chạy; 60 test của Đạt giữ dữ liệu theo `RUN` và có các ca phụ thuộc thứ tự trong cùng nhóm, nên không chạy song song. Một số dữ liệu do nhóm Đạt tạo có thể còn trên demo sau khi test.

## 3. Thành viên

| STT | MSSV | Họ tên | Vai trò | GitHub | Chức năng phụ trách | Thư mục Test Scripts |
|---|---|---|---|---|---|---|
| 1 | 21130507 | Trịnh Minh Quý | Nhóm trưởng | [@minhquy1023](https://github.com/minhquy1023) | Categories, Manufacturers, Suppliers | `21130507_TrinhMinhQuy_TestScripts` |
| 2 | 23130056 | Phạm Hữu Đạt | Thành viên | @emDatdepzaii | Licenses, Predefined Kits, Custom Fields | `23130056_PhamHuuDat_TestScripts` |
| 3 | 23130303 | Nguyễn Hữu Thanh | Thành viên | [@H-thanh0603](https://github.com/H-thanh0603) | Assets, Checkout/Checkin, Asset Models | `23130303_NguyenHuuThanh_TestScripts` |
| 4 | 23130138 | Tạ Văn Huy | Thành viên | @23130138 | Accessories, Consumables, Components | `23130138_TaVanHuy_TestScripts` |
| 5 | 21130420 | Bùi Trọng Linh | Thành viên | [@linhbuitrong](https://github.com/linhbuitrong) | Users, Departments, Locations | `21130420_BuiTrongLinh_TestScripts` |

## 4. Công nghệ và công cụ

| Mục đích | Công cụ |
|---|---|
| Ngôn ngữ | Python 3.12 |
| Framework test | pytest 9.1 |
| Điều khiển trình duyệt | Playwright 1.64 (pytest-playwright 0.10), trình duyệt Chromium |
| Báo cáo | pytest-html (HTML), JUnit XML, screenshot và trace của Playwright |
| Quản lý mã nguồn | Git, GitHub (nhánh riêng từng thành viên, Pull Request, ruleset bảo vệ `main`/`dev`) |
| Tài liệu | Google Docs, Google Sheets, Google Slides, Google Drive |

## 5. Cấu trúc thư mục

```
Group17_SnipeIT/
├── group17.txt                          đường dẫn tất cả tài liệu của nhóm
├── README.md                            hướng dẫn này
├── .gitignore
├── Automation Testing Project - Group 17/   PROJECT AUTOMATION (chạy test ở đây)
│   ├── requirements.txt                 thư viện cần cài
│   ├── pytest.ini                       cấu hình pytest (thư mục test, đường dẫn import)
│   ├── conftest.py                      fixture dùng chung: đăng nhập trước mỗi test, thời gian chờ
│   ├── helpers.py                       cấu hình môi trường (BASE_URL, tài khoản) và hàm dùng chung
│   ├── README.md                        hướng dẫn chi tiết của project
│   └── test-scripts/                    mỗi thành viên một thư mục MaSV_HoTen_TestScripts
│       ├── 21130507_TrinhMinhQuy_TestScripts/
│       ├── 23130056_PhamHuuDat_TestScripts/
│       ├── 23130303_NguyenHuuThanh_TestScripts/
│       ├── 23130138_TaVanHuy_TestScripts/
│       └── 21130420_BuiTrongLinh_TestScripts/
├── Test Report - Group 17/              báo cáo chạy Test Suite (HTML, XML, tóm tắt)
├── Evidence - Group17/                  minh chứng: log, ảnh chụp, trace của test hỏng
├── TestCases/                           file Excel test case của từng thành viên (bản ASM6)
├── AutomationPlan/                      kế hoạch automation chung của nhóm
└── Automation/                          script ASM7 của từng thành viên (giữ để đối chiếu)
```

Mỗi hàm test ứng với một test case trong Google Sheets Test Cases, ví dụ `test_category_03_...` là test case `21130507-CAT-03`. Cột **Automation Script** trong Sheets ghi lệnh chạy riêng test case đó.

## 6. Cài đặt và cấu hình

Yêu cầu: **Python 3.12** trở lên và **Git**. Làm một lần trong PowerShell:

```powershell
git clone https://github.com/minhquy1023/Group17_SnipeIT.git
cd Group17_SnipeIT
cd "Automation Testing Project - Group 17"
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

- Mỗi lần mở Terminal mới, chạy lại `.venv\Scripts\Activate.ps1`; dòng lệnh phải hiện `(.venv)`.
- Tên thư mục có khoảng trắng nên luôn đặt trong ngoặc kép.
- **Cấu hình** nằm ở `helpers.py` (địa chỉ website `BASE_URL`, tài khoản) và `conftest.py` (thời gian chờ: mỗi bước kiểm tra tối đa 10 giây, mỗi thao tác 15 giây, mỗi lần tải trang 30 giây). Không cần sửa gì để chạy trên bản demo.

## 7. Chạy Test Scripts của từng thành viên

Đứng trong thư mục `Automation Testing Project - Group 17` (đã kích hoạt `.venv`):

```powershell
python -m pytest test-scripts/21130507_TrinhMinhQuy_TestScripts -v      # Trịnh Minh Quý
python -m pytest test-scripts/23130056_PhamHuuDat_TestScripts -v        # Phạm Hữu Đạt
python -m pytest test-scripts/23130303_NguyenHuuThanh_TestScripts -v    # Nguyễn Hữu Thanh
python -m pytest test-scripts/23130138_TaVanHuy_TestScripts -v          # Tạ Văn Huy
python -m pytest test-scripts/21130420_BuiTrongLinh_TestScripts -v      # Bùi Trọng Linh
```

Chạy riêng một chức năng hoặc một test case, có mở trình duyệt để xem:

```powershell
python -m pytest -k manufacturer -v
python -m pytest -k category_03 --headed --slowmo 500 -v
```

## 8. Chạy toàn bộ Test Suite

```powershell
# Toàn bộ, kèm báo cáo HTML, XML, ảnh và trace khi test hỏng
python -m pytest -v --html=TestReport_Group17.html --self-contained-html --junitxml=TestReport_Group17.xml --screenshot only-on-failure --tracing retain-on-failure

# Chỉ chạy lại các test hỏng ở lần trước (phân biệt lỗi thật và lỗi môi trường)
python -m pytest --lf -v
```

- Toàn bộ Test Suite mất khoảng 1,5–2 giờ vì chạy tuần tự trên bản demo dùng chung. **Không chạy song song** (`-n`) vì các test có thể ảnh hưởng dữ liệu của nhau.
- Nếu mọi test lỗi ở bước đăng nhập, bản demo đang reset hoặc báo 503: chờ 3–5 phút rồi chạy lại.
- Test hỏng được phân loại: (a) lỗi script, (b) lỗi hệ thống (Defect), (c) lỗi môi trường demo.

## 9. Xem Test Reports và Screenshots

| Kết quả | Vị trí | Cách xem |
|---|---|---|
| Báo cáo HTML | `TestReport_Group17.html` (tạo sau lệnh ở mục 8) | Mở bằng trình duyệt: số test Passed/Failed, thời gian, lỗi của từng test |
| Báo cáo XML | `TestReport_Group17.xml` | Dùng cho công cụ CI hoặc thống kê |
| Screenshot và trace của test hỏng | `test-results/<tên test>/` | Ảnh `.png` mở trực tiếp; trace mở bằng `python -m playwright show-trace test-results/<tên test>/trace.zip` |
| Báo cáo các lần chạy của nhóm | `Test Report - Group 17/` và `Evidence - Group17/` trong repo | Đọc `README.md` trong từng thư mục |
| Test Execution Report, log, screenshot, evidence test case | Google Drive **Test Report & Evidence** (link trong `group17.txt`) | Thư mục `01_TestExecutionReport`, `02_Screenshots_Logs`, `03_Evidence_MaSV_HoTen` |

## Quy trình làm việc với Git

- `main`: bản hoàn chỉnh; `dev`: bản tích hợp. Cả hai được bảo vệ bằng ruleset, mọi thay đổi phải qua Pull Request.
- Mỗi thành viên làm trên nhánh riêng `MaSV-HoTen` tạo từ `dev`, **tự commit, push và tạo Pull Request vào `dev`**. Nhóm trưởng kéo nhánh về chạy thử rồi mới merge; cuối cùng merge `dev` vào `main`.
- Mỗi thành viên chỉ sửa thư mục `test-scripts/MaSV_HoTen_TestScripts` của mình. `conftest.py`, `helpers.py`, `pytest.ini`, `requirements.txt` do nhóm trưởng quản lý.
- Commit message bằng tiếng Anh, bắt đầu bằng động từ (Add, Update, Fix, Move).
