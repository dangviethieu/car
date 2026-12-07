import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { ComparePair } from "@/components/compare-pair";
import { getModelById, getPairs, toLite } from "@/lib/data";
import { dateTimeVN, vndRange } from "@/lib/format";

export const dynamicParams = false;

type Params = { cap: string };

export function generateStaticParams(): Params[] {
  return getPairs().map((p) => ({ cap: p.slug }));
}

function resolve(cap: string) {
  const pair = getPairs().find((p) => p.slug === cap);
  if (!pair) return null;
  const a = getModelById(pair.a)!;
  const b = getModelById(pair.b)!;
  return { a, b };
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const r = resolve((await params).cap);
  if (!r) return {};
  const { a, b } = r;
  return {
    title: `So sánh ${a.brand} ${a.name} và ${b.brand} ${b.name}`,
    description: `${a.brand} ${a.name} (${vndRange(a.minPrice, a.maxPrice)}) và ${b.brand} ${b.name} (${vndRange(b.minPrice, b.maxPrice)}): giá từng phiên bản trên cùng một trục, thông số cơ bản, ưu đãi.`,
  };
}

export default async function PairPage({ params }: { params: Promise<Params> }) {
  const r = resolve((await params).cap);
  if (!r) notFound();
  const { a, b } = r;
  const fetched = [a.fetchedAt, b.fetchedAt].sort().at(-1)!;
  return (
    <main id="noi-dung" className="flex-1">
      <section className="sign-edge bg-sign text-white">
        <div className="mx-auto max-w-5xl px-4 pt-3 pb-5">
          <nav aria-label="Vị trí" className="text-[13px] text-white">
            <Link href="/" className="hover:underline">Giá xe</Link>
            <span aria-hidden> › </span>
            <Link href="/so-sanh/" className="hover:underline">So sánh</Link>
          </nav>
          <h1 className="mt-2 font-sign text-[2.25rem] leading-[1.05] font-bold text-balance">
            {a.brand} {a.name} <span className="font-semibold text-white">hay</span> {b.brand} {b.name}
          </h1>
          <p className="mt-2 text-[13px] text-white">Giá tham khảo · Cập nhật {dateTimeVN(fetched)}</p>
        </div>
      </section>
      <div className="mx-auto max-w-5xl px-4 py-5">
        <ComparePair all={toLite()} initial={[a.variants[0].id, b.variants[0].id]} />
        <p className="mt-6 text-[15px]">
          Xem đủ phiên bản:{" "}
          <Link className="font-semibold text-sign underline" href={`/gia-xe/${a.brandId}/${a.slug}/`}>{a.brand} {a.name}</Link>
          {" · "}
          <Link className="font-semibold text-sign underline" href={`/gia-xe/${b.brandId}/${b.slug}/`}>{b.brand} {b.name}</Link>
        </p>
      </div>
    </main>
  );
}
