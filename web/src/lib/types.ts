// Khớp crawler/schema.py (Variant, PricesFile).
export type Fuel = "gasoline" | "diesel" | "hybrid" | "ev" | "reev";

export interface ColorOption {
  name: string;
  msrp_vnd: number;
}

export interface Variant {
  id: string;
  brand: string;
  model: string;
  model_id: string;
  variant: string;
  fuel: Fuel | null;
  body: string | null;
  seats: number | null;
  segment: string | null;
  specs_verified: boolean;
  msrp_vnd: number | null; // giá màu rẻ nhất khi có colors
  colors: ColorOption[]; // xếp theo giá tăng dần; rỗng khi nguồn không tách theo màu
  promotions: unknown[];
  promo_raw: string[];
  sources: string[];
  fetched_at: string;
}

export interface PricesFile {
  generated_at: string;
  variants: Variant[];
}

export interface CarModel {
  id: string;
  brandId: string;
  brand: string;
  name: string;
  slug: string;
  minPrice: number;
  maxPrice: number;
  body: string | null;
  segment: string | null;
  seats: number | null;
  fuels: Fuel[];
  specsVerified: boolean;
  fetchedAt: string;
  source: string;
  variants: Variant[];
}

/** Dữ liệu gọn của một mẫu xe cho danh sách và bộ lọc phía client. */
export interface ModelLite {
  id: string;
  brandId: string;
  brand: string;
  name: string;
  slug: string;
  minPrice: number;
  maxPrice: number;
  body: string | null;
  segment: string | null;
  seats: number[];
  fuels: Fuel[];
}

export interface ComparePair {
  a: string;
  b: string;
  slug: string;
}

/** Dữ liệu gọn gửi xuống client cho công cụ so sánh. */
export interface VariantLite {
  id: string;
  modelId: string;
  brand: string;
  model: string;
  variant: string;
  href: string;
  msrp: number | null;
  fuel: Fuel | null;
  body: string | null;
  seats: number | null;
  segment: string | null;
  specsVerified: boolean;
  colorNote: string | null;
  promoCount: number;
  promoFirst: string | null;
}

// Khớp crawler/schema.py (SpecsFile, ModelSpecSheet).
export type SpecValue = number | string | boolean | null;

export interface SpecItem {
  key: string;
  label: string;
  unit: string | null;
  values: SpecValue[]; // mỗi cột phiên bản một giá trị
  source_label: string;
}

export interface SpecSheet {
  model_id: string;
  title: string;
  columns: { name: string; variant_ids: string[] }[];
  key_specs: SpecItem[];
  safety: SpecItem[];
  sections: { title: string; rows: { label: string; values: (string | null)[] }[] }[];
  verified: boolean;
  note: string | null;
  source_url: string;
  fetched_at: string;
}

export interface SpecsFile {
  generated_at: string;
  models: Record<string, SpecSheet>;
}
