import pytest

from crawler import normalize
from crawler.normalize import Normalizer, UnknownNameError, compact_key, slugify


@pytest.fixture(scope="module")
def n() -> Normalizer:
    return normalize.default()


def test_slugify_vietnamese():
    assert slugify("Đà Nẵng") == "da-nang"
    assert slugify("Plus (Pin thuê)") == "plus-pin-thue"
    assert slugify("  CR-V  e:HEV RS ") == "cr-v-e-hev-rs"


def test_compact_key():
    assert compact_key("VF 8") == compact_key("vf-8") == compact_key("VF8") == "vf8"


@pytest.mark.parametrize("raw", ["VF8", "VF 8", "vf-8", "Vinfast VF 8", "VinFast VF8", "VINFAST  vf 8"])
def test_vf8_variants_same_id(n, raw):
    assert n.model_id(raw, brand="vinfast" if "vin" not in raw.lower() else None) == "vinfast-vf8"


def test_model_with_brand_prefix_and_brand_given(n):
    assert n.model_id("Vinfast VF 8", brand="VinFast") == "vinfast-vf8"
    assert n.model_id("Toyota Corolla Cross", brand="toyota") == "toyota-corolla-cross"


def test_multiword_and_hyphen_models(n):
    assert n.model_id("Honda CR-V") == "honda-cr-v"
    assert n.model_id("CRV", brand="honda") == "honda-cr-v"
    assert n.model_id("Hyundai SantaFe") == "hyundai-santa-fe"


def test_brand_aliases(n):
    assert n.brand_id("Vin Fast") == "vinfast"
    assert n.brand_id("Hyundai Thành Công") == "hyundai"


def test_resolve_variant(n):
    assert n.resolve("VinFast", "VF 8", "Plus") == "vinfast-vf8-plus"
    assert n.resolve("Toyota", "Vios", "1.5G CVT") == "toyota-vios-1-5g-cvt"


def test_split_model_variant(n):
    assert n.split_model_variant("vinfast", "VF 8\xa0Eco") == ("vinfast-vf8", "Eco")
    assert n.split_model_variant("vinfast", "VF6 Plus") == ("vinfast-vf6", "Plus")
    assert n.split_model_variant("vinfast", "VinFast VF Wild (màu bạc)") == ("vinfast-vf-wild", "(màu bạc)")
    assert n.split_model_variant("vinfast", "EC Van Nâng cao + cửa trượt") == ("vinfast-ec-van", "Nâng cao + cửa trượt")
    assert n.split_model_variant("vinfast", "VF 5") == ("vinfast-vf5", "")
    assert n.split_model_variant("toyota", "Vios 1.5G CVT") == ("toyota-vios", "1.5G CVT")
    assert n.split_model_variant("vinfast", "VF 99 Eco") is None
    assert n.variant_id("vinfast-vf5", "") == "vinfast-vf5-base"


def test_unknown_raises(n):
    with pytest.raises(UnknownNameError):
        n.brand_id("Tesla")
    with pytest.raises(UnknownNameError):
        n.model_id("VF 99", brand="vinfast")
    with pytest.raises(UnknownNameError):
        n.model_id("Model 3")


def test_variant_aliases():
    cfg = {
        "brands": {"vinfast": {"name": "VinFast"}},
        "models": {
            "vinfast-vf8": {
                "brand": "vinfast",
                "name": "VF 8",
                "variants": {"plus": ["Plus", "Plus (pin thuê)", "VF8 Plus"]},
            }
        },
    }
    n = Normalizer(cfg)
    assert n.variant_id("vinfast-vf8", "Plus (Pin Thuê)") == "vinfast-vf8-plus"
    assert n.variant_id("vinfast-vf8", "Eco") == "vinfast-vf8-eco"


def test_duplicate_alias_rejected():
    cfg = {
        "brands": {"x": {"name": "X"}},
        "models": {
            "x-a": {"brand": "x", "name": "A", "aliases": ["Same"]},
            "x-b": {"brand": "x", "name": "B", "aliases": ["same"]},
        },
    }
    with pytest.raises(ValueError, match="alias trùng"):
        Normalizer(cfg)


def test_invalid_ids_rejected():
    with pytest.raises(ValueError):
        Normalizer({"brands": {"Bad Id": {"name": "B"}}, "models": {}})
    with pytest.raises(ValueError, match="phải bắt đầu"):
        Normalizer({"brands": {"x": {"name": "X"}}, "models": {"y-a": {"brand": "x", "name": "A"}}})


def test_config_file_ids_valid(n):
    # Mọi model id trong aliases.json đều đúng dạng và resolve được từ tên hiển thị.
    for model_id, m in n.models.items():
        if not m.require_brand:
            assert n.model_id(m.name, brand=m.brand_id) == model_id
        assert n.model_id(f"{n.brands[m.brand_id].name} {m.name}") == model_id


def test_name_fix_matches_whole_name_loosely():
    n = normalize.Normalizer({
        "brands": {"toyota": {"name": "Toyota"}},
        "models": {"toyota-land-cruiser-prado": {"brand": "toyota", "name": "Land Cruiser Prado"}},
        "name_fixes": {"toyota": [{"from": "Toyota Land Cruiser Cửa sổ trời đơn", "to": "Toyota Land Cruiser Prado M"}]},
    })
    assert n.fix_name("toyota", "toyota land cruiser  cua so troi don") == "Toyota Land Cruiser Prado M"
    assert n.fix_name("toyota", "Toyota Land Cruiser LC300") == "Toyota Land Cruiser LC300"


def test_require_brand_numeric_model_names(n):
    # "2.0 Premium" (phiên bản của CX-30) không được khớp thành Mazda 2
    assert n.split_model_variant("mazda", "2.0 Premium") is None
    assert n.split_model_variant("mazda", "New Mazda 2") == ("mazda-2", "")
    assert n.split_model_variant("mazda", "Mazda CX-30 2.0 Premium") == ("mazda-cx-30", "2.0 Premium")
    assert n.split_model_variant("mg", "MG7 1.5T Luxury") == ("mg-7", "1.5T Luxury")
    assert n.split_model_variant("mg", "MG 5 1.5L MT 2024") == ("mg-5", "1.5L MT 2024")
