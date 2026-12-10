"""Danh mục thông số chuẩn hóa: nhãn dòng nguồn (tiếng Việt, mỗi bài viết một kiểu) → khóa cố định.

Mục đích: so được giữa các xe (bảng so sánh, khối "Điểm nổi bật", lưới tính năng an toàn)
dù mỗi bài thông số đặt tên dòng khác nhau. Dòng không khớp quy tắc nào vẫn nằm nguyên
văn trong `sections`, không mất dữ liệu.

Quy tắc khớp trên nhãn đã bỏ dấu + chữ thường (normalize.slugify, nối bằng "-").
Với mỗi khóa, quy tắc đứng trước được ưu tiên (vd. "tổng công suất" trước "công suất").
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from crawler.schema import SpecValue

_NUM = re.compile(r"\d+(?:[.,]\d+)*")


def to_number(text: str) -> float | None:
    """'4.800' -> 4800, '5,7' -> 5.7, '61,44' -> 61.44, '1.922' -> 1922 (dấu chấm = nghìn)."""
    m = _NUM.search(text)
    if not m:
        return None
    s = m.group()
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):  # 1.922 | 4.800
        s = s.replace(".", "")
    elif re.fullmatch(r"\d{1,3}(?:,\d{3})+", s) and "." not in s and len(s.split(",")[-1]) == 3 and len(s) > 4:
        s = s.replace(",", "")  # 1,922 (ít gặp)
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def _numbers(text: str) -> list[float]:
    return [n for n in (to_number(p) for p in _NUM.findall(text)) if n is not None]


def to_bool(text: str | None) -> bool | None:
    """'Có' / 'Có (…)' / '4' / 'Thủ công' -> True; 'Không' / '-' -> False; trống -> None."""
    if text is None:
        return None
    t = text.strip().lower()
    if not t:
        return None
    if t in {"-", "–", "—", "không", "khong", "không có", "x"} or t.startswith("không "):
        return False
    return True


# ---- Bộ chuyển giá trị ----

def _power_hp(label: str, text: str) -> float | None:
    """'150/201' với nhãn '(kW/mã lực)' -> 201; '107/6000' với '(Hp/rpm)' -> 107."""
    nums = _numbers(text)
    if not nums:
        return None
    lab = label.lower()
    if re.search(r"kw\s*/\s*(mã lực|hp|ps)", lab) and len(nums) >= 2:
        return nums[1]
    if "kw" in lab and not re.search(r"mã lực|hp|ps", lab):
        return round(nums[0] * 1.341)
    return nums[0]


def _first_number(_label: str, text: str) -> float | None:
    nums = _numbers(text)
    return nums[0] if nums else None


def _dims(index: int) -> Callable[[str, str], float | None]:
    def conv(_label: str, text: str) -> float | None:
        nums = _numbers(text)
        return nums[index] if len(nums) == 3 else None

    return conv


def _text(_label: str, text: str) -> str | None:
    return text.strip() or None


@dataclass(frozen=True)
class Rule:
    key: str
    label: str  # nhãn hiển thị
    pattern: re.Pattern[str]
    convert: Callable[[str, str], SpecValue]
    unit: str | None = None
    exclude: re.Pattern[str] | None = None


def _r(key: str, label: str, pattern: str, convert, unit: str | None = None, exclude: str | None = None) -> Rule:
    return Rule(key, label, re.compile(pattern), convert, unit, re.compile(exclude) if exclude else None)


# Thứ tự trong danh sách = thứ tự hiển thị.
KEY_SPEC_RULES: list[Rule] = [
    _r("power_hp", "Công suất", r"tong-cong-suat", _power_hp, "mã lực"),
    _r("power_hp", "Công suất", r"cong-suat-(toi-da|cuc-dai)", _power_hp, "mã lực"),
    _r("power_hp", "Công suất", r"^cong-suat($|-)", _power_hp, "mã lực", exclude=r"sac|pin|loa"),
    _r("torque_nm", "Mô-men xoắn", r"tong-mo-men", _first_number, "Nm"),
    _r("torque_nm", "Mô-men xoắn", r"mo-men-xoan", _first_number, "Nm"),
    _r("accel_s", "Tăng tốc 0–100 km/h", r"0-100", _first_number, "giây"),
    _r("range_km", "Quãng đường mỗi lần sạc", r"(pham-vi|quang-duong).*sac", _first_number, "km"),
    _r("battery_kwh", "Dung lượng pin", r"dung-luong-pin", _first_number, "kWh"),
    _r("displacement_cc", "Dung tích động cơ", r"dung-tich-(xi-lanh|dong-co)", _first_number, "cc"),
    _r("drive", "Dẫn động", r"dan-dong", _text),
    _r("length_mm", "Dài", r"kich-thuoc-tong-the|(^|-)d-?x-?r-?x-?c($|-)|dai-x-rong-x-cao", _dims(0), "mm"),
    _r("width_mm", "Rộng", r"kich-thuoc-tong-the|(^|-)d-?x-?r-?x-?c($|-)|dai-x-rong-x-cao", _dims(1), "mm"),
    _r("height_mm", "Cao", r"kich-thuoc-tong-the|(^|-)d-?x-?r-?x-?c($|-)|dai-x-rong-x-cao", _dims(2), "mm"),
    _r("wheelbase_mm", "Chiều dài cơ sở", r"chieu-dai-co-so|truc-co-so", _first_number, "mm"),
    _r("ground_clearance_mm", "Khoảng sáng gầm", r"khoang-sang-gam", _first_number, "mm"),
    _r("airbags", "Túi khí", r"(so-)?tui-khi", _first_number, "túi"),
]

# Khoảng hợp lý cho xe con bán ở Việt Nam. Ngoài khoảng: nguồn ghi sai, bỏ giá trị (không tự sửa).
PLAUSIBLE: dict[str, tuple[float, float]] = {
    "power_hp": (15, 1100), "torque_nm": (40, 1500), "accel_s": (2, 25), "range_km": (100, 900),
    "battery_kwh": (8, 150), "displacement_cc": (600, 6500), "length_mm": (2400, 6200),
    "width_mm": (1400, 2300), "height_mm": (1300, 2200), "wheelbase_mm": (1800, 3900),
    "ground_clearance_mm": (90, 350), "airbags": (1, 12),
}

_B = lambda _label, text: to_bool(text)  # noqa: E731

SAFETY_RULES: list[Rule] = [
    _r("aeb", "Phanh khẩn cấp tự động", r"phanh-khan-cap|(^|-)aeb($|-)|phong-tranh-va-cham-phia-truoc|(^|-)fca($|-)", _B),
    _r("fcw", "Cảnh báo va chạm phía trước", r"canh-bao-va-cham-(phia-)?truoc|tien-va-cham|(^|-)(fcw|pcs)($|-)", _B),
    _r("pedestrian", "Cảnh báo va chạm người đi bộ", r"nguoi-di-bo", _B),
    _r("acc", "Ga tự động thích ứng", r"hanh-trinh-thich-ung|(^|-)acc($|-)|cruise-control-thich-ung", _B),
    _r("cruise", "Ga tự động", r"kiem-soat-hanh-trinh($|-cruise)|(^|-)cruise-control($|-)", _B, exclude=r"thich-ung"),
    _r("lka", "Hỗ trợ giữ làn", r"ho-tro-(giu|duy-tri)-lan(-duong)?($|-(las|lka|lkas|lta|lfa)$)|(^|-)(lka|lkas|lfa|las)($|-)", _B),
    _r("ldw", "Cảnh báo lệch làn", r"lech-lan|(^|-)(ldw|lda)($|-)", _B),
    _r("elk", "Giữ làn khẩn cấp", r"giu-lan(-duong)?-khan-cap", _B),
    _r("lca", "Hỗ trợ chuyển làn", r"chuyen-lan", _B),
    _r("tja", "Hỗ trợ kẹt xe", r"ket-xe|(^|-)tja($|-)", _B),
    _r("bsm", "Cảnh báo điểm mù", r"diem-mu|(^|-)(bsm|bcw|bsd)($|-)", _B),
    _r("rcta", "Cảnh báo phương tiện cắt ngang phía sau", r"cat-ngang|(^|-)(rcta|rcca)($|-)", _B),
    _r("rcw", "Cảnh báo va chạm phía sau", r"va-cham-(phia-sau|khi-lui)", _B),
    _r("dow", "Cảnh báo mở cửa", r"canh-bao-mo-cua|(^|-)(dow|saw)($|-)", _B),
    _r("speed_limit", "Hỗ trợ giới hạn tốc độ", r"gioi-han-toc-do", _B),
    _r("camera_360", "Camera 360 độ", r"camera-360", _B),
    _r("rear_camera", "Camera lùi", r"camera-(lui|sau|ho-tro-do-xe)", _B),
    _r("parking_sensors", "Cảm biến đỗ xe", r"cam-bien-(ho-tro-)?do-xe|^cam-bien-(truoc|sau|lui)|^ho-tro-do-(phia-)?sau", _B),
    _r("abs", "Chống bó cứng phanh (ABS)", r"bo-cung-phanh|(^|-)abs($|-)", _B),
    _r("ebd", "Phân phối lực phanh điện tử (EBD)", r"phan-phoi-luc-phanh|(^|-)ebd($|-)", _B),
    _r("esc", "Cân bằng điện tử", r"can-bang-dien-tu|on-dinh-than-xe|(^|-)(vsc|esp|esc|vdc|dsc|vsa)($|-)", _B),
    _r("tcs", "Kiểm soát lực kéo", r"kiem-soat-luc-keo|chong-truot|(^|-)(tcs|trc)($|-)", _B),
    _r("hill_start", "Khởi hành ngang dốc", r"khoi-hanh-ngang-doc|(^|-)(hac|hsa|hla|hhc)($|-)", _B),
    _r("hill_descent", "Hỗ trợ đổ đèo", r"do-deo|xuong-doc|(^|-)(hdc|dac)($|-)", _B),
    _r("tpms", "Cảnh báo áp suất lốp", r"ap-suat-lop|(^|-)(tpms|tpws)($|-)", _B),
    _r("epb", "Phanh tay điện tử", r"phanh-tay-dien-tu", _B),
    _r("auto_hold", "Tự động giữ phanh", r"giu-phanh", _B),
]

# Nhóm hiển thị trên web: web/src/lib/specs.ts (SAFETY_GROUPS).
