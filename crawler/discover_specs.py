"""Dò URL bài thông số oto.com.vn cho các mẫu chưa có trong data/config/spec_sources.json.

    python crawler/discover_specs.py            # mọi hãng đang bật
    python crawler/discover_specs.py --brands toyota kia

Đường đi: trang giá hãng (/bang-gia-xe-o-to-{hang}-moi-nhat) → link trang giá từng mẫu
(/bang-gia-xe-o-to-{hang}-{mau}-moi-nhat) → link bài /thong-so-ky-thuat/…-articleid-….
Mục thêm vào có `checked: null`: người cần mở bài, kiểm đời xe rồi điền ngày kiểm tra.
Không ghi đè mục đã có.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from crawler import normalize
from crawler.fetcher import Fetcher, FetchError
from crawler.main import DATA_DIR, ENABLED_BRANDS, write_json_atomic
from crawler.normalize import UnknownNameError
from crawler.sources.prices import oto_com_vn

log = logging.getLogger("discover_specs")

BASE = "https://oto.com.vn"
_SPEC_LINK = re.compile(r'href="(/thong-so-ky-thuat/[^"]+-articleid-[a-z0-9]+)"')
_YEAR = re.compile(r"-(20\d\d)-")


def model_pages(html: str, brand_slug: str) -> list[str]:
    """Slug mẫu ('corolla-cross') từ link trang giá mẫu trên trang hãng."""
    pat = re.compile(rf'href="/bang-gia-xe-o-to-{re.escape(brand_slug)}-([a-z0-9-]+?)-moi-nhat"')
    return list(dict.fromkeys(pat.findall(html)))


def spec_link(html: str) -> str | None:
    links = list(dict.fromkeys(_SPEC_LINK.findall(html)))
    return BASE + links[0] if links else None


def resolve_model(n: normalize.Normalizer, brand_id: str, slug: str, priced: set[str]) -> str | None:
    direct = f"{brand_id}-{slug}"
    if direct in n.models:
        return direct
    try:
        return n.model_id(slug.replace("-", " "), brand=brand_id)
    except UnknownNameError:
        pass
    # Trang theo phiên bản ('lexus/es-250' → lexus-es) hoặc tên rút gọn ('nissan/kicks' → nissan-kicks-e-power):
    # chỉ nhận khi khớp đúng một mẫu.
    cands = [m for m in priced if direct.startswith(f"{m}-") or m.startswith(f"{direct}-")]
    return cands[0] if len(cands) == 1 else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--brands", nargs="*", default=ENABLED_BRANDS)
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)

    path = DATA_DIR / "config" / "spec_sources.json"
    cfg = json.loads(path.read_text(encoding="utf-8"))
    prices = json.loads((DATA_DIR / "prices.json").read_text(encoding="utf-8"))
    priced = {v["model_id"] for v in prices["variants"]}
    n = normalize.default()

    added, missing = 0, []
    with Fetcher() as f:
        for brand_id in args.brands:
            brand_slug = oto_com_vn.BRAND_SLUGS[brand_id]
            try:
                slugs = model_pages(f.get_text(oto_com_vn.url_for(brand_id)), brand_slug)
            except FetchError as e:
                log.error("%s: %s", brand_id, e)
                continue
            for slug in slugs:
                model_id = resolve_model(n, brand_id, slug, priced)
                if model_id is None or model_id not in priced:
                    log.info("bỏ qua %s/%s (không có trong prices.json)", brand_id, slug)
                    continue
                if model_id in cfg["models"]:
                    continue
                url = f"{BASE}/bang-gia-xe-o-to-{brand_slug}-{slug}-moi-nhat"
                try:
                    link = spec_link(f.get_text(url))
                except FetchError as e:
                    log.error("%s: %s", model_id, e)
                    continue
                if not link:
                    missing.append(model_id)
                    continue
                year = _YEAR.search(link)
                cfg["models"][model_id] = {
                    "url": link,
                    "found": f"tự dò {date.today():%d/%m/%Y}" + (f", URL bài ghi đời {year.group(1)}" if year else ""),
                    "checked": None,
                    "note": None,
                }
                added += 1
                log.info("%s → %s", model_id, link)

    cfg["models"] = dict(sorted(cfg["models"].items()))
    write_json_atomic(path, json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    no_page = sorted(priced - set(cfg["models"]) - set(missing))
    log.info("thêm %d mẫu; trang mẫu không có bài thông số: %s", added, ", ".join(missing) or "—")
    log.info("mẫu chưa có nguồn thông số: %d %s", len(no_page), ", ".join(no_page))
    return 0


if __name__ == "__main__":
    sys.exit(main())
