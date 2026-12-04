"""
ASM10 (cap nhat tu ASM8) - Automation test 3 chuc nang: Location, Department, User - Snipe-IT
Nhom 17 - 21130420 - Bui Trong Linh - Nhom chuc nang D (Con nguoi va to chuc)
Website: https://demo.snipeitapp.com (khao sat lai ngay 04/12/2026: v8.8.5 build 27186)
Cong cu: Python 3.12 + pytest + Playwright

Cach chay (dung trong thu muc "Automation Testing Project - Group 17", Terminal phai hien (.venv)):
    python -m pytest test-scripts/21130420_BuiTrongLinh_TestScripts -v
Chay rieng 1 chuc nang:
    python -m pytest test-scripts/21130420_BuiTrongLinh_TestScripts -k location -v
    python -m pytest test-scripts/21130420_BuiTrongLinh_TestScripts -k department -v
    python -m pytest test-scripts/21130420_BuiTrongLinh_TestScripts -k user -v
Chay rieng 1 test case, vi du [Location-7]:
    python -m pytest test-scripts/21130420_BuiTrongLinh_TestScripts -k location_07 --headed --slowmo 500 -v

Moi ham test ung voi 1 test case trong sheet 21130420_Linh (Group17_TestCases) va
TestCases/Group17_21130420_BuiTrongLinh.xlsx (test_location_07_... = 21130420-LOC-07).

Ghi chu khi viet lai (04/12):
- Ban ASM8 bam nut Save bang selector "form button[type='submit']" + .first, trung nut
  #topSearchButton (o "Lookup by Asset Tag" tren header nam trong 1 form rieng) nen form
  khong duoc gui. Ban nay chi bam #submit_button.
- Demo ban moi: o "This user can login" mac dinh KHONG tick, o Password chi hien khi tick;
  mat khau toi thieu 12 ky tu; thong bao tao user la "User was successfully created."
- Demo khoa chuc nang xoa nguoi dung (nut Delete luon disabled, Bulk delete bao
  "This feature has been disabled for the demo installation"), nen user test tao ra
  khong xoa duoc: script chi go phong ban / dia diem khoi user de don phong ban, dia diem.
  User test con lai se mat khi demo tu reset du lieu.
- Test nao Failed do he thong chay khac Expected Output thi giu nguyen, ghi ma
  #G17-BUG-xx (cua Linh) trong cot Note cua file Excel, khong noi dieu kien de cho Passed.
"""

import re
import time
from urllib.parse import parse_qs, urlparse

import pytest
from playwright.sync_api import Browser, Page, expect

from helpers import BASE_URL, unique_name  # phan dung chung cua project

# =====================================================================
# 1. DIA CHI CAC MAN HINH
# =====================================================================
LOC_URL = f"{BASE_URL}/locations"
DEPT_URL = f"{BASE_URL}/departments"
USER_URL = f"{BASE_URL}/users"

# =====================================================================
# 2. CAU THONG BAO DA XAC NHAN TREN DEMO (04/12/2026)
# =====================================================================
MSG_LOC_CREATED = "Location created successfully."
MSG_LOC_UPDATED = "Location updated successfully."
MSG_LOC_DELETED = "The location was deleted successfully."
MSG_DEPT_CREATED = "Department created successfully."
MSG_DEPT_UPDATED = "Department updated successfully."
MSG_DEPT_DELETED = "The department was deleted successfully."
MSG_DEPT_BULK_DELETED = "2 departments were deleted successfully."
MSG_USER_CREATED = "User was successfully created."
MSG_USER_UPDATED = "User was successfully updated."

MSG_FORM_ERROR = "Please check the form below for errors"
MSG_REQUIRED = "This field is required"  # jQuery Validate, kiem tra phia trinh duyet
MSG_NAME_REQUIRED = "The name field is required."
MSG_FIRST_NAME_REQUIRED = "The first name field is required."
MSG_USERNAME_REQUIRED = "The username field is required."
MSG_DEPT_UNIQUE = "The name must be unique within the selected company and location."
MSG_CIRCULAR = "The parent id must not create a circular reference."
MSG_USERNAME_UNIQUE = "The username must be unique."
MSG_EMAIL_INVALID = "Please enter a valid email address"
MSG_PW_MIN = "The password field must be at least 12 characters."
MSG_PW_CONFIRM = "The password field confirmation does not match."
MSG_CANNOT_DELETE = "This item cannot be deleted"
MSG_FORBIDDEN = "403 Forbidden"
MSG_LOGIN_OK = "You have successfully logged in."
MSG_NO_RECORDS = "No matching records found"

PASSWORD = "G17-Linh#2026x"  # >= 12 ky tu theo cau hinh demo


# =====================================================================
# 3. FIXTURE: GHI LAI DU LIEU DA TAO DE DON DEP
# =====================================================================
@pytest.fixture
def track(page: Page):
    """Ghi ten Location / Department / username da tao. Sau test (ke ca khi Failed):
    go phong ban, dia diem khoi user (demo khong cho xoa user), roi xoa phong ban,
    sau cung xoa dia diem (dia diem con duoc tao sau xoa truoc)."""
    data = {"users": [], "departments": [], "locations": []}
    yield data
    try:
        clean_up(page, data)
    except Exception as error:  # don dep loi khong duoc che ket qua test
        print(f"\n[Don dep] Loi: {error}")


def api_headers(page: Page) -> dict:
    token = page.evaluate("() => document.querySelector('meta[name=csrf-token]')?.content")
    if not token:
        page.goto(LOC_URL)
        token = page.locator("meta[name='csrf-token']").get_attribute("content")
    return {"Accept": "application/json", "X-Requested-With": "XMLHttpRequest", "X-CSRF-TOKEN": token}


def api_find(page: Page, kind: str, text: str) -> list:
    """Tim ban ghi qua API cua chinh website (cung endpoint ma bang du lieu dung)."""
    key = text[:40]
    resp = page.request.get(f"{BASE_URL}/api/v1/{kind}", params={"search": key, "limit": 50},
                            headers=api_headers(page))
    rows = resp.json().get("rows", [])
    field = "username" if kind == "users" else "name"
    return [r for r in rows if (r.get(field) or "").startswith(key)]


def clean_up(page: Page, data: dict) -> None:
    headers = api_headers(page)
    for username in data["users"]:
        for row in api_find(page, "users", username):
            page.request.patch(f"{BASE_URL}/api/v1/users/{row['id']}", headers=headers,
                               data={"department_id": None, "location_id": None})
    for kind in ("departments", "locations"):
        for name in reversed(data[kind]):
            for row in api_find(page, kind, name):
                page.request.delete(f"{BASE_URL}/api/v1/{kind}/{row['id']}", headers=headers)


# =====================================================================
# 4. HAM DUNG CHUNG
# =====================================================================
def open_page(page: Page, url: str) -> None:
    page.goto(url)
    if "resetting" in page.title().lower():
        pytest.skip("Demo dang reset du lieu (503) - loi moi truong, chay lai sau")
    # Cho request nen (livewire, saved-searches) xong roi moi thao tac, tranh mat thong bao flash
    page.wait_for_load_state("networkidle")


def type_in(page: Page, css: str, value: str) -> None:
    box = page.locator(css)
    # Cac o Username, Email, Password co class js-antifill-readonly: readonly cho toi khi duoc focus
    box.click()
    box.fill(value)


def pick(page: Page, select_css: str, text: str, search: str | None = None) -> None:
    """Chon trong o Select2 tai du lieu qua API: mo o, go tu khoa, bam ket qua co chua text."""
    page.locator(f"{select_css} + .select2").click()
    page.locator(".select2-container--open .select2-search__field").fill(search or text)
    option = page.locator(".select2-container--open .select2-results__option", has_text=text).first
    expect(option).to_be_visible()
    option.click()


def pick_admin(page: Page, select_css: str) -> None:
    # Option hien "Admin User (admin) - #id": go "admin" de tim, bam dong co "(admin)"
    pick(page, select_css, "(admin)", search="admin")


def selected_text(page: Page, select_css: str) -> str:
    return page.locator(f"{select_css} option:checked").inner_text().strip()


def save(page: Page) -> None:
    page.locator("#submit_button").click()


def ok_alert(page: Page):
    return page.locator("div.alert-success").filter(visible=True).first


def err_alert(page: Page):
    return page.locator("div.alert-danger:not(.js-saved-searches-save-error)").filter(visible=True).first


def visible_text(page: Page, text: str):
    return page.get_by_text(text).filter(visible=True).first


