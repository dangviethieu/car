import Link from "next/link";

import { segmentLabel, vndRange } from "@/lib/format";
import type { ModelLite } from "@/lib/types";
import { cn } from "@/lib/utils";

import { KmPost } from "./km-post";

type Row = Pick<ModelLite, "id" | "brand" | "brandId" | "name" | "slug" | "minPrice" | "maxPrice" | "body" | "segment">;

/**
 * Danh sách mẫu xe: tên, phân khúc, khoảng giá.
 * budget: hiện cột cây số chênh lệch giữa phiên bản rẻ nhất và ngân sách.
 * showBrand: ghi kèm tên hãng (danh sách trộn nhiều hãng).
 */
export function ModelList({
  models,
  budget = null,
  showBrand = false,
  ranked = false,
}: {
  models: Row[];
  budget?: number | null;
  showBrand?: boolean;
  /** Danh sách có thứ tự ý nghĩa (xếp theo ngân sách): một cột để đọc từ trên xuống. */
  ranked?: boolean;
}) {
  return (
    <ul
      className={cn(
        "grid divide-y divide-line-soft overflow-hidden rounded-md border border-line bg-white",
        !ranked && "sm:grid-cols-2 sm:divide-y-0",
      )}
    >
      {models.map((m) => (
        <li key={m.id} className={cn(!ranked && "sm:border-b sm:border-line-soft sm:odd:border-r")}>
          <Link
            href={`/gia-xe/${m.brandId}/${m.slug}/`}
            className={cn("flex gap-3 px-3 py-3 hover:bg-accent", budget != null ? "items-center" : "items-baseline")}
          >
            {budget != null && <KmPost diff={m.minPrice - budget} />}
            <span className="min-w-0 flex-1">
              <span className="block font-semibold">{showBrand ? `${m.brand} ${m.name}` : m.name}</span>
              <span className="block text-[13px] text-muted-foreground">{segmentLabel(m.body, m.segment) ?? "Chưa phân loại"}</span>
            </span>
            <span className="text-right font-sign text-[17px] font-semibold whitespace-nowrap tabular-nums">{vndRange(m.minPrice, m.maxPrice)}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
