import Link from "next/link";

import { ModelList } from "@/components/model-list";
import { getBrands, getGeneratedAt, getModels } from "@/lib/data";
import { dateTimeVN, sourceHost } from "@/lib/format";

export default function Home() {
  const models = getModels();
  const brands = getBrands();
  return (
    <main id="noi-dung" className="flex-1">
      <section className="sign-edge bg-sign text-white">
        <div className="mx-auto max-w-5xl px-4 pt-4 pb-5">
          <h1 className="font-sign text-[2.25rem] leading-tight font-bold">Giá xe ô tô</h1>
          <p className="mt-1 text-[15px] text-white">
            {models.length} mẫu xe của {brands.length} hãng, giá niêm yết theo từng phiên bản.
          </p>
          <p className="mt-3 text-[13px] text-white">
            Giá tham khảo · Cập nhật {dateTimeVN(getGeneratedAt())} · nguồn {sourceHost(models[0].source)}
          </p>
        </div>
      </section>
      <div className="mx-auto max-w-5xl space-y-6 px-4 py-5">
        {brands.map((b) => (
          <section key={b.id} aria-labelledby={`b-${b.id}`}>
            <h2 id={`b-${b.id}`} className="mb-2 font-sign text-xl font-bold">
              <Link href={`/gia-xe/${b.id}/`} className="hover:underline">{b.name}</Link>
            </h2>
            <ModelList models={b.models} />
          </section>
        ))}
      </div>
    </main>
  );
}
