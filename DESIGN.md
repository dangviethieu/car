---
name: Giá xe
description: Công cụ chọn xe theo ngân sách, dựng như hệ biển chỉ dẫn đường bộ Việt Nam.
colors:
  sign: "#0b4ea2"
  sign-deep: "#083d80"
  sign-ink: "#ffffff"
  post: "#d7261e"
  amber: "#f2b705"
  amber-ink: "#3a2c00"
  asphalt: "#1f2328"
  ground: "#eef1f5"
  card: "#ffffff"
  accent: "#e4ecf7"
  line: "#c9d2de"
  line-soft: "#e3e8ef"
  muted-ink: "#424a55"
typography:
  display:
    fontFamily: "Barlow Semi Condensed, Barlow, sans-serif"
    fontSize: "2.5rem"
    fontWeight: 700
    lineHeight: 1.02
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  headline:
    fontFamily: "Barlow Semi Condensed, Barlow, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 600
    lineHeight: 1.25
    fontFeature: "tnum"
  title:
    fontFamily: "Barlow Semi Condensed, Barlow, sans-serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: 1.4
  figure:
    fontFamily: "Barlow Semi Condensed, Barlow, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 600
    lineHeight: 1.4
    fontFeature: "tnum"
  body:
    fontFamily: "Barlow, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "tnum"
  body-strong:
    fontFamily: "Barlow, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1.375
  label:
    fontFamily: "Barlow, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.4
  legend:
    fontFamily: "Barlow Semi Condensed, Barlow, sans-serif"
    fontSize: "11px"
    fontWeight: 700
    letterSpacing: "0.08em"
rounded:
  panel-tight: "3px"
  sm: "0.225rem"
  md: "0.3rem"
  lg: "0.375rem"
  post-cap: "12px"
  full: "9999px"
spacing:
  row-y: "10px"
  card: "12px"
  gutter: "16px"
  section: "24px"
  column-gap: "32px"
components:
  header-bar:
    backgroundColor: "{colors.sign-deep}"
    textColor: "{colors.sign-ink}"
    height: "44px"
    padding: "0 16px"
  model-sign:
    backgroundColor: "{colors.sign}"
    textColor: "{colors.sign-ink}"
    typography: "{typography.display}"
    padding: "12px 16px 20px"
  card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.asphalt}"
    rounded: "{rounded.md}"
    padding: "12px"
  button-primary:
    backgroundColor: "{colors.sign}"
    textColor: "{colors.sign-ink}"
    rounded: "{rounded.lg}"
    height: "44px"
    padding: "0 20px"
  button-ghost:
    textColor: "{colors.sign}"
    rounded: "{rounded.lg}"
    height: "44px"
    padding: "0 12px"
  compare-cta:
    backgroundColor: "{colors.sign}"
    textColor: "{colors.sign-ink}"
    typography: "{typography.figure}"
    rounded: "{rounded.md}"
    height: "48px"
  compare-cta-hover:
    backgroundColor: "{colors.sign-deep}"
  budget-input:
    backgroundColor: "{colors.card}"
    textColor: "{colors.asphalt}"
    typography: "{typography.figure}"
    rounded: "{rounded.lg}"
    height: "44px"
  province-panel:
    backgroundColor: "{colors.sign}"
    textColor: "{colors.sign-ink}"
    rounded: "{rounded.md}"
    padding: "4px"
  province-row:
    textColor: "{colors.sign-ink}"
    rounded: "{rounded.panel-tight}"
    height: "48px"
    padding: "10px"
  province-row-selected:
    backgroundColor: "{colors.card}"
    textColor: "{colors.sign}"
  km-post-under:
    backgroundColor: "{colors.post}"
    textColor: "{colors.sign-ink}"
    typography: "{typography.legend}"
    width: "60px"
  km-post-over:
    backgroundColor: "{colors.amber}"
    textColor: "{colors.amber-ink}"
    typography: "{typography.legend}"
    width: "60px"
  shortlist-toggle:
    textColor: "{colors.sign}"
    rounded: "{rounded.full}"
    size: "44px"
  shortlist-toggle-on:
    backgroundColor: "{colors.sign}"
    textColor: "{colors.sign-ink}"
  honesty-badge:
    textColor: "{colors.amber-ink}"
    rounded: "{rounded.sm}"
    padding: "2px 6px"
