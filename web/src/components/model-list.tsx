import Link from "next/link";

import { segmentLabel, vndRange } from "@/lib/format";
import type { CarModel } from "@/lib/types";

/** Danh sách mẫu xe của một hãng: tên, phân khúc, khoảng giá. Dùng ở trang chủ. */
export function ModelList({ models }: { models: CarModel[] }) {
  return (
    <ul className="grid divide-y divide-line-soft overflow-hidden rounded-md border border-line bg-white sm:grid-cols-2 sm:divide-y-0">
      {models.map((m) => (
        <li key={m.id} className="sm:border-b sm:border-line-soft sm:odd:border-r">
          <Link href={`/gia-xe/${m.brandId}/${m.slug}/`} className="flex items-baseline gap-3 px-3 py-3 hover:bg-accent">
            <span className="flex-1">
              <span className="block font-semibold">{m.name}</span>
              <span className="block text-[13px] text-muted-foreground">{segmentLabel(m.body, m.segment) ?? "Chưa phân loại"}</span>
            </span>
            <span className="font-sign text-[17px] font-semibold whitespace-nowrap tabular-nums">{vndRange(m.minPrice, m.maxPrice)}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
