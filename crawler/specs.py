"""Gắn thuộc tính cấp mẫu (data/config/models.json) vào từng phiên bản.

Thứ tự: giá trị của mẫu → quy tắc theo tên phiên bản → variant_overrides của mẫu.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from crawler.normalize import slugify
from crawler.schema import Fuel, Variant

MODELS_PATH = Path(__file__).resolve().parent.parent / "data" / "config" / "models.json"

Body = Literal["sedan", "hatchback", "suv", "mpv", "pickup", "van"]
Segment = Literal["A", "B", "C", "D", "E", "F"]


class Override(BaseModel):
    model_config = ConfigDict(extra="forbid")

    match: str  # regex, không phân biệt hoa thường, trên tên phiên bản
    body: Body | None = None
    seats: int | None = Field(default=None, gt=0, le=50)
    fuel: Fuel | None = None


class ModelSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: Body | None
    seats: int | None = Field(gt=0, le=50)
    segment: Segment | None
    fuel: Fuel | None
    verified: bool
    variant_overrides: list[Override] = []
    source_url: str | None
    evidence: str


class ModelsFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    doc: str = Field(alias="_doc")
    models: dict[str, ModelSpec]


# Quy tắc chung theo tên phiên bản (đã slugify, dạng "1-8hev-trang-ngoc-trai")
_FUEL_RULES: list[tuple[re.Pattern[str], Fuel]] = [
    (re.compile(r"(^|-)(e-)?hev($|-)|hybrid|(^|-)\d-\dhev"), "hybrid"),
    (re.compile(r"diesel|(^|-)may-dau($|-)|(^|-)dau($|-)"), "diesel"),
    (re.compile(r"(^|-)(may-)?xang($|-)"), "gasoline"),
]
_SEATS = re.compile(r"(?:^|-)(\d{1,2})-cho(?:$|-)")
_BODY_RULES: list[tuple[re.Pattern[str], Body]] = [
    (re.compile(r"(^|-)sedan($|-)"), "sedan"),
    (re.compile(r"(^|-)hatchback($|-)"), "hatchback"),
]


@lru_cache(maxsize=1)
def load(path: Path = MODELS_PATH) -> ModelsFile:
    return ModelsFile.model_validate(json.loads(path.read_text(encoding="utf-8")))


def apply(variant: Variant, specs: ModelsFile) -> Variant:
    spec = specs.models.get(variant.model_id)
    if spec is None:
        return variant
    body, seats, fuel = spec.body, spec.seats, spec.fuel
    name = slugify(variant.variant)

    for pattern, value in _FUEL_RULES:
        if pattern.search(name):
            fuel = value
            break
    if m := _SEATS.search(name):
        seats = int(m.group(1))
    for pattern, value in _BODY_RULES:
        if pattern.search(name):
            body = value
            break
    for ov in spec.variant_overrides:
        if re.search(ov.match, variant.variant, re.I):
            body = ov.body or body
            seats = ov.seats or seats
            fuel = ov.fuel or fuel

    return variant.model_copy(update={
        "body": body,
        "seats": seats,
        "segment": spec.segment,
        "fuel": fuel,
        "specs_verified": spec.verified,
    })