---

# Design System: Giá xe

## Overview

**Creative North Star: "Biển chỉ dẫn đường bộ"**

Ngân sách là điểm xuất phát; mỗi phiên bản xe là một đích đến, và khoảng cách tiền tới đích được ghi rõ như trên biển chỉ dẫn và cột cây số ven quốc lộ Việt Nam. Hệ thống mượn trọn vật liệu của biển báo: mảng xanh đặc chữ trắng, viền phản quang trắng trong xanh, chữ hẹp đậm đọc nhanh từ xa, mũ đỏ của cột cây số, vàng cảnh báo. Đây là công cụ ở chế độ thao tác (Operate), ưu tiên điện thoại: người dùng đứng ở đại lý hoặc ngồi bàn với gia đình, cần đọc số trong một cái liếc.

Mật độ trung bình, nhịp đều: dải biển xanh đầu trang mang tên mẫu và khoảng giá, phía dưới là các khối thẻ trắng phẳng trên nền xám lạnh, mỗi hàng dữ liệu có số căn phải bằng chữ số đều bề rộng (tabular numerals). Không có ảnh xe (kiểu dáng xe chỉ hiện bằng ký hiệu trắng như hình trên biển báo), không đổ bóng, không trang trí ngoài chính các ký hiệu của biển báo. Hệ thống từ chối kiểu mặc định của ngành: ảnh xe to, thẻ trắng nổi bóng và nút xanh "Xem lăn bánh".

Sự trung thực về dữ liệu là một phần của ngôn ngữ thị giác: chỗ nào chưa có số thì hiện trạng thái "Chưa tính", "chưa xác minh", "Chưa xác minh thời hạn" bằng chính kiểu chữ và vị trí mà con số lẽ ra đứng.

**Key Characteristics:**
- Dải biển xanh `sign` với viền phản quang `sign-edge` ở đầu mỗi trang.
- Cột cây số chênh lệch ngân sách (KmPost) ở đầu mỗi hàng phiên bản.
- Bộ chọn nơi đăng ký là một khối biển chỉ dẫn gồm các hàng có mũi tên hướng.
- Số liệu luôn dùng Barlow Semi Condensed, chữ số đều bề rộng, căn phải.
- Phẳng hoàn toàn: chiều sâu đến từ màu và viền, không từ bóng đổ.
- Trạng thái thiếu dữ liệu được thiết kế như một thành phần, không bị giấu.

## Colors

Bảng màu của biển báo giao thông: một màu xanh chỉ dẫn làm chủ, đỏ và vàng dành riêng cho ý nghĩa ngân sách, mọi thứ còn lại là xám lạnh và chữ nhựa đường.

### Primary
- **Xanh biển chỉ dẫn** (`sign`): dải đầu trang mẫu xe/so sánh, khối chọn nơi đăng ký, nút chính, nút "So sánh" dính đáy, đầu bảng so sánh, phần thanh giá trong ngân sách, nút khoanh xe đã chọn, viền focus và màu bôi chọn văn bản. Cũng là `themeColor` của trình duyệt.
- **Xanh biển đậm** (`sign-deep`): thanh điều hướng trên cùng (nằm trên dải biển để tách lớp), trạng thái hover của nút "So sánh", chữ "Còn … tr" trong bảng so sánh, số đếm trong huy hiệu "So sánh".
- **Chữ trên biển** (`sign-ink`): chữ trắng trên mọi nền xanh; cũng là lớp viền trong của `sign-edge`.

### Secondary
- **Đỏ mũ cột cây số** (`post`): mũ "Còn" của KmPost, vạch ngân sách trên trục giá, chữ báo lỗi nhập liệu. Không dùng làm màu trang trí hay nút.
- **Vàng vượt ngân sách** (`amber`): mũ "Vượt" của KmPost, phần thanh giá vượt ngân sách (có sọc chéo), viền và nền 15% của nhãn "Chưa xác minh thời hạn".
- **Chữ trên vàng** (`amber-ink`): chữ trên nền vàng và chữ "Vượt … tr" / "Chưa xác minh thời hạn" trên nền trắng.