def field_error(page: Page, field_name: str):
    """Thong bao loi phia may chu nam duoi 1 truong (span.alert-msg trong form-group)."""
    group = page.locator(".form-group").filter(has=page.locator(f"[name='{field_name}']")).first
    return group.locator(".alert-msg")


def field_group(page: Page, field_name: str):
    """Ca khoi form-group cua 1 truong (chua ca loi phia trinh duyet cua jQuery Validate)."""
    return page.locator(".form-group").filter(has=page.locator(f"[name='{field_name}']")).first


def no_records(page: Page):
    return page.locator("tr.no-records-found")


def long_name(length: int) -> str:
    prefix = f"G17_{time.time_ns() // 1_000_000}_"
    return prefix + "A" * (length - len(prefix))


def search_current(page: Page, text: str):
    """Tim tren bang dang mo, cho dung phan hoi API co search == text roi moi doc bang."""
    box = page.locator(".bootstrap-table .search input").first
    if box.input_value() == text:
        expect(page.locator(".fixed-table-loading.open")).to_have_count(0)
        return page.get_by_role("row").filter(has_text=text)
    with page.expect_response(
        lambda r: "/api/v1/" in r.url and parse_qs(urlparse(r.url).query).get("search") == [text]
    ):
        box.fill(text)
        box.press("Enter")
    expect(page.locator(".fixed-table-loading.open")).to_have_count(0)
    return page.get_by_role("row").filter(has_text=text)


def find_in_list(page: Page, url: str, text: str):
    open_page(page, url)
    return search_current(page, text)


def open_edit(page: Page, url: str, text: str) -> None:
    rows = find_in_list(page, url, text)
    # Neu nhieu dong cung chua text (vd dong con hien ten cha o cot Parent),
    # loc theo o ten nam o cot thu 2 (ngay sau cot checkbox)
    if rows.count() > 1:
        rows = rows.filter(
            has=page.locator("td:nth-child(2) a", has_text=re.compile(rf"^\s*{re.escape(text)}\s*$"))
        )
    expect(rows).to_have_count(1)
    rows.first.get_by_role("link", name="Update").click()
    page.wait_for_url(re.compile(r"/\d+/edit"))
    page.wait_for_load_state("networkidle")


def header_texts(page: Page) -> list:
    expect(page.locator(".fixed-table-loading.open")).to_have_count(0)
    return [t.strip() for t in page.locator(".bootstrap-table thead th").all_inner_texts()]


def delete_button_disabled(row) -> bool:
    return row.locator("a.delete-asset.disabled").count() == 1


def login_as(browser: Browser, username: str, password: str) -> Page:
    """Dang nhap bang tai khoan khac trong 1 context rieng (khong anh huong phien admin)."""
    other = browser.new_context().new_page()
    other.goto(f"{BASE_URL}/login")
    other.get_by_role("textbox", name="Username").fill(username)
    other.get_by_role("textbox", name="Password").fill(password)
    other.get_by_role("textbox", name="Password").press("Enter")
    other.wait_for_load_state("networkidle")
    return other


# ---------- Location ----------
def create_location(page: Page, track: dict, name: str, **fields) -> None:
    """Tao dia diem. Ghi ten vao danh sach don dep TRUOC khi bam Save."""
    track["locations"].append(name)
    open_page(page, f"{LOC_URL}/create")
    type_in(page, "#name", name)
    fill_location_fields(page, fields)
    save(page)


def fill_location_fields(page: Page, fields: dict) -> None:
    for key, value in fields.items():
        if key == "parent":
            pick(page, "#parent_id_location_select", value)
        elif key == "manager":
            pick_admin(page, "#manager_id_select")
        elif key in ("country", "currency"):
            page.locator(f"select[name='{key}']").select_option(value)
        elif key == "notes":
            page.locator("#notes").fill(value)
        else:
            type_in(page, f"#{key}", value)


def create_location_ok(page: Page, track: dict, name: str, **fields) -> None:
    create_location(page, track, name, **fields)
    page.wait_for_url(LOC_URL)
    expect(ok_alert(page)).to_contain_text(MSG_LOC_CREATED)


# ---------- Department ----------
def create_department(page: Page, track: dict, name: str, **fields) -> None:
    track["departments"].append(name)
    open_page(page, f"{DEPT_URL}/create")
    type_in(page, "#name", name)
    for key, value in fields.items():
        if key == "location":
            pick(page, "#location_id_location_select", value)
        elif key == "manager":
            pick_admin(page, "#manager_id_select")
        elif key == "notes":
            page.locator("#notes").fill(value)
        else:
            type_in(page, f"#{key}", value)
    save(page)


def create_department_ok(page: Page, track: dict, name: str, **fields) -> None:
    create_department(page, track, name, **fields)
    page.wait_for_url(DEPT_URL)
    expect(ok_alert(page)).to_contain_text(MSG_DEPT_CREATED)


def users_count(row) -> str:
    """Cot so nguoi dung (icon nguoi) cua dong phong ban: o so nam ngay truoc cot Actions."""
    cells = row.locator("td")
    return cells.nth(cells.count() - 2).inner_text().strip()


# ---------- User ----------
def fill_user_fields(page: Page, fields: dict) -> None:
    for key, value in fields.items():
        if key == "department":
            pick(page, "#department_select", value)
        elif key == "location":
            pick(page, "#location_id_location_select", value)
        elif key == "manager":
            pick_admin(page, "#manager_id_select")
        elif key == "notes":
            page.locator("#notes").fill(value)
        else:
            type_in(page, f"#{key}", value)


def create_user(page: Page, track: dict, first: str, username: str,
                password: str | None = None, confirm: str | None = None, **fields) -> None:
    """Tao user. password=None: user khong dang nhap (khong tick This user can login)."""
    track["users"].append(username)
    open_page(page, f"{USER_URL}/create")
    type_in(page, "#first_name", first)
    type_in(page, "#username", username)
    if password is not None:
        page.locator("#activated").check()
        type_in(page, "#password", password)
        type_in(page, "#password_confirm", confirm if confirm is not None else password)
    fill_user_fields(page, fields)
    save(page)


def create_user_ok(page: Page, track: dict, first: str, username: str, **kwargs) -> None:
    create_user(page, track, first, username, **kwargs)
    page.wait_for_url(USER_URL)
    expect(ok_alert(page)).to_contain_text(MSG_USER_CREATED)


def new_username(label: str) -> str:
    return unique_name(label).lower()


# =====================================================================
# 5. LOCATION (20 test case)
# =====================================================================
def test_location_01_list_screen(page: Page):
    """[Location-1] Man hinh danh sach Locations: tieu de, cot, thanh cong cu, phan trang."""
    open_page(page, LOC_URL)
    expect(page).to_have_title(re.compile("Locations"))
    headers = header_texts(page)
    for col in ("Name", "Parent", "Address", "City", "State"):
        assert col in headers, f"Thieu cot {col}. Cac cot hien co: {headers}"
    expect(page.locator("button[name='btnAdd']")).to_be_visible()
    expect(page.locator(".bootstrap-table .search input")).to_be_visible()
    expect(page.locator(".fixed-table-pagination .pagination-info").first).to_contain_text("Showing 1 to")


def test_location_02_create_form_fields(page: Page):
    """[Location-2] Form tao moi: du truong, Name bat buoc, gioi han do dai tung o."""
    open_page(page, f"{LOC_URL}/create")
    expect(page.locator("#name")).to_have_attribute("required", "")
    expect(page.locator("#name")).to_have_attribute("maxlength", "255")
    expect(page.locator("#zip")).to_have_attribute("maxlength", "10")
    expect(page.locator("#fax")).to_have_attribute("maxlength", "34")
    for css in ("#parent_id_location_select", "#manager_id_select", "select[name='currency']",
                "select[name='country']", "#address", "#address2", "#city", "#state", "#phone"):
        expect(page.locator(css)).to_be_attached()
    expect(page.locator("#submit_button")).to_be_visible()


def test_location_03_create_required_only(page: Page, track):
    """[Location-3] Them moi chi nhap Name: luu thanh cong, cac truong khac de trong."""
    name = unique_name("KhoTong")
    create_location_ok(page, track, name)

    rows = find_in_list(page, LOC_URL, name)
    expect(rows).to_have_count(1)
    open_edit(page, LOC_URL, name)
    expect(page.locator("#name")).to_have_value(name)
    expect(page.locator("#city")).to_have_value("")
    expect(page.locator("#parent_id_location_select")).to_have_value("")


