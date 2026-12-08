from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from crawler import normalize
from crawler.qa import check
from crawler.schema import PricesFile, Variant

TS = datetime(2026, 12, 7, 6, 0, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))


def v(id_: str, model_id: str, price: int | None, **kw) -> Variant:
    return Variant(id=id_, brand="VinFast", model="VF 8", model_id=model_id, variant="x",
                   msrp_vnd=price, promo_raw=["- Giảm 9%"], sources=["https://x"], fetched_at=kw.get("ts", TS),
                   fuel="ev", body="suv", seats=5, segment="D")


def test_model_without_specs_warns():
    bare = v("vinfast-vf8-eco", "vinfast-vf8", 898_000_000).model_copy(
        update={"fuel": None, "body": None, "seats": None, "segment": None})
    assert any("chưa có thông số" in w for w in run([bare]).warnings)


def run(variants, previous=None):
    return check(PricesFile(generated_at=TS, variants=variants), normalizer=normalize.default(),
                 previous=PricesFile(generated_at=TS, variants=previous) if previous else None, now=TS)


def test_clean_data_passes():
    r = run([v("vinfast-vf8-eco", "vinfast-vf8", 898_000_000), v("vinfast-vf8-plus", "vinfast-vf8", 1_079_000_000)])
    assert r.ok and not r.warnings


def test_duplicate_id_is_error():
    r = run([v("vinfast-vf8-eco", "vinfast-vf8", 898_000_000)] * 2)
    assert any("id trùng" in e for e in r.errors)


def test_unknown_model_is_error():
    r = run([v("vinfast-vf99-eco", "vinfast-vf99", 898_000_000)])
    assert any("không có trong aliases" in e for e in r.errors)


def test_abnormal_price_warns():
    r = run([v("vinfast-vf8-eco", "vinfast-vf8", 89_800_000), v("vinfast-vf8-plus", "vinfast-vf8", 25_000_000_000)])
    assert r.ok
    assert sum("giá bất thường" in w for w in r.warnings) == 2


def test_near_duplicate_and_same_price_warn():
    r = run([v("vinfast-vf8-plus", "vinfast-vf8", 1_079_000_000), v("vinfast-vf8-pluss", "vinfast-vf8", 1_079_000_000)])
    assert any("cùng giá" in w and "RẤT GIỐNG" in w for w in r.warnings)


def test_distinct_variants_same_name_shape_not_warned():
    r = run([v("vinfast-vf8-eco", "vinfast-vf8", 898_000_000), v("vinfast-vf8-ecp", "vinfast-vf8", 899_000_000)])
    assert not r.warnings


def test_stale_data_warns():
    r = run([v("vinfast-vf8-eco", "vinfast-vf8", 898_000_000, ts=TS - timedelta(days=3))])
    assert any("dữ liệu cũ" in w for w in r.warnings)


def test_compare_with_previous():
    old = [v("vinfast-vf8-eco", "vinfast-vf8", 898_000_000), v("vinfast-vf8-plus", "vinfast-vf8", 1_079_000_000)]
    new = [v("vinfast-vf8-eco", "vinfast-vf8", 700_000_000)]
    r = run(new, previous=old)
    assert any("biến mất" in w and "vinfast-vf8-plus" in w for w in r.warnings)
    assert any("-22.0%" in w for w in r.warnings)


def _colored(price: int, colors: list[tuple[str, int]]) -> Variant:
    from crawler.schema import ColorOption
    return v("vinfast-vf8-eco", "vinfast-vf8", price).model_copy(
        update={"colors": [ColorOption(name=n, msrp_vnd=p) for n, p in colors]})


def test_colors_consistent_passes():
    r = run([_colored(898_000_000, [("Các màu khác", 898_000_000), ("Trắng ngọc trai", 906_000_000)])])
    assert r.ok and not r.warnings


def test_msrp_not_cheapest_color_is_error():
    r = run([_colored(906_000_000, [("Các màu khác", 898_000_000), ("Trắng ngọc trai", 906_000_000)])])
    assert any("màu rẻ nhất" in e for e in r.errors)


def test_large_color_surcharge_warns():
    r = run([_colored(898_000_000, [("Đen", 898_000_000), ("Trắng", 1_079_000_000)])])
    assert any("phụ phí màu" in w for w in r.warnings)
