"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useEffect } from "react";

import { MAX_COMPARE } from "@/lib/site";
import { useShortlist } from "@/lib/store";
import type { VariantLite } from "@/lib/types";

import { CompareView } from "./compare-view";

/** /so-sanh: lựa chọn nằm trên URL (?v=a,b,c) để chia sẻ được, đồng bộ với danh sách đã khoanh. */
export function CompareTool({ all }: { all: VariantLite[] }) {
  const params = useSearchParams();
  const router = useRouter();
  const shortlist = useShortlist();
  const known = new Set(all.map((v) => v.id));
  const fromUrl = (params.get("v") ?? "").split(",").filter((id) => known.has(id)).slice(0, MAX_COMPARE);
  const ids = params.has("v") ? fromUrl : shortlist.list.filter((id) => known.has(id));
  const key = ids.join(",");

  useEffect(() => {
    if (key !== shortlist.list.join(",")) shortlist.setAll(key ? key.split(",") : []);
    // chỉ đồng bộ khi lựa chọn đổi
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  const update = (next: string[]) => {
    shortlist.setAll(next);
    router.replace(next.length ? `?v=${next.join(",")}` : "?", { scroll: false });
  };

  return <CompareView all={all} ids={ids} onChange={update} />;
}