def test_location_04_create_all_fields(page: Page, track):
    """[Location-4] Them moi nhap day du 12 truong, mo lai form sua kiem tra tung truong."""
    parent = unique_name("TruSoChinh")
    create_location_ok(page, track, parent)

    name = unique_name("ChiNhanhDaNang")
    data = {
        "address": "54 Nguyen Luong Bang", "address2": "Tang 3, Toa nha A",
        "city": "Da Nang", "state": "Lien Chieu", "zip": "550000",
        "phone": "02363888999", "fax": "02363888998",
    }
    create_location_ok(page, track, name, parent=parent, manager="(admin)",
                       currency="VND", country="VN", notes="Chi nhanh mien Trung - G17", **data)

    open_edit(page, LOC_URL, name)
    for field, value in data.items():
        expect(page.locator(f"#{field}")).to_have_value(value)
    assert parent in selected_text(page, "#parent_id_location_select")
    assert "admin" in selected_text(page, "#manager_id_select").lower()
    expect(page.locator("select[name='currency']")).to_have_value("VND")
    expect(page.locator("select[name='country']")).to_have_value("VN")
    expect(page.locator("#notes")).to_have_value("Chi nhanh mien Trung - G17")


def test_location_05_empty_name_keeps_input(page: Page, track):
    """[Location-5] Bo trong Name, cac truong khac co du lieu: bao loi, giu lai du lieu da nhap."""
    open_page(page, f"{LOC_URL}/create")
    type_in(page, "#address", "12 Le Loi")
    type_in(page, "#city", "Hue")
    save(page)

    expect(visible_text(page, MSG_REQUIRED)).to_be_visible()
    expect(page).to_have_url(f"{LOC_URL}/create")
    expect(page.locator("#address")).to_have_value("12 Le Loi")
    expect(page.locator("#city")).to_have_value("Hue")


def test_location_06_name_only_spaces(page: Page, track):
    """[Location-6] Name chi co khoang trang: may chu bao loi, khong tao ban ghi."""
    open_page(page, f"{LOC_URL}/create")
    type_in(page, "#name", "     ")
    type_in(page, "#city", "Hue")
    save(page)

    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    expect(field_error(page, "name")).to_contain_text(MSG_NAME_REQUIRED)
    expect(page.locator("#city")).to_have_value("Hue")


def test_location_07_duplicate_name(page: Page, track):
    """[Location-7] Them dia diem trung ten: chan lai va bao loi de doc.
    Khao sat 04/12: thong bao hien ma dich chua dich 'validation.unique_undeleted_in_scope'
    (#G17-BUG-01)."""
    name = unique_name("KhoTrung")
    create_location_ok(page, track, name)
    create_location(page, track, name, city="Hue")

    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    message = field_error(page, "name").inner_text().strip()
    expect(find_in_list(page, LOC_URL, name)).to_have_count(1)  # khong tao ban ghi thu 2
    assert "validation." not in message and "unique" in message.lower(), \
        f"Thong bao loi khong dung: '{message}'"


def test_location_08_name_max_length_255(page: Page, track):
    """[Location-8] Name dai dung 255 ky tu (bang maxlength): phai luu du 255 ky tu.
    Khao sat 04/12: bao luu thanh cong nhung chi con 191 ky tu (#G17-BUG-02)."""
    name = long_name(255)
    track["locations"].append(name[:191])  # phong khi he thong cat ten
    create_location_ok(page, track, name)

    rows = find_in_list(page, LOC_URL, name[:40])
    expect(rows).to_have_count(1)
    rows.first.get_by_role("link", name="Update").click()
    page.wait_for_url(re.compile(r"/\d+/edit"))
    saved = page.locator("#name").input_value()
    assert len(saved) == 255, f"Ten luu duoc {len(saved)} ky tu, mat {255 - len(saved)} ky tu cuoi"


def test_location_09_vietnamese_and_special_chars(page: Page, track):
    """[Location-9] Ten, dia chi, thanh pho tieng Viet co dau va ky tu dac biet."""
    name = f"G17_Chi nhÃ¡nh ÄÃ  Náºµng - Táº§ng 3 (P.301) & Kho #2_{time.time_ns() // 1_000_000}"
    create_location_ok(page, track, name, address="54 Nguyá»…n LÆ°Æ¡ng Báº±ng, P. HÃ²a KhÃ¡nh Báº¯c",
                       city="ÄÃ  Náºµng", state="LiÃªn Chiá»ƒu")

    rows = find_in_list(page, LOC_URL, name)
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text("ÄÃ  Náºµng")
    open_edit(page, LOC_URL, name)
    expect(page.locator("#name")).to_have_value(name)
    expect(page.locator("#address")).to_have_value("54 Nguyá»…n LÆ°Æ¡ng Báº±ng, P. HÃ²a KhÃ¡nh Báº¯c")
    expect(page.locator("#state")).to_have_value("LiÃªn Chiá»ƒu")


def test_location_10_html_script_in_name(page: Page, track):
    """[Location-10] Name chua ma HTML/JavaScript: hien dang chu, khong thuc thi."""
    dialogs = []
    page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    stamp = time.time_ns() // 1_000_000
    name = f"G17_<script>alert({stamp})</script><b>Kho{stamp}</b>"
    create_location_ok(page, track, name, city="<i>Hue</i>")

    rows = find_in_list(page, LOC_URL, f"Kho{stamp}")
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text(f"<b>Kho{stamp}</b>")  # hien nguyen van the HTML
    expect(rows.first.locator("b", has_text=f"Kho{stamp}")).to_have_count(0)
    assert dialogs == [], f"Ma JavaScript da duoc thuc thi: {dialogs}"


def test_location_11_zip_boundary_and_format(page: Page, track):
    """[Location-11] O Zip: go qua 10 ky tu bi cat o 10 (maxlength); ky tu dac biet phai bi tu choi.
    Khao sat 04/12: Zip 'AB#$xy!@' van duoc luu (#G17-BUG-04)."""
    open_page(page, f"{LOC_URL}/create")
    page.locator("#zip").press_sequentially("12345678901")
    expect(page.locator("#zip")).to_have_value("1234567890")  # ky tu thu 11 bi chan

    name = unique_name("KhoZip")
    create_location(page, track, name, zip="AB#$xy!@")
    page.wait_for_load_state("networkidle")
    created = page.url.rstrip("/") == LOC_URL
    if created:
        open_edit(page, LOC_URL, name)
        saved_zip = page.locator("#zip").input_value()
    else:
        saved_zip = None
    assert not created, f"Zip sai dinh dang van duoc luu: '{saved_zip}'"


def test_location_12_create_sub_location(page: Page, track):
    """[Location-12] Tao dia diem con thuoc dia diem cha: cot Parent hien dung ten cha."""
    parent = unique_name("ToaNhaA")
    child = unique_name("PhongServer")
    create_location_ok(page, track, parent, city="Thu Duc")
    create_location_ok(page, track, child, parent=parent)

    rows = find_in_list(page, LOC_URL, child)
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text(parent)
    open_edit(page, LOC_URL, child)
    assert parent in selected_text(page, "#parent_id_location_select")


def test_location_13_circular_parent(page: Page, track):
    """[Location-13] Chan quan he cha-con vong tron: A la cha B, sua A nhan B lam cha;
    sua B chon chinh B lam cha. Ca 2 lan deu phai bao loi, du lieu giu nguyen."""
    loc_a = unique_name("KhuA")
    loc_b = unique_name("KhuB")
    create_location_ok(page, track, loc_a)
    create_location_ok(page, track, loc_b, parent=loc_a)

    open_edit(page, LOC_URL, loc_a)
    pick(page, "#parent_id_location_select", loc_b)
    save(page)
    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    expect(field_error(page, "parent_id")).to_contain_text(MSG_CIRCULAR)

    open_edit(page, LOC_URL, loc_b)
    pick(page, "#parent_id_location_select", loc_b)
    save(page)
    expect(field_error(page, "parent_id")).to_contain_text(MSG_CIRCULAR)

    open_edit(page, LOC_URL, loc_a)
    expect(page.locator("#parent_id_location_select")).to_have_value("")


def test_location_14_search_by_name_and_city(page: Page, track):
    """[Location-14] Tim kiem theo mot phan ten, ten day du va theo thanh pho."""
    token = unique_name("TimKho")
    city = f"QuyNhon{time.time_ns() // 1_000_000}"
    create_location_ok(page, track, f"{token}_A", city=city)
    create_location_ok(page, track, f"{token}_B")

    expect(find_in_list(page, LOC_URL, token)).to_have_count(2)
    rows = search_current(page, f"{token}_A")
    expect(rows).to_have_count(1)
    rows = search_current(page, city)
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text(f"{token}_A")


