"use client";

import { ArrowRight, ArrowUp, ArrowUpRight } from "lucide-react";

import { type Province, useProvince } from "@/lib/store";
import { cn } from "@/lib/utils";

/*
 * Bộ chọn nơi đăng ký dạng hàng biển chỉ dẫn (radiogroup).
 * Chưa có data/config/fees.json từ văn bản chính thức (CLAUDE.md mục 6), nên
 * không hiển thị con số lăn bánh nào: chỉ trạng thái "Chưa tính".
 */
const ROWS: { id: Province; name: string; Icon: typeof ArrowUp }[] = [
  { id: "ha-noi", name: "Hà Nội", Icon: ArrowUp },
  { id: "tp-hcm", name: "TP. Hồ Chí Minh", Icon: ArrowUpRight },
  { id: "khac", name: "Tỉnh, thành khác", Icon: ArrowRight },
];

export function ProvinceSigns({ idPrefix = "lb" }: { idPrefix?: string }) {
  const [province, setProvince] = useProvince();
  const headingId = `${idPrefix}-lan-banh`;

  const onKey = (e: React.KeyboardEvent, i: number) => {
    const step = e.key === "ArrowDown" || e.key === "ArrowRight" ? 1 : e.key === "ArrowUp" || e.key === "ArrowLeft" ? -1 : 0;
    if (!step) return;
    e.preventDefault();
    const next = ROWS[(i + step + ROWS.length) % ROWS.length];
    setProvince(next.id);
    (e.currentTarget.parentElement?.querySelector(`[data-id="${next.id}"]`) as HTMLElement | null)?.focus();
  };

  return (
    <section aria-labelledby={headingId}>
      <h2 id={headingId} className="mb-2 font-sign text-[17px] font-semibold">Giá lăn bánh theo nơi đăng ký</h2>
      <div role="radiogroup" aria-labelledby={headingId} className="sign-edge rounded-md bg-sign p-1 text-white">
        {ROWS.map(({ id, name, Icon }, i) => {
          const on = province === id;
          return (
            <button
              key={id}
              type="button"
              role="radio"
              aria-checked={on}
              data-id={id}
              tabIndex={on ? 0 : -1}
              onClick={() => setProvince(id)}
              onKeyDown={(e) => onKey(e, i)}
              className={cn(
                "flex min-h-12 w-full items-center gap-2.5 rounded-[3px] px-2.5 py-2.5 text-left transition-colors",
                on ? "bg-white text-sign" : "hover:bg-white/10",
              )}
            >
              <Icon className="size-5 flex-none" aria-hidden />
              <span className="font-sign text-lg font-semibold">{name}</span>
              <span className="ml-auto font-sign text-[15px] font-medium">Chưa tính</span>
            </button>
          );
        })}
      </div>
      <p className="mt-2 text-[13px] text-muted-foreground">
        Đang đối chiếu lệ phí trước bạ, phí biển số theo văn bản chính thức. Chưa xong thì chưa hiện số, để tránh sai.
      </p>
    </section>
  );
}
