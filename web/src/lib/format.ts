import type { ColorOption, Fuel } from "./types";

const TRIEU = 1_000_000;
const TY = 1_000_000_000;

/** 458000000 → "458 triệu"; 1079000000 → "1,079 tỷ" (dấu phẩy thập phân kiểu Việt). */
/** fixed: luôn 3 chữ số thập phân cho tỷ, dùng trong cột giá để số thẳng hàng. */
export function vnd(value: number | null | undefined, { short = false, fixed = false } = {}): string {
  if (value == null) return "—";
  if (value >= TY) {
    const s = (value / TY).toLocaleString("vi-VN", { minimumFractionDigits: fixed ? 3 : 0, maximumFractionDigits: 3 });
    return `${s} tỷ`;
  }
  const s = Math.round(value / TRIEU).toLocaleString("vi-VN");
  return short ? `${s} tr` : `${s} triệu`;
}

/** Khoảng giá: "458 – 545 triệu", "1,055 – 1,407 tỷ", "898 triệu – 1,079 tỷ". */
export function vndRange(min: number, max: number): string {
  if (min === max) return vnd(min);
  if (max < TY) return `${Math.round(min / TRIEU).toLocaleString("vi-VN")} – ${vnd(max)}`;
  if (min >= TY) return `${(min / TY).toLocaleString("vi-VN", { maximumFractionDigits: 3 })} – ${vnd(max)}`;
  return `${vnd(min)} – ${vnd(max)}`;
}

/** Chênh lệch theo triệu, có dấu: "+12", "−42" (dấu trừ thật). */
export function deltaTrieu(diff: number): string {
  const n = Math.round(diff / TRIEU);
  if (n === 0) return "0";
  return `${n > 0 ? "+" : "−"}${Math.abs(n).toLocaleString("vi-VN")}`;
}

export function dateTimeVN(iso: string): string {
  const d = new Date(iso);
  return new Intl.DateTimeFormat("vi-VN", {
    timeZone: "Asia/Ho_Chi_Minh",
    day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit",
  }).format(d);
}

export const FUEL_LABEL: Record<Fuel, string> = {
  gasoline: "Xăng", diesel: "Dầu", hybrid: "Hybrid", ev: "Điện", reev: "Điện mở rộng",
};

export const BODY_LABEL: Record<string, string> = {
  sedan: "Sedan", hatchback: "Hatchback", suv: "SUV", mpv: "MPV", pickup: "Bán tải", van: "Van",
};

export function segmentLabel(body: string | null, segment: string | null): string | null {
  if (!body) return null;
  const b = BODY_LABEL[body] ?? body;
  return segment ? `${b} hạng ${segment}` : b;
}

export function sourceHost(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
}

/**
 * Giá theo màu, so với màu rẻ nhất (giá đang hiển thị):
 * "Các màu khác · Trắng ngọc trai +8 tr · 2 tông màu +12 tr". Không tách màu → null.
 */
export function colorNote(colors: ColorOption[]): string | null {
  if (colors.length < 2) return null;
  const base = colors[0].msrp_vnd;
  return colors
    .map((c, i) => (i === 0 || c.msrp_vnd === base ? c.name : `${c.name} ${deltaTrieu(c.msrp_vnd - base)} tr`))
    .join(" · ");
}
