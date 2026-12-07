# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Đã chốt trong CLAUDE.md mục 2: Next.js static export (`output: "export"`), TypeScript, Tailwind CSS, shadcn/ui, Recharts (biểu đồ), Fuse.js (tìm kiếm phía client), PWA (manifest + service worker). Node 20+. Hosting giai đoạn 1: GitHub Pages.

## Users

Người dùng ưu tiên: **người đang chọn xe ở Việt Nam**. Họ có một mức ngân sách, chưa chốt mẫu, đang cân nhắc 2–3 xe cùng tầm giá và cần biết số tiền thật phải bỏ ra (giá lăn bánh theo tỉnh, khuyến mãi còn hiệu lực). Phần lớn xem trên điện thoại.

Nhóm thứ hai (phục vụ sau, không thiết kế riêng ở giai đoạn đầu): người đã chốt mẫu, đang săn thời điểm và giá tốt.

## Product Purpose

Giúp người mua xe ra quyết định dựa trên dữ liệu có cấu trúc theo thời gian: so sánh phiên bản, giá niêm yết, khuyến mãi hiện hành, giá lăn bánh theo tỉnh, trả góp; về sau thêm lịch sử giá, giá rao thực tế so với niêm yết, doanh số, triệu hồi, tin tức theo mẫu xe, thông báo khi xe đang theo dõi thay đổi.

Thành công: người dùng chốt được danh sách 2–3 xe phù hợp ngân sách và biết rõ chi phí thật của từng xe, không cần mở thêm trang báo hay hỏi đại lý mới có con số.

## Positioning

Báo chí đăng bảng giá theo tháng dưới dạng bài viết. Trang này biến cùng dữ liệu đó thành công cụ: bộ lọc, so sánh song song, lăn bánh tự tính theo văn bản phí chính thức, lịch sử giá và khuyến mãi theo ngày, cảnh báo thay đổi. Mỗi con số đều có nguồn và thời điểm cập nhật.

## Operating Context

- Dữ liệu do crawler cập nhật tự động 2 lần/ngày (6h, 12h giờ VN); trang tĩnh build lại khi dữ liệu đổi.
- Người dùng thường đến từ Google (tìm "giá xe {mẫu} tháng {m}/{năm}", "so sánh {xe A} và {xe B}", "giá lăn bánh {xe}") hoặc link chia sẻ qua Zalo/Facebook.
- Hay xem trên điện thoại, thường giữa lúc đi xem xe ở đại lý hoặc khi bàn với gia đình.

## Capabilities and Constraints

- Ngôn ngữ giao diện tiếng Việt, đơn vị VND. Ghi số theo kiểu Việt Nam (dấu chấm phân cách nghìn; "1,079 tỷ", "898 triệu").
- Mọi giá luôn kèm "Giá tham khảo" và "Cập nhật lúc …" cùng nguồn.
- URL cố định theo CLAUDE.md mục 10.1 (`/gia-xe/{hang}/{mau}`, `/so-sanh/{mau-a}-vs-{mau-b}` chỉ cho cặp trong `compare_pairs.json`, …). Tiêu đề cập nhật theo tháng, URL không đổi.
- Không sinh trang hàng loạt theo tỉnh hoặc mọi cặp xe (chính sách spam của Google). Lăn bánh: một trang mỗi mẫu + bộ chọn tỉnh.
- Không xin quyền thông báo khi vào trang; chỉ hỏi sau khi bấm "Theo dõi giá xe này".
- Thuật ngữ: "phiên bản" (variant), "mẫu xe" (model), "hãng", "giá niêm yết", "giá lăn bánh", "khuyến mãi"/"ưu đãi", "giá rao".
- Chưa quyết: tên thương hiệu, tên miền.

## Brand Commitments

- Tên thương hiệu: **chưa có**. Dùng tên tạm trong giao diện, không tự đặt tên chính thức.
- Giọng điệu: **tư vấn, gần gũi**, như một người quen rành xe: diễn giải số liệu và đưa nhận định rõ ràng ("giá này đang thấp hơn tháng trước", "khuyến mãi sắp hết hạn"). Nhận định phải dựa trên dữ liệu hiển thị ngay đó, không khen chê xe theo cảm tính, không giật tít.

## Evidence on Hand

- `data/prices.json`: 164 phiên bản / 52 mẫu / 4 hãng (VinFast, Toyota, Hyundai, Honda), giá niêm yết từ oto.com.vn, cập nhật 07/12/2026.
- Ưu đãi: mới có văn bản thô (`promo_raw`), chưa tách và chưa lọc hạn (có đợt đã hết hạn). Chưa được hiển thị như dữ liệu đã xác minh.
- Chưa có: lịch sử giá (mới 1 snapshot), giá rao, doanh số, triệu hồi, tin tức, thông số kỹ thuật (nhiên liệu, kiểu dáng, số chỗ, phân khúc đang trống), bảng phí lăn bánh (`fees.json` chờ văn bản chính thức).
- Không có ảnh xe. Không dùng ảnh của báo. Nguồn ảnh hợp lệ chưa quyết.
- Không có lời chứng thực, khách hàng, số liệu traffic: không được bịa.

## Product Principles

1. Số liệu trước, nhận định sau: mỗi nhận định đi kèm con số và nguồn làm căn cứ.
2. Tiền thật, không phải giá đẹp: ưu tiên hiển thị chi phí người mua thật sự trả (lăn bánh, sau khuyến mãi còn hiệu lực).
3. Thiếu thì nói thiếu: dữ liệu chưa có hoặc chưa rõ hạn thì ghi rõ, không suy đoán.
4. Công cụ hơn bài viết: mỗi trang phải có dữ liệu, biểu đồ hoặc công cụ riêng, không chỉ văn bản.

## Accessibility & Inclusion

- Mobile-first; dùng được bằng bàn phím; tôn trọng `prefers-reduced-motion`; đủ tương phản màu; copy tiếng Việt rõ ràng, có dấu đầy đủ.
