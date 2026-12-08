"use client";

import { Check, Plus } from "lucide-react";

import { colorNote, FUEL_LABEL, vnd } from "@/lib/format";
import { useBudget, useShortlist } from "@/lib/store";
import type { Variant } from "@/lib/types";
import { cn } from "@/lib/utils";

import { KmPost } from "./km-post";

export function VariantList({ variants }: { variants: Variant[] }) {
  const [budget] = useBudget();
  const shortlist = useShortlist();
  const modelFuels = new Set(variants.map((v) => v.fuel));
  const modelSeats = new Set(variants.map((v) => v.seats));

  return (
    <ul className="divide-y divide-line-soft overflow-hidden rounded-md border border-line bg-white">
      {variants.map((v) => {
        const picked = shortlist.has(v.id);
        const details = [
          modelFuels.size > 1 && v.fuel ? FUEL_LABEL[v.fuel] : null,
          modelSeats.size > 1 && v.seats ? `${v.seats} chỗ` : null,
          v.promo_raw.length ? `${countPromos(v.promo_raw)} ưu đãi` : null,
        ].filter(Boolean);
        const colors = colorNote(v.colors);
        return (
          <li key={v.id} className="flex items-center gap-3 px-3 py-3">
            {budget != null && v.msrp_vnd != null && <KmPost diff={v.msrp_vnd - budget} />}
            <div className="min-w-0 flex-1">
              <p className="text-base leading-snug font-semibold">{v.variant}</p>
              {details.length > 0 && <p className="text-[13px] text-muted-foreground">{details.join(" · ")}</p>}
              {colors && <p className="text-[13px] text-muted-foreground">Màu: {colors}</p>}
            </div>
            <p className="text-right font-sign text-lg font-semibold whitespace-nowrap">{vnd(v.msrp_vnd, { fixed: true })}</p>
            <button
              type="button"
              onClick={() => shortlist.toggle(v.id)}
              aria-pressed={picked}
              aria-label={`${picked ? "Bỏ khoanh" : "Khoanh để so sánh"}: ${v.model} ${v.variant}`}
              className={cn(
                "grid size-11 flex-none place-items-center rounded-full border-2 transition-colors active:scale-95",
                picked ? "border-sign bg-sign text-white" : "border-line text-sign hover:border-sign",
              )}
            >
              {picked ? <Check className="size-5" aria-hidden /> : <Plus className="size-5" aria-hidden />}
            </button>
          </li>
        );
      })}
    </ul>
  );
}

/** Đếm dòng ưu đãi cấp 1 (bắt đầu bằng "-"), bỏ các dòng con "+". */
function countPromos(lines: string[]): number {
  const top = lines.filter((l) => l.startsWith("-")).length;
  return top || lines.length;
}
