"use client";

import { X } from "lucide-react";
import Link from "next/link";
import { useId, useMemo, useState } from "react";

import { BODY_LABEL, deltaTrieu, FUEL_LABEL, vnd } from "@/lib/format";
import { MAX_COMPARE } from "@/lib/site";
import { useBudget } from "@/lib/store";
import type { VariantLite } from "@/lib/types";
import { cn } from "@/lib/utils";

import { BudgetBar } from "./budget-bar";

type Props = {
  all: VariantLite[];
  ids: string[];
  onChange: (ids: string[]) => void;
};

export function CompareView({ all, ids, onChange }: Props) {
  const byId = useMemo(() => new Map(all.map((v) => [v.id, v])), [all]);
  const cars = ids.map((id) => byId.get(id)).filter((v): v is VariantLite => v != null);
  const [budget] = useBudget();

  return (
    <div className="space-y-6">
      <section aria-labelledby="chon-xe">
        <h2 id="chon-xe" className="mb-2 font-sign text-[17px] font-semibold">Xe đang so ({cars.length}/{MAX_COMPARE})</h2>
        <ul className="grid gap-2 sm:grid-cols-3">
          {cars.map((c) => (
            <li key={c.id} className="flex items-start gap-2 rounded-md border border-line bg-white p-3">
              <div className="min-w-0 flex-1">
                <Link href={c.href} className="font-semibold hover:underline">{c.brand} {c.model}</Link>
                <p className="text-[14px] text-muted-foreground">{c.variant}</p>
              </div>
              <button
                type="button"
                onClick={() => onChange(ids.filter((x) => x !== c.id))}
                aria-label={`Bỏ ${c.brand} ${c.model} ${c.variant}`}
                className="grid size-11 flex-none place-items-center rounded-full text-muted-foreground hover:bg-accent hover:text-sign"
              >
                <X className="size-5" aria-hidden />
              </button>
            </li>
          ))}
          {cars.length < MAX_COMPARE && (
            <li><Picker all={all} exclude={ids} onPick={(id) => onChange([...ids, id])} /></li>
          )}
        </ul>
      </section>

      {cars.length === 0 && (
        <p className="rounded-md border border-line bg-white p-4 text-[15px] text-muted-foreground">
          Chọn 2 hoặc 3 phiên bản để so giá và thông số. Có thể khoanh xe ngay ở trang từng mẫu.
        </p>
      )}
      {cars.length === 1 && (
        <p className="rounded-md border border-line bg-white p-4 text-[15px] text-muted-foreground">Thêm ít nhất 1 xe nữa để so.</p>
      )}
      {cars.length >= 2 && (
        <>
          <BudgetBar />
          <PriceAxis cars={cars} budget={budget} />
          <CompareTable cars={cars} budget={budget} />
        </>
      )}
    </div>
  );
}

function Picker({ all, exclude, onPick }: { all: VariantLite[]; exclude: string[]; onPick: (id: string) => void }) {
  const [modelId, setModelId] = useState("");
  const id = useId();
  const models = useMemo(() => {
    const seen = new Map<string, { label: string; brand: string }>();
    for (const v of all) if (!seen.has(v.modelId)) seen.set(v.modelId, { label: `${v.brand} ${v.model}`, brand: v.brand });
    return [...seen.entries()];
  }, [all]);
  const brands = [...new Set(models.map(([, m]) => m.brand))];
  const variants = all.filter((v) => v.modelId === modelId && !exclude.includes(v.id));

  const selectCls = "h-11 w-full rounded-md border border-line bg-white px-3 text-[15px]";
  return (
    <div className="space-y-2 rounded-md border-2 border-dashed border-line p-3">
      <label htmlFor={`${id}-m`} className="block text-[14px] font-medium">Thêm xe</label>
      <select id={`${id}-m`} className={selectCls} value={modelId} onChange={(e) => setModelId(e.target.value)}>
        <option value="">Chọn mẫu xe…</option>
        {brands.map((b) => (
          <optgroup key={b} label={b}>
            {models.filter(([, m]) => m.brand === b).map(([mid, m]) => <option key={mid} value={mid}>{m.label}</option>)}
          </optgroup>
        ))}
      </select>
      {modelId && (
        <select
          aria-label="Chọn phiên bản"
          className={selectCls}
          value=""
          onChange={(e) => { if (e.target.value) { onPick(e.target.value); setModelId(""); } }}
        >
          <option value="">Chọn phiên bản…</option>
          {variants.map((v) => <option key={v.id} value={v.id}>{v.variant} · {vnd(v.msrp)}</option>)}
        </select>
      )}
    </div>
  );
}

