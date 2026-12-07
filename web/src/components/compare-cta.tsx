"use client";

import Link from "next/link";

import { useShortlist } from "@/lib/store";

/** Nút cố định đáy màn hình: sang so sánh với xe đã khoanh, hoặc gợi ý khoanh. */
export function CompareCta({ fallbackIds }: { fallbackIds: string[] }) {
  const { list } = useShortlist();
  const ids = list.length >= 2 ? list : fallbackIds;
  const label = list.length >= 2 ? `So sánh ${list.length} xe đã khoanh` : "So sánh với xe cùng tầm giá";
  return (
    <div className="sticky bottom-0 z-10 border-t border-line bg-ground/95 px-4 py-3 backdrop-blur-sm">
      <Link
        href={`/so-sanh/?v=${ids.join(",")}`}
        className="mx-auto flex h-12 max-w-5xl items-center justify-center rounded-md bg-sign font-sign text-lg font-semibold text-white hover:bg-sign-deep"
      >
        {label}
      </Link>
    </div>
  );
}