def test_location_15_search_no_result_then_clear(page: Page):
    """[Location-15] Tim tu khoa khong ton tai, sau do xoa tu khoa: bang hien lai du lieu."""
    find_in_list(page, LOC_URL, f"KhongTonTai_{time.time_ns()}")
    expect(no_records(page)).to_contain_text(MSG_NO_RECORDS)

    box = page.locator(".bootstrap-table .search input").first
    with page.expect_response(lambda r: "/api/v1/locations" in r.url):
        box.fill("")
        box.press("Enter")
    expect(page.locator(".fixed-table-loading.open")).to_have_count(0)
    expect(no_records(page)).to_have_count(0)
    assert page.locator(".bootstrap-table tbody tr").count() > 0


def test_location_16_edit_many_times(page: Page, track):
    """[Location-16] Sua lien tiep 3 lan (dia chi -> zip/state -> ten), tai lai trang
    kiem tra du lieu cuoi cung, ten cu khong con tim thay."""
    name = unique_name("KhoSua")
    new_name = unique_name("KhoSuaXong")
    track["locations"].append(new_name)
    create_location_ok(page, track, name, address="Dia chi cu", city="Ha Noi")

    open_edit(page, LOC_URL, name)
    type_in(page, "#address", "99 Tran Phu")
    type_in(page, "#city", "Nha Trang")
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_LOC_UPDATED)
    expect(find_in_list(page, LOC_URL, name).first).to_contain_text("Nha Trang")

    open_edit(page, LOC_URL, name)
    type_in(page, "#state", "Khanh Hoa")
    type_in(page, "#zip", "650000")
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_LOC_UPDATED)

    open_edit(page, LOC_URL, name)
    type_in(page, "#name", new_name)
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_LOC_UPDATED)

    open_edit(page, LOC_URL, new_name)
    page.reload()
    for field, value in (("address", "99 Tran Phu"), ("city", "Nha Trang"),
                         ("state", "Khanh Hoa"), ("zip", "650000")):
        expect(page.locator(f"#{field}")).to_have_value(value)
    find_in_list(page, LOC_URL, name + "_")  # ten cu (them _ de khong khop ten moi)
    expect(no_records(page)).to_be_visible()


def test_location_17_cancel_edit(page: Page, track):
    """[Location-17] Sua nhieu truong roi bam Cancel: khong luu thay doi nao."""
    name = unique_name("KhoHuySua")
    create_location_ok(page, track, name, city="Can Tho", zip="900000")

    open_edit(page, LOC_URL, name)
    type_in(page, "#city", "Vinh Long")
    type_in(page, "#zip", "890000")
    page.get_by_role("link", name="Cancel").click()
    page.wait_for_url(re.compile(r"/locations"))

    open_edit(page, LOC_URL, name)
    expect(page.locator("#city")).to_have_value("Can Tho")
    expect(page.locator("#zip")).to_have_value("900000")


def test_location_18_cancel_then_delete(page: Page, track):
    """[Location-18] Xoa dia diem chua dung: bam Cancel o hop xac nhan truoc (van con),
    sau do xoa that (bam Yes) va tim lai khong thay."""
    name = unique_name("KhoXoa")
    create_location_ok(page, track, name)

    rows = find_in_list(page, LOC_URL, name)
    rows.first.get_by_role("link", name="Delete", exact=True).click()
    expect(visible_text(page, f"Are you sure you wish to delete: {name}")).to_be_visible()
    page.get_by_role("button", name="Cancel").click()
    expect(find_in_list(page, LOC_URL, name)).to_have_count(1)

    find_in_list(page, LOC_URL, name).first.get_by_role("link", name="Delete", exact=True).click()
    page.get_by_role("button", name="Yes").click()
    expect(ok_alert(page)).to_contain_text(MSG_LOC_DELETED)
    find_in_list(page, LOC_URL, name)
    expect(no_records(page)).to_contain_text(MSG_NO_RECORDS)


def test_location_19_cannot_delete_location_in_use(page: Page, track):
    """[Location-19] Dia diem dang co dia diem con va co nguoi dung: nut Delete bi khoa."""
    loc = unique_name("KhoDangDung")
    child = unique_name("KhoCon")
    create_location_ok(page, track, loc)
    create_location_ok(page, track, child, parent=loc)
    create_user_ok(page, track, "NhanVien", new_username("nvkho"), location=child)

    for name in (loc, child):
        row = find_in_list(page, LOC_URL, name).filter(has_text=name).first
        assert delete_button_disabled(row), f"{name} dang duoc dung nhung van xoa duoc"
        expect(row.get_by_text(MSG_CANNOT_DELETE)).to_be_attached()


def test_location_20_search_from_page_2_and_reload(page: Page, track):
    """[Location-20] Dang o trang 2 thi tim kiem: ket qua hien tu trang 1;
    tai lai trang (F5) van giu tu khoa va ket qua."""
    name = unique_name("KhoTrang2")
    create_location_ok(page, track, name)

    open_page(page, LOC_URL)
    expect(page.locator(".fixed-table-loading.open")).to_have_count(0)
    page.locator("li.page-next a").first.click()
    expect(page.locator("li.page-item.active").first).to_have_text("2")

    rows = search_current(page, name)
    expect(rows).to_have_count(1)
    expect(page.locator(".fixed-table-pagination .pagination-info").first).to_contain_text("Showing 1 to 1")

    page.reload()
    page.wait_for_load_state("networkidle")
    expect(page.locator(".bootstrap-table .search input").first).to_have_value(name)
    expect(page.get_by_role("row").filter(has_text=name)).to_have_count(1)


# =====================================================================
# 6. DEPARTMENT (20 test case)
# =====================================================================
def test_department_01_list_screen(page: Page):
    """[Department-1] Man hinh danh sach Departments: tieu de, cot, nut tao moi, o tim kiem."""
    open_page(page, DEPT_URL)
    expect(page).to_have_title(re.compile("Departments"))
    headers = header_texts(page)
    for col in ("Name", "Manager", "Location"):
        assert col in headers, f"Thieu cot {col}. Cac cot hien co: {headers}"
    expect(page.locator("button[name='btnAdd']")).to_be_visible()
    expect(page.locator(".bootstrap-table .search input")).to_be_visible()


def test_department_02_create_form_fields(page: Page):
    """[Department-2] Form tao moi: du truong, Name bat buoc, gioi han do dai."""
    open_page(page, f"{DEPT_URL}/create")
    expect(page.locator("#name")).to_have_attribute("required", "")
    expect(page.locator("#name")).to_have_attribute("maxlength", "255")
    expect(page.locator("#phone")).to_have_attribute("maxlength", "255")
    expect(page.locator("#fax")).to_have_attribute("maxlength", "34")
    for css in ("#company_id_select", "#manager_id_select", "#location_id_location_select", "#notes"):
        expect(page.locator(css)).to_be_attached()


def test_department_03_create_required_only(page: Page, track):
    """[Department-3] Them moi chi nhap Name."""
    name = unique_name("PhongKeToan")
    create_department_ok(page, track, name)

    rows = find_in_list(page, DEPT_URL, name)
    expect(rows).to_have_count(1)
    open_edit(page, DEPT_URL, name)
    expect(page.locator("#name")).to_have_value(name)
    expect(page.locator("#location_id_location_select")).to_have_value("")


def test_department_04_create_all_fields(page: Page, track):
    """[Department-4] Them moi day du: Manager, Location, Phone, Fax, Notes; kiem tra
    tren danh sach va trong form sua."""
    loc = unique_name("VPHaNoi")
    create_location_ok(page, track, loc)
    name = unique_name("PhongCNTT")
    create_department_ok(page, track, name, manager="(admin)", location=loc,
                         phone="02438690000", fax="02438690001", notes="Phong IT tang 5")

    row = find_in_list(page, DEPT_URL, name).first
    expect(row).to_contain_text(loc)
    expect(row).to_contain_text("Admin")
    open_edit(page, DEPT_URL, name)
    expect(page.locator("#phone")).to_have_value("02438690000")
    expect(page.locator("#fax")).to_have_value("02438690001")
    expect(page.locator("#notes")).to_have_value("Phong IT tang 5")
    assert loc in selected_text(page, "#location_id_location_select")
    assert "admin" in selected_text(page, "#manager_id_select").lower()


