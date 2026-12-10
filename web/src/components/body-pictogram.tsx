/**
 * Ký hiệu kiểu dáng xe như hình trên biển báo: mảng trắng đặc, không phải ảnh xe.
 * DESIGN.md: không dùng ảnh xe lớn, không dùng ảnh của báo; ảnh chính hãng sẽ thêm sau khi
 * có điều khoản sử dụng rõ ràng.
 */
const BODIES: Record<string, string> = {
  sedan: "M6 35 L7 27 Q9 23.5 19 22.5 L35 21 Q44 12 56 11.5 L73 11.5 Q84 12 93 20.5 L108 22.5 Q114 23.5 115 29 L115 35 Z",
  hatchback: "M10 35 L11 26 Q13 22.5 23 21.5 L37 20 Q46 11 58 10.5 L88 10.5 Q96 11 101 19 L106 25 L107 35 Z",
  suv: "M6 36 L7 25 Q8 21.5 18 20.5 L30 19.5 L41 9.5 Q43 8 47 8 L101 8 Q105 8 107 12 L112 21 Q114 24 114 29 L114 36 Z",
  mpv: "M6 36 L7 25 Q8 21 16 19.5 L31 8.5 Q33 7 37 7 L104 7 Q110 7 112 13 L114 29 L114 36 Z",
  pickup: "M6 36 L7 25 Q8 21.5 18 20.5 L30 19.5 L41 9.5 Q43 8 47 8 L70 8 Q74 8 74 12 L74 20 L114 20 L114 36 Z",
  van: "M6 36 L6 23 L20 8.5 Q22 7 26 7 L112 7 Q114 7 114 9 L114 36 Z",
};

export function BodyPictogram({ body, className }: { body: string | null; className?: string }) {
  const d = body ? BODIES[body] : undefined;
  if (!d) return null;
  const rear = body === "hatchback" ? 88 : 92;
  const front = body === "hatchback" ? 30 : 28;
  return (
    <svg viewBox="0 0 120 48" className={className} aria-hidden focusable="false">
      <path d={d} fill="currentColor" />
      {[front, rear].map((cx) => (
        <circle key={cx} cx={cx} cy={36} r={8} fill="currentColor" stroke="var(--sign)" strokeWidth={3} />
      ))}
    </svg>
  );
}
