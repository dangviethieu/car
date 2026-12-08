"""Chuẩn hóa tên hãng / mẫu / phiên bản xe về id thống nhất.

Id có dạng ``hang-mau-phienban`` (vd. ``vinfast-vf8-plus``), chỉ gồm chữ thường
không dấu, số và dấu ``-``. Bảng ánh xạ nằm ở ``data/config/aliases.json``.

Python 3.11+.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

ALIASES_PATH = Path(__file__).resolve().parent.parent / "data" / "config" / "aliases.json"

_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_TOKEN = re.compile(r"[^\W_]+")

BASE_VARIANT = "base"  # slug khi nguồn chỉ ghi tên mẫu, không ghi tên phiên bản


class UnknownNameError(LookupError):
    """Tên hãng/mẫu chưa có trong aliases.json. Crawler nên ghi log để bổ sung."""


def slugify(text: str) -> str:
    """'Vinfast VF 8 Plus (Pin thuê)' -> 'vinfast-vf-8-plus-pin-thue'."""
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return _NON_ALNUM.sub("-", text.lower()).strip("-")


def compact_key(text: str) -> str:
    """Khóa so khớp bỏ mọi khoảng trắng/dấu: 'VF 8', 'VF-8', 'vf8' -> 'vf8'."""
    return slugify(text).replace("-", "")


@dataclass(frozen=True)
class Model:
    id: str
    brand_id: str
    name: str
    variants: dict[str, str] = field(default_factory=dict)  # compact alias -> variant slug
    require_brand: bool = False  # chỉ khớp khi tên có kèm hãng (xem aliases.json)


@dataclass(frozen=True)
class Brand:
    id: str
    name: str


class Normalizer:
    def __init__(self, config: dict) -> None:
        self.brands: dict[str, Brand] = {}
        self._brand_keys: dict[str, str] = {}
        self.models: dict[str, Model] = {}
        self._model_keys: dict[str, dict[str, str]] = {}  # brand_id -> {compact alias: model_id}
        # brand_id -> {compact tên sai của nguồn: tên đúng}. Xem aliases.json "name_fixes".
        self.name_fixes: dict[str, dict[str, str]] = {}
        # brand_id -> regex các dòng không phải xe bán lẻ (xe dự án, xe chuyên dụng). Xem "skip_patterns".
        self.skip_patterns: dict[str, list[re.Pattern[str]]] = {}

        for brand_id, b in config["brands"].items():
            self._check_id(brand_id)
            self.brands[brand_id] = Brand(brand_id, b["name"])
            for alias in [brand_id, b["name"], *b.get("aliases", [])]:
                self._register(self._brand_keys, compact_key(alias), brand_id, "brand")
            self._model_keys[brand_id] = {}

        for model_id, m in config["models"].items():
            self._check_id(model_id)
            brand_id = m["brand"]
            if brand_id not in self.brands:
                raise ValueError(f"model {model_id!r}: brand {brand_id!r} không tồn tại")
            if not model_id.startswith(brand_id + "-"):
                raise ValueError(f"model id {model_id!r} phải bắt đầu bằng '{brand_id}-'")
            variants: dict[str, str] = {}
            for slug, aliases in m.get("variants", {}).items():
                self._check_id(slug)
                for alias in [slug, *aliases]:
                    self._register(variants, compact_key(alias), slug, f"variant of {model_id}")
            self.models[model_id] = Model(model_id, brand_id, m["name"], variants, bool(m.get("require_brand")))
            keys = self._model_keys[brand_id]
            if m.get("require_brand"):
                # Tên mẫu chỉ là số ("2", "5", "2008") dễ trùng phần đầu tên phiên bản ("2.0 Premium"):
                # chỉ khớp khi đi kèm tên hãng ("Mazda 2", "MG5") hoặc alias ghi đủ.
                names = [f'{b["name"]} {m["name"]}' for b in [config["brands"][brand_id]]]
                names += m.get("aliases", [])
            else:
                names = [m["name"], model_id.removeprefix(brand_id + "-"), *m.get("aliases", [])]
            for alias in names:
                self._register(keys, compact_key(alias), model_id, f"model of {brand_id}")

        for brand_id, fixes in config.get("name_fixes", {}).items():
            if brand_id not in self.brands:
                raise ValueError(f"name_fixes: brand {brand_id!r} không tồn tại")
            table = self.name_fixes.setdefault(brand_id, {})
            for f in fixes:
                self._register(table, compact_key(f["from"]), f["to"], f"name_fix of {brand_id}")

        for brand_id, patterns in config.get("skip_patterns", {}).items():
            if brand_id not in self.brands:
                raise ValueError(f"skip_patterns: brand {brand_id!r} không tồn tại")
            self.skip_patterns[brand_id] = [re.compile(p["pattern"], re.I) for p in patterns]

    @staticmethod
    def _check_id(value: str) -> None:
        if slugify(value) != value:
            raise ValueError(f"id {value!r} không hợp lệ, phải là {slugify(value)!r}")

    @staticmethod
    def _register(table: dict[str, str], key: str, target: str, kind: str) -> None:
        if not key:
            return
        existing = table.get(key)
        if existing is not None and existing != target:
            raise ValueError(f"alias trùng ({kind}): {key!r} -> {existing!r} và {target!r}")
        table[key] = target

    # ---- API ----

    def brand_id(self, raw: str) -> str:
        key = compact_key(raw)
        try:
            return self._brand_keys[key]
        except KeyError:
            raise UnknownNameError(f"hãng chưa biết: {raw!r}") from None

    def model_id(self, raw: str, brand: str | None = None) -> str:
        """Nhận 'VF8', 'VF 8' (kèm brand) hoặc 'Vinfast VF 8' (tên có tiền tố hãng)."""
        if brand is not None:
            return self._match_model(self.brand_id(brand), compact_key(raw), raw)

        # Không có brand: tìm tiền tố hãng dài nhất ở đầu chuỗi.
        words = slugify(raw).split("-")
        for i in range(len(words) - 1, 0, -1):
            brand_id = self._brand_keys.get("".join(words[:i]))
            if brand_id:
                return self._match_model(brand_id, "".join(words[i:]), raw)
        raise UnknownNameError(f"không xác định được hãng trong {raw!r}")

    def _match_model(self, brand_id: str, key: str, raw: str) -> str:
        keys = self._model_keys[brand_id]
        brand_prefix = compact_key(self.brands[brand_id].name)
        # brand_prefix + key: mẫu require_brand chỉ đăng ký tên có kèm hãng ("mazda2")
        for candidate in (key, key.removeprefix(brand_prefix), key.removeprefix(brand_id.replace("-", "")),
                          brand_prefix + key):
            if candidate in keys:
                return keys[candidate]
        raise UnknownNameError(f"mẫu chưa biết của {brand_id}: {raw!r}")

    def fix_name(self, brand_id: str, text: str) -> str:
        """Sửa tên nguồn ghi sai (khớp nguyên dòng, bỏ qua hoa thường/dấu/khoảng trắng)."""
        return self.name_fixes.get(brand_id, {}).get(compact_key(text), text)

    def skip_row(self, brand_id: str, text: str) -> bool:
        return any(p.search(text) for p in self.skip_patterns.get(brand_id, []))

    def split_model_variant(self, brand_id: str, text: str) -> tuple[str, str] | None:
        """'VinFast VF 8 Eco' -> ('vinfast-vf8', 'Eco'); không khớp mẫu nào -> None.

        Bỏ tiền tố hãng nếu có, rồi lấy tiền tố dài nhất khớp tên mẫu. Phần còn lại
        (giữ nguyên chữ gốc) là tên phiên bản, có thể rỗng.
        """
        tokens = list(_TOKEN.finditer(text))
        words = [slugify(t.group(0)).replace("-", "") for t in tokens]
        brand_keys = {compact_key(self.brands[brand_id].name), brand_id.replace("-", "")}
        start = 0
        for i in range(len(words), 0, -1):
            if "".join(words[:i]) in brand_keys or self._brand_keys.get("".join(words[:i])) == brand_id:
                start = i
                break
        keys = self._model_keys[brand_id]
        best: tuple[int, str] | None = None
        # Thử cả khi bỏ tên hãng (start) lẫn giữ tên hãng (0, cho mẫu require_brand): lấy khớp dài nhất.
        for s in {start, 0}:
            for end in range(len(words), s, -1):
                model_id = keys.get("".join(words[s:end]))
                if model_id:
                    if best is None or end > best[0]:
                        best = (end, model_id)
                    break
        if best is None:
            return None
        end, model_id = best
        rest = text[tokens[end - 1].end():] if end < len(tokens) else ""
        return model_id, rest.strip(" \t\xa0-–:,")

    def variant_id(self, model_id: str, raw_variant: str) -> str:
        """Ghép id phiên bản. Dùng alias nếu có, không thì slugify tên phiên bản."""
        model = self.models.get(model_id)
        if model is None:
            raise UnknownNameError(f"model id chưa biết: {model_id!r}")
        slug = model.variants.get(compact_key(raw_variant)) or slugify(raw_variant) or BASE_VARIANT
        return f"{model_id}-{slug}"

    def resolve(self, brand: str, model: str, variant: str) -> str:
        """Tiện ích: (hãng, mẫu, phiên bản) thô -> variant_id."""
        return self.variant_id(self.model_id(model, brand=brand), variant)


@lru_cache(maxsize=1)
def default() -> Normalizer:
    return load(ALIASES_PATH)


def load(path: Path) -> Normalizer:
    with path.open(encoding="utf-8") as f:
        return Normalizer(json.load(f))
