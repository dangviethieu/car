import { Check, Minus } from "lucide-react";

import { dateTimeVN, sourceHost } from "@/lib/format";
import { adasCounts, dimensions, formatValue, highlights, SAFETY_GROUPS } from "@/lib/specs";
import type { Fuel, SpecSheet } from "@/lib/types";
import { cn } from "@/lib/utils";

function SourceNote({ sheet }: { sheet: SpecSheet }) {
  return (
    <p className="mt-2 text-[13px] text-muted-foreground">
      {!sheet.verified && "Thông số chưa được xác minh với trang chính hãng. "}
      Cập nhật {dateTimeVN(sheet.fetched_at)} ·{" "}
      <a href={sheet.source_url} rel="nofollow noopener" target="_blank" className="underline hover:text-sign">
        {sourceHost(sheet.source_url)}
      </a>
    </p>
  );
}

/** Điểm nổi bật: các con số lớn đọc trong một cái liếc, như cột số trên biển chỉ dẫn. */
export function SpecHighlights({ sheet, fuels }: { sheet: SpecSheet; fuels: Fuel[] }) {
  const figures = highlights(sheet, fuels);
  const adas = adasCounts(sheet);
  const dims = dimensions(sheet);
  const adasMax = Math.max(0, ...adas.have);
  const adasMin = Math.min(...adas.have);
  if (!figures.length && !adasMax) return null;

  return (
    <section aria-labelledby="noi-bat">
      <h2 id="noi-bat" className="mb-2 font-sign text-[17px] font-semibold">Điểm nổi bật</h2>
      <dl className="grid grid-cols-2 overflow-hidden rounded-md border border-line bg-white sm:grid-cols-3">
        {figures.map((f) => (
          <div key={f.key} className="px-3 py-2.5 outline outline-line-soft">
            <dt className="text-[13px] text-muted-foreground">{f.label}</dt>
            <dd>
              <span className="font-sign text-[1.375rem] leading-tight font-semibold">{f.text}</span>
              {f.unit && <span className="ml-1 text-[13px] text-muted-foreground">{f.unit}</span>}
              {f.perColumn && <span className="block text-[12px] leading-snug text-muted-foreground">{f.perColumn}</span>}
            </dd>
          </div>
        ))}
        {adasMax > 0 && (
          <div className="px-3 py-2.5 outline outline-line-soft">
            <dt className="text-[13px] text-muted-foreground">Hỗ trợ lái an toàn</dt>
            <dd>
              <span className="font-sign text-[1.375rem] leading-tight font-semibold">
                {adasMin === adasMax ? adasMax : `${adasMin} – ${adasMax}`}
              </span>
              {/* Không ghi "/ tổng": nguồn không liệt kê đủ, thiếu dòng không có nghĩa là xe không có. */}
              <span className="ml-1 text-[13px] text-muted-foreground">tính năng</span>
              <a href="#an-toan" className="block text-[12px] text-sign underline">Xem chi tiết</a>
            </dd>
          </div>
        )}
      </dl>
      {dims && <p className="mt-2 text-[13px] text-muted-foreground">Dài × rộng × cao: {dims}</p>}
    </section>
  );
}

function Mark({ value }: { value: boolean | null }) {
  if (value === true)
    return (
      <span className="inline-flex size-6 items-center justify-center rounded-full bg-sign text-white">
        <Check className="size-4" strokeWidth={3} aria-hidden />
        <span className="sr-only">Có</span>
      </span>
    );
  if (value === false)
    return (
      <span className="inline-flex size-6 items-center justify-center text-muted-foreground">
        <Minus className="size-4" aria-hidden />
        <span className="sr-only">Không</span>
      </span>
    );
  return <span className="text-[12px] text-muted-foreground">Không rõ</span>;
}