### Neutral
- **Nhựa đường** (`asphalt`): chữ chính, viền cột cây số.
- **Nền xám lạnh** (`ground`): nền trang, cột nhãn giữa của bảng so sánh, nền thanh "So sánh" dính đáy (95% kèm làm mờ phía sau).
- **Trắng thẻ** (`card`): mọi thẻ dữ liệu, thanh ngân sách, hàng tỉnh đang chọn.
- **Xanh nhạt tương tác** (`accent`): nền hover/focus của hàng liên kết (danh sách mẫu, xe cùng phân khúc) và nút bỏ xe.
- **Viền** (`line`): viền thẻ, viền nút khoanh chưa chọn, viền ô nhập.
- **Viền mảnh** (`line-soft`): đường kẻ giữa các hàng trong thẻ, rãnh nền của thanh giá.
- **Chữ phụ** (`muted-ink`): ghi chú, nhãn, thuộc tính phụ; đạt tương phản ≥ 7:1 trên `ground`.

### Named Rules
**The Budget Colors Rule.** Đỏ `post` và vàng `amber` chỉ mang nghĩa ngân sách (vạch ngân sách, "Còn", "Vượt") hoặc cảnh báo dữ liệu chưa xác minh. Không dùng chúng cho nút, liên kết hay trang trí.

**The White-on-Blue Rule.** Trên nền `sign`/`sign-deep`, mọi chữ đều trắng đặc 100%, kể cả chữ phụ và breadcrumb; không làm mờ chữ trắng bằng độ trong suốt. Viền focus trên nền xanh đổi sang trắng.

## Typography

**Display Font:** Barlow Semi Condensed (fallback Barlow, sans-serif), các độ đậm 500/600/700
**Body Font:** Barlow (fallback sans-serif), các độ đậm 400/500/600
Cả hai nạp qua `next/font/google` với tập ký tự `vietnamese`.

**Character:** Họ chữ hẹp, gốc từ chữ biển báo giao thông: Barlow Semi Condensed cho tên xe, số tiền và tiêu đề (như chữ trên biển), Barlow cho câu chữ. Toàn trang bật `font-variant-numeric: tabular-nums` trên `body` để các cột giá thẳng hàng.

### Hierarchy
- **Display** (700, 2.5rem, line-height 1.02, tracking -0.01em): tên mẫu xe trong dải biển. Trang chủ, trang so sánh dùng 2.25rem.
- **Headline** (600, 1.375rem): khoảng giá dưới tên mẫu.
- **Title** (600, 17px): tiêu đề mục (h2) như "Giá lăn bánh theo nơi đăng ký", "So sánh chi tiết". Tên hãng ở trang chủ dùng 700, 1.25rem.
- **Figure** (600, 1.125rem, căn phải): giá từng phiên bản, giá trong bảng so sánh, số ngân sách (1.25rem), tên tỉnh trong khối biển. Giá trong danh sách liên kết dùng 17px.
- **Body** (400, 15px): văn bản ưu đãi, ô bảng, thông số. Tên phiên bản dùng Body-strong (600, 16px).
- **Label** (400, 13px, `muted-ink`): ghi chú nguồn, "Cập nhật lúc…", thuộc tính phụ, nhãn hàng trong bảng (500).
- **Legend** (700, 11px, tracking 0.08em, chữ in hoa): chỉ dùng cho mũ "Còn"/"Vượt" của cột cây số, như chữ khắc trên cột thật.

### Named Rules
**The Number-in-Sign-Type Rule.** Mọi con số tiền đứng một mình (giá, ngân sách, chênh lệch) dùng Barlow Semi Condensed 600–700, chữ số đều bề rộng, căn phải trong cột của nó.

