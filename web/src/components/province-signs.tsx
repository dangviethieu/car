import { ArrowRight, ArrowUp, ArrowUpRight } from "lucide-react";

/*
 * Bộ chọn nơi đăng ký dạng hàng biển chỉ dẫn.
 * Chưa có data/config/fees.json từ văn bản chính thức (CLAUDE.md mục 6), nên
 * không hiển thị con số lăn bánh nào: chỉ trạng thái "chưa tính được".
 */
const ROWS = [
  { name: "Hà Nội", Icon: ArrowUp },
  { name: "TP. Hồ Chí Minh", Icon: ArrowUpRight },
  { name: "Tỉnh, thành khác", Icon: ArrowRight },
];

export function ProvinceSigns() {
  return (
    <section aria-labelledby="lan-banh">
      <h2 id="lan-banh" className="mb-2 font-sign text-[17px] font-semibold">Giá lăn bánh theo nơi đăng ký</h2>
      <div className="sign-edge rounded-md bg-sign p-1 text-white">
        {ROWS.map(({ name, Icon }) => (
          <div key={name} className="flex items-center gap-2.5 border-b border-white/30 px-2.5 py-2.5 last:border-0">
            <Icon className="size-5 flex-none" aria-hidden />
            <span className="font-sign text-lg font-semibold">{name}</span>
            <span className="ml-auto font-sign text-[15px] font-medium text-white/80">Chưa tính</span>
          </div>
        ))}
      </div>
      <p className="mt-2 text-[13px] text-muted-foreground">
        Đang đối chiếu lệ phí trước bạ, phí biển số theo văn bản chính thức. Chưa xong thì chưa hiện số, để tránh sai.
      </p>
    </section>
  );
}
