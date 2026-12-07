"""Crawler bảng giá oto.com.vn: /bang-gia-xe-o-to-{hang}-moi-nhat.

Cấu trúc trang (khảo sát 07/12/2026): một bảng 3 cột
"Dòng xe/Phiên bản | Giá bán lẻ (VNĐ) | Ưu đãi".
- Dòng 1 ô (colspan) = tiêu đề nhóm mẫu xe, vd. "VinFast VF 8".
- Dòng phiên bản: tên, giá "1.079.000.000", ô ưu đãi (thường có rowspan phủ nhiều dòng).
Ưu đãi chỉ lưu nguyên văn vào `promo_raw`; tách + lọc hạn ở bước LLM (extract/promotions.py).
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime

from selectolax.lexbor import LexborHTMLParser, LexborNode

from crawler.fetcher import Fetcher
from crawler.normalize import Normalizer
from crawler.schema import Variant

log = logging.getLogger(__name__)

SOURCE = "oto.com.vn"
URL_TEMPLATE = "https://oto.com.vn/bang-gia-xe-o-to-{slug}-moi-nhat"
# brand_id -> slug trên URL của oto.com.vn
BRAND_SLUGS = {
    "vinfast": "vinfast",
    "toyota": "toyota",
    "hyundai": "hyundai",
    "honda": "honda",
}

_PRICE = re.compile(r"^\d{1,3}(?:\.\d{3})+$")
_LINE_BREAK = re.compile(r"<br\s*/?>|</p>|</li>|</div>", re.I)
_SPACES = re.compile(r"[ \t\xa0]+")
MAX_BAD_ROW_RATIO = 0.3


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
    return _SPACES.sub(" ", node.text(deep=True)).strip()


def _cell_lines(node: LexborNode) -> list[str]:
    html = _LINE_BREAK.sub("\n", node.html or "")
    text = LexborHTMLParser(html).body.text(deep=True) if html else ""
    lines = (_SPACES.sub(" ", ln).strip() for ln in text.split("\n"))
    return [ln for ln in lines if ln]


def _parse_price(text: str) -> int | None:
    text = text.replace(" ", "")
    return int(text.replace(".", "")) if _PRICE.match(text) else None


def _find_table(tree: LexborHTMLParser) -> LexborNode:
    for table in tree.css("#carprice-content table") or tree.css("table"):
        first = table.css_first("tr")
        if first is None:
            continue
        header = " ".join(_cell_text(c) for c in first.css("td,th")).lower()
        if "phiên bản" in header and "giá" in header:
            return table
    raise ParseError("không tìm thấy bảng giá có tiêu đề 'Dòng xe/Phiên bản | Giá'")


def parse(
    html: str,
    *,
    brand_id: str,
    normalizer: Normalizer,
    source_url: str,
    fetched_at: datetime,
) -> ParseResult:
    tree = LexborHTMLParser(html)
    rows = _find_table(tree).css("tr")[1:]
    brand_name = normalizer.brands[brand_id].name

    variants: dict[str, Variant] = {}
    unmatched: list[str] = []
    bad_rows: list[str] = []
    group_model: str | None = None
    promo_lines: list[str] = []
    promo_rows_left = 0

    for row in rows:
        cells = row.css("td,th")
        if not cells:
            continue
        if len(cells) == 1:  # tiêu đề nhóm
            split = normalizer.split_model_variant(brand_id, _cell_text(cells[0]))
            group_model = split[0] if split and not split[1] else None
            continue

        name, price_text = _cell_text(cells[0]), _cell_text(cells[1])
        if len(cells) >= 3:
            promo_lines = _cell_lines(cells[2])
            promo_rows_left = max(int(cells[2].attributes.get("rowspan") or 1), 1) - 1
            row_promos = promo_lines
        elif promo_rows_left > 0:
            promo_rows_left -= 1
            row_promos = promo_lines
        else:
            row_promos = []

        if not name:
            bad_rows.append(f"<tên trống> {price_text!r}")
            continue
        price = _parse_price(price_text)
        if price is None:
            bad_rows.append(f"{name!r}: giá {price_text!r}")
            continue

        split = normalizer.split_model_variant(brand_id, name)
        if split is None and group_model is not None:
            split = (group_model, name)
        if split is None:
            unmatched.append(name)
            continue
        model_id, variant_text = split
        if variant_text.startswith("(") and variant_text.endswith(")"):
            variant_text = variant_text[1:-1].strip()
        vid = normalizer.variant_id(model_id, variant_text)
        if vid in variants:
            raise ParseError(f"id trùng {vid!r} (dòng {name!r})")
        variants[vid] = Variant(
            id=vid,
            brand=brand_name,
            model=normalizer.models[model_id].name,
            model_id=model_id,
            variant=variant_text or name,
            msrp_vnd=price,
            promo_raw=list(row_promos),
            sources=[source_url],
            fetched_at=fetched_at,
        )

    total = len(variants) + len(unmatched) + len(bad_rows)
    if not variants:
        raise ParseError(f"không tách được phiên bản nào (dòng lỗi: {bad_rows[:5]}, chưa khớp: {unmatched[:5]})")
    if len(bad_rows) / total > MAX_BAD_ROW_RATIO:
        raise ParseError(f"{len(bad_rows)}/{total} dòng không đọc được giá: {bad_rows[:5]}")
    for b in bad_rows:
        log.warning("%s %s: bỏ qua dòng %s", SOURCE, brand_id, b)
    for u in unmatched:
        log.warning("%s %s: chưa có trong aliases.json: %r", SOURCE, brand_id, u)
    return ParseResult(list(variants.values()), unmatched)
