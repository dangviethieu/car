"""Kiểm tra chất lượng data/prices.json (ROADMAP bước 2.5).

    python crawler/qa.py                  # báo cáo, mã thoát 1 nếu có LỖI
    python crawler/qa.py --sample 5       # in thêm 5 phiên bản ngẫu nhiên để đối chiếu tay
    python crawler/qa.py --compare data/history/2026-12-06.json

Mức độ:
- LỖI: dữ liệu sai chắc chắn (id trùng, sai schema, model_id không có trong aliases).
- CẢNH BÁO: cần người xem (giá bất thường, id gần giống, thiếu giá, giá đổi mạnh).
"""

from __future__ import annotations

import argparse
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pydantic import ValidationError

from crawler import normalize
from crawler.schema import PricesFile, Variant

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PRICE_MIN_VND = 100_000_000
PRICE_MAX_VND = 20_000_000_000
NEAR_DUP_RATIO = 0.9
PRICE_JUMP_PCT = 15.0
COLOR_SURCHARGE_MAX_PCT = 10
STALE_AFTER = timedelta(days=2)
OPTIONAL_SPEC_FIELDS = ("fuel", "body", "seats", "segment")


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    info: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _vnd(v: int | None) -> str:
    return "—" if v is None else f"{v:,}".replace(",", ".")


def check(prices: PricesFile, *, normalizer: normalize.Normalizer, previous: PricesFile | None = None,
          now: datetime | None = None) -> Report:
    r = Report()
    variants = prices.variants

    # Số lượng theo hãng / mẫu
    by_brand = Counter(v.brand for v in variants)
    by_model: dict[str, list[Variant]] = defaultdict(list)
    for v in variants:
        by_model[v.model_id].append(v)
    r.info.append(f"Tổng {len(variants)} phiên bản, {len(by_model)} mẫu: "
                  + ", ".join(f"{b} {n}" for b, n in sorted(by_brand.items())))

    # Id trùng
    for vid, n in Counter(v.id for v in variants).items():
        if n > 1:
            r.errors.append(f"id trùng {n} lần: {vid}")

    # model_id phải có trong aliases và khớp tiền tố id
    for v in variants:
        if v.model_id not in normalizer.models:
            r.errors.append(f"{v.id}: model_id {v.model_id!r} không có trong aliases.json")
        elif not v.id.startswith(v.model_id + "-"):
            r.errors.append(f"{v.id}: id không bắt đầu bằng model_id {v.model_id!r}")

    # Cùng mẫu + cùng giá: có thể là một xe bị ghi 2 tên. Tên càng giống càng đáng nghi.
    # (Không cảnh báo chỉ vì id giống nhau: "G"/"L", "AT"/"MT" là phiên bản khác nhau thật.)
    for model_id, vs in by_model.items():
        prices_in_model = Counter(v.msrp_vnd for v in vs if v.msrp_vnd)
        for price, n in prices_in_model.items():
            if n > 1:
                same = sorted(v.id for v in vs if v.msrp_vnd == price)
                sim = max(SequenceMatcher(None, a, b).ratio() for i, a in enumerate(same) for b in same[i + 1:])
                tag = "RẤT GIỐNG, " if sim >= NEAR_DUP_RATIO else ""
                r.warnings.append(f"cùng giá {_vnd(price)} trong {model_id} ({tag}tên giống {sim:.0%}): "
                                  + ", ".join(same))

    # Giá
    for v in variants:
        if v.msrp_vnd is None:
            r.warnings.append(f"{v.id}: thiếu giá niêm yết")
        elif not PRICE_MIN_VND <= v.msrp_vnd <= PRICE_MAX_VND:
            r.warnings.append(f"{v.id}: giá bất thường {_vnd(v.msrp_vnd)} VND")

    # Trường thiếu
    if missing_promo := [v.id for v in variants if not v.promo_raw and not v.promotions]:
        r.info.append(f"{len(missing_promo)} phiên bản không có ưu đãi: {', '.join(missing_promo[:10])}"
                      + (" …" if len(missing_promo) > 10 else ""))
    for f in OPTIONAL_SPEC_FIELDS:
        n = sum(getattr(v, f) is None for v in variants)
        if n:
            r.info.append(f"trường {f!r} trống ở {n}/{len(variants)} phiên bản")
    if unverified := sorted({v.model_id for v in variants if not v.specs_verified}):
        r.info.append(f"thông số chưa xác minh ở {len(unverified)}/{len(by_model)} mẫu "
                      "(data/config/models.json, verified=false)")
    if no_spec := sorted({v.model_id for v in variants
                          if all(getattr(v, f) is None for f in OPTIONAL_SPEC_FIELDS)}):
        r.warnings.append(f"{len(no_spec)} mẫu chưa có thông số nào: {', '.join(no_spec)}")
    # Giá theo màu: msrp_vnd là màu rẻ nhất; phụ phí màu thường chỉ vài triệu đến vài chục triệu.
    for v in variants:
        if not v.colors:
            continue
        prices_ = [c.msrp_vnd for c in v.colors]
        if v.msrp_vnd != min(prices_):
            r.errors.append(f"{v.id}: msrp_vnd {_vnd(v.msrp_vnd)} khác giá màu rẻ nhất {_vnd(min(prices_))}")
        if len({c.name for c in v.colors}) != len(v.colors):
            r.errors.append(f"{v.id}: tên màu lặp")
        if (max(prices_) - min(prices_)) > COLOR_SURCHARGE_MAX_PCT / 100 * min(prices_):
            r.warnings.append(f"{v.id}: phụ phí màu > {COLOR_SURCHARGE_MAX_PCT}% (có thể gộp nhầm 2 phiên bản)")

    for v in variants:
        if not v.sources:
            r.errors.append(f"{v.id}: thiếu sources")

    # Dữ liệu cũ
    now = now or datetime.now(prices.generated_at.tzinfo)
    for v in variants:
        if now - v.fetched_at > STALE_AFTER:
            r.warnings.append(f"{v.id}: dữ liệu cũ, fetched_at {v.fetched_at:%Y-%m-%d %H:%M}")

    # So với snapshot trước
    if previous is not None:
        old = {v.id: v for v in previous.variants}
        new = {v.id: v for v in variants}
        if gone := sorted(old.keys() - new.keys()):
            r.warnings.append(f"{len(gone)} phiên bản biến mất so với snapshot trước: {', '.join(gone)}")
        if added := sorted(new.keys() - old.keys()):
            r.info.append(f"{len(added)} phiên bản mới: {', '.join(added)}")
        for vid in sorted(old.keys() & new.keys()):
            a, b = old[vid].msrp_vnd, new[vid].msrp_vnd
            if a and b and a != b:
                pct = (b - a) / a * 100
                line = f"{vid}: giá {_vnd(a)} → {_vnd(b)} ({pct:+.1f}%)"
                (r.warnings if abs(pct) >= PRICE_JUMP_PCT else r.info).append(line)
            old_colors = {c.name: c.msrp_vnd for c in old[vid].colors}
            for c in new[vid].colors:
                if (p := old_colors.get(c.name)) and p != c.msrp_vnd and c.msrp_vnd != b:
                    r.info.append(f"{vid} ({c.name}): giá {_vnd(p)} → {_vnd(c.msrp_vnd)}")
    return r


