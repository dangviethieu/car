import Link from "next/link";

import { SITE_NAME } from "@/lib/site";

import { ShortlistLink } from "./shortlist-link";

export function SiteHeader() {
  return (
    <header className="bg-sign-deep text-white">
      <nav aria-label="Chính" className="mx-auto flex h-11 max-w-5xl items-center gap-5 px-4 text-[15px]">
        <Link href="/" className="flex h-11 items-center font-sign text-lg font-bold tracking-tight">
          {SITE_NAME}
        </Link>
        <Link href="/" className="flex h-11 items-center hover:underline">
          Mẫu xe
        </Link>
        <ShortlistLink />
      </nav>
    </header>
  );
}
