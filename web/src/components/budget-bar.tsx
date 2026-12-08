"use client";

import { Pencil } from "lucide-react";
import { useEffect, useId, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { vnd } from "@/lib/format";
import { useBudget } from "@/lib/store";

const TRIEU = 1_000_000;

/** Ngân sách người dùng (theo giá niêm yết, đến khi có giá lăn bánh). */
export function BudgetBar() {
  const [budget, setBudget] = useBudget();
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState<string | null>(null);
  const inputId = useId();

  // Link chia sẻ có thể mang ngân sách: ?ngan-sach=600 (triệu).
  useEffect(() => {
    const raw = new URLSearchParams(window.location.search).get("ngan-sach");
    const n = raw ? Number(raw) : NaN;
    if (Number.isFinite(n) && n >= 100 && n <= 20000) setBudget(n * TRIEU);
  }, [setBudget]);

  const startEdit = () => {
    setDraft(budget ? String(Math.round(budget / TRIEU)) : "");
    setError(null);
    setEditing(true);
  };

  const save = (e: React.FormEvent) => {
    e.preventDefault();
    const n = Number(draft.replace(/[^\d]/g, ""));
    if (!draft.trim()) {
      setBudget(null);
      setEditing(false);
      return;
    }
    if (!Number.isFinite(n) || n < 100 || n > 20000) {
      setError("Nhập số triệu đồng, từ 100 đến 20.000 (vd. 600).");
      return;
    }
    setBudget(n * TRIEU);
    setEditing(false);
  };

  if (editing || budget == null) {
    return (
      <form onSubmit={save} className="rounded-md border border-line bg-white p-3" noValidate>
        <label htmlFor={inputId} className="block text-[15px] font-medium">
          {budget == null ? "Ngân sách của bạn là bao nhiêu?" : "Sửa ngân sách"}
        </label>
        {budget == null && (
          <p className="mt-0.5 text-[13px] text-muted-foreground">Mỗi phiên bản sẽ hiện còn cách hay vượt ngân sách bao nhiêu.</p>
        )}
        <div className="mt-2 flex items-center gap-2">
          <div className="relative flex-1">
            <Input
              id={inputId}
              inputMode="numeric"
              autoComplete="off"
              placeholder="vd. 600"
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              aria-invalid={error ? true : undefined}
              aria-describedby={error ? `${inputId}-err` : undefined}
              className="h-11 pr-16 font-sign text-lg font-semibold placeholder:font-sans placeholder:text-base placeholder:font-normal"
            />
            <span className="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 text-[15px] text-muted-foreground">triệu</span>
          </div>
          <Button type="submit" className="h-11 px-5 text-[15px]">Lưu</Button>
        </div>
        {error && (
          <p id={`${inputId}-err`} className="mt-1.5 text-[13px] font-medium text-post">{error}</p>
        )}
      </form>
    );
  }

  return (
    <div className="flex items-center gap-3 rounded-md border border-line bg-white px-3 py-2.5">
      <span className="text-[13px] text-muted-foreground">Ngân sách</span>
      <span className="font-sign text-xl font-semibold">{vnd(budget)}</span>
      <Button variant="ghost" onClick={startEdit} className="ml-auto h-11 gap-1.5 px-3 text-sign" aria-label="Sửa ngân sách">
        <Pencil className="size-4" aria-hidden /> Sửa
      </Button>
    </div>
  );
}
