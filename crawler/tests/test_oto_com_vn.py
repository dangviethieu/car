from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from crawler import main as crawler_main
from crawler import normalize
from crawler.fetcher import FetchError
from crawler.schema import PricesFile
from crawler.sources.prices import oto_com_vn
from crawler.sources.prices.oto_com_vn import ParseError, parse

FIXTURES = Path(__file__).parent / "fixtures" / "oto_com_vn"
TS = datetime(2026, 12, 7, 6, 0, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))


@pytest.fixture(scope="module")
def vinfast_html() -> str:
    return (FIXTURES / "vinfast.html").read_text(encoding="utf-8")


def run_parse(html: str):
    return parse(html, brand_id="vinfast", normalizer=normalize.default(), source_url="https://x", fetched_at=TS)


def test_parse_vinfast_fixture(vinfast_html):
    result = run_parse(vinfast_html)
    by_id = {v.id: v for v in result.variants}
    assert result.unmatched == []
    assert len(by_id) == 23  # VF Wild: 2 dòng màu gộp thành 1 phiên bản
    assert by_id["vinfast-vf8-plus"].msrp_vnd == 1_079_000_000
    assert by_id["vinfast-vf9-eco"].msrp_vnd == 1_348_000_000
    assert by_id["vinfast-vf6-eco"].variant == "Eco"
    assert by_id["vinfast-vf6-eco"].model == "VF 6"
    wild = by_id["vinfast-vf-wild-base"]
    assert wild.variant == "VF Wild" and wild.msrp_vnd == 860_000_000
    assert [(c.name, c.msrp_vnd) for c in wild.colors] == [("Đen, đỏ, trắng", 860_000_000), ("Bạc", 872_000_000)]
    assert by_id["vinfast-vf6-eco"].colors == []
    assert by_id["vinfast-ec-van-nang-cao-cua-truot"].msrp_vnd == 306_000_000
    assert by_id["vinfast-vf5-base"].msrp_vnd == 496_000_000


def test_rowspan_promo_shared(vinfast_html):
    by_id = {v.id: v for v in run_parse(vinfast_html).variants}
    eco, plus = by_id["vinfast-vf3-eco"], by_id["vinfast-vf3-plus"]
    assert eco.promo_raw and eco.promo_raw == plus.promo_raw
    assert eco.promo_raw[0] == "- Giảm 3% giá trị xe"


def test_output_validates_against_schema(vinfast_html):
    variants = run_parse(vinfast_html).variants
    PricesFile.model_validate_json(PricesFile(generated_at=TS, variants=variants).model_dump_json())


def test_missing_table_fails():
    with pytest.raises(ParseError, match="không tìm thấy bảng"):
        run_parse("<html><body><p>Trang đã đổi giao diện</p></body></html>")


def test_changed_header_fails(vinfast_html):
    with pytest.raises(ParseError):
        run_parse(vinfast_html.replace("Giá bán lẻ (VNĐ)", "Niêm yết"))


def test_price_format_change_fails(vinfast_html):
    broken = vinfast_html
    for price in ["898.000.000", "1.079.000.000", "646.000.000", "699.000.000", "740.000.000",
                  "830.000.000", "850.000.000", "285.000.000", "296.000.000", "1.348.000.000"]:
        broken = broken.replace(f">{price}<", ">Liên hệ<")
    with pytest.raises(ParseError, match="không đọc được giá"):
        run_parse(broken)


class FakeFetcher:
    def __init__(self, html: str | None):
        self.html = html

    def get_text(self, url: str) -> str:
        if self.html is None:
            raise FetchError("HTTP 503")
        return self.html


def test_main_keeps_old_data_on_failure(tmp_path, vinfast_html):
    failed = crawler_main.crawl_prices(["vinfast"], tmp_path, FakeFetcher(vinfast_html))
    assert failed == []
    prices = tmp_path / "prices.json"
    before = prices.read_text(encoding="utf-8")

    # Trang đổi cấu trúc -> báo lỗi, không ghi đè.
    failed = crawler_main.crawl_prices(["vinfast"], tmp_path, FakeFetcher("<html><body>đổi</body></html>"))
    assert failed == ["vinfast"]
    after = PricesFile.model_validate_json(prices.read_text(encoding="utf-8"))
    assert {v.id for v in after.variants} == {v.id for v in PricesFile.model_validate_json(before).variants}

    # Lỗi mạng -> cũng giữ dữ liệu cũ.
    assert crawler_main.crawl_prices(["vinfast"], tmp_path, FakeFetcher(None)) == ["vinfast"]
    assert len(PricesFile.model_validate_json(prices.read_text(encoding="utf-8")).variants) == 23


def test_main_first_run_failure_writes_nothing(tmp_path):
    assert crawler_main.crawl_prices(["vinfast"], tmp_path, FakeFetcher(None)) == ["vinfast"]
    assert not (tmp_path / "prices.json").exists()


def test_url_for():
    assert oto_com_vn.url_for("vinfast") == "https://oto.com.vn/bang-gia-xe-o-to-vinfast-moi-nhat"


