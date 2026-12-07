// Khớp crawler/schema.py (Variant, PricesFile).
export type Fuel = "gasoline" | "diesel" | "hybrid" | "ev" | "reev";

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
  msrp_vnd: number | null;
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
  promoCount: number;
  promoFirst: string | null;
}
