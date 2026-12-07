"use client";

import { useState } from "react";

import type { VariantLite } from "@/lib/types";

import { CompareView } from "./compare-view";

export function ComparePair({ all, initial }: { all: VariantLite[]; initial: string[] }) {
  const [ids, setIds] = useState(initial);
  return <CompareView all={all} ids={ids} onChange={setIds} />;
}