**The Vietnamese Money Rule.** Tiền viết theo `web/src/lib/format.ts`, không tự định dạng:
- Dưới 1 tỷ: làm tròn đến triệu, phân cách nghìn bằng dấu chấm, hậu tố " triệu" (bản rút gọn " tr"): "458 triệu", "898 triệu". Từ 1 tỷ trở lên thì đổi đơn vị.
- Từ 1 tỷ: chia cho tỷ, dấu phẩy thập phân kiểu Việt, tối đa 3 chữ số lẻ.
  - Số đứng riêng (ngân sách, khoảng giá): bỏ số 0 thừa: "1,2 tỷ", "1,055 – 1,407 tỷ".
  - Số trong cột để so (danh sách phiên bản, bảng so sánh, nhãn trục giá): `vnd(x, { fixed: true })`, luôn đủ 3 chữ số lẻ để thẳng hàng: "1,290 tỷ", "1,298 tỷ".
- Khoảng giá dùng gạch nối có khoảng trắng và chỉ ghi đơn vị một lần khi hai đầu cùng đơn vị: "458 – 545 triệu", "1,055 – 1,407 tỷ", "898 triệu – 1,079 tỷ".
- Chênh lệch tính theo triệu, có dấu: "+12", dùng dấu trừ thật "−42" (U+2212), không dùng gạch ngang.
- Thiếu giá thì hiện "—".
- Ngày giờ theo `vi-VN`, múi giờ Asia/Ho_Chi_Minh, dạng "23:03 07/12/2026".

## Layout

Thiết kế ưu tiên di động (390px), lề hai bên 16px, nội dung trong khung tối đa 64rem căn giữa. Dải biển đầu trang tràn hết chiều ngang, phần ruột nằm trong khung.

- **Di động:** một cột, các mục cách nhau 24px. Thứ tự trang mẫu xe: dải biển → thanh ngân sách → khối chọn nơi đăng ký → danh sách phiên bản → ưu đãi → thông số → xe cùng phân khúc. Thanh "So sánh" dính đáy màn hình; `scroll-padding-bottom: 6rem` giữ phần tử được focus không bị che.
- **Từ 768px:** hai cột, cột chính co giãn và cột phụ rộng 22rem, khoảng cách 32px. Khối chọn nơi đăng ký chuyển sang đầu cột phụ.
- **Từ 640px:** danh sách mẫu ở trang chủ và các thẻ "Xe đang so" chia 2–3 cột.
- **Nhịp bên trong thẻ:** đệm 12px, hàng dữ liệu cao theo đệm dọc 10–12px, ngăn bằng đường kẻ `line-soft`.
- **Vùng chạm tối thiểu 44px** (nút khoanh, nút sửa, nút bỏ xe, ô nhập); hàng tỉnh và nút "So sánh" cao 48px.

## Elevation & Depth

Hệ thống phẳng hoàn toàn, không có `box-shadow` nào. Chiều sâu đến từ ba thứ: tương phản mảng màu (xanh đặc trên nền xám, thẻ trắng trên nền xám), viền 1px `line`, và viền phản quang `sign-edge` (viền trắng 2px bên trong, viền xanh 2px bên ngoài) đánh dấu bề mặt là "biển". Ngoại lệ duy nhất có lớp chồng là thanh "So sánh" dính đáy: nền `ground` 95% với làm mờ phía sau nhẹ và viền trên `line`.

### Named Rules
**The Reflective Edge Rule.** Chỉ bề mặt đóng vai biển báo (dải đầu trang, khối chọn nơi đăng ký) mang `sign-edge`. Thẻ dữ liệu trắng chỉ có viền `line`, không bóng.

## Shapes

Góc gần vuông như tấm biển kim loại: thẻ, nút "So sánh", khối biển dùng bo nhẹ (`md`); nút và ô nhập dùng `lg`; hàng tỉnh bên trong khối biển bo 3px; nhãn nhỏ và thanh giá dùng `sm`. Hai hình dạng đặc trưng: cột cây số (bo 12px phía trên, 3px phía dưới, viền 1.5px `asphalt`, rộng 60px) và nút khoanh tròn (viền 2px). Thanh vượt ngân sách dùng sọc chéo 135° (vạch 2px đen 18% mỗi 6px) trên nền vàng.

## Components

