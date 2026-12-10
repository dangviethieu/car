import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { BudgetBar } from "@/components/budget-bar";
import { CompareCta } from "@/components/compare-cta";
import { ModelSign } from "@/components/model-sign";
import { PromoBlock } from "@/components/promo-block";
import { ProvinceSigns } from "@/components/province-signs";
import { Rivals } from "@/components/rivals";
import { SafetyFeatures, SpecHighlights, SpecTable } from "@/components/spec-details";
import { VariantList } from "@/components/variant-list";
import { getModel, getModels, getRivals, getSpecSheet } from "@/lib/data";
import { BODY_LABEL, FUEL_LABEL, vnd } from "@/lib/format";

export const dynamicParams = false;

type Params = { hang: string; mau: string };

export function generateStaticParams(): Params[] {
  return getModels().map((m) => ({ hang: m.brandId, mau: m.slug }));
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const { hang, mau } = await params;
  const m = getModel(hang, mau);
  if (!m) return {};
  const d = new Date(m.fetchedAt);
  const month = `${d.getMonth() + 1}/${d.getFullYear()}`;
  return {
    title: `Giá xe ${m.brand} ${m.name} tháng ${month}`,
    description: `${m.brand} ${m.name}: ${m.variants.length} phiên bản, giá niêm yết từ ${vnd(m.minPrice)}. Ưu đãi, so sánh xe cùng phân khúc. Ghi rõ nguồn và thời điểm cập nhật.`,
    alternates: { canonical: `/gia-xe/${m.brandId}/${m.slug}/` },
  };
}

export default async function ModelPage({ params }: { params: Promise<Params> }) {
  const { hang, mau } = await params;
  const model = getModel(hang, mau);
  if (!model) notFound();
  const rivals = getRivals(model);
  const sheet = getSpecSheet(model.id);
  const fallback = [model.variants[0].id, ...rivals.slice(0, 2).map((r) => r.variants[0].id)];

  const specRows: [string, string][] = [
    [
      "Kiểu dáng",
      [...new Set(model.variants.map((v) => v.body).filter((b): b is string => b != null))]
        .map((b) => BODY_LABEL[b] ?? b)
        .join(" / ") || "Chưa có",
    ],
    ["Phân khúc", model.segment ? `Hạng ${model.segment}` : "Không xếp hạng"],
    ["Số chỗ", [...new Set(model.variants.map((v) => v.seats).filter(Boolean))].join(" / ") || "Chưa có"],
    ["Nhiên liệu", model.fuels.map((f) => FUEL_LABEL[f]).join(" / ") || "Chưa có"],
  ];

  return (
    <>
      <main id="noi-dung" className="flex-1">
        <ModelSign model={model} />
        <div className="mx-auto grid max-w-5xl gap-6 px-4 py-5 md:grid-cols-[minmax(0,1fr)_minmax(0,22rem)] md:gap-8">
          <div className="space-y-6">
            <BudgetBar />
            <div className="md:hidden">
              <ProvinceSigns idPrefix="lb-m" />
            </div>
            <section aria-labelledby="phien-ban">
              <h2 id="phien-ban" className="mb-2 font-sign text-[17px] font-semibold">
                {model.variants.length} phiên bản · giá niêm yết
              </h2>
              <VariantList variants={model.variants} />
              <p className="mt-2 text-[13px] text-muted-foreground">Bấm dấu + để khoanh tối đa 3 xe rồi so sánh.</p>
            </section>
            {sheet && <SpecHighlights sheet={sheet} fuels={model.fuels} />}
            <PromoBlock variants={model.variants} />
            {sheet && <SafetyFeatures sheet={sheet} />}
            {sheet && <SpecTable sheet={sheet} />}
          </div>
          <div className="space-y-6">
            <div className="hidden md:block">
              <ProvinceSigns idPrefix="lb-d" />
            </div>
            <section aria-labelledby="thong-so">
              <h2 id="thong-so" className="mb-2 font-sign text-[17px] font-semibold">Thông số cơ bản</h2>
              <dl className="divide-y divide-line-soft rounded-md border border-line bg-white text-[15px]">
                {specRows.map(([k, v]) => (
                  <div key={k} className="flex justify-between gap-4 px-3 py-2.5">
                    <dt className="text-muted-foreground">{k}</dt>
                    <dd className="text-right font-medium">{v}</dd>
                  </div>
                ))}
              </dl>
              {!model.specsVerified && (
                <p className="mt-2 text-[13px] text-muted-foreground">Thông số chưa được xác minh với trang chính hãng.</p>
              )}
            </section>
            <Rivals model={model} rivals={rivals} />
          </div>
        </div>
      </main>
      <CompareCta fallbackIds={fallback} />
    </>
  );
}
