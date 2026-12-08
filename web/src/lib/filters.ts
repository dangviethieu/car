import type { Fuel, ModelLite } from "./types";

/*
 * Bộ lọc trang chủ. Trong một nhóm: khớp một trong các lựa chọn (OR).
 * Giữa các nhóm: phải khớp tất cả (AND). Trạng thái nằm trên URL để chia sẻ được.
 */

export type SeatBucket = "4" | "5" | "7" | "8";
export interface Filters {
  body: string[];
  segment: string[];
  fuel: Fuel[];
  seats: SeatBucket[];
}

export const EMPTY_FILTERS: Filters = { body: [], segment: [], fuel: [], seats: [] };

/** Tên tham số URL, tiếng Việt không dấu cho dễ đọc khi chia sẻ. */
export const PARAM: Record<keyof Filters, string> = {
  body: "kieu",
  segment: "phan-khuc",
  fuel: "nhien-lieu",
  seats: "cho",
};

export const SEAT_LABEL: Record<SeatBucket, string> = { "4": "2–4 chỗ", "5": "5 chỗ", "7": "6–7 chỗ", "8": "8 chỗ trở lên" };

/** Xe vượt ngân sách tối đa bao nhiêu vẫn hiện (người mua thường co giãn một chút). */
export const BUDGET_STRETCH = 0.1;

function seatBucket(n: number): SeatBucket {
  if (n <= 4) return "4";
  if (n === 5) return "5";
  if (n <= 7) return "7";
  return "8";
}

export function isEmpty(f: Filters): boolean {
  return Object.values(f).every((v) => v.length === 0);
}

export function matches(m: ModelLite, f: Filters, budget: number | null): boolean {
  if (budget != null && m.minPrice > budget * (1 + BUDGET_STRETCH)) return false;
  if (f.body.length && !(m.body && f.body.includes(m.body))) return false;
  if (f.segment.length && !(m.segment && f.segment.includes(m.segment))) return false;
  if (f.fuel.length && !m.fuels.some((x) => f.fuel.includes(x))) return false;
  if (f.seats.length && !m.seats.some((n) => f.seats.includes(seatBucket(n)))) return false;
  return true;
}

/** Có ngân sách: xe gần ngân sách nhất lên trước. Không có: rẻ trước. */
export function sortModels(models: ModelLite[], budget: number | null): ModelLite[] {
  const key = budget == null ? (m: ModelLite) => m.minPrice : (m: ModelLite) => Math.abs(m.minPrice - budget);
  return [...models].sort((a, b) => key(a) - key(b) || a.minPrice - b.minPrice);
}

/** Các lựa chọn có trong dữ liệu, theo thứ tự cố định. */
export function options(models: ModelLite[]) {
  const has = <T,>(order: readonly T[], present: Set<T>) => order.filter((x) => present.has(x));
  return {
    body: has(["sedan", "hatchback", "suv", "mpv", "pickup", "van"], new Set(models.map((m) => m.body).filter((b): b is string => !!b))),
    segment: has(["A", "B", "C", "D", "E", "F"], new Set(models.map((m) => m.segment).filter((s): s is string => !!s))),
    fuel: has<Fuel>(["gasoline", "diesel", "hybrid", "ev", "reev"], new Set(models.flatMap((m) => m.fuels))),
    seats: has<SeatBucket>(["4", "5", "7", "8"], new Set(models.flatMap((m) => m.seats.map(seatBucket)))),
  };
}

export function fromSearch(search: string, allowed: ReturnType<typeof options>): Filters {
  const p = new URLSearchParams(search);
  const read = <K extends keyof Filters>(k: K) =>
    (p.get(PARAM[k]) ?? "").split(",").filter((x) => (allowed[k] as readonly string[]).includes(x)) as Filters[K];
  return { body: read("body"), segment: read("segment"), fuel: read("fuel"), seats: read("seats") };
}

/** Ghi bộ lọc lên URL, giữ các tham số khác (vd. ngan-sach). */
export function toSearch(f: Filters, current: string): string {
  const p = new URLSearchParams(current);
  for (const k of Object.keys(PARAM) as (keyof Filters)[]) {
    if (f[k].length) p.set(PARAM[k], f[k].join(","));
    else p.delete(PARAM[k]);
  }
  const s = p.toString().replace(/%2C/g, ",");
  return s ? `?${s}` : "";
}
