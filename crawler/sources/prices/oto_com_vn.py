"""Crawler bảng giá oto.com.vn: /bang-gia-xe-o-to-{hang}-moi-nhat.

Cấu trúc trang (khảo sát 07/12/2026), mỗi hãng một bảng, bố cục hơi khác nhau:
- Có thể có dòng tiêu đề bảng trước dòng tiêu đề cột ("Bảng giá xe Toyota mới nhất").
- Dòng tiêu đề cột chứa "Giá …" và đơn vị: "(VNĐ)" (VinFast) hoặc "(Triệu đồng)" (Toyota,
  Hyundai, Honda). Giá triệu có thể dùng "." hoặc "," phân cách nghìn: "1.320", "1,069".
- Dòng 1 ô (colspan) = tiêu đề nhóm mẫu xe, vd. "Toyota Vios" hoặc chỉ "CR-V".
- Dòng phiên bản: [tên …] | giá | [ưu đãi]. Ô tên và ô ưu đãi có thể có rowspan
  (vd. Yaris Cross: ô "Yaris Cross Xăng" phủ 3 dòng, mỗi dòng 1 ô màu + giá).
Bảng được trải rowspan thành lưới logic; ô giá là ô đầu tiên khớp định dạng giá, các ô
bên trái ghép thành tên, các ô bên phải là ưu đãi.

Màu sơn có phụ phí thường là một dòng riêng ("1.8G (Trắng ngọc trai)"): các dòng cùng
phiên bản gốc được gộp thành một Variant với `colors` (crawler/colors.py). Dòng chỉ ghi
màu ("Alphard (Trắng ngọc trai, …)") thuộc phiên bản của dòng ngay trên, cùng mẫu.

Ưu đãi chỉ lưu nguyên văn vào `promo_raw`; tách + lọc hạn ở bước LLM (extract/promotions.py).
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime

from selectolax.lexbor import LexborHTMLParser, LexborNode

from crawler.colors import OTHER_COLORS, split_color
from crawler.fetcher import Fetcher
from crawler.normalize import Normalizer
from crawler.schema import ColorOption, Variant

log = logging.getLogger(__name__)

SOURCE = "oto.com.vn"
URL_TEMPLATE = "https://oto.com.vn/bang-gia-xe-o-to-{slug}-moi-nhat"
# brand_id -> slug trên URL của oto.com.vn
BRAND_SLUGS = {
    "vinfast": "vinfast",
    "toyota": "toyota",
    "hyundai": "hyundai",
    "honda": "honda",
    "kia": "kia",
    "mazda": "mazda",
    "mitsubishi": "mitsubishi",
    "ford": "ford",
    "suzuki": "suzuki",
    "mg": "mg",
    "byd": "byd",
    "nissan": "nissan",
    "peugeot": "peugeot",
    "subaru": "subaru",
    "isuzu": "isuzu",
    "lexus": "lexus",
}

_PRICE = re.compile(r"^\d{1,3}(?:[.,]\d{3})*$")  # 510 | 1.320 | 1,069 | 1.079.000.000
_LINE_BREAK = re.compile(r"<br\s*/?>|</p>|</li>|</div>", re.I)
_CURRENCY_SUFFIX = re.compile(r"(?:vnđ|vnd|đồng|đ)$", re.I)  # "659.000.000đ"
_SPACES = re.compile(r"[ \t\r\n\xa0\u200b\ufeff]+")  # cả ký tự trắng vô hình (Kia "7S\u200b")
HEADER_SEARCH_ROWS = 3
MAX_BAD_ROW_RATIO = 0.3
MAX_NO_PRICE_RATIO = 0.6  # nhiều hơn thế: có thể trang đổi cách hiện giá


class ParseError(RuntimeError):
    """Cấu trúc trang khác dự kiến. Không được ghi đè dữ liệu cũ."""


@dataclass
class ParseResult:
    variants: list[Variant]
    unmatched: list[str] = field(default_factory=list)  # tên xe chưa có trong aliases.json


def url_for(brand_id: str) -> str:
    try:
        return URL_TEMPLATE.format(slug=BRAND_SLUGS[brand_id])
    except KeyError:
        raise ValueError(f"oto.com.vn: chưa cấu hình slug cho hãng {brand_id!r}") from None


def fetch(brand_id: str, fetcher: Fetcher) -> str:
    return fetcher.get_text(url_for(brand_id))


def _cell_text(node: LexborNode) -> str:
    # separator " " để "Raize<br>Trắng" không bị dính thành "RaizeTrắng"
    return _SPACES.sub(" ", node.text(deep=True, separator=" ")).strip()


def _cell_lines(node: LexborNode) -> list[str]:
    html = _LINE_BREAK.sub("\n", node.html or "")
    text = LexborHTMLParser(html).body.text(deep=True) if html else ""
    lines = (_SPACES.sub(" ", ln).strip() for ln in text.split("\n"))
    # Ô chỉ có "-" hay "–" nghĩa là không có ưu đãi: bỏ các dòng không có chữ/số.
    return [ln for ln in lines if re.search(r"\w", ln)]


def _span(node: LexborNode, attr: str) -> int:
    try:
        return max(int(node.attributes.get(attr) or 1), 1)
    except ValueError:
        return 1


@dataclass
class _Row:
    model_id: str
    base: str  # tên phiên bản đã bỏ màu, có thể rỗng
    color: str | None
    price: int
    promo: list[str]
    raw: str


def _group_colors(rows: list[_Row], normalizer: Normalizer, **common) -> dict[str, Variant]:
    """Gộp các dòng khác màu của cùng một phiên bản thành một Variant."""
    groups: dict[str, list[_Row]] = {}
    for r in rows:
        groups.setdefault(normalizer.variant_id(r.model_id, r.base), []).append(r)

    variants: dict[str, Variant] = {}
    for vid, rs in groups.items():
        first = rs[0]
        model_name = normalizer.models[first.model_id].name
        colors: list[ColorOption] = []
        if any(r.color for r in rs):
            seen: set[str] = set()
            for r in sorted(rs, key=lambda r: r.price):
                name = r.color or OTHER_COLORS
                if name in seen:
                    # Nguồn ghi trùng tên màu với giá khác (vd. Suzuki XL7 "1 tông màu" hai lần):
                    # giữ dòng rẻ hơn, cảnh báo để người sửa bằng name_fixes.
                    log.warning("%s: màu %r lặp trong %s, bỏ dòng %r (%d)", SOURCE, name, vid, r.raw, r.price)
                    continue
                seen.add(name)
                colors.append(ColorOption(name=name, msrp_vnd=r.price))
        elif len(rs) > 1:
            raise ParseError(f"id trùng {vid!r} (dòng {[r.raw for r in rs]!r})")
        promo = list(dict.fromkeys(ln for r in rs for ln in r.promo))
        variants[vid] = Variant(
            id=vid,
            model=model_name,
            model_id=first.model_id,
            variant=first.base or model_name,
            msrp_vnd=min(r.price for r in rs),
            colors=colors,
            promo_raw=promo,
            **common,
        )
    return variants


@dataclass
class _Cell:
    node: LexborNode
    text: str
    carried: bool  # ô được kéo xuống từ rowspan của dòng trên


def _expand_rows(rows: list[LexborNode]) -> list[list[_Cell]]:
    """Trải rowspan: mỗi dòng logic chứa cả các ô kéo xuống từ dòng trên, đúng thứ tự cột."""
    pending: dict[int, tuple[LexborNode, int, int]] = {}  # cột -> (ô, số dòng còn lại, colspan)
    texts: dict[int, str] = {}
    out: list[list[_Cell]] = []
    for tr in rows:
        actual = tr.css("td,th")
        logical: list[_Cell] = []
        col, i = 0, 0
        while i < len(actual) or any(c >= col for c in pending):
            if col in pending:
                node, left, span = pending.pop(col)
                if left > 1:
                    pending[col] = (node, left - 1, span)
                logical.append(_Cell(node, texts[id(node)], carried=True))
                col += span
                continue
            if i >= len(actual):
                col = min(c for c in pending if c >= col)
                continue
            node = actual[i]
            i += 1
            span, rows_left = _span(node, "colspan"), _span(node, "rowspan")
            texts[id(node)] = _cell_text(node)
            if rows_left > 1:
                pending[col] = (node, rows_left - 1, span)
            logical.append(_Cell(node, texts[id(node)], carried=False))
            col += span
        out.append(logical)
    return out


def _find_table(tree: LexborHTMLParser) -> tuple[LexborNode, int]:
    """Trả về (bảng, chỉ số dòng tiêu đề cột)."""
    for table in tree.css("#carprice-content table") or tree.css("table"):
        for idx, tr in enumerate(table.css("tr")[:HEADER_SEARCH_ROWS]):
            cells = tr.css("td,th")
            texts = [_cell_text(c).lower() for c in cells]
            # Ô tiêu đề cột giá ngắn và bắt đầu bằng "Giá" (tránh nhầm với ô ưu đãi "… giá trị xe")
            if len(cells) >= 2 and any(t.startswith("giá") and len(t) <= 40 for t in texts):
                return table, idx
    raise ParseError("không tìm thấy bảng giá (dòng tiêu đề cột chứa 'Giá')")


def _parse_price(text: str) -> int | None:
    """Đọc giá, suy đơn vị từ độ lớn con số (tiêu đề cột của nguồn hay ghi sai đơn vị).

    "510", "1.320", "8,950" (< 100.000) -> triệu đồng.
    "599.000.000", "928.000.000đ" (>= 100 triệu) -> đồng.
    Khoảng giữa (vd. "1.234.567") không phải giá xe -> None.
    """
    text = _CURRENCY_SUFFIX.sub("", text.replace(" ", ""))
    if not _PRICE.match(text):
        return None
    n = int(re.sub(r"[.,]", "", text))
    if 0 < n < 100_000:
        return n * 1_000_000
    if n >= 100_000_000:
        return n
    return None


def _no_price(cells: list[_Cell]) -> bool:
    """Dòng có tên nhưng nguồn không ghi giá ("Liên hệ" hoặc ô trống): bỏ qua, không phải lỗi."""
    rest = [c.text.strip().lower() for c in cells[1:]]
    return any(t == "liên hệ" for t in rest) or (bool(cells[0].text) and not any(rest))


def parse(
    html: str,
    *,
    brand_id: str,
    normalizer: Normalizer,
    source_url: str,
    fetched_at: datetime,
) -> ParseResult:
    tree = LexborHTMLParser(html)
    table, header_idx = _find_table(tree)
    rows = _expand_rows(table.css("tr"))[header_idx + 1:]
    brand_name = normalizer.brands[brand_id].name

    parsed: list[_Row] = []
    unmatched: list[str] = []
    bad_rows: list[str] = []
    no_price: list[str] = []
    skipped: list[str] = []
    group_model: str | None = None
    used_fixes: set[str] = set()

    for cells in rows:
        if not cells:
            continue
        price_idx = next((i for i, c in enumerate(cells) if i > 0 and _parse_price(c.text)), None)
        if price_idx is None:
            own = [c for c in cells if not c.carried]
            if len(own) > 1 and _no_price(cells):
                no_price.append(cells[0].text)
            elif len(own) == 1:  # tiêu đề nhóm (bỏ qua ô rowspan lỡ kéo xuống)
                split = normalizer.split_model_variant(brand_id, own[0].text)
                group_model = split[0] if split and not split[1] else None
            else:
                bad_rows.append(" | ".join(c.text for c in cells)[:120])
            continue

        name = " ".join(c.text for c in cells[:price_idx] if c.text)
        fixed = normalizer.fix_name(brand_id, name)
        if fixed != name:
            used_fixes.add(fixed)
            name = fixed
        if normalizer.skip_row(brand_id, name):
            skipped.append(name)
            continue
        price = _parse_price(cells[price_idx].text)
        promo = [ln for c in cells[price_idx + 1:] for ln in _cell_lines(c.node)]

        split = normalizer.split_model_variant(brand_id, name)
        if split is None and group_model is not None:
            split = (group_model, name)
        if split is None:
            unmatched.append(name)
            continue
        model_id, variant_text = split
        base, color = split_color(variant_text)
        if base.startswith("(") and base.endswith(")"):
            base = base[1:-1].strip()
        prev = parsed[-1] if parsed else None
        if not base and color and prev and prev.model_id == model_id and prev.base:
            base = prev.base  # dòng chỉ ghi màu: thuộc phiên bản ngay trên
        parsed.append(_Row(model_id, base, color, price, promo, name))

    variants = _group_colors(
        parsed, normalizer, brand=brand_name, sources=[source_url], fetched_at=fetched_at
    )

    total = len(parsed) + len(unmatched) + len(bad_rows) + len(no_price)
    if not variants:
        raise ParseError(f"không tách được phiên bản nào (dòng lỗi: {bad_rows[:5]}, chưa khớp: {unmatched[:5]})")
    if len(bad_rows) / total > MAX_BAD_ROW_RATIO:
        raise ParseError(f"{len(bad_rows)}/{total} dòng không đọc được giá: {bad_rows[:5]}")
    if len(no_price) / total > MAX_NO_PRICE_RATIO:
        raise ParseError(f"{len(no_price)}/{total} dòng không có giá ('Liên hệ'): {no_price[:5]}")
    if no_price:
        log.info("%s %s: %d dòng không có giá, bỏ qua: %s", SOURCE, brand_id, len(no_price), no_price)
    if skipped:
        log.info("%s %s: bỏ qua theo skip_patterns: %s", SOURCE, brand_id, skipped)
    for b in bad_rows:
        log.warning("%s %s: bỏ qua dòng %r", SOURCE, brand_id, b)
    for to in set(normalizer.name_fixes.get(brand_id, {}).values()) - used_fixes:
        log.warning("%s %s: name_fixes không còn khớp dòng nào (nguồn đã sửa?): -> %r", SOURCE, brand_id, to)
    for u in unmatched:
        log.warning("%s %s: chưa có trong aliases.json: %r", SOURCE, brand_id, u)
    return ParseResult(list(variants.values()), unmatched)
