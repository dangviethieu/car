import "server-only";

import fs from "node:fs";
import path from "node:path";

import { colorNote } from "./format";
import type { CarModel, ComparePair, PricesFile, SpecSheet, SpecsFile, Variant } from "./types";

// Build chạy trong web/, dữ liệu nằm ở ../data (CLAUDE.md mục 3).
const DATA_DIR = path.join(process.cwd(), "..", "data");

function readJson<T>(rel: string): T {
  return JSON.parse(fs.readFileSync(path.join(DATA_DIR, rel), "utf-8")) as T;
}

let cache: { prices: PricesFile; models: CarModel[]; pairs: ComparePair[]; specs: SpecsFile["models"] } | null = null;

function load() {
  // Dev: đọc lại JSON mỗi lần để thấy ngay dữ liệu crawler vừa ghi.
  if (cache && process.env.NODE_ENV === "production") return cache;
  const prices = readJson<PricesFile>("prices.json");
  const aliases = readJson<{ brands: Record<string, { name: string }> }>("config/aliases.json");

  const byModel = new Map<string, Variant[]>();
  for (const v of prices.variants) {
    const list = byModel.get(v.model_id) ?? [];
    list.push(v);
    byModel.set(v.model_id, list);
  }

  const models: CarModel[] = [];
  for (const [modelId, variants] of byModel) {
    variants.sort((a, b) => (a.msrp_vnd ?? 0) - (b.msrp_vnd ?? 0));
    const first = variants[0];
    const brandId = Object.keys(aliases.brands).find((b) => modelId.startsWith(`${b}-`));
    if (!brandId) throw new Error(`không xác định được hãng của ${modelId}`);
    // Giá cao nhất tính cả phụ phí màu sơn.
    const prices_ = variants
      .flatMap((v) => (v.colors.length ? v.colors.map((c) => c.msrp_vnd) : [v.msrp_vnd]))
      .filter((p): p is number => p != null);
    models.push({
      id: modelId,
      brandId,
      brand: first.brand,
      name: first.model,
      slug: modelId.slice(brandId.length + 1),
      minPrice: Math.min(...prices_),
      maxPrice: Math.max(...prices_),
      body: first.body,
      segment: first.segment,
      seats: first.seats,
      fuels: [...new Set(variants.map((v) => v.fuel).filter((f) => f != null))],
      specsVerified: variants.every((v) => v.specs_verified),
      fetchedAt: variants.map((v) => v.fetched_at).sort().at(-1)!,
      source: first.sources[0],
      variants,
    });
  }
  models.sort((a, b) => a.brand.localeCompare(b.brand, "vi") || a.minPrice - b.minPrice);

  const modelIds = new Set(models.map((m) => m.id));
  const rawPairs = readJson<{ pairs: { a: string; b: string }[] }>("config/compare_pairs.json").pairs;
  const pairs = rawPairs.map(({ a, b }) => {
    for (const id of [a, b]) if (!modelIds.has(id)) throw new Error(`compare_pairs.json: không có mẫu ${id}`);
    return { a, b, slug: `${a}-vs-${b}` };
  });

  // Thông số chi tiết chỉ có cho các mẫu khai báo trong config/spec_sources.json.
  const specsPath = path.join(DATA_DIR, "specs.json");
  const specs = fs.existsSync(specsPath) ? readJson<SpecsFile>("specs.json").models : {};

  cache = { prices, models, pairs, specs };
  return cache;
}

export const getModels = () => load().models;
export const getGeneratedAt = () => load().prices.generated_at;
export const getPairs = () => load().pairs;
export const getSpecSheet = (modelId: string): SpecSheet | undefined => load().specs[modelId];

export type Brand = { id: string; name: string; models: CarModel[] };

/** Hãng theo thứ tự chữ cái, mỗi hãng kèm mẫu xe xếp theo giá. */
export function getBrands(): Brand[] {
  const out = new Map<string, Brand>();
  for (const m of load().models) {
    const b = out.get(m.brandId) ?? { id: m.brandId, name: m.brand, models: [] };
    b.models.push(m);
    out.set(m.brandId, b);
  }
  return [...out.values()];
}

export function getBrand(id: string): Brand | undefined {
  return getBrands().find((b) => b.id === id);
}

export function getModel(brandId: string, slug: string): CarModel | undefined {
  return load().models.find((m) => m.brandId === brandId && m.slug === slug);
}

export function getModelById(id: string): CarModel | undefined {
  return load().models.find((m) => m.id === id);
}

/** Đối thủ: cùng kiểu dáng, cùng phân khúc (nếu có), giá gần nhất. */
export function getRivals(model: CarModel, limit = 4): CarModel[] {
  return load()
    .models.filter(
      (m) => m.id !== model.id && m.brandId !== model.brandId && m.body === model.body && m.body != null &&
        (model.segment == null || m.segment === model.segment),
    )
    .sort((a, b) => Math.abs(a.minPrice - model.minPrice) - Math.abs(b.minPrice - model.minPrice))
    .slice(0, limit);
}

export function toModelLite(): import("./types").ModelLite[] {
  return load().models.map((m) => ({
    id: m.id,
    brandId: m.brandId,
    brand: m.brand,
    name: m.name,
    slug: m.slug,
    minPrice: m.minPrice,
    maxPrice: m.maxPrice,
    body: m.body,
    segment: m.segment,
    seats: [...new Set(m.variants.map((v) => v.seats).filter((s): s is number => s != null))].sort((a, b) => a - b),
    fuels: m.fuels,
  }));
}

export function toLite(): import("./types").VariantLite[] {
  return load().models.flatMap((m) =>
    m.variants.map((v) => ({
      id: v.id,
      modelId: m.id,
      brand: m.brand,
      model: m.name,
      variant: v.variant,
      href: `/gia-xe/${m.brandId}/${m.slug}/`,
      msrp: v.msrp_vnd,
      fuel: v.fuel,
      body: v.body,
      seats: v.seats,
      segment: v.segment,
      specsVerified: v.specs_verified,
      colorNote: colorNote(v.colors),
      promoCount: v.promo_raw.filter((l) => l.startsWith("-")).length || v.promo_raw.length,
      promoFirst: v.promo_raw[0]?.replace(/^[-+]\s*/, "") ?? null,
    })),
  );
}