/** Các thanh giá trên cùng một trục (0 → giá lớn nhất), vạch ngân sách, phần vượt tô vàng. */
function PriceAxis({ cars, budget }: { cars: VariantLite[]; budget: number | null }) {
  const max = Math.max(...cars.map((c) => c.msrp ?? 0), budget ?? 0) * 1.05;
  const pct = (n: number) => `${(n / max) * 100}%`;
  return (
    <section aria-labelledby="truc-gia">
      <h2 id="truc-gia" className="mb-2 font-sign text-[17px] font-semibold">Giá niêm yết trên cùng một trục</h2>
      <div className="space-y-3 rounded-md border border-line bg-white p-3">
        {budget != null && (
          <p className="flex items-center gap-2 text-[13px] text-muted-foreground">
            <span className="inline-block h-3.5 w-0.5 bg-post" aria-hidden /> Vạch đỏ: ngân sách {vnd(budget)}
          </p>
        )}
        {cars.map((c) => {
          const price = c.msrp ?? 0;
          const within = budget != null ? Math.min(price, budget) : price;
          const over = budget != null ? Math.max(price - budget, 0) : 0;
          return (
            <div key={c.id}>
              <div className="flex justify-between text-[14px]">
                <span className="truncate font-medium">{c.model} {c.variant}</span>
                <span className="font-sign font-semibold">{vnd(c.msrp, { fixed: true })}</span>
              </div>
              <div className="relative mt-1 flex h-3 rounded-sm bg-line-soft">
                {budget != null && (
                  <span className="absolute -top-1 -bottom-1 z-10 w-0.5 -translate-x-1/2 bg-post" style={{ left: pct(budget) }} aria-hidden />
                )}
                <span className="h-full rounded-l-sm bg-sign" style={{ width: pct(within) }} />
                {over > 0 && (
                  <span
                    className="h-full bg-amber"
                    style={{ width: pct(over), backgroundImage: "repeating-linear-gradient(135deg, transparent 0 4px, rgb(0 0 0 / .18) 4px 6px)" }}
                    title={`Vượt ngân sách ${deltaTrieu(over)} triệu`}
                  />
                )}
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}

type Row = { label: string; values: (c: VariantLite) => React.ReactNode };

function CompareTable({ cars, budget }: { cars: VariantLite[]; budget: number | null }) {
  const cheapest = Math.min(...cars.map((c) => c.msrp ?? Infinity));
  const rows: Row[] = [
    {
      label: "Giá niêm yết",
      values: (c) => (
        <>
          <span className="font-sign text-lg font-semibold">{vnd(c.msrp, { fixed: true })}</span>
          {c.msrp != null && c.msrp > cheapest && (
            <span className="block text-[13px] text-muted-foreground">đắt hơn {deltaTrieu(c.msrp - cheapest).slice(1)} tr</span>
          )}
          {c.colorNote && <span className="mt-1 block text-[13px] leading-snug text-muted-foreground">Màu: {c.colorNote}</span>}
        </>
      ),
    },
    ...(budget != null
      ? [{
          label: "So với ngân sách",
          values: (c: VariantLite) =>
            c.msrp == null ? "—" : (
              <span className={cn("font-sign font-semibold", c.msrp > budget ? "text-amber-ink" : "text-sign-deep")}>
                {c.msrp > budget ? "Vượt " : "Còn "}{deltaTrieu(Math.abs(c.msrp - budget)).replace(/^[+−]/, "")} tr
              </span>
            ),
        }]
      : []),
    { label: "Lăn bánh", values: () => <span className="text-muted-foreground">Chưa tính</span> },
    { label: "Kiểu dáng", values: (c) => (c.body ? BODY_LABEL[c.body] ?? c.body : "—") },
    { label: "Phân khúc", values: (c) => (c.segment ? `Hạng ${c.segment}` : "—") },
    { label: "Số chỗ", values: (c) => c.seats ?? "—" },
    { label: "Nhiên liệu", values: (c) => (c.fuel ? FUEL_LABEL[c.fuel] : "—") },
    {
      label: "Ưu đãi",
      values: (c) =>
        c.promoFirst ? (
          <span className="text-[14px] leading-snug">
            {c.promoFirst}
            {c.promoCount > 1 && (
              <Link href={`${c.href}#uu-dai`} className="block text-sign underline">+{c.promoCount - 1} ưu đãi khác</Link>
            )}
            <span className="mt-1 block text-[12px] font-semibold text-amber-ink">Chưa xác minh thời hạn</span>
          </span>
        ) : (
          <span className="text-muted-foreground">Nguồn không ghi</span>
        ),
    },
  ];
  const unverified = cars.some((c) => !c.specsVerified);

  return (
    <section aria-labelledby="bang-so-sanh">
      <h2 id="bang-so-sanh" className="mb-2 font-sign text-[17px] font-semibold">So sánh chi tiết</h2>
      {cars.length === 2 ? <MirrorTable cars={cars} rows={rows} /> : <GridTable cars={cars} rows={rows} />}
      {unverified && <p className="mt-2 text-[13px] text-muted-foreground">Thông số chưa được xác minh với trang chính hãng.</p>}
    </section>
  );
}

/** 2 xe: đối xứng qua cột nhãn ở giữa. */
function MirrorTable({ cars: [a, b], rows }: { cars: VariantLite[]; rows: Row[] }) {
  return (
    <table className="w-full table-fixed border-separate border-spacing-0 overflow-hidden rounded-md border border-line bg-white text-[15px]">
      <thead>
        <tr className="bg-sign text-white">
          <th scope="col" className="px-3 py-2.5 text-right font-sign font-semibold">{a.model}<span className="block text-[13px] font-medium text-white">{a.variant}</span></th>
          <th scope="col" className="w-[7.5rem] px-1 text-center text-[12px] font-medium text-white uppercase">vs</th>
          <th scope="col" className="px-3 py-2.5 text-left font-sign font-semibold">{b.model}<span className="block text-[13px] font-medium text-white">{b.variant}</span></th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.label} className="[&>*]:border-t [&>*]:border-line-soft">
            <td className="px-3 py-2.5 text-right">{r.values(a)}</td>
            <th scope="row" className="bg-ground px-1 py-2.5 text-center text-[13px] font-medium text-muted-foreground">{r.label}</th>
            <td className="px-3 py-2.5 text-left">{r.values(b)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** 3 xe: cột nhãn trái cố định, cuộn ngang khi hẹp. */
function GridTable({ cars, rows }: { cars: VariantLite[]; rows: Row[] }) {
  return (
    <div className="overflow-x-auto rounded-md border border-line bg-white">
      <table className="w-full min-w-[34rem] border-separate border-spacing-0 text-[15px]">
        <thead>
          <tr className="bg-sign text-white">
            <th scope="col" className="sticky left-0 w-28 bg-sign px-3 py-2.5 text-left text-[12px] font-medium text-white uppercase">Xe</th>
            {cars.map((c) => (
              <th key={c.id} scope="col" className="px-3 py-2.5 text-right font-sign font-semibold">
                {c.model}<span className="block text-[13px] font-medium text-white">{c.variant}</span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.label} className="[&>*]:border-t [&>*]:border-line-soft">
              <th scope="row" className="sticky left-0 bg-ground px-3 py-2.5 text-left text-[13px] font-medium text-muted-foreground">{r.label}</th>
              {cars.map((c) => <td key={c.id} className="px-3 py-2.5 text-right">{r.values(c)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
