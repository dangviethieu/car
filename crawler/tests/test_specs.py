from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from crawler import normalize, specs
from crawler.schema import Variant

TS = datetime(2026, 12, 7, 6, 0, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))


def variant(model_id: str, name: str) -> Variant:
    return Variant(id=f"{model_id}-x", brand="X", model="X", model_id=model_id, variant=name,
                   msrp_vnd=500_000_000, sources=["https://x"], fetched_at=TS)


@pytest.fixture(scope="module")
def cfg():
    return specs.load()


def test_every_alias_model_has_spec(cfg):
    assert set(cfg.models) == set(normalize.default().models)


def test_model_defaults(cfg):
    v = specs.apply(variant("toyota-vios", "1.5G CVT"), cfg)
    assert (v.body, v.seats, v.segment, v.fuel) == ("sedan", 5, "B", "gasoline")
    assert v.specs_verified is False


@pytest.mark.parametrize("model_id,name,fuel", [
    ("toyota-corolla-cross", "1.8HEV (Các màu khác)", "hybrid"),
    ("honda-civic", "e:HEV RS", "hybrid"),
    ("hyundai-santa-fe", "Hybrid", "hybrid"),
    ("hyundai-tucson", "2.0 Diesel Đặc biệt", "diesel"),
    ("hyundai-starex", "9 chỗ (Máy dầu)", "diesel"),
    ("hyundai-starex", "9 chỗ (Máy xăng)", "gasoline"),
    ("toyota-yaris-cross", "Xăng Đen", "gasoline"),
    ("toyota-corolla-cross", "1.8V (Trắng ngọc trai)", "gasoline"),
    ("hyundai-stargazer", "Đặc biệt", "gasoline"),  # "dac-biet" không bị nhầm là "dầu"
])
def test_fuel_from_variant_name(cfg, model_id, name, fuel):
    assert specs.apply(variant(model_id, name), cfg).fuel == fuel


def test_seats_and_body_from_variant_name(cfg):
    assert specs.apply(variant("hyundai-palisade", "Prestige 6 chỗ"), cfg).seats == 6
    assert specs.apply(variant("hyundai-grand-i10", "Sedan 1.2 AT"), cfg).body == "sedan"
    assert specs.apply(variant("hyundai-grand-i10", "1.2 AT"), cfg).body == "hatchback"


def test_model_overrides(cfg):
    assert specs.apply(variant("honda-cr-v", "e:HEV RS"), cfg).seats == 5
    assert specs.apply(variant("honda-cr-v", "G"), cfg).seats == 7
    assert specs.apply(variant("toyota-fortuner", "Legender 2.8AT 4x4"), cfg).fuel == "diesel"
    assert specs.apply(variant("toyota-fortuner", "2.7AT 4x2"), cfg).fuel == "gasoline"


def test_unknown_model_untouched(cfg):
    v = variant("vinfast-vf99", "Eco")
    assert specs.apply(v, cfg) == v