def sample_lines(prices: PricesFile, k: int, seed: int | None = None) -> list[str]:
    rng = random.Random(seed)
    picked = rng.sample(prices.variants, min(k, len(prices.variants)))
    def colors(v) -> str:
        return "".join(f"\n      màu {c.name}: {_vnd(c.msrp_vnd)} VND" for c in v.colors)

    return [f"[ ] {v.brand} {v.model} | {v.variant} | {_vnd(v.msrp_vnd)} VND | {v.sources[0]}{colors(v)}"
            for v in picked]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="QA cho prices.json")
    ap.add_argument("path", nargs="?", type=Path, default=DATA_DIR / "prices.json")
    ap.add_argument("--compare", type=Path, help="snapshot cũ để so (vd. data/history/YYYY-MM-DD.json)")
    ap.add_argument("--sample", type=int, default=0, help="số phiên bản ngẫu nhiên để đối chiếu tay")
    ap.add_argument("--seed", type=int)
    args = ap.parse_args(argv)

    try:
        prices = PricesFile.model_validate_json(args.path.read_text(encoding="utf-8"))
        previous = (PricesFile.model_validate_json(args.compare.read_text(encoding="utf-8"))
                    if args.compare else None)
    except (OSError, ValidationError) as e:
        print(f"LỖI: không đọc/validate được file: {e}")
        return 1

    report = check(prices, normalizer=normalize.default(), previous=previous)
    print(f"QA {args.path} (generated_at {prices.generated_at:%Y-%m-%d %H:%M})\n")
    for title, items in (("LỖI", report.errors), ("CẢNH BÁO", report.warnings), ("THÔNG TIN", report.info)):
        print(f"== {title} ({len(items)})")
        for line in items:
            print(f"  - {line}")
        print()
    if args.sample:
        print(f"== ĐỐI CHIẾU TAY ({args.sample} phiên bản ngẫu nhiên)")
        for line in sample_lines(prices, args.sample, args.seed):
            print(f"  {line}")
        print()
    print("KẾT QUẢ:", "ĐẠT" if report.ok else "KHÔNG ĐẠT")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