### Buttons
Dứt khoát, đặc màu, như mặt biển.
- **Shape:** bo `lg`, cao tối thiểu 44px.
- **Primary:** nền `sign`, chữ trắng ("Lưu" trong thanh ngân sách). Hover: nền `sign` 80%.
- **Ghost:** chữ `sign` kèm biểu tượng bút ("Sửa"), hover nền `line-soft`.
- **Nút "So sánh" dính đáy (CTA: call to action, nút kêu gọi hành động):** liên kết khối, cao 48px, nền `sign`, chữ Figure trắng, hover `sign-deep`. Nhãn đổi theo trạng thái: "So sánh với xe cùng tầm giá" hoặc "So sánh N xe đã khoanh".
- **Focus:** viền 3px `sign` cách 2px (trắng khi trên nền xanh).

### Nút khoanh xe (shortlist toggle)
Vòng tròn 44px, viền 2px `line`, biểu tượng "+" màu `sign`; hover viền `sign`; khi chọn: nền `sign`, dấu tích trắng, `aria-pressed`. Nhấn thu nhỏ 95%. Tối đa 3 xe, lưu trên máy (localStorage, bọc try/catch, rơi về bộ nhớ tạm khi bị chặn), không gửi đi đâu.

### Cards / Containers
- **Corner Style:** bo `md`.
- **Background:** `card` trên nền `ground`.
- **Shadow Strategy:** không bóng (xem Elevation & Depth).
- **Border:** 1px `line`; hàng bên trong ngăn bằng `line-soft`.
- **Internal Padding:** 12px; thẻ trạng thái trống 16px.

### Inputs / Fields
- **Thanh ngân sách:** thẻ trắng. Khi chưa có ngân sách: câu hỏi "Ngân sách của bạn là bao nhiêu?", ô nhập số (bàn phím số) cao 44px, chữ Figure, hậu tố "triệu" nằm trong ô. Khi đã có: "Ngân sách" + số (Figure 1.25rem) + nút "Sửa".
- **Error:** câu báo lỗi 13px đậm màu `post`, gắn `aria-describedby`; nhận 100–20.000 triệu.
- **Select (bộ chọn thêm xe):** ô chọn gốc của trình duyệt, cao 44px, bo `md`, viền `line`, nằm trong khung viền đứt 2px.

### Bộ lọc trang chủ (HomeExplorer)
- **Bố cục:** desktop cột trái 17rem dính khi cuộn (thanh ngân sách + thẻ lọc), kết quả bên phải. Di động: thanh ngân sách, rồi nút "Lọc theo kiểu dáng, phân khúc…" cao 48px (`aria-expanded`, huy hiệu tròn `sign` đếm số lựa chọn), khung lọc thu gọn mặc định.
- **Nút lọc (chip):** cao 44px, bo `lg`, viền `line`, nền trắng; hover viền `sign`; đang chọn: nền `sign`, chữ trắng, dấu tích, `aria-pressed`. Mỗi nhóm là `fieldset` có `legend` 13px. Trong nhóm: khớp một trong các lựa chọn; giữa các nhóm: khớp tất cả.
- **Kết quả:** chưa lọc gì thì giữ danh sách theo hãng (2 cột). Có ngân sách hoặc bộ lọc: một cột, tên kèm hãng, "N mẫu phù hợp" (`aria-live`). Có ngân sách: cột cây số so phiên bản rẻ nhất với ngân sách, gồm cả xe vượt tối đa 10%, xe gần ngân sách nhất lên trước.
- **Trống:** "Không có mẫu nào khớp mọi điều kiện." + gợi ý + "Bỏ chọn tất cả".
- **URL:** `?kieu=suv,mpv&phan-khuc=B&nhien-lieu=ev&cho=7` (cùng `?ngan-sach=`) để chia sẻ được.

### Navigation
Thanh trên cùng cao 44px nền `sign-deep`, chữ trắng 15px: tên tạm "Giá xe" (Barlow Semi Condensed 700), "Mẫu xe", và "So sánh" căn phải kèm huy hiệu tròn trắng đếm số xe đã khoanh. Hover gạch chân. Breadcrumb 13px trắng trong dải biển, ngăn bằng "›". Có liên kết "Bỏ qua, tới nội dung chính" hiện khi focus.

