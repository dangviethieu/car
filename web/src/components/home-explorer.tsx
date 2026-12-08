"use client";

import { Check, ChevronDown } from "lucide-react";
import { useCallback, useEffect, useId, useMemo, useState } from "react";

import { BUDGET_STRETCH, EMPTY_FILTERS, type Filters, fromSearch, isEmpty, matches, options, SEAT_LABEL, sortModels, toSearch } from "@/lib/filters";
import { BODY_LABEL, FUEL_LABEL, vnd } from "@/lib/format";
import { useBudget } from "@/lib/store";
import type { ModelLite } from "@/lib/types";
import { cn } from "@/lib/utils";

import { BudgetBar } from "./budget-bar";
import { ModelList } from "./model-list";

/**
 * Trang chủ: ngân sách + bộ lọc bên trái (trên cùng ở di động), kết quả bên phải.
 * Chưa lọc gì: hiện `children` (danh sách theo hãng, render sẵn ở server cho SEO).
 */
export function HomeExplorer({ models, children }: { models: ModelLite[]; children: React.ReactNode }) {
  const [budget] = useBudget();
  const opts = useMemo(() => options(models), [models]);
  const [filters, setFilters] = useState<Filters>(EMPTY_FILTERS);
  const [open, setOpen] = useState(false); // di động: khung lọc thu gọn
  const panelId = useId();

  // Đọc bộ lọc từ URL sau khi hydrate (trang tĩnh: server không biết query string).
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- đồng bộ một lần từ URL
    setFilters(fromSearch(window.location.search, opts));
  }, [opts]);

  const update = useCallback((next: Filters) => {
    setFilters(next);
    const url = `${window.location.pathname}${toSearch(next, window.location.search)}${window.location.hash}`;
    window.history.replaceState(window.history.state, "", url);
  }, []);

  const toggle = <K extends keyof Filters>(key: K, value: Filters[K][number]) => {
    const cur = filters[key] as string[];
    const next = cur.includes(value) ? cur.filter((x) => x !== value) : [...cur, value];
    update({ ...filters, [key]: next });
  };

  const active = budget != null || !isEmpty(filters);
  const chosen = Object.values(filters).reduce((n, v) => n + v.length, 0);
  const results = useMemo(
    () => (active ? sortModels(models.filter((m) => matches(m, filters, budget)), budget) : []),
    [active, models, filters, budget],
  );

  return (
    <div className="mx-auto grid max-w-5xl gap-6 px-4 py-5 md:grid-cols-[17rem_minmax(0,1fr)] md:gap-8">
      <aside aria-label="Ngân sách và bộ lọc" className="flex flex-col gap-4 md:sticky md:top-4 md:self-start">
        <BudgetBar />
        <button
          type="button"
          aria-expanded={open}
          aria-controls={panelId}
          onClick={() => setOpen((o) => !o)}
          className="flex h-12 w-full items-center gap-2 rounded-md border border-line bg-white px-3 text-left text-[15px] font-medium md:hidden"
        >
          <span className="flex-1">
            Lọc theo kiểu dáng, phân khúc…
            {chosen > 0 && <span className="ml-1.5 rounded-full bg-sign px-2 py-0.5 font-sign text-[13px] font-semibold text-white">{chosen}</span>}
          </span>
          <ChevronDown className={cn("size-5 text-sign transition-transform motion-reduce:transition-none", open && "rotate-180")} aria-hidden />
        </button>
        <div id={panelId} className={cn("space-y-4 rounded-md border border-line bg-white p-3 md:block", !open && "hidden")}>
          <ChipGroup label="Kiểu dáng" values={opts.body} selected={filters.body} label_={(v) => BODY_LABEL[v] ?? v} onToggle={(v) => toggle("body", v)} />
          <ChipGroup label="Phân khúc" values={opts.segment} selected={filters.segment} label_={(v) => `Hạng ${v}`} onToggle={(v) => toggle("segment", v)} />
          <ChipGroup label="Nhiên liệu" values={opts.fuel} selected={filters.fuel} label_={(v) => FUEL_LABEL[v]} onToggle={(v) => toggle("fuel", v)} />
          <ChipGroup label="Số chỗ" values={opts.seats} selected={filters.seats} label_={(v) => SEAT_LABEL[v]} onToggle={(v) => toggle("seats", v)} />
          {!isEmpty(filters) && (
            <button
              type="button"
              onClick={() => update(EMPTY_FILTERS)}
              className="inline-flex min-h-11 items-center text-[15px] font-medium text-sign underline-offset-2 hover:underline"
            >
              Bỏ chọn tất cả
            </button>
          )}
        </div>
      </aside>

      <section aria-labelledby="ket-qua" className="min-w-0">
        <h2 id="ket-qua" className="sr-only">Mẫu xe</h2>
        {active ? (
          <>
            <p aria-live="polite" className="mb-2 font-sign text-[17px] font-semibold">
              {results.length} mẫu phù hợp
              {budget != null && (
                <span className="block font-sans text-[13px] font-normal text-muted-foreground">
                  Giá phiên bản rẻ nhất so với ngân sách {vnd(budget)}, gồm cả xe vượt tối đa {BUDGET_STRETCH * 100}%. Xe gần ngân sách nhất xếp trước.
                </span>
              )}
            </p>
            {results.length > 0 ? (
              <ModelList models={results} budget={budget} showBrand ranked />
            ) : (
              <div className="rounded-md border border-line bg-white p-4 text-[15px]">
                <p>Không có mẫu nào khớp mọi điều kiện.</p>
                <p className="mt-1 text-muted-foreground">
                  {budget != null ? "Thử nới ngân sách hoặc bỏ bớt lựa chọn." : "Thử bỏ bớt lựa chọn."}
                </p>
                {!isEmpty(filters) && (
                  <button
                    type="button"
                    onClick={() => update(EMPTY_FILTERS)}
                    className="mt-2 inline-flex min-h-11 items-center font-medium text-sign underline-offset-2 hover:underline"
                  >
                    Bỏ chọn tất cả
                  </button>
                )}
              </div>
            )}
          </>
        ) : (
          children
        )}
      </section>
    </div>
  );
}

function ChipGroup<T extends string>({
  label,
  values,
  selected,
  label_,
  onToggle,
}: {
  label: string;
  values: readonly T[];
  selected: readonly T[];
  label_: (v: T) => string;
  onToggle: (v: T) => void;
}) {
  if (values.length === 0) return null;
  return (
    <fieldset>
      <legend className="mb-1.5 text-[13px] font-medium text-muted-foreground">{label}</legend>
      <div className="flex flex-wrap gap-1.5">
        {values.map((v) => {
          const on = selected.includes(v);
          return (
            <button
              key={v}
              type="button"
              aria-pressed={on}
              onClick={() => onToggle(v)}
              className={cn(
                "inline-flex h-11 items-center gap-1 rounded-lg border px-3 text-[15px] transition-colors active:scale-95",
                on ? "border-sign bg-sign font-medium text-white" : "border-line bg-white text-foreground hover:border-sign",
              )}
            >
              {on && <Check className="size-4" aria-hidden />}
              {label_(v)}
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}
