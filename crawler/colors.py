"""Tách màu sơn khỏi tên phiên bản.

Bảng giá nguồn hay ghi mỗi màu sơn có phụ phí thành một dòng riêng:
"1.8G (Màu khác)" 725 tr, "1.8G (Trắng ngọc trai)" 733 tr. Đó là một phiên bản với
hai mức giá theo màu, không phải hai phiên bản. Module này tách tên thành
(phiên bản gốc, màu) để parser gộp các dòng lại.
"""

from __future__ import annotations

import re

# Từ mở đầu một cụm màu. Chỉ dùng tiếng Việt: tên phiên bản tiếng Anh ("Green", "Black
# Edition") là tên thương mại, không phải màu sơn.
_COLOR_WORD = r"(?:trắng|đen|đỏ|xanh|bạc|xám|vàng|nâu|cam|ngọc|màu|tông)"
_HAS_COLOR = re.compile(rf"(?<!\w){_COLOR_WORD}(?!\w)", re.I)
# Cụm màu trong ngoặc ở cuối: "1.8G (Trắng ngọc trai)", "G ( Đỏ cá tính, … )".
_PAREN_TAIL = re.compile(r"^(?P<base>.*?)\s*\((?P<color>[^()]*)\)\s*$")
# Cụm màu không ngoặc ở cuối: "CVT Top Trắng ngọc trai", "Hybrid Đen", "CVT các màu khác".
_BARE_TAIL = re.compile(rf"^(?P<base>.*?)\s*(?<!\w)(?P<color>(?:các\s+|\d\s+)?{_COLOR_WORD}(?!\w).*)$", re.I)

OTHER_COLORS = "Các màu khác"
_OTHER = re.compile(r"^(?:các\s+)?màu\s+khác$", re.I)


def split_color(text: str) -> tuple[str, str | None]:
    """'1.8G (Trắng ngọc trai)' -> ('1.8G', 'Trắng ngọc trai'); không có màu -> (text, None).

    Phiên bản gốc có thể rỗng khi cả tên chỉ là màu ("Đỏ, đen", "màu bạc").
    """
    text = text.strip()
    m = _PAREN_TAIL.match(text)
    if m and _HAS_COLOR.search(m["color"]):
        return m["base"].strip(), clean_color(m["color"])
    m = _BARE_TAIL.match(text)
    if m:
        return m["base"].strip(), clean_color(m["color"])
    return text, None


def clean_color(raw: str) -> str:
    """Chuẩn hóa nhãn màu: gọn khoảng trắng, viết hoa chữ đầu, gộp các cách ghi "màu khác"."""
    s = re.sub(r"\s+", " ", raw).strip(" ,;-")
    s = re.sub(r"\s*/\s*", "/", s)
    s = re.sub(r"\s+,", ",", s)
    if _OTHER.match(s):
        return OTHER_COLORS
    s = re.sub(r"^màu\s+", "", s, flags=re.I)
    return s[:1].upper() + s[1:]