### Dải biển mẫu xe (ModelSign)
Mảng `sign` tràn ngang có `sign-edge`: breadcrumb → tên mẫu (Display) → khoảng giá (Headline) → thuộc tính "kiểu dáng hạng X · N chỗ · nhiên liệu" → dòng "Giá tham khảo · Cập nhật … · nguồn". Thuộc tính nằm dưới tên, không phải dòng nhỏ phía trên tên.

### Ký hiệu kiểu dáng (BodyPictogram)
Hình bóng xe nhìn ngang, trắng đặc, bánh xe tách thân bằng vòng `sign` 3px, như hình xe trên biển báo. Đặt bên phải tên mẫu trong dải biển, cao 40px (56px từ 640px), `aria-hidden`. Mỗi kiểu dáng một hình: sedan, hatchback, SUV, MPV, bán tải, van. Không thay bằng ảnh chụp.

### Thông số chi tiết (chỉ khi mẫu có trong `data/specs.json`)
- **Điểm nổi bật:** lưới 2 cột (3 cột từ 640px), các ô trắng ngăn bằng khe 1px `line-soft`. Mỗi ô: nhãn 13px → số Headline (Barlow Semi Condensed 600, 1.375rem) + đơn vị 13px → dòng 12px từng phiên bản khi các phiên bản khác nhau (từ 4 phiên bản trở lên chỉ ghi "Tùy phiên bản"). Ô ngăn nhau bằng outline 1px `line-soft` trên nền trắng (ô trống cuối lưới vẫn trắng). Xe điện: công suất, 0–100, quãng đường, pin, mô-men; xe xăng/dầu: công suất, 0–100, dung tích, mô-men, khoảng sáng gầm. Ô cuối "Hỗ trợ lái an toàn: N tính năng" (chỉ đếm tính năng chủ động nguồn ghi "Có"; không ghi "/ tổng" vì nguồn không liệt kê đủ; ẩn khi bằng 0) có liên kết tới lưới an toàn. Nằm ngay dưới danh sách phiên bản.
- **Bảng nhiều phiên bản:** cột nhãn rộng tối thiểu 10rem, dính bên trái khi cuộn ngang; khung bảng cuộn ngang, trang không cuộn ngang.
- **Tính năng an toàn:** bảng, đầu bảng nền `sign` (tên phiên bản Barlow Semi Condensed), hàng "Túi khí" ghi số, rồi các nhóm (Tránh va chạm / Giữ làn, ga tự động / Quan sát, đỗ xe / Phanh, ổn định) có hàng tiêu đề nền `ground`. Có: chấm tròn `sign` 24px dấu tích trắng; không: gạch `muted-ink`; nguồn trống: "Không rõ" 12px.
- **Thông số kỹ thuật:** mỗi nhóm của bài nguồn là một `<details>` (nhóm đầu mở sẵn), hàng tóm tắt cao ≥ 44px, hover `accent`. Nhãn 13px `muted-ink`, giá trị căn phải nguyên văn nguồn; giá trị giống nhau ở mọi phiên bản thì gộp một ô (căn trái khi trên 3 phiên bản để không lọt khỏi vùng nhìn khi cuộn ngang).
- Dưới lưới an toàn và bảng thông số luôn có "Thông số chưa được xác minh với trang chính hãng." (khi `verified: false`) + "Cập nhật …" + tên miền nguồn; ghi chú đời xe/điểm lệch của nguồn hiện dưới bảng.

### Cột cây số (KmPost)
Thành phần đặc trưng. Đặt ở đầu hàng phiên bản khi người dùng đã nhập ngân sách. Mũ đỏ `post` ghi "CÒN" + số triệu còn dư; mũ vàng `amber` ghi "VƯỢT" + "+số triệu". Thân trắng, số 17px đậm. Có `aria-label` đầy đủ ("Còn cách ngân sách 145 triệu").

### Khối biển chọn nơi đăng ký (ProvinceSigns)
Thành phần đặc trưng. Khối `sign` có `sign-edge`, đệm 4px, gồm các hàng cao 48px: mũi tên hướng (lên, chéo, phải) + tên nơi (Figure) + giá trị căn phải. Hàng đang chọn đảo trắng, chữ `sign`. Là `radiogroup` thật: một hàng nhận tab, phím mũi tên chuyển chọn và focus. Hiện có Hà Nội, TP. Hồ Chí Minh, Tỉnh/thành khác; giá trị hiện "Chưa tính" cho đến khi có `fees.json`.