def parse_brand(brand_id: str):
    html = (FIXTURES / f"{brand_id}.html").read_text(encoding="utf-8")
    return parse(html, brand_id=brand_id, normalizer=normalize.default(), source_url="https://x", fetched_at=TS)


@pytest.mark.parametrize("brand_id,count", [("toyota", 43), ("hyundai", 47), ("honda", 15)])
def test_other_brands_all_matched(brand_id, count):
    result = parse_brand(brand_id)
    assert result.unmatched == []
    assert len(result.variants) == count


def test_million_unit_prices():
    toyota = {v.id: v for v in parse_brand("toyota").variants}
    assert toyota["toyota-camry-hev-premium"].msrp_vnd == 1_320_000_000  # "1.320" triệu
    assert toyota["toyota-vios-1-5e-mt"].msrp_vnd == 458_000_000          # "458" triệu
    hyundai = {v.id: v for v in parse_brand("hyundai").variants}
    assert hyundai["hyundai-santa-fe-exclusive"].msrp_vnd == 1_069_000_000  # "1,069" dấu phẩy


def test_rowspan_name_cell_yaris_cross():
    toyota = {v.id: v for v in parse_brand("toyota").variants}
    xang, hybrid = toyota["toyota-yaris-cross-xang"], toyota["toyota-yaris-cross-hybrid"]
    assert xang.msrp_vnd == 650_000_000
    assert [c.msrp_vnd for c in hybrid.colors] == [733_000_000, 741_000_000, 745_000_000]
    assert hybrid.colors[1].name == "Trắng ngọc trai"
    assert hybrid.promo_raw[0].startswith("- Hỗ trợ 100% lệ phí trước bạ")
    assert len(hybrid.promo_raw) == len(set(hybrid.promo_raw))  # ưu đãi chung của các màu không lặp


def test_colors_grouped_into_one_variant():
    toyota = {v.id: v for v in parse_brand("toyota").variants}
    altis = toyota["toyota-corolla-altis-1-8g"]
    assert altis.variant == "1.8G" and altis.msrp_vnd == 725_000_000
    assert [(c.name, c.msrp_vnd) for c in altis.colors] == [
        ("Các màu khác", 725_000_000), ("Trắng ngọc trai", 733_000_000)]
    # Dòng không ghi màu cạnh dòng có màu -> "Các màu khác"
    fortuner = toyota["toyota-fortuner-legender-2-4at-4x2"]
    assert [c.name for c in fortuner.colors] == ["Các màu khác", "Trắng ngọc trai", "2 tông màu"]
    # Dòng chỉ ghi màu thuộc phiên bản ngay trên: "Alphard (Trắng ngọc trai, …)" sau "Alphard Xăng"
    assert toyota["toyota-alphard-xang"].colors[1].msrp_vnd == 4_530_000_000
    # Cả mẫu chỉ phân theo màu -> một phiên bản mang tên mẫu
    raize = toyota["toyota-raize-base"]
    assert raize.variant == "Raize" and len(raize.colors) == 3
    assert not any("ngoc-trai" in vid or "mau-khac" in vid for vid in toyota)
    # Phiên bản không có màu giữ colors rỗng
    assert toyota["toyota-vios-1-5e-mt"].colors == []


def test_inline_break_not_glued_and_group_fallback():
    toyota = {v.id for v in parse_brand("toyota").variants}
    assert "toyota-raize-base" in toyota  # "Raize<br>Trắng ngọc trai" -> mẫu Raize, màu Trắng ngọc trai
    hyundai = {v.id for v in parse_brand("hyundai").variants}
    assert "hyundai-santa-fe-hybrid" in hyundai      # dòng chỉ ghi "Hybrid", lấy mẫu từ tiêu đề nhóm
    honda = {v.id for v in parse_brand("honda").variants}
    assert {"honda-cr-v-g", "honda-accord-base"} <= honda  # "New CR-V G", "Accord"


def test_unknown_price_unit_fails(vinfast_html):
    with pytest.raises(ParseError, match="đơn vị giá"):
        run_parse(vinfast_html.replace("Giá bán lẻ (VNĐ)", "Giá bán lẻ (USD)"))


def test_dash_only_promo_cell_is_empty():
    honda = {v.id: v for v in parse_brand("honda").variants}
    assert honda["honda-cr-v-g"].promo_raw == []


def test_name_fix_moves_prado_m_out_of_land_cruiser():
    toyota = {v.id: v for v in parse_brand("toyota").variants}
    assert "toyota-land-cruiser-cua-so-troi-don" not in toyota
    prado_m = toyota["toyota-land-cruiser-prado-m"]
    assert prado_m.model_id == "toyota-land-cruiser-prado" and prado_m.msrp_vnd == 3_460_000_000


def test_unused_name_fix_warns(caplog):
    html = (FIXTURES / "toyota.html").read_text(encoding="utf-8").replace("Cửa sổ trời đơn", "Prado M")
    with caplog.at_level("WARNING"):
        parse(html, brand_id="toyota", normalizer=normalize.default(), source_url="https://x", fetched_at=TS)
    assert any("name_fixes không còn khớp" in r.message for r in caplog.records)
