import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from crawler import main as crawler_main
from crawler.fetcher import FetchError
from crawler.schema import SpecsFile, Variant
from crawler.sources.specs import oto_com_vn_specs
from crawler.sources.specs.oto_com_vn_specs import ParseError, parse
from crawler.spec_keys import to_bool, to_number

FIXTURES = Path(__file__).parent / "fixtures" / "oto_com_vn_specs"
TS = datetime(2026, 12, 10, 6, 0, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))


def _variant(vid: str) -> Variant:
    return Variant(id=vid, brand="BYD", model="Seal", model_id="byd-seal", variant=vid, sources=["x"], fetched_at=TS)


VARIANTS = [_variant("byd-seal-advanced-my2024"), _variant("byd-seal-performance-my2024"), _variant("byd-seal-5-dynamic")]


@pytest.fixture(scope="module")
def seal_html() -> str:
    return (FIXTURES / "byd-seal.html").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def seal(seal_html):
    return parse(seal_html, model_id="byd-seal", variants=VARIANTS, source_url="https://x", fetched_at=TS)


def item(items, key):
    return next(i for i in items if i.key == key)


def test_sections_and_columns(seal):
    assert [s.title for s in seal.sections] == ["Kích thước", "Động cơ và vận hành", "Ngoại thất", "Nội thất", "Tính năng an toàn"]
    assert [(c.name, c.variant_ids) for c in seal.columns] == [
        ("Advanced", ["byd-seal-advanced-my2024"]),
        ("Performance", ["byd-seal-performance-my2024"]),
    ]


def test_colspan_shared_value_and_two_level_label(seal):
    rows = {r.label: r.values for s in seal.sections for r in s.rows}
    assert rows["Kích thước tổng thể D x R x C (mm)"] == ["4.800 x 1.875 x 1.460"] * 2
    assert rows["Loại mô-tơ điện trên cầu trước – Công suất tối đa (kW/mã lực)"] == ["-", "160/214"]
    assert rows["Cảnh báo va chạm với người đi bộ"] == ["Có", None]  # ô trống ở nguồn


def test_key_specs(seal):
    assert item(seal.key_specs, "power_hp").values == [201, 522]  # tổng, không phải mô-tơ sau
    assert item(seal.key_specs, "torque_nm").values == [310, 670]
    assert item(seal.key_specs, "accel_s").values == [7.5, 3.8]
    assert item(seal.key_specs, "range_km").values == [460, 520]
    assert item(seal.key_specs, "battery_kwh").values == [61.44, 82.56]
    assert item(seal.key_specs, "length_mm").values == [4800, 4800]
    assert item(seal.key_specs, "airbags").values == [6, 6]


def test_safety(seal):
    assert item(seal.safety, "aeb").values == [True, True]
    assert item(seal.safety, "acc").values == [False, True]
    assert item(seal.safety, "pedestrian").values == [True, None]
    # "Hỗ trợ giữ làn đường khẩn cấp" không được lấy nhầm cho "Hỗ trợ giữ làn"
    assert item(seal.safety, "lka").source_label == "Hỗ trợ giữ làn đường"


def test_layout_change_raises(seal_html):
    no_tables = seal_html.replace("<table", "<div").replace("</table>", "</div>")
    with pytest.raises(ParseError):
        parse(no_tables, model_id="byd-seal", variants=VARIANTS, source_url="https://x", fetched_at=TS)
    price_only = "<table><tr><td>Phiên bản</td><td>Giá xe (triệu đồng)</td></tr><tr><td>Advanced</td><td>1.119</td></tr></table>"
    with pytest.raises(ParseError):
        parse(price_only, model_id="byd-seal", variants=VARIANTS, source_url="https://x", fetched_at=TS)


def test_price_table_skipped_and_model_name_stripped():
    """Bài có bảng giá đứng trước; tên cột kèm tên mẫu ('Seal Advanced')."""
    rows = "".join(
        f"<tr><td>{label}</td><td>{a}</td><td>{b}</td></tr>"
        for label, a, b in [("Công suất tối đa (mã lực)", "201", "522"), ("Mô-men xoắn cực đại (Nm)", "310", "670"),
                            ("Số túi khí", "6", "6"), *[(f"Mục {i}", "Có", "Không") for i in range(20)]]
    )
    html = (
        "<h2>Giá xe</h2><table><tr><td>Phiên bản</td><td>Giá xe (VNĐ)</td></tr><tr><td>Advanced</td><td>1</td></tr></table>"
        "<h2>Thông số: Động cơ</h2><table><tr><td colspan='3'>Thông số kỹ thuật BYD Seal</td></tr>"
        f"<tr><td>Thông số Seal</td><td>BYD Seal Advanced</td><td>BYD Seal Performance</td></tr>{rows}</table>"
    )
    sheet = parse(html, model_id="byd-seal", variants=VARIANTS, source_url="x", fetched_at=TS)
    assert [c.variant_ids for c in sheet.columns] == [["byd-seal-advanced-my2024"], ["byd-seal-performance-my2024"]]
    assert sheet.sections[0].title == "Động cơ"
    assert item(sheet.key_specs, "power_hp").values == [201, 522]
    with pytest.raises(ParseError):
        parse("<html><body><p>trống</p></body></html>", model_id="byd-seal", variants=VARIANTS, source_url="x", fetched_at=TS)


@pytest.mark.parametrize("text,expected", [("4.800", 4800), ("5,7", 5.7), ("61,44", 61.44), ("1.922", 1922), ("abc", None)])
def test_to_number(text, expected):
    assert to_number(text) == expected


@pytest.mark.parametrize("text,expected", [("Có", True), ("Không", False), ("-", False), ("", None), (None, None), ("4", True)])
def test_to_bool(text, expected):
    assert to_bool(text) is expected


def _data_dir(tmp_path: Path) -> Path:
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "spec_sources.json").write_text(
        json.dumps({"models": {"byd-seal": {"url": "https://x/seal", "note": None}}}), encoding="utf-8"
    )
    return tmp_path


def test_crawl_specs_writes_and_keeps_old_on_failure(tmp_path, seal_html, monkeypatch):
    data = _data_dir(tmp_path)
    monkeypatch.setattr(oto_com_vn_specs, "fetch", lambda url, f: seal_html)
    assert crawler_main.crawl_specs(data, fetcher=None) == []
    first = SpecsFile.model_validate_json((data / "specs.json").read_text(encoding="utf-8"))
    assert "byd-seal" in first.models

    def boom(url, f):
        raise FetchError("down")

    monkeypatch.setattr(oto_com_vn_specs, "fetch", boom)
    assert crawler_main.crawl_specs(data, fetcher=None) == ["byd-seal"]
    after = SpecsFile.model_validate_json((data / "specs.json").read_text(encoding="utf-8"))
    assert after.models["byd-seal"] == first.models["byd-seal"]


def test_implausible_value_dropped(seal_html):
    broken = seal_html.replace(">2.920<", ">1.675<")
    assert broken != seal_html
    sheet = parse(broken, model_id="byd-seal", variants=VARIANTS, source_url="x", fetched_at=TS)
    assert all(i.key != "wheelbase_mm" for i in sheet.key_specs)