def test_department_05_empty_name(page: Page):
    """[Department-5] Bo trong Name (co nhap Phone): bao loi phia trinh duyet, o lai form."""
    open_page(page, f"{DEPT_URL}/create")
    type_in(page, "#phone", "0909000111")
    save(page)
    expect(visible_text(page, MSG_REQUIRED)).to_be_visible()
    expect(page).to_have_url(f"{DEPT_URL}/create")
    expect(page.locator("#phone")).to_have_value("0909000111")


def test_department_06_name_only_spaces(page: Page):
    """[Department-6] Name chi co khoang trang: may chu bao loi."""
    open_page(page, f"{DEPT_URL}/create")
    type_in(page, "#name", "      ")
    save(page)
    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    expect(field_error(page, "name")).to_contain_text(MSG_NAME_REQUIRED)


def test_department_07_duplicate_name_same_location(page: Page, track):
    """[Department-7] Trung ten trong cung cong ty, cung dia diem: bi chan."""
    loc = unique_name("VPHue")
    create_location_ok(page, track, loc)
    name = unique_name("PhongNhanSu")
    create_department_ok(page, track, name, location=loc)
    create_department(page, track, name, location=loc)

    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    expect(field_error(page, "name")).to_contain_text(MSG_DEPT_UNIQUE)
    expect(find_in_list(page, DEPT_URL, name)).to_have_count(1)


def test_department_08_same_name_other_location(page: Page, track):
    """[Department-8] Cung ten nhung khac dia diem: duoc phep (quy tac unique theo company + location)."""
    loc1 = unique_name("VPHCM")
    loc2 = unique_name("VPCanTho")
    create_location_ok(page, track, loc1)
    create_location_ok(page, track, loc2)
    name = unique_name("PhongKinhDoanh")
    create_department_ok(page, track, name, location=loc1)
    create_department_ok(page, track, name, location=loc2)

    rows = find_in_list(page, DEPT_URL, name)
    expect(rows).to_have_count(2)
    expect(rows.filter(has_text=loc1)).to_have_count(1)
    expect(rows.filter(has_text=loc2)).to_have_count(1)


def test_department_09_name_max_length_255(page: Page, track):
    """[Department-9] Name dai 255 ky tu: phai luu du.
    Khao sat 04/12: chi luu 191 ky tu (#G17-BUG-02, cung nguyen nhan voi Location-8)."""
    name = long_name(255)
    track["departments"].append(name[:191])
    create_department_ok(page, track, name)

    rows = find_in_list(page, DEPT_URL, name[:40])
    expect(rows).to_have_count(1)
    rows.first.get_by_role("link", name="Update").click()
    page.wait_for_url(re.compile(r"/\d+/edit"))
    saved = page.locator("#name").input_value()
    assert len(saved) == 255, f"Ten luu duoc {len(saved)} ky tu, mat {255 - len(saved)} ky tu cuoi"


def test_department_10_vietnamese_and_special_chars(page: Page, track):
    """[Department-10] Ten phong ban tieng Viet co dau, ky tu & ( ) - /."""
    name = f"G17_PhÃ²ng NghiÃªn cá»©u & PhÃ¡t triá»ƒn (R&D) - Khá»‘i Ká»¹ thuáº­t/{time.time_ns() // 1_000_000}"
    create_department_ok(page, track, name)
    rows = find_in_list(page, DEPT_URL, name)
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text("PhÃ²ng NghiÃªn cá»©u & PhÃ¡t triá»ƒn (R&D)")


def test_department_11_html_in_name(page: Page, track):
    """[Department-11] Ten chua the HTML/script: hien dang chu, khong thuc thi."""
    dialogs = []
    page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    stamp = time.time_ns() // 1_000_000
    name = f"G17_<b>PhongIT{stamp}</b><img src=x onerror=alert({stamp})>"
    create_department_ok(page, track, name)

    rows = find_in_list(page, DEPT_URL, f"PhongIT{stamp}")
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text(f"<b>PhongIT{stamp}</b>")
    expect(rows.first.locator("b, img[src='x']")).to_have_count(0)
    assert dialogs == [], f"Ma JavaScript da duoc thuc thi: {dialogs}"


def test_department_12_phone_fax_format_and_length(page: Page, track):
    """[Department-12] Phone/Fax: chu cai, ky tu dac biet phai bi tu choi; Phone 30 chu so
    (duoi maxlength 255) phai luu du.
    Khao sat 04/12: chuoi chu duoc luu (#G17-BUG-05); Phone dai bi cat con 20 ky tu (#G17-BUG-03)."""
    name = unique_name("PhongSoDT")
    create_department(page, track, name, phone="abc_!@#$%^&", fax="khong co fax")
    page.wait_for_load_state("networkidle")
    accepted_text = page.url.rstrip("/") == DEPT_URL

    long_phone = "0" + "9" * 29  # 30 chu so
    name2 = unique_name("PhongSoDai")
    create_department_ok(page, track, name2, phone=long_phone)
    open_edit(page, DEPT_URL, name2)
    saved_phone = page.locator("#phone").input_value()

    problems = []
    if accepted_text:
        problems.append("Phone/Fax chua chu cai, ky tu dac biet van duoc luu")
    if saved_phone != long_phone:
        problems.append(f"Phone 30 chu so chi con '{saved_phone}' ({len(saved_phone)} ky tu)")
    assert not problems, "; ".join(problems)


def test_department_13_search_partial_and_exact(page: Page, track):
    """[Department-13] Tim theo mot phan ten (2 ket qua) va ten day du (1 ket qua)."""
    token = unique_name("PhongTim")
    create_department_ok(page, track, f"{token}_KeToan")
    create_department_ok(page, track, f"{token}_NhanSu")

    expect(find_in_list(page, DEPT_URL, token)).to_have_count(2)
    expect(search_current(page, f"{token}_NhanSu")).to_have_count(1)


def test_department_14_search_no_result(page: Page):
    """[Department-14] Tim tu khoa khong ton tai."""
    find_in_list(page, DEPT_URL, f"KhongCoPhong_{time.time_ns()}")
    expect(no_records(page)).to_contain_text(MSG_NO_RECORDS)


def test_department_15_edit_many_times(page: Page, track):
    """[Department-15] Sua lien tiep: gan Manager -> doi Location -> doi ten; moi lan luu
    deu kiem tra, cuoi cung tai lai trang xem du lieu."""
    loc1 = unique_name("VPCu")
    loc2 = unique_name("VPMoi")
    create_location_ok(page, track, loc1)
    create_location_ok(page, track, loc2)
    name = unique_name("PhongSua")
    new_name = unique_name("PhongSuaXong")
    track["departments"].append(new_name)
    create_department_ok(page, track, name, location=loc1)

    open_edit(page, DEPT_URL, name)
    pick_admin(page, "#manager_id_select")
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_DEPT_UPDATED)

    open_edit(page, DEPT_URL, name)
    pick(page, "#location_id_location_select", loc2)
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_DEPT_UPDATED)
    expect(find_in_list(page, DEPT_URL, name).first).to_contain_text(loc2)

    open_edit(page, DEPT_URL, name)
    type_in(page, "#name", new_name)
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_DEPT_UPDATED)

    open_edit(page, DEPT_URL, new_name)
    page.reload()
    page.wait_for_load_state("networkidle")
    assert loc2 in selected_text(page, "#location_id_location_select")
    assert "admin" in selected_text(page, "#manager_id_select").lower()


def test_department_16_cancel_edit(page: Page, track):
    """[Department-16] Doi ten va Phone roi bam Cancel: du lieu giu nguyen."""
    name = unique_name("PhongHuySua")
    create_department_ok(page, track, name, phone="0281111222")

    open_edit(page, DEPT_URL, name)
    type_in(page, "#name", name + "_DOI")
    type_in(page, "#phone", "0283333444")
    page.get_by_role("link", name="Cancel").click()
    page.wait_for_url(re.compile(r"/departments"))

    open_edit(page, DEPT_URL, name)
    expect(page.locator("#name")).to_have_value(name)
    expect(page.locator("#phone")).to_have_value("0281111222")


