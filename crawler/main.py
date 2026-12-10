"""Entrypoint crawler. Chạy được trên GitHub Actions lẫn cron VPS.

    python crawler/main.py                    # mọi hãng đang bật
    python crawler/main.py --brands vinfast   # chỉ một số hãng
    python crawler/main.py --job specs        # thông số chi tiết (data/specs.json), chạy hằng tuần

Nguyên tắc: hãng nào lỗi thì giữ nguyên dữ liệu cũ của hãng đó, vẫn ghi phần đã thành
công, và thoát với mã 1 để workflow báo lỗi.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__ in (None, ""):  # chạy dạng script: python crawler/main.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from crawler import normalize, specs
from crawler.fetcher import Fetcher, FetchError
from crawler.schema import ModelSpecSheet, PricesFile, SpecsFile, Variant
from crawler.sources.prices import oto_com_vn
from crawler.sources.specs import oto_com_vn_specs

log = logging.getLogger("crawler")

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ENABLED_BRANDS = [
    "vinfast", "toyota", "hyundai", "honda",
    "kia", "mazda", "mitsubishi", "ford", "suzuki", "mg",
    "byd", "nissan", "peugeot", "subaru", "isuzu", "lexus",
]


def write_json_atomic(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def load_existing(path: Path) -> list[Variant]:
    if not path.exists():
        return []
    return PricesFile.model_validate_json(path.read_text(encoding="utf-8")).variants


def crawl_prices(brands: list[str], data_dir: Path, fetcher: Fetcher) -> list[str]:
    """Trả về danh sách hãng bị lỗi."""
    n = normalize.default()
    prices_path = data_dir / "prices.json"
    by_brand: dict[str, list[Variant]] = {}
    for v in load_existing(prices_path):
        brand_id = n.models[v.model_id].brand_id if v.model_id in n.models else f"?{v.model_id}"
        by_brand.setdefault(brand_id, []).append(v)

    failed: list[str] = []
    for brand_id in brands:
        url = oto_com_vn.url_for(brand_id)
        try:
            html = oto_com_vn.fetch(brand_id, fetcher)
            result = oto_com_vn.parse(
                html, brand_id=brand_id, normalizer=n, source_url=url, fetched_at=datetime.now(VN_TZ)
            )
        except (FetchError, oto_com_vn.ParseError) as e:
            log.error("%s: LỖI, giữ dữ liệu cũ (%d bản ghi): %s", brand_id, len(by_brand.get(brand_id, [])), e)
            failed.append(brand_id)
            continue
        model_specs = specs.load()
        by_brand[brand_id] = [specs.apply(v, model_specs) for v in result.variants]
        log.info("%s: %d phiên bản, %d tên chưa khớp aliases", brand_id, len(result.variants), len(result.unmatched))

    now = datetime.now(VN_TZ)
    variants = sorted((v for vs in by_brand.values() for v in vs), key=lambda v: v.id)
    if not variants:
        log.error("không có dữ liệu nào để ghi")
        return failed or brands
    payload = PricesFile(generated_at=now, variants=variants).model_dump_json(indent=2, exclude_none=False)
    write_json_atomic(prices_path, payload + "\n")
    write_json_atomic(data_dir / "history" / f"{now:%Y-%m-%d}.json", payload + "\n")
    log.info("đã ghi %s (%d phiên bản)", prices_path, len(variants))
    return failed


def crawl_specs(data_dir: Path, fetcher: Fetcher, only: list[str] | None = None) -> list[str]:
    """Thông số chi tiết theo data/config/spec_sources.json. Trả về danh sách mẫu bị lỗi.

    Mẫu lỗi giữ bản cũ; mẫu đã bỏ khỏi config bị xóa khỏi specs.json.
    """
    sources = json.loads((data_dir / "config" / "spec_sources.json").read_text(encoding="utf-8"))["models"]
    specs_path = data_dir / "specs.json"
    old: dict[str, ModelSpecSheet] = {}
    if specs_path.exists():
        old = SpecsFile.model_validate_json(specs_path.read_text(encoding="utf-8")).models
    variants = load_existing(data_dir / "prices.json")

    out: dict[str, ModelSpecSheet] = {k: v for k, v in old.items() if k in sources}
    failed: list[str] = []
    for model_id, cfg in sources.items():
        if only and model_id not in only:
            continue
        url = cfg["url"]
        try:
            html = oto_com_vn_specs.fetch(url, fetcher)
            sheet = oto_com_vn_specs.parse(
                html, model_id=model_id, variants=variants, source_url=url,
                fetched_at=datetime.now(VN_TZ), note=cfg.get("note"),
            )
        except (FetchError, oto_com_vn_specs.ParseError) as e:
            log.error("%s: LỖI thông số, giữ bản cũ (%s): %s", model_id, "có" if model_id in old else "không có", e)
            failed.append(model_id)
            continue
        if model_id in old:
            sheet.verified = old[model_id].verified and old[model_id].sections == sheet.sections
        out[model_id] = sheet
        log.info("%s: %d nhóm, %d an toàn, %d nổi bật", model_id, len(sheet.sections), len(sheet.safety), len(sheet.key_specs))

    if not out:
        log.error("không có thông số nào để ghi")
        return failed or list(sources)
    payload = SpecsFile(generated_at=datetime.now(VN_TZ), models=dict(sorted(out.items())))
    write_json_atomic(specs_path, payload.model_dump_json(indent=2) + "\n")
    log.info("đã ghi %s (%d mẫu)", specs_path, len(out))
    return failed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Crawler giá xe")
    ap.add_argument("--brands", nargs="*", default=ENABLED_BRANDS)
    ap.add_argument("--data-dir", type=Path, default=DATA_DIR)
    ap.add_argument("--job", choices=["prices", "specs"], default="prices")
    ap.add_argument("--models", nargs="*", help="--job specs: chỉ các model_id này")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    with Fetcher() as fetcher:
        if args.job == "specs":
            failed = crawl_specs(args.data_dir, fetcher, args.models)
        else:
            failed = crawl_prices(args.brands, args.data_dir, fetcher)
    if failed:
        log.error("lỗi: %s", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
