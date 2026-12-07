import { sourceHost } from "@/lib/format";
import type { Variant } from "@/lib/types";

/** Ưu đãi: văn bản gốc từ nguồn, gộp theo nhóm phiên bản có cùng nội dung. */
export function PromoBlock({ variants }: { variants: Variant[] }) {
  const groups = new Map<string, { lines: string[]; names: string[]; source: string }>();
  for (const v of variants) {
    if (!v.promo_raw.length) continue;
    const key = v.promo_raw.join("\n");
    const g = groups.get(key) ?? { lines: v.promo_raw, names: [], source: v.sources[0] };
    g.names.push(v.variant);
    groups.set(key, g);
  }

  return (
    <section aria-labelledby="uu-dai">
      <h2 id="uu-dai" className="mb-2 font-sign text-[17px] font-semibold">Ưu đãi</h2>
      {groups.size === 0 ? (
        <p className="rounded-md border border-line bg-white p-3 text-[15px] text-muted-foreground">
          Nguồn chưa ghi ưu đãi nào cho mẫu này.
        </p>
      ) : (
        <div className="space-y-3">
          {[...groups.values()].map((g) => (
            <div key={g.names.join()} className="rounded-md border border-line bg-white p-3">
              {groups.size > 1 && <p className="mb-1.5 text-[13px] font-semibold text-sign">{g.names.join(", ")}</p>}
              <ul className="space-y-1 text-[15px] leading-relaxed">
                {g.lines.map((l, i) => (
                  <li key={i} className={l.startsWith("+") ? "pl-4 text-muted-foreground" : undefined}>
                    {l.replace(/^[-+]\s*/, "")}
                  </li>
                ))}
              </ul>
              <p className="mt-2 inline-block rounded-sm border border-amber bg-amber/15 px-1.5 py-0.5 text-[12px] font-semibold text-amber-ink">
                Chưa xác minh thời hạn
              </p>
              <span className="ml-2 text-[12px] text-muted-foreground">nguồn {sourceHost(g.source)}</span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