def test_department_17_cancel_then_delete(page: Page, track):
    """[Department-17] Bam Cancel o hop xac nhan (van con), sau do xoa that."""
    name = unique_name("PhongXoa")
    create_department_ok(page, track, name)

    find_in_list(page, DEPT_URL, name).first.get_by_role("link", name="Delete", exact=True).click()
    expect(visible_text(page, f"Are you sure you wish to delete: {name}")).to_be_visible()
    page.get_by_role("button", name="Cancel").click()
    expect(find_in_list(page, DEPT_URL, name)).to_have_count(1)

    find_in_list(page, DEPT_URL, name).first.get_by_role("link", name="Delete", exact=True).click()
    page.get_by_role("button", name="Yes").click()
    expect(ok_alert(page)).to_contain_text(MSG_DEPT_DELETED)
    find_in_list(page, DEPT_URL, name)
    expect(no_records(page)).to_contain_text(MSG_NO_RECORDS)


def test_department_18_cannot_delete_department_with_user(page: Page, track):
    """[Department-18] Phong ban dang co nguoi dung: nut Delete bi khoa, ban ghi van con."""
    name = unique_name("PhongCoNguoi")
    create_department_ok(page, track, name)
    create_user_ok(page, track, "ThanhVien", new_username("tvpb"), department=name)

    row = find_in_list(page, DEPT_URL, name).first
    assert users_count(row) == "1"
    assert delete_button_disabled(row), "Phong ban co nguoi dung nhung van xoa duoc"
    expect(row.get_by_text(MSG_CANNOT_DELETE)).to_be_attached()


def test_department_19_user_count_when_moving_user(page: Page, track):
    """[Department-19] Lien ket User - Department: them user vao phong A (A=1), chuyen sang
    phong B (A=0, B=1); A het nguoi thi xoa duoc, B co nguoi thi bi khoa."""
    dept_a = unique_name("PhongA")
    dept_b = unique_name("PhongB")
    create_department_ok(page, track, dept_a)
    create_department_ok(page, track, dept_b)
    username = new_username("chuyenpb")
    create_user_ok(page, track, "ChuyenPhong", username, department=dept_a)

    rows = find_in_list(page, DEPT_URL, dept_a)
    assert users_count(rows.first) == "1"

    open_edit(page, USER_URL, username)
    pick(page, "#department_select", dept_b)
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_UPDATED)

    row_a = find_in_list(page, DEPT_URL, dept_a).first
    assert users_count(row_a) == "0"
    assert not delete_button_disabled(row_a)
    row_b = find_in_list(page, DEPT_URL, dept_b).first
    assert users_count(row_b) == "1"
    assert delete_button_disabled(row_b)


def test_department_20_bulk_delete(page: Page, track):
    """[Department-20] Chon 2 phong ban trong (checkbox), Bulk Actions > Delete: ca 2 bi xoa."""
    token = unique_name("PhongXoaLoat")
    create_department_ok(page, track, f"{token}_1")
    create_department_ok(page, track, f"{token}_2")

    rows = find_in_list(page, DEPT_URL, token)
    expect(rows).to_have_count(2)
    for i in range(2):
        rows.nth(i).locator("input[type='checkbox']").check()
    expect(page.get_by_text("2 selected")).to_be_visible()
    page.locator("select[name='bulk_actions']").select_option(label="Delete")
    page.get_by_role("button", name="Go").click()
    yes = page.get_by_role("button", name="Yes").filter(visible=True)
    if yes.count():
        yes.first.click()
    expect(ok_alert(page)).to_contain_text(MSG_DEPT_BULK_DELETED)
    find_in_list(page, DEPT_URL, token)
    expect(no_records(page)).to_contain_text(MSG_NO_RECORDS)


# =====================================================================
# 7. USER (30 test case)
# =====================================================================
def test_user_01_list_screen(page: Page):
    """[User-1] Man hinh danh sach Users: tieu de, cot, nut tao moi, Export, tim kiem."""
    open_page(page, USER_URL)
    expect(page).to_have_title(re.compile("Users"))
    headers = header_texts(page)
    for col in ("Username", "Name", "Title", "Email", "Department"):
        assert col in headers, f"Thieu cot {col}. Cac cot hien co: {headers}"
    expect(page.locator("button[name='btnAdd']")).to_be_visible()
    expect(page.locator("button[name='btnExport']")).to_be_visible()
    expect(page.locator(".bootstrap-table .search input")).to_be_visible()


def test_user_02_create_form_layout(page: Page):
    """[User-2] Form tao user: 2 tab Information/Permissions, truong bat buoc, o Password
    chi hien khi tick 'This user can login'."""
    open_page(page, f"{USER_URL}/create")
    expect(page.locator("#first_name")).to_have_attribute("required", "")
    expect(page.locator("#username")).to_have_attribute("required", "")
    expect(page.locator("#first_name")).to_have_attribute("maxlength", "191")
    expect(page.locator("#password")).to_be_hidden()

    page.locator("#activated").check()
    expect(page.locator("#password")).to_be_visible()
    expect(page.locator("#password_confirm")).to_be_visible()

    page.get_by_role("link", name="Permissions").click()
    expect(page.locator("label[for='superuser_inherit']")).to_be_visible()
    expect(page.locator("#superuser_inherit")).to_be_checked()
    page.get_by_role("link", name="Information").click()
    expect(page.locator("#first_name")).to_be_visible()


def test_user_03_default_values(page: Page):
    """[User-3] Gia tri mac dinh: cac checkbox chua tick, o text trong, moi quyen = Inherit."""
    open_page(page, f"{USER_URL}/create")
    for css in ("#activated", "#send_welcome", "#vip", "#remote", "#autoassign_licenses"):
        expect(page.locator(css)).not_to_be_checked()
    for css in ("#first_name", "#last_name", "#employee_num", "#jobtitle", "#phone"):
        expect(page.locator(css)).to_have_value("")
    inherit = page.locator("input[type='radio'][id$='_inherit']")
    assert inherit.count() > 50
    assert page.locator("input[type='radio'][id$='_inherit']:checked").count() == inherit.count(), \
        "Co quyen khong o trang thai Inherit khi tao moi"


def test_user_04_create_minimum(page: Page, track):
    """[User-4] Tao user chi voi First Name + Username (khong cho dang nhap)."""
    username = new_username("toithieu")
    create_user_ok(page, track, "ToiThieu", username)

    rows = find_in_list(page, USER_URL, username)
    expect(rows).to_have_count(1)
    open_edit(page, USER_URL, username)
    expect(page.locator("#first_name")).to_have_value("ToiThieu")
    expect(page.locator("input[name='activated']")).not_to_be_checked()


def test_user_05_create_login_user_and_login(page: Page, browser: Browser, track):
    """[User-5] Tao user co quyen dang nhap + mat khau 14 ky tu, roi dang nhap bang user do."""
    username = new_username("dangnhap")
    create_user_ok(page, track, "DangNhap", username, password=PASSWORD)

    other = login_as(browser, username, PASSWORD)
    try:
        expect(other.locator("div.alert-success")).to_contain_text(MSG_LOGIN_OK)
        expect(other).not_to_have_url(re.compile(r"/login"))
    finally:
        other.context.close()


def test_user_06_create_all_fields(page: Page, track):
    """[User-6] Tao user nhap day du 15 truong + Department, Location, Manager;
    kiem tra danh sach va form sua."""
    loc = unique_name("VPDaLat")
    dept = unique_name("PhongQA")
    create_location_ok(page, track, loc)
    create_department_ok(page, track, dept)
    username = new_username("daydu")
    info = {
        "last_name": "Bui", "email": f"{username}@st.hcmuaf.edu.vn", "employee_num": f"NV-{username[-6:]}",
        "jobtitle": "Software Tester", "phone": "0987654321", "mobile": "0912345678",
        "website": "https://hcmuaf.edu.vn", "address": "Khu pho 6, Linh Trung", "city": "Thu Duc",
        "state": "TP HCM", "zip": "700000",
    }
    create_user_ok(page, track, "Linh", username, department=dept, location=loc,
                   manager="(admin)", notes="Tao boi G17", **info)

    row = find_in_list(page, USER_URL, username).first
    expect(row).to_contain_text(dept)
    expect(row).to_contain_text("Software Tester")
    open_edit(page, USER_URL, username)
    for field, value in info.items():
        expect(page.locator(f"#{field}")).to_have_value(value)
    assert dept in selected_text(page, "#department_select")
    assert loc in selected_text(page, "#location_id_location_select")
    assert "admin" in selected_text(page, "#manager_id_select").lower()


