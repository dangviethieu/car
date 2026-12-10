"""Crawler bài thông số kỹ thuật oto.com.vn: /thong-so-ky-thuat/xe-{...}-articleid-{id}.

Cấu trúc bài (khảo sát 10/12/2026, BYD Seal):
- Mỗi nhóm thông số là một <h2> ("Thông số kỹ thuật xe BYD Seal 2025: Kích thước") rồi
  một <table class="tblnormal">.
- Dòng đầu bảng: "Thông số" (colspan 2) | tên phiên bản 1 | tên phiên bản 2 …
- Ô giá trị dùng chung cho mọi phiên bản: colspan phủ hết các cột phiên bản.
- Nhãn hai tầng: ô nhãn chính có rowspan, ô nhãn phụ ở cột thứ hai
  ("Loại mô-tơ điện trên cầu sau" | "Công suất tối đa (kW/mã lực)" | 150/201 | 230/308).
Bảng được trải rowspan + colspan thành lưới ô logic; cột nhãn = các cột trước cột phiên
bản đầu tiên.

Không có URL bài thông số theo quy tắc cố định, nên mỗi mẫu được khai báo tay trong
data/config/spec_sources.json (kèm ngày kiểm tra và ghi chú đời xe).
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime

from selectolax.lexbor import LexborHTMLParser, LexborNode

from crawler.fetcher import Fetcher
from crawler.normalize import slugify
from crawler.schema import ModelSpecSheet, SpecColumn, SpecItem, SpecRow, SpecSection, Variant
from crawler.spec_keys import KEY_SPEC_RULES, PLAUSIBLE, SAFETY_RULES, Rule

log = logging.getLogger(__name__)

SOURCE = "oto.com.vn"
_SPACES = re.compile(r"[ \t\r\n\xa0​﻿]+")
MIN_ROWS = 20
MIN_KEY_SPECS = 3  # ít hơn: có thể không phải bảng thông số


class ParseError(RuntimeError):
    """Cấu trúc bài khác dự kiến. Không được ghi đè dữ liệu cũ."""


def fetch(url: str, fetcher: Fetcher) -> str:
    return fetcher.get_text(url)


def _text(node: LexborNode) -> str:
    return _SPACES.sub(" ", node.text(deep=True, separator=" ")).strip()


def _span(node: LexborNode, attr: str) -> int:
    try:
        return max(int(node.attributes.get(attr) or 1), 1)
    except ValueError:
        return 1


def _grid(table: LexborNode) -> list[list[tuple[int, str] | None]]:
    """Lưới ô logic: mỗi ô là (id ô nguồn, văn bản). Ô bị rowspan/colspan phủ dùng chung id."""
    grid: list[list[tuple[int, str] | None]] = []
    taken: dict[tuple[int, int], tuple[int, str]] = {}
    for r, tr in enumerate(table.css("tr")):
        row: list[tuple[int, str] | None] = []
        col = 0
        for node in tr.css("td,th"):
            while (r, col) in taken:
                row.append(taken.pop((r, col)))
                col += 1
            cell = (id(node), _text(node))
            cs, rs = _span(node, "colspan"), _span(node, "rowspan")
            for dc in range(cs):
                row.append(cell)
                for dr in range(1, rs):
                    taken[(r + dr, col + dc)] = cell
            col += cs
        while (r, col) in taken:
            row.append(taken.pop((r, col)))
            col += 1
        grid.append(row)
    return grid


_NUMBERING = re.compile(r"^\d+[.)]\s*")
_TS_PREFIX = re.compile(r"^thông số\b\s*(?:thuật\s+)?(?:kỹ\s*thuật\s*)?", re.I)
_CAR_SUFFIX = re.compile(r"\s*(?:của\s+)?xe\b.*$", re.I)


def _section_title(heading: str | None, brand: str | None = None) -> str:
    """Bỏ phần lặp tên xe trong tiêu đề nhóm:
    'Thông số kỹ thuật xe BYD Seal 2025: Kích thước' -> 'Kích thước';
    'Thông số kỹ thuật Toyota Vios 2025 về động cơ - vận hành' -> 'Động cơ - vận hành';
    '2. Thông số kỹ thuật xe Ford Mustang Mach-E 2025: Động cơ' -> 'Động cơ';
    'Thông số ngoại thất xe Hyundai Tucson 2025' -> 'Ngoại thất'."""
    if not heading:
        return "Thông số"
    t = _NUMBERING.sub("", heading.strip())
    if _TS_PREFIX.match(t):
        if ":" in t:
            t = t.split(":", 1)[1]
        elif " về " in t:
            t = t.split(" về ", 1)[1]
        else:
            t = _CAR_SUFFIX.sub("", _TS_PREFIX.sub("", t))
    if brand:  # 'Ngoại thất Lexus RX 350 2025' -> 'Ngoại thất'
        t = re.sub(rf"\s+(?:xe\s+)?{re.escape(brand)}\b.*$", "", t, flags=re.I)
    t = t.strip(" :-–")
    return (t[0].upper() + t[1:]) if t else "Thông số"


_PRICE_HEADER = re.compile(r"(^|-)(gia|mau|bang-gia)($|-)")


def _full_width(cells: list[tuple[int, str] | None]) -> str | None:
    """Dòng chỉ có một ô phủ cả bảng (tiêu đề bảng / tiêu đề nhóm trong bảng): trả về chữ."""
    ids = {c[0] for c in cells if c}
    if len(ids) == 1 and all(cells) and cells[0][1]:
        return cells[0][1]
    return None


@dataclass
class _Table:
    names: list[str]
    # (tiêu đề nhóm trong bảng hoặc None, dòng)
    rows: list[tuple[str | None, SpecRow]]


def _parse_table(table: LexborNode) -> _Table | None:
    """None khi không phải bảng thông số (bảng giá, bảng màu, bảng rỗng)."""
    grid = [r for r in _grid(table) if r]
    start = 0
    while start < len(grid) and _full_width(grid[start]):
        start += 1  # dòng tiêu đề bảng phủ hết chiều ngang
    if len(grid) - start < 2:
        return None
    header = grid[start]
    if any(c and _PRICE_HEADER.search(slugify(c[1])) for c in header):
        return None
    # Cột nhãn = phần ô đầu tiên của dòng tiêu đề phủ ("Thông số", colspan 2); sau đó mỗi ô là một phiên bản.
    first_id = header[0][0] if header[0] else None
    label_span = 1
    while label_span < len(header) and header[label_span] and header[label_span][0] == first_id:
        label_span += 1
    spans: list[tuple[str, int, int]] = []  # (tên, cột đầu, cột cuối + 1)
    for col in range(label_span, len(header)):
        c = header[col]
        if c is None:
            continue
        if spans and header[spans[-1][1]][0] == c[0]:
            spans[-1] = (spans[-1][0], spans[-1][1], col + 1)
        else:
            spans.append((c[1], col, col + 1))
    names = [n for n, _, _ in spans]
    if not names or any(not n for n in names):
        return None

    rows: list[tuple[str | None, SpecRow]] = []
    group: str | None = None
    for cells in grid[start + 1 :]:
        title = _full_width(cells)
        if title:
            group = title
            continue
        label_parts: list[str] = []
        for c in cells[:label_span]:
            if c and c[1] and c[1] not in label_parts:
                label_parts.append(c[1])
        values: list[str | None] = []
        for _, a, b in spans:
            seen: list[tuple[int, str]] = []
            for c in cells[a:b]:
                if c and c not in seen:
                    seen.append(c)
            if len(spans) == 1:  # một phiên bản: ô phụ trong vùng cột là nhãn tầng 2
                for c in seen[:-1]:
                    if c[1] and c[1] not in label_parts:
                        label_parts.append(c[1])
            values.append((seen[-1][1] or None) if seen else None)
        label = " – ".join(label_parts)
        if label and any(v is not None for v in values):
            rows.append((group, SpecRow(label=label, values=values)))
    return _Table(names, rows) if rows else None


_SYNONYMS = {"hybrid": "hev", "dau": "diesel", "lux": "luxury", "del": "deluxe", "std": "standard"}
_STOP = {"my"}  # "MY2024" = "2024"


def _tokens(text: str) -> list[str]:
    """'Elantra 1.6 AT Tiêu chuẩn' -> [elantra, 1, 6, at, tieu, chuan]; '2-7at' -> [2, 7, at];
    '1.5L' -> [1, 5]; '4x2' / '4×2' -> [4, 2]. Chữ 'L' đứng riêng (Honda City L) được giữ."""
    slug = slugify(text.replace("×", "x"))
    slug = re.sub(r"(\d)l(?=-|$)", r"\1", slug)
    slug = re.sub(r"(\d)x(\d)", r"\1-\2", slug)
    raw = re.findall(r"[a-z]+|\d+", slug)
    return [_SYNONYMS.get(t, t) for t in raw if t not in _STOP]


def _match_columns(names: list[str], model_id: str, model_name: str, variants: list[Variant]) -> list[SpecColumn]:
    """Khớp cột với phiên bản trong prices.json: 'Elantra 1.6 AT Tiêu chuẩn' ↔ 'hyundai-elantra-1-6-at-tieu-chuan',
    'Advanced' ↔ 'byd-seal-advanced-my2024'. Tên cột bỏ tên hãng/mẫu ở đầu; cột và phiên bản khớp khi tập
    token của bên này nằm trong bên kia. Mỗi phiên bản về cột khớp sát nhất; hòa điểm thì bỏ.
    Bài chỉ có một cột: áp cho mọi phiên bản của mẫu."""
    mine = [v for v in variants if v.model_id == model_id]
    if len(names) == 1:
        return [SpecColumn(name=names[0], variant_ids=sorted(v.id for v in mine))]

    brand = model_id.split("-", 1)[0]
    prefixes = [_tokens(brand), _tokens(model_name), _tokens(model_id.split("-", 1)[1])]

    def col_tokens(name: str) -> Counter[str]:
        toks = _tokens(name)
        changed = True
        while changed:
            changed = False
            for pre in prefixes:
                if pre and toks[: len(pre)] == pre and len(toks) > len(pre):
                    toks = toks[len(pre) :]
                    changed = True
        return Counter(toks)

    cols = [col_tokens(n) for n in names]
    assigned: dict[int, list[str]] = {i: [] for i in range(len(names))}
    for v in mine:
        vt = Counter(_tokens(v.id.removeprefix(f"{model_id}-")))
        scores: list[tuple[float, int]] = []
        for i, ct in enumerate(cols):
            if ct and vt and (not ct - vt or not vt - ct):  # bên này nằm trọn trong bên kia (đếm cả số lần lặp)
                diff = (ct - vt) + (vt - ct)
                scores.append((sum((ct & vt).values()) - 0.1 * sum(diff.values()), i))
        scores.sort(reverse=True)
        if not scores or (len(scores) > 1 and scores[0][0] == scores[1][0]):
            continue
        assigned[scores[0][1]].append(v.id)

    out = [SpecColumn(name=n, variant_ids=sorted(assigned[i])) for i, n in enumerate(names)]
    for c in out:
        if not c.variant_ids:
            log.warning("%s: cột %r chưa khớp phiên bản nào trong prices.json", model_id, c.name)
    return out


def _extract(rules: list[Rule], sections: list[SpecSection]) -> list[SpecItem]:
    rows = [r for s in sections for r in s.rows]
    found: dict[str, SpecItem] = {}
    for rule in rules:
        if rule.key in found:
            continue
        for row in rows:
            slug = slugify(row.label)
            if not rule.pattern.search(slug) or (rule.exclude and rule.exclude.search(slug)):
                continue
            values = [rule.convert(row.label, v) if v is not None else None for v in row.values]
            lo, hi = PLAUSIBLE.get(rule.key, (float("-inf"), float("inf")))
            for i, v in enumerate(values):
                if isinstance(v, float) and not lo <= v <= hi:
                    log.warning("%s: %r = %s ngoài khoảng hợp lý %s–%s, bỏ", rule.key, row.label, v, lo, hi)
                    values[i] = None
            if all(v is None for v in values):
                continue
            found[rule.key] = SpecItem(
                key=rule.key, label=rule.label, unit=rule.unit, values=values, source_label=row.label
            )
            break
    return list(found.values())


def parse(
    html: str,
    *,
    model_id: str,
    variants: list[Variant],
    source_url: str,
    fetched_at: datetime,
    note: str | None = None,
) -> ModelSpecSheet:
    tree = LexborHTMLParser(html)
    # Tiêu đề nhóm = <h2>/<h3> gần nhất đứng trước bảng, theo thứ tự trong tài liệu.
    tables: list[tuple[LexborNode, str | None]] = []
    heading: str | None = None
    for node in tree.css("h2, h3, table"):
        if node.tag == "table":
            if "tblnormal" in (node.attributes.get("class") or "") or not tree.css_first("table.tblnormal"):
                tables.append((node, heading))
            heading = None
        else:
            heading = _text(node)
    if not tables:
        raise ParseError("không thấy bảng thông số nào")
    h1 = tree.css_first("h1")
    title = _text(h1) if h1 else model_id

    # Bài có thể kèm bảng giá, bảng màu, hoặc bảng lệch số cột: giữ nhóm bảng cùng số cột nhiều dòng nhất.
    parsed = [(t, head) for table, head in tables if (t := _parse_table(table))]
    if not parsed:
        raise ParseError("không có bảng nào có dòng tiêu đề phiên bản")
    by_width: dict[int, list[tuple[_Table, str | None]]] = {}
    for t, head in parsed:
        by_width.setdefault(len(t.names), []).append((t, head))
    chosen = max(by_width.values(), key=lambda g: sum(len(t.rows) for t, _ in g))
    if len(chosen) < len(parsed):
        log.info("%s: bỏ %d bảng lệch số cột", model_id, len(parsed) - len(chosen))
    columns = max(chosen, key=lambda th: len(th[0].rows))[0].names

    brand = next((v.brand for v in variants if v.model_id == model_id), None)
    sections: list[SpecSection] = []
    for t, head in chosen:
        for group, row in t.rows:
            title = group or _section_title(head, brand)
            if not sections or sections[-1].title != title:
                sections.append(SpecSection(title=title, rows=[]))
            sections[-1].rows.append(row)

    n_rows = sum(len(s.rows) for s in sections)
    key_specs = _extract(KEY_SPEC_RULES, sections)
    if n_rows < MIN_ROWS or len(key_specs) < MIN_KEY_SPECS:
        raise ParseError(f"quá ít dữ liệu: {n_rows} dòng, {len(key_specs)} thông số chính (cần ≥{MIN_ROWS}, ≥{MIN_KEY_SPECS})")
    model_name = next((v.model for v in variants if v.model_id == model_id), model_id)

    return ModelSpecSheet(
        model_id=model_id,
        title=title,
        columns=_match_columns(columns, model_id, model_name, variants),
        key_specs=key_specs,
        safety=_extract(SAFETY_RULES, sections),
        sections=sections,
        note=note,
        source_url=source_url,
        fetched_at=fetched_at,
    )
