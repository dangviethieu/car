import Link from "next/link";

import { segmentLabel, vndRange } from "@/lib/format";
import type { CarModel } from "@/lib/types";

export function Rivals({ model, rivals }: { model: CarModel; rivals: CarModel[] }) {
  if (!rivals.length) return null;
  const seg = segmentLabel(model.body, model.segment);
  return (
    <section aria-labelledby="doi-thu">
      <h2 id="doi-thu" className="mb-2 font-sign text-[17px] font-semibold">
        {seg ? `Cùng phân khúc: ${seg}` : "Xe cùng kiểu dáng"}
      </h2>
      <ul className="divide-y divide-line-soft rounded-md border border-line bg-white">
        {rivals.map((r) => (
          <li key={r.id}>
            <Link
              href={`/gia-xe/${r.brandId}/${r.slug}/`}
              className="flex items-center gap-3 px-3 py-3 hover:bg-accent focus-visible:bg-accent"
            >
              <span className="flex-1 text-base font-semibold">{r.brand} {r.name}</span>
              <span className="font-sign text-[17px] font-semibold whitespace-nowrap">{vndRange(r.minPrice, r.maxPrice)}</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
