"""Entrypoint crawler. Chạy được trên GitHub Actions lẫn cron VPS.

    python crawler/main.py                    # mọi hãng đang bật
    python crawler/main.py --brands vinfast   # chỉ một số hãng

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
from crawler.schema import PricesFile, Variant
from crawler.sources.prices import oto_com_vn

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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Crawler giá xe")
    ap.add_argument("--brands", nargs="*", default=ENABLED_BRANDS)
    ap.add_argument("--data-dir", type=Path, default=DATA_DIR)
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    with Fetcher() as fetcher:
        failed = crawl_prices(args.brands, args.data_dir, fetcher)
    if failed:
        log.error("các hãng lỗi: %s", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
