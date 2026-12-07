import { cn } from "@/lib/utils";
import { deltaTrieu } from "@/lib/format";

/**
 * Cột cây số: chênh lệch giá so với ngân sách, đơn vị triệu.
 * Mũ đỏ = còn trong ngân sách, mũ vàng = vượt.
 */
export function KmPost({ diff, className }: { diff: number; className?: string }) {
  const over = diff > 0;
  const label = over ? "Vượt" : "Còn";
  return (
    <div
      className={cn(
        "w-[60px] flex-none overflow-hidden rounded-t-[12px] rounded-b-[3px] border-[1.5px] border-asphalt bg-white text-center font-sign",
        className,
      )}
      aria-label={`${over ? "Vượt" : "Còn cách"} ngân sách ${deltaTrieu(Math.abs(diff)).replace("+", "")} triệu`}
    >
      <span className={cn("block py-px text-[11px] font-bold tracking-[0.08em] uppercase", over ? "bg-amber text-amber-ink" : "bg-post text-white")}>
        {label}
      </span>
      <span className="block py-1 text-[17px] leading-none font-bold">{deltaTrieu(diff)}</span>
    </div>
  );
}
