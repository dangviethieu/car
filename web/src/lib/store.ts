"use client";

import { useCallback, useSyncExternalStore } from "react";

import { MAX_COMPARE } from "./site";

/*
 * Trạng thái cá nhân lưu trên máy người dùng (localStorage), không gửi đi đâu.
 * localStorage có thể bị chặn (chế độ riêng tư): mọi truy cập bọc try/catch,
 * trang vẫn chạy bình thường khi không lưu được.
 */
const KEYS = { budget: "gx:budget", shortlist: "gx:shortlist", province: "gx:province" } as const;
const listeners = new Set<() => void>();

function read(key: string): string | null {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return memory.get(key) ?? null;
  }
}

const memory = new Map<string, string>();

function write(key: string, value: string | null) {
  try {
    if (value == null) window.localStorage.removeItem(key);
    else window.localStorage.setItem(key, value);
  } catch {
    if (value == null) memory.delete(key);
    else memory.set(key, value);
  }
  listeners.forEach((l) => l());
}

function subscribe(cb: () => void) {
  listeners.add(cb);
  const onStorage = (e: StorageEvent) => {
    if (Object.values(KEYS).includes(e.key as (typeof KEYS)[keyof typeof KEYS])) cb();
  };
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(cb);
    window.removeEventListener("storage", onStorage);
  };
}

/** Ngân sách (VND) hoặc null khi chưa nhập. */
export function useBudget(): [number | null, (v: number | null) => void] {
  const raw = useSyncExternalStore(subscribe, () => read(KEYS.budget), () => null);
  const n = raw == null ? NaN : Number(raw);
  const budget = Number.isFinite(n) && n > 0 ? n : null;
  const set = useCallback((v: number | null) => write(KEYS.budget, v == null ? null : String(Math.round(v))), []);
  return [budget, set];
}

const EMPTY: string[] = [];
let lastRaw: string | null = null;
let lastList: string[] = EMPTY;

function parseList(raw: string | null): string[] {
  if (raw === lastRaw) return lastList;
  lastRaw = raw;
  try {
    const v = raw ? JSON.parse(raw) : [];
    lastList = Array.isArray(v) ? v.filter((x): x is string => typeof x === "string").slice(0, MAX_COMPARE) : EMPTY;
  } catch {
    lastList = EMPTY;
  }
  return lastList;
}

/** Danh sách phiên bản đã "khoanh" để so sánh (tối đa MAX_COMPARE, cũ nhất bị đẩy ra). */
export function useShortlist() {
  const list = useSyncExternalStore(subscribe, () => parseList(read(KEYS.shortlist)), () => EMPTY);
  const toggle = useCallback((id: string) => {
    const cur = parseList(read(KEYS.shortlist));
    const next = cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id].slice(-MAX_COMPARE);
    write(KEYS.shortlist, JSON.stringify(next));
  }, []);
  const setAll = useCallback((ids: string[]) => write(KEYS.shortlist, JSON.stringify(ids.slice(0, MAX_COMPARE))), []);
  return { list, toggle, setAll, has: (id: string) => list.includes(id) };
}

export const PROVINCES = ["ha-noi", "tp-hcm", "khac"] as const;
export type Province = (typeof PROVINCES)[number];

/** Nơi đăng ký xe đang chọn (mặc định Hà Nội). */
export function useProvince(): [Province, (p: Province) => void] {
  const raw = useSyncExternalStore(subscribe, () => read(KEYS.province), () => null);
  const value = (PROVINCES as readonly string[]).includes(raw ?? "") ? (raw as Province) : "ha-noi";
  const set = useCallback((p: Province) => write(KEYS.province, p), []);
  return [value, set];
}
