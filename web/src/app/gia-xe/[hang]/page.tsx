import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { BudgetBar } from "@/components/budget-bar";
import { CompareCta } from "@/components/compare-cta";
import { VariantList } from "@/components/variant-list";
import { getBrand, getBrands } from "@/lib/data";
import { dateTimeVN, segmentLabel, sourceHost, vnd } from "@/lib/format";

export const dynamicParams = false;

type Params = { hang: string };

export function generateStaticParams(): Params[] {
  return getBrands().map((b) => ({ hang: b.id }));
}

function latest(isos: string[]): string {
  return isos.sort().at(-1)!;
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const { hang } = await params;
  const b = getBrand(hang);
  if (!b) return {};
  const d = new Date(latest(b.models.map((m) => m.fetchedAt)));
  const n = b.models.reduce((s, m) => s + m.variants.length, 0);
  const min = Math.min(...b.models.map((m) => m.minPrice));
  return {
    title: `Bảng giá xe ${b.name} tháng ${d.getMonth() + 1}/${d.getFullYear()}`,
    description: `${b.models.length} mẫu, ${n} phiên bản ${b.name}, giá niêm yết từ ${vnd(min)}. Ghi rõ nguồn và thời điểm cập nhật.`,
    alternates: { canonical: `/gia-xe/${b.id}/` },
  };
}

/** Bảng giá hãng: mọi phiên bản của mọi mẫu, khoanh được để so sánh. */
export default async function BrandPage({ params }: { params: Promise<Params> }) {
  const { hang } = await params;
  const brand = getBrand(hang);
  if (!brand) notFound();
  const variantCount = brand.models.reduce((s, m) => s + m.variants.length, 0);
  const source = brand.models[0].source;

  return (
    <>
      <main id="noi-dung" className="flex-1">
        <section className="sign-edge bg-sign text-white" aria-labelledby="brand-title">
          <div className="mx-auto max-w-5xl px-4 pt-3 pb-5">
            <nav aria-label="Vị trí" className="text-[13px] text-white">
              <Link href="/" className="hover:text-white hover:underline">Giá xe</Link>
              <span aria-hidden> › </span>
              <span>{brand.name}</span>
            </nav>
            <h1 id="brand-title" className="mt-2 font-sign text-[2.5rem] leading-[1.02] font-bold tracking-[-0.01em] text-balance">
              Bảng giá xe {brand.name}
            </h1>
            <p className="mt-1 text-[15px] text-white">
              {brand.models.length} mẫu, {variantCount} phiên bản, giá niêm yết.
            </p>
            <p className="mt-3 text-[13px] text-white">
              Giá tham khảo · Cập nhật {dateTimeVN(latest(brand.models.map((m) => m.fetchedAt)))} ·{" "}
              <a href={source} rel="nofollow noopener" target="_blank" className="underline hover:text-white">
                {sourceHost(source)}
              </a>
            </p>
          </div>
        </section>
        <div className="mx-auto grid max-w-5xl items-start gap-6 px-4 py-5 md:grid-cols-2 md:gap-x-8">
          <div className="md:col-span-2">
            <BudgetBar />
          </div>
          {brand.models.map((m) => (
            <section key={m.id} aria-labelledby={`m-${m.id}`}>
              <div className="mb-2 flex items-baseline gap-3">
                <h2 id={`m-${m.id}`} className="flex-1 font-sign text-xl font-bold">
                  <Link href={`/gia-xe/${m.brandId}/${m.slug}/`} className="hover:underline">
                    {m.brand} {m.name}
                  </Link>
                </h2>
                <span className="text-[13px] text-muted-foreground">{segmentLabel(m.body, m.segment) ?? "Chưa phân loại"}</span>
              </div>
              <VariantList variants={m.variants} />
              <Link
                href={`/gia-xe/${m.brandId}/${m.slug}/`}
                className="inline-flex min-h-11 items-center text-[13px] font-medium text-sign underline-offset-2 hover:underline"
              >
                Ưu đãi, thông số, xe cùng phân khúc của {m.name}
              </Link>
            </section>
          ))}
        </div>
      </main>
      <CompareCta />
    </>
  );
}
