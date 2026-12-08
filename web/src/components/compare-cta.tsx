"use client";

import Link from "next/link";

import { useShortlist } from "@/lib/store";

/**
 * Nút cố định đáy màn hình: sang so sánh với xe đã khoanh, hoặc với xe cùng tầm giá
 * (fallbackIds). Không có fallbackIds thì chỉ hiện khi đã khoanh từ 2 xe.
 */
export function CompareCta({ fallbackIds }: { fallbackIds?: string[] }) {
  const { list } = useShortlist();
  if (list.length < 2 && !fallbackIds?.length) return null;
  const ids = list.length >= 2 ? list : fallbackIds!;
  const label = list.length >= 2 ? `So sánh ${list.length} xe đã khoanh` : "So sánh với xe cùng tầm giá";
  return (
    <div className="sticky bottom-0 z-10 border-t border-line bg-ground/95 py-3 backdrop-blur-sm">
      <div className="mx-auto max-w-5xl px-4">
      <Link
        href={`/so-sanh/?v=${ids.join(",")}`}
        className="flex h-12 items-center justify-center rounded-md bg-sign font-sign text-lg font-semibold text-white hover:bg-sign-deep"
      >
        {label}
      </Link>
      </div>
    </div>
  );
}