def test_user_07_empty_first_name(page: Page):
    """[User-7] Bo trong First Name (co Username): bao loi, o lai form."""
    open_page(page, f"{USER_URL}/create")
    type_in(page, "#username", new_username("thieuten"))
    save(page)
    expect(field_group(page, "first_name")).to_contain_text(MSG_REQUIRED)
    expect(page).to_have_url(f"{USER_URL}/create")


def test_user_08_empty_username(page: Page):
    """[User-8] Bo trong Username (co First Name, Last Name): bao loi, giu du lieu da nhap."""
    open_page(page, f"{USER_URL}/create")
    type_in(page, "#first_name", "Thieu")
    type_in(page, "#last_name", "Username")
    save(page)
    expect(field_group(page, "username")).to_contain_text(MSG_REQUIRED)
    expect(page.locator("#last_name")).to_have_value("Username")


def test_user_09_names_only_spaces(page: Page):
    """[User-9] First Name va Username chi co khoang trang: may chu bao 2 loi de doc.
    Khao sat 04/12: loi Username hien 'The username field is required unless ldap import
    is in 1.' (lo dieu kien ky thuat, #G17-BUG-06)."""
    open_page(page, f"{USER_URL}/create")
    type_in(page, "#first_name", "   ")
    type_in(page, "#username", "   ")
    save(page)

    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    expect(field_error(page, "first_name")).to_contain_text(MSG_FIRST_NAME_REQUIRED)
    message = field_error(page, "username").inner_text().strip()
    assert message == MSG_USERNAME_REQUIRED, f"Thong bao loi Username: '{message}'"


def test_user_10_duplicate_username_any_case(page: Page, track):
    """[User-10] Username da ton tai (admin) va viet hoa (ADMIN): deu bi chan."""
    for username in ("admin", "ADMIN"):
        open_page(page, f"{USER_URL}/create")
        type_in(page, "#first_name", "TrungTen")
        type_in(page, "#username", username)
        save(page)
        expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
        expect(field_error(page, "username")).to_contain_text(MSG_USERNAME_UNIQUE)


def test_user_11_invalid_email_formats(page: Page):
    """[User-11] Email sai dinh dang (3 dang khac nhau): deu bao loi, khong luu."""
    open_page(page, f"{USER_URL}/create")
    type_in(page, "#first_name", "Email")
    type_in(page, "#username", new_username("saiemail"))
    for bad in ("khongphaiemail", "linh@", "@hcmuaf.edu.vn"):
        type_in(page, "#email", bad)
        save(page)
        expect(field_group(page, "email")).to_contain_text(MSG_EMAIL_INVALID)
        expect(page).to_have_url(f"{USER_URL}/create")


def test_user_12_password_too_short(page: Page, track):
    """[User-12] Mat khau 11 ky tu (duoi 12): bao loi do dai, khong tao user."""
    username = new_username("mkngan")
    create_user(page, track, "MatKhau", username, password="Abc@1234567")
    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    expect(visible_text(page, MSG_PW_MIN)).to_be_visible()
    find_in_list(page, USER_URL, username)
    expect(no_records(page)).to_be_visible()


def test_user_13_password_confirm_mismatch(page: Page, track):
    """[User-13] Mat khau xac nhan khac mat khau: bao loi, khong tao user."""
    username = new_username("mklech")
    create_user(page, track, "MatKhau", username, password=PASSWORD, confirm=PASSWORD + "x")
    expect(err_alert(page)).to_contain_text(MSG_FORM_ERROR)
    expect(visible_text(page, MSG_PW_CONFIRM)).to_be_visible()
    find_in_list(page, USER_URL, username)
    expect(no_records(page)).to_be_visible()


def test_user_14_username_with_spaces(page: Page, track):
    """[User-14] Username chua khoang trang ('g17 linh 123'): phai bi tu choi.
    Khao sat 04/12: van tao duoc va dang nhap duoc (#G17-BUG-07)."""
    username = f"g17 linh {time.time_ns() // 1_000_000}"
    create_user(page, track, "CoDauCach", username)
    page.wait_for_load_state("networkidle")
    created = page.url.rstrip("/") == USER_URL
    assert not created, f"Username '{username}' co khoang trang van duoc tao"


def test_user_15_first_name_max_length_191(page: Page, track):
    """[User-15] First Name dung 191 ky tu (bang maxlength): luu du; go them ky tu 192 bi chan."""
    first = long_name(191)
    username = new_username("ten191")
    open_page(page, f"{USER_URL}/create")
    type_in(page, "#first_name", first)
    page.locator("#first_name").press_sequentially("Z")
    expect(page.locator("#first_name")).to_have_value(first)
    track["users"].append(username)
    type_in(page, "#username", username)
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_CREATED)

    open_edit(page, USER_URL, username)
    expect(page.locator("#first_name")).to_have_value(first)


def test_user_16_vietnamese_names(page: Page, track):
    """[User-16] Ho ten, chuc danh tieng Viet co dau: luu va hien dung tren danh sach."""
    username = new_username("tiengviet")
    create_user_ok(page, track, "Trá»ng Linh", username, last_name="BÃ¹i", jobtitle="Kiá»ƒm thá»­ viÃªn",
                   city="Thá»§ Äá»©c")
    row = find_in_list(page, USER_URL, username).first
    expect(row).to_contain_text("Trá»ng Linh")
    expect(row).to_contain_text("BÃ¹i")
    expect(row).to_contain_text("Kiá»ƒm thá»­ viÃªn")


def test_user_17_html_script_in_fields(page: Page, track):
    """[User-17] First Name, Title chua ma HTML/script: hien dang chu, khong thuc thi."""
    dialogs = []
    page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    stamp = time.time_ns() // 1_000_000
    username = new_username("xss")
    create_user_ok(page, track, f"<script>alert({stamp})</script>", username,
                   jobtitle=f"<b>Title{stamp}</b>")
    row = find_in_list(page, USER_URL, username).first
    expect(row).to_contain_text(f"<b>Title{stamp}</b>")
    expect(row.locator("b", has_text=f"Title{stamp}")).to_have_count(0)
    row.get_by_role("link", name=username).first.click()  # mo trang chi tiet user
    page.wait_for_url(re.compile(r"/users/\d+$"))
    page.wait_for_load_state("networkidle")
    assert dialogs == [], f"Ma JavaScript da duoc thuc thi: {dialogs}"


def test_user_18_phone_mobile_format(page: Page, track):
    """[User-18] Phone, Mobile nhap chu cai va ky tu dac biet: phai bi tu choi.
    Khao sat 04/12: van luu (#G17-BUG-05, cung loi voi Department-12)."""
    username = new_username("sodt")
    create_user(page, track, "SoDienThoai", username, phone="abc_!@#$%^&", mobile="khong co so")
    page.wait_for_load_state("networkidle")
    created = page.url.rstrip("/") == USER_URL
    assert not created, "Phone/Mobile chua chu cai, ky tu dac biet van duoc luu"


def test_user_19_duplicate_employee_number(page: Page, track):
    """[User-19] 2 nguoi dung cung Employee Number: user thu 2 phai bi chan.
    Khao sat 04/12: ca 2 deu tao duoc (#G17-BUG-08)."""
    emp = f"NV-{time.time_ns() // 1_000_000}"
    user1 = new_username("manv1")
    user2 = new_username("manv2")
    create_user_ok(page, track, "NhanVienMot", user1, employee_num=emp)
    create_user(page, track, "NhanVienHai", user2, employee_num=emp)
    page.wait_for_load_state("networkidle")
    second_created = page.url.rstrip("/") == USER_URL

    if second_created:  # ghi lai bang chung: user 2 mang dung ma cua user 1
        open_edit(page, USER_URL, user2)
        expect(page.locator("#employee_num")).to_have_value(emp)
    assert not second_created, f"User {user2} van duoc tao voi Employee Number {emp} da thuoc ve {user1}"


def test_user_20_clone_user(page: Page, track):
    """[User-20] Clone user: form moi co san Department, Location, Title; Username trong
    de nhap moi; luu ban sao thanh cong."""
    loc = unique_name("VPClone")
    dept = unique_name("PhongClone")
    create_location_ok(page, track, loc)
    create_department_ok(page, track, dept)
    source = new_username("goc")
    create_user_ok(page, track, "Goc", source, department=dept, location=loc, jobtitle="Ky su mang")

    find_in_list(page, USER_URL, source).first.get_by_role("link", name="Clone Item").click()
    page.wait_for_url(re.compile(r"/clone"))
    page.wait_for_load_state("networkidle")
    expect(page.locator("#username")).to_have_value("")
    expect(page.locator("#jobtitle")).to_have_value("Ky su mang")
    assert dept in selected_text(page, "#department_select")
    assert loc in selected_text(page, "#location_id_location_select")

    copy = new_username("banSao")
    track["users"].append(copy)
    type_in(page, "#first_name", "BanSao")
    type_in(page, "#username", copy)
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_CREATED)
    expect(find_in_list(page, USER_URL, copy).first).to_contain_text(dept)