### Trục giá chung (PriceAxis)
Mỗi xe một thanh cao 12px trên cùng một trục từ 0 đến giá lớn nhất (+5%), rãnh `line-soft`. Phần trong ngân sách màu `sign`; phần vượt màu `amber` có sọc chéo. Vạch ngân sách đỏ `post` rộng 2px nhô quá thanh, có chú giải "Vạch đỏ: ngân sách …". Tên xe trái, giá Figure phải.

### Bảng so sánh
- **2 xe (đối xứng):** đầu bảng nền `sign`; cột nhãn ở giữa rộng 7.5rem nền `ground`, chữ 13px; xe trái căn phải, xe phải căn trái, như hai phía của một con đường.
- **3 xe:** cột nhãn trái dính khi cuộn ngang, các giá trị căn phải, bề rộng tối thiểu 34rem.
- Hàng "Giá niêm yết" có dòng phụ "đắt hơn N tr" so với xe rẻ nhất; hàng "So với ngân sách" ghi "Còn N tr" (`sign-deep`) hoặc "Vượt N tr" (`amber-ink`).

### Nhãn trung thực (honesty states)
Thành phần hệ thống, không phải lỗi:
- **"Chưa tính"** ở vị trí giá lăn bánh (khối tỉnh, bảng so sánh), kèm câu giải thích vì sao chưa có số.
- **"(thông số chưa xác minh)"** trong dải biển và "Thông số chưa được xác minh với trang chính hãng." dưới bảng thông số.
- **"Chưa xác minh thời hạn"**: nhãn bo `sm`, viền `amber`, nền vàng 15%, chữ 12px đậm `amber-ink`, dưới mỗi nhóm ưu đãi (văn bản gốc từ nguồn, kèm tên miền nguồn).
- **"Nguồn chưa ghi ưu đãi nào cho mẫu này." / "Nguồn không ghi" / "Chưa có"** khi trống.

## Do's and Don'ts

### Do:
- **Do** đặt mọi giá kèm "Giá tham khảo", "Cập nhật …" (giờ Việt Nam) và tên miền nguồn có liên kết.
- **Do** định dạng tiền chỉ qua `vnd()`, `vndRange()`, `deltaTrieu()` trong `web/src/lib/format.ts`.
- **Do** dùng Barlow Semi Condensed và chữ số đều bề rộng cho mọi con số, căn phải trong cột.
- **Do** hiện "Chưa tính" / "chưa xác minh" / "Chưa xác minh thời hạn" đúng chỗ con số lẽ ra đứng khi dữ liệu chưa đủ.
- **Do** giữ vùng chạm tối thiểu 44px và focus nhìn thấy được (3px `sign`, trắng trên nền xanh).
- **Do** để chuyển động chỉ là đổi màu và thu nhỏ khi nhấn; `prefers-reduced-motion` tắt mọi chuyển động.
- **Do** dùng `sign-edge` cho bề mặt đóng vai biển báo, và mũi tên hướng như ký hiệu của biển chỉ dẫn.

### Don't:
- **Don't** hiển thị số lăn bánh, phí hay thời hạn ưu đãi khi chưa có nguồn chính thức; không điền số ước đoán.
- **Don't** dùng `post` hay `amber` ngoài ý nghĩa ngân sách và cảnh báo xác minh.
- **Don't** thêm bóng đổ, thẻ nổi hay ảnh xe lớn kiểu trang bán xe thông thường.
- **Don't** dùng ảnh của báo chí.
- **Don't** làm mờ chữ trắng trên nền xanh bằng độ trong suốt.
- **Don't** viết số tiền kiểu "1.079.000.000 đ" hay "1.079 tỷ"; dùng "1,079 tỷ".
- **Don't** đặt dòng chữ nhỏ in hoa phía trên tiêu đề; thuộc tính mẫu xe nằm dưới tên.
