"use client";

import Link from "next/link";

import { useShortlist } from "@/lib/store";

export function ShortlistLink() {
  const { list } = useShortlist();
  const href = list.length ? `/so-sanh/?v=${list.join(",")}` : "/so-sanh/";
  return (
    <Link href={href} className="ml-auto flex items-center gap-2 opacity-85 hover:opacity-100">
      So sánh
      {list.length > 0 && (
        <span className="grid size-5 place-items-center rounded-full bg-white font-sign text-sm font-bold text-sign-deep">
          {list.length}
        </span>
      )}
    </Link>
  );
}
