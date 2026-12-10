import Link from "next/link";

import { BodyPictogram } from "./body-pictogram";
import { dateTimeVN, FUEL_LABEL, segmentLabel, sourceHost, vndRange } from "@/lib/format";
import type { CarModel } from "@/lib/types";

/** Dải biển xanh đầu trang mẫu xe: tên, khoảng giá, thuộc tính, nguồn. */
export function ModelSign({ model }: { model: CarModel }) {
  const facts = [
    segmentLabel(model.body, model.segment),
    model.seats ? `${model.seats} chỗ` : null,
    model.fuels.map((f) => FUEL_LABEL[f]).join(" / ") || null,
  ].filter(Boolean);

  return (
    <section className="sign-edge bg-sign text-white" aria-labelledby="model-title">
      <div className="mx-auto max-w-5xl px-4 pt-3 pb-5">
        <nav aria-label="Vị trí" className="text-[13px] text-white">
          <Link href="/" className="hover:text-white hover:underline">Giá xe</Link>
          <span aria-hidden> › </span>
          <Link href={`/gia-xe/${model.brandId}/`} className="hover:text-white hover:underline">{model.brand}</Link>
        </nav>
        <div className="mt-2 flex items-end justify-between gap-4">
          <h1 id="model-title" className="font-sign text-[2.5rem] leading-[1.02] font-bold tracking-[-0.01em] text-balance">
            {model.brand} {model.name}
          </h1>
          <BodyPictogram body={model.body} className="h-10 w-auto shrink-0 text-white sm:h-14" />
        </div>
        <p className="mt-1 font-sign text-[1.375rem] font-semibold">{vndRange(model.minPrice, model.maxPrice)}</p>
        {facts.length > 0 && (
          <p className="mt-1 text-[15px] text-white">
            {facts.join(" · ")}
            {!model.specsVerified && <span className="text-white"> (thông số chưa xác minh)</span>}
          </p>
        )}
        <p className="mt-3 text-[13px] text-white">
          Giá tham khảo · Cập nhật {dateTimeVN(model.fetchedAt)} ·{" "}
          <a href={model.source} rel="nofollow noopener" target="_blank" className="underline hover:text-white">
            {sourceHost(model.source)}
          </a>
        </p>
      </div>
    </section>
  );
}
