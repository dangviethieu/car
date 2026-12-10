"""Pydantic schema cho dữ liệu xuất ra data/*.json (CLAUDE.md mục 5)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Fuel = Literal["gasoline", "diesel", "hybrid", "ev", "reev"]
PromoType = Literal[
    "cash_discount", "percent_discount", "registration_fee_support", "gift", "financing", "membership"
]


class Promotion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: PromoType
    value: float | None = None
    unit: str | None = None
    conditions: str | None = None
    valid_from: date | None = None
    valid_to: date | None = None
    scope: Literal["national", "dealer", "region"] = "national"
    raw_text: str
    source_url: str
    confidence: float = Field(ge=0, le=1)


class ColorOption(BaseModel):
    """Giá theo màu sơn. Nguồn ghi riêng các màu có phụ phí (vd. trắng ngọc trai +8 triệu)."""

    model_config = ConfigDict(extra="forbid")

    name: str  # "Trắng ngọc trai", "Các màu khác"
    msrp_vnd: int = Field(gt=0)


class Variant(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    brand: str
    model: str
    model_id: str
    variant: str
    fuel: Fuel | None = None
    body: str | None = None
    seats: int | None = None
    segment: str | None = None
    specs_verified: bool = False  # fuel/body/seats/segment đã được người xác minh (data/config/models.json)
    msrp_vnd: int | None = Field(default=None, gt=0)  # giá thấp nhất trong `colors` nếu có
    # Rỗng khi nguồn không tách giá theo màu. Có từ 1 màu trở lên: xếp theo giá tăng dần.
    colors: list[ColorOption] = []
    promotions: list[Promotion] = []
    # Văn bản ưu đãi gốc từ nguồn, chưa tách. Bước 3 (LLM) đọc trường này để sinh `promotions`.
    promo_raw: list[str] = []
    sources: list[str]
    fetched_at: datetime


class PricesFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    generated_at: datetime
    variants: list[Variant]


# ---- Thông số chi tiết (data/specs.json) ----

SpecValue = float | str | bool | None


class SpecColumn(BaseModel):
    """Một cột phiên bản trong bảng thông số nguồn ("Advanced", "Performance")."""

    model_config = ConfigDict(extra="forbid")

    name: str
    variant_ids: list[str] = []  # phiên bản trong prices.json khớp với cột; rỗng nếu chưa khớp


class SpecRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str
    values: list[str | None]  # mỗi cột một giá trị, nguyên văn nguồn; None = ô trống


class SpecSection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    rows: list[SpecRow]


class SpecItem(BaseModel):
    """Thông số đã chuẩn hóa theo danh mục cố định (crawler/spec_keys.py) để so giữa các xe."""

    model_config = ConfigDict(extra="forbid")

    key: str
    label: str
    unit: str | None = None
    values: list[SpecValue]  # mỗi cột một giá trị
    source_label: str  # nhãn dòng gốc, để đối chiếu


class ModelSpecSheet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_id: str
    title: str
    columns: list[SpecColumn]
    key_specs: list[SpecItem]
    safety: list[SpecItem]
    sections: list[SpecSection]
    verified: bool = False  # người đã đối chiếu trang chính hãng
    note: str | None = None
    source_url: str
    fetched_at: datetime


class SpecsFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    generated_at: datetime
    models: dict[str, ModelSpecSheet]