/** Lưới tính năng an toàn theo nhóm; mỗi phiên bản một cột. */
export function SafetyFeatures({ sheet }: { sheet: SpecSheet }) {
  const byKey = new Map(sheet.safety.map((s) => [s.key, s]));
  const groups = SAFETY_GROUPS.map((g) => ({ ...g, items: g.keys.flatMap((k) => byKey.get(k) ?? []) })).filter(
    (g) => g.items.length,
  );
  const airbags = sheet.key_specs.find((s) => s.key === "airbags");
  if (!groups.length) return null;
  const cols = sheet.columns;
  const multi = cols.length > 1;

  return (
    <section aria-labelledby="an-toan" className="scroll-mt-4">
      <h2 id="an-toan" className="mb-2 font-sign text-[17px] font-semibold">Tính năng an toàn</h2>
      <div className="overflow-x-auto rounded-md border border-line bg-white">
        <table className="w-full text-[15px]">
          <caption className="sr-only">Tính năng an toàn theo phiên bản</caption>
          {multi && (
            <thead>
              <tr className="bg-sign text-white">
                <th scope="col" className="sticky left-0 min-w-40 bg-sign px-3 py-2 text-left text-[13px] font-medium">Tính năng</th>
                {cols.map((c) => (
                  <th key={c.name} scope="col" className="min-w-20 px-2 py-2 text-center font-sign text-[15px] leading-tight font-semibold">
                    {c.name}
                  </th>
                ))}
              </tr>
            </thead>
          )}
          {airbags && (
            <tbody>
              <tr>
                <th scope="row" className="sticky left-0 bg-white px-3 py-2.5 text-left font-normal">Túi khí</th>
                {airbags.values.map((v, i) => (
                  <td key={i} className="px-2 py-2.5 text-center font-sign text-[17px] font-semibold">
                    {formatValue(v)}
                  </td>
                ))}
              </tr>
            </tbody>
          )}
          {groups.map((g) => (
            <tbody key={g.title}>
              <tr>
                <th
                  scope="colgroup"
                  colSpan={cols.length + 1}
                  className="border-t border-line bg-ground px-3 py-1.5 text-left text-[13px] font-semibold"
                >
                  {g.title}
                </th>
              </tr>
              {g.items.map((s) => {
                const same = !multi || s.values.every((v) => v === s.values[0]);
                return (
                  <tr key={s.key} className="border-t border-line-soft">
                    <th scope="row" className={cn("sticky left-0 min-w-40 bg-white px-3 py-2 text-left font-normal", same && s.values[0] === false && "text-muted-foreground")}>
                      {s.label}
                    </th>
                    {s.values.map((v, i) => (
                      <td key={i} className="px-2 py-2 text-center">
                        <Mark value={typeof v === "boolean" ? v : null} />
                      </td>
                    ))}
                  </tr>
                );
              })}
            </tbody>
          ))}
        </table>
      </div>
      <SourceNote sheet={sheet} />
    </section>
  );
}

/** Bảng thông số đầy đủ, nguyên văn nguồn, mỗi nhóm thu gọn được. */
export function SpecTable({ sheet }: { sheet: SpecSheet }) {
  const cols = sheet.columns;
  return (
    <section aria-labelledby="thong-so-day-du">
      <h2 id="thong-so-day-du" className="mb-2 font-sign text-[17px] font-semibold">Thông số kỹ thuật</h2>
      <div className="divide-y divide-line overflow-hidden rounded-md border border-line bg-white">
        {sheet.sections.map((sec, idx) => (
          <details key={sec.title} open={idx === 0} className="group">
            <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between px-3 py-2 font-medium hover:bg-accent [&::-webkit-details-marker]:hidden">
              {sec.title}
              <span className="text-[13px] text-muted-foreground">
                {sec.rows.length} mục <span aria-hidden className="inline-block transition-transform group-open:rotate-90 motion-reduce:transition-none">›</span>
              </span>
            </summary>
            <div className="overflow-x-auto">
              <table className="w-full text-[15px]">
                <caption className="sr-only">{sec.title}</caption>
                {cols.length > 1 && (
                  <thead>
                    <tr className="border-t border-line-soft bg-ground text-[13px]">
                      <th scope="col" className="sticky left-0 min-w-40 bg-ground px-3 py-1.5 text-left font-medium">Hạng mục</th>
                      {cols.map((c) => (
                        <th key={c.name} scope="col" className="min-w-24 px-3 py-1.5 text-right leading-tight font-semibold">{c.name}</th>
                      ))}
                    </tr>
                  </thead>
                )}
                <tbody>
                  {sec.rows.map((r, i) => {
                    const same = r.values.every((v) => v === r.values[0]);
                    return (
                      <tr key={i} className="border-t border-line-soft align-top">
                        <th scope="row" className="sticky left-0 min-w-40 bg-white px-3 py-2 text-left text-[13px] font-medium text-muted-foreground">{r.label}</th>
                        {same ? (
                          <td colSpan={cols.length} className={cn("px-3 py-2", cols.length > 3 ? "text-left" : "text-right")}>{r.values[0] ?? "Không rõ"}</td>
                        ) : (
                          r.values.map((v, j) => (
                            <td key={j} className="px-3 py-2 text-right">{v ?? "Không rõ"}</td>
                          ))
                        )}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </details>
        ))}
      </div>
      {sheet.note && <p className="mt-2 text-[13px] text-muted-foreground">Ghi chú: {sheet.note}</p>}
      <SourceNote sheet={sheet} />
    </section>
  );
}
