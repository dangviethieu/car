---
version: 1
slug: "web-app-gia-xe"
primary_target: "web/app/gia-xe"
related_targets: ["web/app/so-sanh"]
---

# Surface: trang mẫu xe + so sánh

Scope: `/gia-xe/{hang}/{mau}` (mẫu xe), `/so-sanh` (công cụ tự chọn 2–3 phiên bản, noindex), `/so-sanh/{a}-vs-{b}` (cặp trong data/config/compare_pairs.json, cùng layout). Mode: Operate, mobile-first.

Audience/job: người đang chọn xe có ngân sách, cân nhắc 2–3 xe; cần chi phí thật theo tỉnh. Proof: giá niêm yết kèm nguồn + "Cập nhật lúc", nhãn "Giá tham khảo".

Constraints: chưa có fees.json → lăn bánh hiện trạng thái "chưa tính được", không số giả. Thông số `specs_verified=false` → ghi "chưa xác minh". Khuyến mãi là văn bản thô → nhãn "Chưa xác minh thời hạn". Chưa có tên thương hiệu, chưa có ảnh xe hợp lệ (không dùng ảnh báo).

Unresolved: tên thương hiệu; nguồn ảnh; danh sách tỉnh theo văn bản hiện hành (fees.json).

## Direction contract

THESIS: Ngân sách là điểm xuất phát, mỗi phiên bản là một đích đến có khoảng cách tiền ghi rõ như biển chỉ dẫn. Từ chối kiểu mặc định của ngành: ảnh xe to + thẻ trắng + nút xanh "Xem lăn bánh".

OWN-WORLD: Biển chỉ dẫn đường bộ VN. Xanh biển #0b4ea2 cho dải đầu và khối chọn tỉnh, viền trắng trong viền xanh như biển phản quang; nền xám nhạt lạnh #eef1f5; chữ nhựa đường #1f2328; đỏ mũ cột cây số #d7261e; vàng #f2b705 cho vượt ngân sách. Barlow Semi Condensed cho tên/số, Barlow cho thân bài, số tabular căn phải.

STORY: Người xem thấy ngay khoảng giá và nguồn, nhập ngân sách, chọn tỉnh, đọc từng phiên bản cách ngân sách bao xa, khoanh 2–3 xe, rồi sang so sánh.

FIRST VIEWPORT: (390px) dải biển xanh trên cùng: breadcrumb, thuộc tính (kiểu dáng · số chỗ · nhiên liệu), tên mẫu cỡ lớn, khoảng giá, dòng nguồn. Dưới: thanh ngân sách trắng. Rồi khối biển chọn tỉnh (hàng đang chọn đảo trắng). Rồi danh sách phiên bản, trái là cột cây số chênh lệch, phải là giá. Nút cố định đáy "So sánh với xe cùng tầm giá".

FORM: Biển chỉ dẫn đường bộ, vị trí 6/7 trong danh sách; seed:7440d69b7b13bc52. Raises: số tabular căn cột (ikeda); so 2 xe đối xứng qua cột nhãn giữa (labanotation); khoanh xe lưu trên máy (doujin); biểu đồ so sánh chung một trục (botanical); vượt ngân sách hiện vạch tràn (cassette). Signature: cột cây số chênh lệch + hàng biển chọn tỉnh.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
