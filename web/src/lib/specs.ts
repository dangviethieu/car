import type { Fuel, SpecItem, SpecSheet, SpecValue } from "./types";

/** Nhóm hiển thị tính năng an toàn. Khóa khớp crawler/spec_keys.py (SAFETY_RULES). */
export const SAFETY_GROUPS: { title: string; keys: string[] }[] = [
  { title: "Tránh va chạm", keys: ["aeb", "fcw", "pedestrian", "rcw"] },
  { title: "Giữ làn, ga tự động", keys: ["acc", "cruise", "lka", "ldw", "elk", "lca", "tja", "speed_limit"] },
  { title: "Quan sát, đỗ xe", keys: ["bsm", "rcta", "dow", "camera_360", "rear_camera", "parking_sensors"] },
  { title: "Phanh, ổn định", keys: ["abs", "ebd", "esc", "tcs", "hill_start", "hill_descent", "tpms", "epb", "auto_hold"] },
];

// Tính năng an toàn chủ động (ADAS: hệ thống hỗ trợ lái nâng cao). Không gồm tính năng cơ bản
// gần như xe nào cũng có (ABS, camera lùi, ga tự động thường…).
const ADAS_KEYS = new Set(["aeb", "fcw", "pedestrian", "rcw", "acc", "lka", "ldw", "elk", "lca", "tja", "speed_limit", "bsm", "rcta", "dow", "camera_360"]);

const HIGHLIGHT_ORDER: Record<"ev" | "ice", string[]> = {
  ev: ["power_hp", "accel_s", "range_km", "battery_kwh", "torque_nm", "airbags"],
  ice: ["power_hp", "accel_s", "displacement_cc", "torque_nm", "ground_clearance_mm", "airbags"],
};

export function formatNumber(n: number): string {
  return n.toLocaleString("vi-VN", { maximumFractionDigits: 2 });
}

export function formatValue(v: SpecValue): string {
  if (v == null) return "Không rõ";
  if (typeof v === "number") return formatNumber(v);
  if (typeof v === "boolean") return v ? "Có" : "Không";
  return v;
}

export type Figure = { key: string; label: string; unit: string | null; text: string; perColumn: string | null };

/** "201" khi mọi phiên bản như nhau; "201 – 522" khi khác, kèm "Advanced 201 · Performance 522". */
export function toFigure(item: SpecItem, columns: string[]): Figure | null {
  const nums = item.values.filter((v): v is number => typeof v === "number");
  if (!nums.length) return null;
  const min = Math.min(...nums);
  const max = Math.max(...nums);
  const same = min === max && nums.length === item.values.length;
  // Tối đa 3 phiên bản thì ghi từng bản; nhiều hơn thì dòng chú thích quá dài, chỉ ghi "tùy phiên bản".
  const perColumn = same
    ? null
    : columns.length > 3
      ? "Tùy phiên bản"
      : item.values.map((v, i) => `${columns[i]} ${v == null ? "không rõ" : formatValue(v)}`).join(" · ");
  return {
    key: item.key,
    label: item.label,
    unit: item.unit,
    text: min === max ? formatNumber(min) : `${formatNumber(min)} – ${formatNumber(max)}`,
    perColumn,
  };
}

export function highlights(sheet: SpecSheet, fuels: Fuel[], limit = 5): Figure[] {
  const order = HIGHLIGHT_ORDER[fuels.length && fuels.every((f) => f === "ev") ? "ev" : "ice"];
  const names = sheet.columns.map((c) => c.name);
  const byKey = new Map(sheet.key_specs.map((s) => [s.key, s]));
  return order
    .map((k) => byKey.get(k))
    .filter((s): s is SpecItem => s != null)
    .map((s) => toFigure(s, names))
    .filter((f): f is Figure => f != null)
    .slice(0, limit);
}

/** Số tính năng an toàn chủ động có trên từng phiên bản. */
export function adasCounts(sheet: SpecSheet): { have: number[]; total: number } {
  const items = sheet.safety.filter((s) => ADAS_KEYS.has(s.key));
  return {
    have: sheet.columns.map((_, i) => items.filter((s) => s.values[i] === true).length),
    total: items.length,
  };
}

export function dimensions(sheet: SpecSheet): string | null {
  const get = (k: string) => sheet.key_specs.find((s) => s.key === k)?.values;
  const [l, w, h] = ["length_mm", "width_mm", "height_mm"].map(get);
  if (!l || !w || !h) return null;
  const same = (vals: SpecValue[]) => vals.every((v) => v === vals[0]) && typeof vals[0] === "number";
  if (!same(l) || !same(w) || !same(h)) return null;
  return `${formatNumber(l[0] as number)} × ${formatNumber(w[0] as number)} × ${formatNumber(h[0] as number)} mm`;
}
