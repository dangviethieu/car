import Link from "next/link";

import { getGeneratedAt, getModels } from "@/lib/data";
import { dateTimeVN, segmentLabel, vndRange } from "@/lib/format";

export default function Home() {
  const models = getModels();
  const brands = [...new Set(models.map((m) => m.brand))];
  return (
    <main id="noi-dung" className="flex-1">
      <section className="sign-edge bg-sign text-white">
        <div className="mx-auto max-w-5xl px-4 pt-4 pb-5">
          <h1 className="font-sign text-[2.25rem] leading-tight font-bold">Giá xe ô tô</h1>
          <p className="mt-1 text-[15px] text-white">
            {models.length} mẫu xe, giá niêm yết theo từng phiên bản. Cập nhật {dateTimeVN(getGeneratedAt())}.
          </p>
        </div>
      </section>
      <div className="mx-auto max-w-5xl space-y-6 px-4 py-5">
        {brands.map((brand) => (
          <section key={brand} aria-labelledby={`b-${brand}`}>
            <h2 id={`b-${brand}`} className="mb-2 font-sign text-xl font-bold">{brand}</h2>
            <ul className="grid divide-y divide-line-soft overflow-hidden rounded-md border border-line bg-white sm:grid-cols-2 sm:divide-y-0">
              {models.filter((m) => m.brand === brand).map((m) => (
                <li key={m.id} className="sm:border-b sm:border-line-soft sm:odd:border-r">
                  <Link href={`/gia-xe/${m.brandId}/${m.slug}/`} className="flex items-baseline gap-3 px-3 py-3 hover:bg-accent">
                    <span className="flex-1">
                      <span className="block font-semibold">{m.name}</span>
                      <span className="block text-[13px] text-muted-foreground">{segmentLabel(m.body, m.segment) ?? "Chưa phân loại"}</span>
                    </span>
                    <span className="font-sign text-[17px] font-semibold whitespace-nowrap">{vndRange(m.minPrice, m.maxPrice)}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </main>
  );
}
