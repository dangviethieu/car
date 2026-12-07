import type { Metadata } from "next";
import { Suspense } from "react";

import { CompareTool } from "@/components/compare-tool";
import { getGeneratedAt, toLite } from "@/lib/data";
import { dateTimeVN } from "@/lib/format";

// Công cụ tự chọn: không cho index (CLAUDE.md mục 10.2, chỉ trang cặp soạn sẵn mới index).
export const metadata: Metadata = {
  title: "So sánh xe",
  robots: { index: false, follow: true },
};

export default function ComparePage() {
  return (
    <main id="noi-dung" className="flex-1">
      <section className="sign-edge bg-sign text-white">
        <div className="mx-auto max-w-5xl px-4 pt-3 pb-5">
          <h1 className="font-sign text-[2.25rem] leading-tight font-bold">So sánh xe</h1>
          <p className="mt-1 text-[15px] text-white">Tối đa 3 phiên bản, giá niêm yết cùng một trục.</p>
          <p className="mt-2 text-[13px] text-white">Giá tham khảo · Cập nhật {dateTimeVN(getGeneratedAt())}</p>
        </div>
      </section>
      <div className="mx-auto max-w-5xl px-4 py-5">
        <Suspense fallback={<p className="text-muted-foreground">Đang tải…</p>}>
          <CompareTool all={toLite()} />
        </Suspense>
      </div>
    </main>
  );
}
