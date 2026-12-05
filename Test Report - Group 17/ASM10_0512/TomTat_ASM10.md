# Tóm tắt chạy Full Test Suite ASM10 – Nhóm 17 (05/12/2026)

## 1. Thông tin lần chạy

| Mục | Giá trị |
|---|---|
| Ngày chạy | 05/12/2026 |
| Lần đầu | 00:41:17 – 02:29:46 (1 giờ 48 phút 29 giây) |
| Chạy lại (`--lf`) | 02:30:36 – 02:50:25 (19 phút 49 giây) |
| Commit | `0a532d6` (Merge pull request #43), nhánh `dev` |
| Phiên bản Snipe-IT | v8.8.6 - build 27220 (master), đọc từ footer demo sau khi đăng nhập |
| Môi trường | Windows 11, Python 3.12.10, pytest 9.1.1, Playwright 1.64.1, pytest-playwright 0.10.0, pytest-html 4.2.0, Chromium (headless) |
| Website | https://demo.snipeitapp.com (admin / password) |

Lệnh chạy lần đầu (trong thư mục `Automation Testing Project - Group 17/`):

```
python -m pytest -v --html="..\Test Report - Group 17\ASM10_0512\TestReport_Group17_ASM10.html" --self-contained-html --junitxml="..\Test Report - Group 17\ASM10_0512\TestReport_Group17_ASM10.xml" --screenshot only-on-failure --tracing retain-on-failure --output="..\Test Report - Group 17\ASM10_0512\test-results"
```

Lệnh chạy lại: như trên, thêm `--lf`, đổi tên file thành `..._rerun.html`, `..._rerun.xml`, thư mục `test-results-rerun`.

## 2. Bảng tổng

Số liệu tính theo từng test case (mỗi test đếm 1 lần). Tỷ lệ Pass = Passed / Tổng.

| Lần chạy | Tổng | Passed | Failed | Skipped | xfail | Error | Tỷ lệ Pass |
|---|---|---|---|---|---|---|---|
| Lần đầu | 282 | 215 | 34 | 18 | 0 | 15 | 76,2% |
| Chạy lại (`--lf`) | 49 | 18 | 31 | 0 | 0 | 0 | 36,7% |
| **Kết quả cuối** | **282** | **233** | **31** | **18** | **0** | **0** | **82,6%** |

Lưu ý khi đọc báo cáo HTML/log: dòng cuối của pytest ghi "34 failed, 217 passed, 18 skipped, 63 errors" (lần đầu) và "31 failed, 18 passed, 31 errors" (chạy lại). pytest đếm theo **từng bước** (setup, chạy, teardown) nên một test có thể bị đếm 2 lần. Đối chiếu với bảng trên:
- 63 errors lần đầu = 14 test lỗi đăng nhập ở setup (mỗi test 2 lỗi: setup + teardown = 28) + 34 lỗi teardown trên các test Failed + 1 lỗi teardown của component_21. 31 errors khi chạy lại = 31 lỗi teardown trên 31 test Failed.
- Các lỗi teardown trên test Failed/Error là lỗi **khi lưu trace/ảnh**: đường dẫn thư mục kết quả vượt giới hạn 260 ký tự của Windows (`FileNotFoundError: [WinError 3]`). Không ảnh hưởng kết quả Passed/Failed, nhưng **không có trace Playwright** cho các test hỏng (xem mục 6).
- 217 passed = 215 + 2 test bị đếm trùng: `component_21` (Passed ở bước chạy, lỗi khi dọn dữ liệu → bảng trên tính là Error; Passed khi chạy lại) và `consumable_18` (Passed ở bước chạy, bị skip ở teardown vì "Demo dang reset database" → JUnit XML ghi Skipped, bảng trên tính là Skipped).

## 3. Bảng theo thành viên (kết quả cuối)

| Thành viên | Số test | Passed | Failed | Khác (Skipped) | Tỷ lệ Pass |
|---|---|---|---|---|---|
| 21130420 Bùi Trọng Linh | 70 | 60 | 9 | 1 | 85,7% |
| 21130507 Trịnh Minh Quý | 86 | 73 | 13 | 0 | 84,9% |
| 23130138 Tạ Văn Huy | 80 | 58 | 5 | 17 | 72,5% |
| 23130303 Nguyễn Hữu Thanh | 46 | 42 | 4 | 0 | 91,3% |
| **Tổng** | **282** | **233** | **31** | **18** | **82,6%** |

Skipped:
- Linh – `test_user_23_delete_unused_user`: script tự skip, lý do "BLOCKED: demo khoa chuc nang xoa nguoi dung".
- Huy – 17 test (`consumable_18` → `consumable_25`, `component_03` → `component_11`): script của Huy tự skip khi gặp demo bảo trì ("Demo dang reset database" / "Demo HTTP 503; maintenance=True … Khong tinh Passed"). Đây là lỗi môi trường (c). Riêng `consumable_18` đã chạy xong phần kiểm tra (PASSED), chỉ bị skip ở bước dọn dữ liệu. `--lf` không chạy lại test Skipped nên 17 test này không có kết quả trong số liệu chính thức; kết quả chạy bổ sung ở mục 7.

## 4. Test Failed cuối cùng (31 test)

(a) Lỗi script · (b) Lỗi hệ thống · (c) Lỗi môi trường. Mã Defect lấy từ docstring hoặc thông báo lỗi; "—" là không ghi.

| # | Test | Thành viên | Nhóm | Lý do | Mã Defect |
|---|---|---|---|---|---|
| 1 | test_location_07_duplicate_name | Linh | (b) | Thông báo trùng tên hiện mã chưa dịch `validation.unique_undeleted_in_scope` | #G17-BUG-01 |
| 2 | test_location_08_name_max_length_255 | Linh | (b) | Name 255 ký tự chỉ lưu được 191 ký tự | #G17-BUG-02 |
| 3 | test_location_11_zip_boundary_and_format | Linh | (b) | Zip sai định dạng `AB#$xy!@` vẫn được lưu | #G17-BUG-04 |
| 4 | test_department_09_name_max_length_255 | Linh | (b) | Name 255 ký tự chỉ lưu được 191 ký tự | #G17-BUG-02 |
| 5 | test_department_12_phone_fax_format_and_length | Linh | (b) | Phone/Fax có chữ cái vẫn lưu; Phone 30 chữ số bị cắt còn 20 | #G17-BUG-05, #G17-BUG-03 |
| 6 | test_user_09_names_only_spaces | Linh | (b) | Lỗi Username hiện "…required unless ldap import is in 1." | #G17-BUG-06 |
| 7 | test_user_14_username_with_spaces | Linh | (b) | Username có khoảng trắng vẫn tạo được | #G17-BUG-07 |
| 8 | test_user_18_phone_mobile_format | Linh | (b) | Phone/Mobile có chữ cái, ký tự đặc biệt vẫn lưu | #G17-BUG-05 |
| 9 | test_user_19_duplicate_employee_number | Linh | (b) | Hai user cùng Employee Number đều tạo được | #G17-BUG-08 |
| 10 | test_category_12_name_max_length_255 | Quý | (b) | Name 255 ký tự lưu bị cắt, tìm theo tên đầy đủ không thấy | — |
| 11 | test_category_13_type_over_max_length | Quý | (b) | Gõ 256 ký tự: tên lưu bị cắt, tìm theo tên 255 ký tự không thấy | — |
| 12 | test_category_31_paste_over_max_length | Quý | (b) | Dán 256 ký tự không có cảnh báo "Please enter no more than 255 characters." | #G17-BUG-03 |
| 13 | test_manufacturer_09_name_max_length_255 | Quý | (b) | Name 255 ký tự chỉ lưu 191 ký tự | — |
| 14 | test_manufacturer_10_paste_over_max_length | Quý | (b) | Dán 256 ký tự không có cảnh báo | — |
| 15 | test_manufacturer_23_bulk_delete | Quý | (b) | Xóa hàng loạt không có hộp xác nhận | — |
| 16 | test_manufacturer_24_delete_used_by_accessory | Quý | (a) – chưa chắc | Không tìm thấy link `Delete` trên dòng nhà sản xuất đang dùng (timeout 15 s). Nhiều khả năng v8.8.6 khóa nút Delete như CAT-26 → cần kiểm tra tay | (cũ: "Manufacturer_name" thay tên thật) |
| 17 | test_manufacturer_25_delete_used_by_asset_model | Quý | (b) | Hệ thống cho xóa, không có thông báo lỗi | G17-21130507-04 |
| 18 | test_manufacturer_26_view_deleted | Quý | (b) | Nút Deleted không lọc ra bản ghi đã xóa | — |
| 19 | test_supplier_09_name_max_length_255 | Quý | (b) | Supplier Name 255 ký tự chỉ lưu 191 ký tự | — |
| 20 | test_supplier_10_paste_over_max_length | Quý | (b) | Dán 256 ký tự không có cảnh báo | — |
| 21 | test_supplier_26_bulk_delete | Quý | (b) | Xóa hàng loạt không có hộp xác nhận | — |
| 22 | test_supplier_27_delete_used_by_accessory | Quý | (b) | Thông báo hiện "Supplier_name … :accessory_count" (không thay giá trị) | — |
| 23 | test_accessory_11_decimal_quantity | Huy | (b) | Quantity thập phân vẫn được chấp nhận | — |
| 24 | test_accessory_28_checkout_valid | Huy | (a) | Locator tìm lựa chọn "Admin User", danh sách thật hiện "User Admin (admin) - #18963" | — |
| 25 | test_accessory_29_checkout_over_stock | Huy | (a) | Cùng nguyên nhân với accessory_28 | — |
| 26 | test_consumable_10_decimal_quantity | Huy | (b) | Quantity thập phân vẫn được chấp nhận | — |
| 27 | test_component_26_state_multitab_lost_update | Huy | (b) | Tab 2 ghi đè Name đã sửa ở Tab 1 (Lost Update) | G17-23130138-09 |
| 28 | test_asset_05_default_values | Thanh | (b) | Asset Tag tự sinh là `ES010000009520`, không phải dãy số như kỳ vọng | — |
| 29 | test_asset_09_asset_tag_boundary_191_192 | Thanh | (b) | Asset Tag 192 ký tự vẫn được lưu | #G17-BUG-02 |
| 30 | test_asset_15_purchase_date_invalid | Thanh | (b) | Ngày 30/02/2026 vẫn được lưu (thành ngày hiện tại) | #G17-BUG-03 |
| 31 | test_asset_27_delete_deployed | Thanh | (b) | Xóa được tài sản đang cấp phát, không cảnh báo | #G17-BUG-01 |

Tổng: (a) 3 test (1 chưa chắc), (b) 28 test, (c) 0 test Failed (lỗi môi trường đã được tách ra ở mục 3 và 5).

Lưu ý: mã `#G17-BUG-xx` đang bị **trùng giữa các thành viên** (ví dụ #G17-BUG-01 của Linh là thông báo chưa dịch, của Thanh là xóa tài sản đang cấp phát). Nên thống nhất lại theo dạng `G17-<MSSV>-xx` trong Google Sheets Defects.

## 5. Test flaky (Failed/Error lần đầu, Passed khi chạy lại): 18 test

| Test | Thành viên | Lần đầu | Nguyên nhân |
|---|---|---|---|
| test_department_13_search_partial_and_exact | Linh | Failed | Tìm kiếm trả 0 dòng (ngay trước lúc demo sập) |
| test_department_14 → test_department_20 (7 test) | Linh | Error | Không đăng nhập được: không thấy ô Username (demo bảo trì) |
| test_user_01 → test_user_07 (7 test) | Linh | Error | Như trên |
| test_category_21_cannot_change_type | Quý | Failed | `net::ERR_CONNECTION_REFUSED` (demo mất kết nối) |
| test_consumable_14_edit_name | Huy | Failed + Error teardown | Không thấy thông báo thành công; dọn dữ liệu lỗi |
| test_component_21_checkout_valid | Huy | Error teardown | Dọn dữ liệu chưa xong ("Cleanup chua hoan tat") |

Tất cả xếp vào "flaky / môi trường", không tính là Failed.

## 6. Điểm bất thường

1. **Demo bảo trì/sập nhiều lần trong lúc chạy:** 14 test của Linh lỗi đăng nhập, Quý gặp `ERR_CONNECTION_REFUSED`, 17 test của Huy tự skip vì HTTP 503. Ngay sau lần chạy lại (khoảng 02:51), demo vẫn trả 503; khoảng 02:57 trả lại 200.
2. **17 test Skipped của Huy** đã được chạy bổ sung (ngoài quy trình bàn giao, xem mục 7). Số liệu chính thức ở mục 2–4 vẫn tính 17 test này là Skipped.
3. **Không có trace Playwright cho test hỏng** ở lần đầu và lần chạy lại: đường dẫn `--output="..\Test Report - Group 17\ASM10_0512\test-results"` cộng với tên thư mục test dài vượt 260 ký tự (MAX_PATH của Windows). Lần chạy bổ sung dùng đường dẫn tuyệt đối ngắn hơn (`...\ASM10_0512\bs`) thì lưu được trace, xác nhận đúng nguyên nhân. Nếu cần trace làm minh chứng cho test Failed, chạy lại test đó với `--output` ngắn, hoặc bật Long Paths của Windows. Ảnh minh chứng riêng của Huy (`test-results/screenshots/`) vẫn lưu được.
4. **manufacturer_25** trước đây là xfailed, nay script không còn dùng xfail nên tính là Failed (đúng như docstring "Ky vong FAILED").
5. **category_26** (trước đây Failed) nay Passed sau khi sửa cho v8.8.6 (PR #43). **manufacturer_24** có thể cần sửa tương tự (mục 4, dòng 16) – chưa sửa vì lần chạy này không được sửa code.
   Sau khi sửa script cho v8.8.6 (commit 42f8e66), chạy lại manufacturer_24: Passed. Số liệu chính thức lần chạy 05/12 vẫn là 73 Passed / 13 Failed.

## 7. Chạy bổ sung 17 test Skipped của Huy (tham khảo, ngoài quy trình)

`--lf` không chạy lại test Skipped, nên sau khi demo trả HTTP 200 trở lại, 17 test của Huy bị skip do 503 được chạy riêng một lần: 05/12/2026 02:57:57 – 03:11:01 (13 phút 3 giây). Kết quả lưu ở `TestReport_Group17_ASM10_bosung.html/.xml`, `run_ASM10_bosung.log`, trace ở thư mục `bs/`.

```
python -m pytest -v -p no:cacheprovider -k "consumable_18_ or consumable_19_ or consumable_20_ or consumable_21_ or consumable_22_ or consumable_23_ or consumable_24_ or consumable_25_ or component_03_ or component_04_ or component_05_ or component_06_ or component_07_ or component_08_ or component_09_ or component_10_ or component_11_" test-scripts/23130138_TaVanHuy_TestScripts --html=...bosung.html --self-contained-html --junitxml=...bosung.xml --screenshot only-on-failure --tracing retain-on-failure --output=<đường dẫn tuyệt đối>\bs
```

Kết quả: **14 passed, 3 failed**.

| Test | Nhóm | Lý do | Mã Defect |
|---|---|---|---|
| test_consumable_22_checkout_valid | (a) | Locator tìm lựa chọn "Admin User", danh sách hiện "User Admin (admin) - #…" (cùng lỗi với accessory_28/29) | — |
| test_consumable_24_checkout_over_stock | (a) | Như trên | — |
| test_component_09_decimal_quantity | (b) | Quantity thập phân vẫn được chấp nhận (cùng loại với accessory_11, consumable_10) | — |

Nếu Quý quyết định gộp lần bổ sung này vào kết quả cuối (cần ghi rõ trong báo cáo):

| Phạm vi | Tổng | Passed | Failed | Skipped | Tỷ lệ Pass |
|---|---|---|---|---|---|
| Huy (gộp bổ sung) | 80 | 72 | 8 | 0 | 90,0% |
| Cả nhóm (gộp bổ sung) | 282 | 247 | 34 | 1 | 87,6% |

Khi gộp, nhóm (a) tăng lên 5 test (1 chưa chắc), nhóm (b) lên 29 test.
