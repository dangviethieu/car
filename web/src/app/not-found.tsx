import type { Metadata } from "next";
import Link from "next/link";

import { ModelList } from "@/components/model-list";
import { getBrands } from "@/lib/data";

export const metadata: Metadata = {
  title: "Không tìm thấy trang",
  robots: { index: false },
};

export default function NotFound() {
  const brands = getBrands();
  return (
    <main id="noi-dung" className="flex-1">
      <section className="sign-edge bg-sign text-white">
        <div className="mx-auto max-w-5xl px-4 pt-4 pb-5">
          <h1 className="font-sign text-[2.25rem] leading-tight font-bold">Không có trang này</h1>
          <p className="mt-1 text-[15px] text-white">
            Đường dẫn có thể đã gõ sai, hoặc mẫu xe không còn bán. Chọn hãng hoặc mẫu xe bên dưới.
          </p>
        </div>
      </section>
      <div className="mx-auto max-w-5xl space-y-6 px-4 py-5">
        {brands.map((b) => (
          <section key={b.id} aria-labelledby={`nf-${b.id}`}>
            <h2 id={`nf-${b.id}`} className="mb-2 font-sign text-xl font-bold">
              <Link href={`/gia-xe/${b.id}/`} className="hover:underline">{b.name}</Link>
            </h2>
            <ModelList models={b.models} />
          </section>
        ))}
      </div>
    </main>
  );
}