def test_user_21_edit_many_times(page: Page, track):
    """[User-21] Sua lien tiep: Title + Phone -> Department + Location -> First Name;
    tai lai trang kiem tra du lieu cuoi cung."""
    loc = unique_name("VPNhaTrang")
    dept = unique_name("PhongVanHanh")
    create_location_ok(page, track, loc)
    create_department_ok(page, track, dept)
    username = new_username("suanv")
    create_user_ok(page, track, "TenCu", username, jobtitle="Junior QA")

    open_edit(page, USER_URL, username)
    type_in(page, "#jobtitle", "Senior QA")
    type_in(page, "#phone", "0909123456")
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_UPDATED)

    open_edit(page, USER_URL, username)
    pick(page, "#department_select", dept)
    pick(page, "#location_id_location_select", loc)
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_UPDATED)
    expect(find_in_list(page, USER_URL, username).first).to_contain_text(dept)

    open_edit(page, USER_URL, username)
    type_in(page, "#first_name", "TenMoi")
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_UPDATED)

    open_edit(page, USER_URL, username)
    page.reload()
    page.wait_for_load_state("networkidle")
    expect(page.locator("#first_name")).to_have_value("TenMoi")
    expect(page.locator("#jobtitle")).to_have_value("Senior QA")
    expect(page.locator("#phone")).to_have_value("0909123456")
    assert dept in selected_text(page, "#department_select")
    assert loc in selected_text(page, "#location_id_location_select")


def test_user_22_cancel_edit(page: Page, track):
    """[User-22] Doi Title, Phone roi bam Cancel: khong luu."""
    username = new_username("huysua")
    create_user_ok(page, track, "HuySua", username, jobtitle="Tester", phone="0901000200")

    open_edit(page, USER_URL, username)
    type_in(page, "#jobtitle", "Manager")
    type_in(page, "#phone", "0999999999")
    page.get_by_role("link", name="Cancel").click()
    page.wait_for_url(re.compile(r"/users"))

    open_edit(page, USER_URL, username)
    expect(page.locator("#jobtitle")).to_have_value("Tester")
    expect(page.locator("#phone")).to_have_value("0901000200")


def test_user_23_delete_unused_user(page: Page, track):
    """[User-23] Xoa user chua duoc cap phat gi.
    Demo khoa chuc nang xoa user (nut Delete disabled cho moi user, Bulk delete bao
    'This feature has been disabled for the demo installation') -> BLOCKED."""
    username = new_username("xoanv")
    create_user_ok(page, track, "XoaNV", username)
    row = find_in_list(page, USER_URL, username).first
    if delete_button_disabled(row):
        pytest.skip("BLOCKED: demo khoa chuc nang xoa nguoi dung")
    row.get_by_role("link", name="Delete", exact=True).click()
    page.get_by_role("button", name="Yes").click()
    expect(ok_alert(page)).to_be_visible()
    find_in_list(page, USER_URL, username)
    expect(no_records(page)).to_be_visible()


def test_user_24_cannot_delete_current_admin(page: Page):
    """[User-24] Tai khoan dang dang nhap (admin): nut Delete bi khoa, khong tu xoa duoc."""
    rows = find_in_list(page, USER_URL, "admin")
    row = rows.filter(has=page.locator("a", has_text=re.compile(r"^\s*admin\s*$"))).first
    expect(row).to_be_visible()
    assert delete_button_disabled(row), "Admin dang dang nhap van xoa duoc chinh minh"


def test_user_25_search_by_username_email_title(page: Page, track):
    """[User-25] Tim kiem user theo username, email va chuc danh."""
    username = new_username("timnv")
    title = f"Chuyen vien {time.time_ns() // 1_000_000}"
    create_user_ok(page, track, "TimKiem", username, email=f"{username}@example.com", jobtitle=title)

    expect(find_in_list(page, USER_URL, username)).to_have_count(1)
    expect(search_current(page, f"{username}@example.com")).to_have_count(1)
    rows = search_current(page, title)
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text(username)


def test_user_26_search_no_result(page: Page):
    """[User-26] Tim username khong ton tai."""
    find_in_list(page, USER_URL, f"khongtontai_{time.time_ns()}")
    expect(no_records(page)).to_contain_text(MSG_NO_RECORDS)


def test_user_27_permission_saved(page: Page, track):
    """[User-27] Tab Permissions: dat Users = Allow, Locations = Deny; luu va mo lai van dung."""
    username = new_username("phanquyen")
    open_page(page, f"{USER_URL}/create")
    track["users"].append(username)
    type_in(page, "#first_name", "PhanQuyen")
    type_in(page, "#username", username)
    page.get_by_role("link", name="Permissions").click()
    # O radio that bi an, nguoi dung bam vao icon (label) cua tung quyen
    page.locator("label[for='usersview_allow']").click()
    page.locator("label[for='locationsview_deny']").click()
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_CREATED)

    open_edit(page, USER_URL, username)
    page.get_by_role("link", name="Permissions").click()
    expect(page.locator("#usersview_allow")).to_be_checked()
    expect(page.locator("#locationsview_deny")).to_be_checked()
    expect(page.locator("#departmentsview_inherit")).to_be_checked()


def test_user_28_no_permission_user_forbidden(page: Page, browser: Browser, track):
    """[User-28] User khong co quyen: vao Users, Locations, Departments va form tao moi deu 403."""
    username = new_username("khongquyen")
    create_user_ok(page, track, "KhongQuyen", username, password=PASSWORD)

    other = login_as(browser, username, PASSWORD)
    try:
        for url in (USER_URL, LOC_URL, DEPT_URL, f"{USER_URL}/create", f"{LOC_URL}/create"):
            other.goto(url)
            expect(other.locator("body")).to_contain_text(MSG_FORBIDDEN)
    finally:
        other.context.close()


def test_user_29_view_permission_only(page: Page, browser: Browser, track):
    """[User-29] User chi duoc Users > View: xem danh sach Users duoc, tao moi user va
    xem Locations bi 403."""
    username = new_username("chixem")
    track["users"].append(username)
    open_page(page, f"{USER_URL}/create")
    type_in(page, "#first_name", "ChiXem")
    type_in(page, "#username", username)
    page.locator("#activated").check()
    type_in(page, "#password", PASSWORD)
    type_in(page, "#password_confirm", PASSWORD)
    page.get_by_role("link", name="Permissions").click()
    page.locator("label[for='usersview_allow']").click()
    save(page)
    expect(ok_alert(page)).to_contain_text(MSG_USER_CREATED)

    other = login_as(browser, username, PASSWORD)
    try:
        other.goto(USER_URL)
        expect(other.locator("body")).not_to_contain_text(MSG_FORBIDDEN)
        expect(other.locator(".bootstrap-table").first).to_be_visible()
        other.goto(f"{USER_URL}/create")
        expect(other.locator("body")).to_contain_text(MSG_FORBIDDEN)
        other.goto(LOC_URL)
        expect(other.locator("body")).to_contain_text(MSG_FORBIDDEN)
    finally:
        other.context.close()


def test_user_30_detail_page_links(page: Page, track):
    """[User-30] Trang chi tiet user hien dung Department, Location; bam vao Department
    mo trang phong ban co user do trong danh sach."""
    loc = unique_name("VPVungTau")
    dept = unique_name("PhongKho")
    create_location_ok(page, track, loc)
    create_department_ok(page, track, dept)
    username = new_username("chitiet")
    create_user_ok(page, track, "ChiTiet", username, department=dept, location=loc)

    row = find_in_list(page, USER_URL, username).first
    row.get_by_role("link", name=re.compile("ChiTiet")).first.click()
    page.wait_for_url(re.compile(r"/users/\d+$"))
    page.wait_for_load_state("networkidle")
    expect(page.locator("body")).to_contain_text(dept)
    expect(page.locator("body")).to_contain_text(loc)

    page.get_by_role("link", name=dept).first.click()
    page.wait_for_url(re.compile(r"/departments/\d+"))
    page.wait_for_load_state("networkidle")
    expect(page.get_by_role("row").filter(has_text=username)).to_have_count(1)
