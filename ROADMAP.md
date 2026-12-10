# ROADMAP.md: Thứ tự triển khai

> Đọc kèm CLAUDE.md. Mỗi bước có: việc cần làm, prompt gợi ý cho Claude Code, tiêu chí hoàn thành.
> Đánh dấu [x] khi xong. Không nhảy bước khi bước trước chưa đạt tiêu chí.

---

## Giai đoạn 0: Chuẩn bị (làm tay, trước khi code)
- [ ] Đọc robots.txt + điều khoản: oto.com.vn, bonbanh.com, xe.chotot.com
  - [x] robots.txt (07/12/2026): cả 3 cho phép trang cần dùng. Chợ tốt cấm query lọc (`carbrand=`, `condition_ad=`, `price=`…) → chỉ dùng URL dạng path. Điều khoản sử dụng: chưa đọc.
- [x] Tạo repo GitHub, thêm CLAUDE.md + ROADMAP.md (github.com/dangviethieu/car, push qua SSH alias `github-dangviethieu`)
- [ ] Chọn nhà cung cấp LLM, tạo API key, đặt ngưỡng chi phí/tháng
  - [x] Chọn: Claude API (dự kiến Haiku 5.5, so thử với Opus 5.5 ở bước 3). Gói Pro không dùng cho crawler; bỏ reviewer PR.
  - [ ] Tạo API key trên Console, đặt giới hạn chi tiêu, lưu secret `LLM_API_KEY` (cần trước bước 3)
- [x] Cài skill UI trong repo (07/12/2026: impeccable 4.13.1 bản Claude Code, design-taste-frontend 2.5.1; đã đọc code trước khi cài; Node 22 qua `fnm`, chạy `eval "$(fnm env)"` trước khi dùng npx):
  ```bash
  npx skills add https://github.com/pbakaus/impeccable --skill impeccable
  npx skills add https://github.com/Leonxlnx/taste-skill --skill design-taste-frontend
  ```
- [ ] (Không bắt buộc ngay) Mua tên miền

**Xong khi:** repo có 2 file hướng dẫn, đã có API key, đã biết nguồn nào được phép crawl.

---

## Giai đoạn 1: Nền dữ liệu

### Bước 1: Chuẩn hóa tên xe ✅
> Prompt: *"Đọc CLAUDE.md. Làm mục 16 bước 1: `crawler/normalize.py` + `data/config/aliases.json`. Hàm chuẩn hóa hãng/mẫu/phiên bản về id dạng `hang-mau-phienban`, có unit test."*

**Xong khi:** "VF8", "VF 8", "Vinfast VF 8" → cùng một id; test chạy qua.

### Bước 2: Crawler giá oto.com.vn ✅ (VinFast, Toyota, Hyundai, Honda)
> Prompt: *"Làm mục 16 bước 2: `crawler/sources/prices/oto_com_vn.py` cho VinFast, xuất `data/prices.json` theo schema mục 5. Có `fetch()`, `parse()`, test với HTML mẫu trong `tests/fixtures/`, rate limit, fail rõ ràng khi trang đổi cấu trúc."*

**Xong khi:** chạy `python crawler/main.py` ra `prices.json` đúng schema.

### Bước 2.5: Kiểm tra chất lượng ⚠️ BẮT BUỘC
> Prompt: *"Viết `crawler/qa.py` kiểm tra `prices.json`: đếm phiên bản theo hãng, tìm id trùng/gần giống, giá bất thường (< 100 triệu hoặc > 20 tỷ), trường thiếu. In báo cáo."*

- [ ] Kiểm tra ngẫu nhiên 5 phiên bản khớp với trang nguồn (đã khớp bảng HTML thô cả 4 hãng; cần người mở trình duyệt xem lại: `python crawler/qa.py --sample 5`)
- [x] Không có id trùng (VinFast, Toyota, Hyundai, Honda: `qa.py` ĐẠT)
- [x] Sửa file HTML mẫu → crawler báo lỗi, KHÔNG ghi đè dữ liệu cũ (test `test_main_keeps_old_data_on_failure`)

Sau đó mở rộng sang Toyota, Hyundai, Honda (mỗi hãng chạy lại bước 2.5).

### Bước 3: Tách khuyến mãi bằng LLM
> Prompt: *"Làm mục 16 bước 3: `crawler/extract/promotions.py` dùng LLM tách khuyến mãi theo schema mục 5, validate Pydantic, lọc ưu đãi hết hạn, cache theo hash `raw_text`."*

**Xong khi:** mỗi phiên bản có `promotions[]` hợp lệ; chạy lần 2 không gọi LLM cho văn bản cũ; ưu đãi hết hạn bị loại.

---

## Giai đoạn 2: Web chạy được

### Bước 4: Thiết kế + khung Next.js (đang làm)
- [x] `PRODUCT.md` (impeccable init): người dùng chính = người đang chọn xe; chưa có tên thương hiệu; giọng tư vấn, gần gũi
- [x] Shape vòng 1 (khám phá): crawl thông số TRƯỚC khi dựng web; KM hiển thị văn bản thô + nhãn "Chưa xác minh thời hạn" (chừa chỗ cho dữ liệu bước 3); so sánh = công cụ tự chọn 2–3 xe (noindex) + trang cặp soạn sẵn cho SEO
- [x] Thông số cấp mẫu (hướng A): `data/config/models.json` 52 mẫu + `crawler/specs.py` (suy nhiên liệu/số chỗ/kiểu dáng theo tên phiên bản). bonbanh chỉ có 35/52 mẫu, bố cục không đồng nhất nên không crawl tự động.
- [ ] **Làm tay:** xác minh `models.json` (đang `verified: false` cả 52 mẫu), đổi thành `true` khi đã đối chiếu trang chính hãng
- [ ] (Sau) Thông số chi tiết cho bảng so sánh: kích thước, động cơ, công suất, hộp số
- [x] Shape vòng 2: chọn hướng **Biển chỉ dẫn đường bộ** (seed:7440d69b7b13bc52, code-led, phác: `.impeccable/mocks/decision/assigned.html`)
- [x] Duyệt brief thiết kế → dựng Next.js (Prompt 2): `web/` Next 16.5 static export, 61 trang (trang chủ, 52 trang mẫu xe, `/so-sanh`, 4 trang cặp). Lint sạch, `impeccable detect` 0 lỗi.
- [x] Finish review (impeccable, 3 vòng: fix → fix → **ship**) + DESIGN.md + `.impeccable/design.json` (Prompt 3). Đã soát thêm bằng taste-skill (chỉ các mục a11y/nhất quán; luật trang marketing không áp cho công cụ)
> Prompt 1: *"Chạy `/impeccable shape` cho trang mẫu xe và trang so sánh, dùng dữ liệu thật trong `prices.json`. Đề xuất design plan, CHƯA code."*

> Prompt 2 (sau khi duyệt plan): *"Dựng Next.js static export theo plan: trang hãng, trang mẫu xe, trang so sánh 2–3 xe, bộ lọc. URL theo mục 10.1."*

> Prompt 3: *"Chạy `/impeccable document` để tạo DESIGN.md."*

**Xong khi:** `npm run build` ra trang tĩnh; xem tốt trên mobile.

### Bước 5: Tính lăn bánh + trả góp
- [ ] **Làm tay:** thu thập văn bản chính thức về phí → điền `data/config/fees.json`
> Prompt: *"Làm mục 6: hàm tính lăn bánh đọc `fees.json` (có ngày hiệu lực, cờ ưu đãi xe điện). Thêm công cụ trả góp. Có unit test với số liệu mẫu."*

**Xong khi:** kết quả tính khớp tính tay cho 3 xe ở 3 tỉnh khác nhau.

### Bước 6: Tự động hóa + deploy
> Prompt: *"Làm `crawl.yml` và `deploy.yml` theo mục 12, deploy GitHub Pages."*

- [x] Viết `crawl.yml` (test → crawl → QA → commit nếu QA đạt → gọi deploy; cảnh báo Telegram nếu có secret) + `deploy.yml` (basePath/URL lấy từ cấu hình Pages)
- [x] Bật Pages + push: deploy đầu tiên thành công 08/12, https://dangviethieu.github.io/car/
- [x] Chạy tay workflow lần đầu → không bị chặn IP (08/12: 164 phiên bản, QA đạt, tự deploy)
- [x] Chạy `/impeccable polish` trước khi công khai (08/12)

**Xong khi:** web online, tự cập nhật giá 2 lần/ngày.

---

## 🛑 MỐC ĐÁNH GIÁ (1–2 tuần)
- [ ] Crawler chạy ổn định, không lỗi liên tục?
- [ ] Dữ liệu đúng khi đối chiếu ngẫu nhiên?
- [ ] Chi phí LLM trong ngưỡng?
- [ ] Bị chặn IP? → nếu có, cân nhắc chuyển crawler sang VPS ở Việt Nam sớm
- [ ] Gắn Google Search Console (nếu đã có tên miền)

Chỉ đi tiếp khi các mục trên ổn.

---

## Giai đoạn 3: Dữ liệu khác biệt

### Bước 7: Giá rao thực tế → chỉ số "giá này tốt không"
> Prompt: *"Làm crawler tin rao bonbanh + chợ tốt (mục 4.2), chỉ xe mới đời hiện hành, lọc ngoại lai, xuất `listings.json` (min/trung vị/deal_gap_pct). Hiển thị trên trang mẫu xe kèm biểu đồ."*

### Bước 8: Tin tức
> Prompt: *"Làm pipeline tin tức mục 9: RSS VnExpress + Autopro, loại trùng, LLM gắn thẻ + tóm tắt tự viết, `news.json`, trang `/tin-tuc` và khối tin trên trang mẫu xe. Thêm `news.yml`."*

**Lưu ý:** chỉ tiêu đề + tóm tắt tự viết + link. Không chép toàn văn, không dùng ảnh của báo.

---

## Giai đoạn 4: Giữ chân người dùng

### Bước 9: PWA + Web Push + thông báo
- [ ] **Làm tay:** chọn OneSignal hay Supabase để lưu subscription
> Prompt: *"Làm mục 8: manifest, service worker, nút 'Theo dõi giá xe này', trang hướng dẫn thêm vào màn hình chính cho iOS, `notify.py` sinh sự kiện và gửi push theo topic `model_id`."*

- [ ] Test thật trên iPhone (đã thêm vào màn hình chính) + Android
- [ ] Thêm kênh Telegram (tùy chọn)

### Bước 10: Doanh số, triệu hồi, SEO nâng cao
> Prompt: *"Làm `sales.json`, `recalls.json` (mục 4.3), trang `/doanh-so/{yyyy-mm}`, `/trieu-hoi`, nhãn triệu hồi trên trang mẫu xe. Thêm structured data, sitemap, OG image theo mục 10.3."*

- [ ] Kiểm tra mục 10.2: KHÔNG sinh trang hàng loạt theo tỉnh/cặp xe

---

## Giai đoạn 5: Mở rộng (khi có traffic)
- [ ] Chuyển hosting sang Cloudflare Pages + gắn quảng cáo
- [ ] Chi phí sở hữu 5 năm, quiz chọn xe, lịch xe sắp ra mắt
- [ ] VPS + PostgreSQL: tài khoản người dùng, cổng đại lý tự đăng khuyến mãi
- [ ] Zalo OA, bản tin email tuần

---

## Trạng thái hiện tại (cập nhật 08/12/2026)

**Đang ở:** Bước 6 xong (web online, crawl 2 lần/ngày, polish xong). Đang chờ MỐC ĐÁNH GIÁ 1–2 tuần. Bước 4 xong (web dựng + finish review ship + DESIGN.md). Bước 3 (LLM khuyến mãi) đã tạm bỏ qua theo quyết định của chủ dự án.

**Việc tiếp theo, theo thứ tự đề xuất:**
1. ~~Sửa nhỏ còn mở từ DESIGN.md~~ (xong 08/12: focus Button/Input dùng viền `sign` chung, hover nút chính `sign-deep`, xóa select/tabs/label).
2. **Làm tay:** xác minh `data/config/models.json` (52 mẫu đang `verified: false`), đối chiếu 5 phiên bản ngẫu nhiên (`python crawler/qa.py --sample 5`), đọc điều khoản sử dụng oto.com.vn / bonbanh / chợ tốt.
3. **Làm tay:** thu thập văn bản phí lăn bánh chính thức → Bước 5 (`fees.json`, tính lăn bánh + trả góp). Đến lúc đó bộ chọn tỉnh vẫn hiện "Chưa tính".
4. **Làm tay:** tạo API key Claude, đặt giới hạn chi tiêu, lưu secret `LLM_API_KEY` → Bước 3 (tách khuyến mãi).
5. ~~Bước 6~~ xong 08/12: https://dangviethieu.github.io/car/. Tùy chọn: secret `TELEGRAM_BOT_TOKEN` + `TELEGRAM_ADMIN_CHAT_ID`.
6. Theo dõi MỐC ĐÁNH GIÁ 1–2 tuần (crawl ổn định?). Trong lúc chờ, việc code được: bổ sung trang hãng + 404 + dòng màu vào DESIGN.md; UI còn thiếu không bị chặn: trả góp, `/khuyen-mai`, sitemap/robots.

**Cách chạy lại trên máy:**
- Crawler: `.venv/bin/python crawler/main.py` rồi `.venv/bin/python crawler/qa.py`; test: `.venv/bin/pytest -q`.
- Web: `eval "$(fnm env)" && fnm use 22`, rồi trong `web/`: `npm run build` (ra `web/out`), xem thử: `cd web/out && python3 -m http.server 4173`.
- Skill UI (bị gitignore): khôi phục bằng `npx skills install` (theo `skills-lock.json`); impeccable dùng bản `.claude/skills/impeccable` của repo gốc.

## Ghi chú tiến độ
| Ngày | Bước | Ghi chú / vấn đề gặp phải |
|---|---|---|
| 2026-12-10 | Thông số chi tiết: mở rộng 81 mẫu | `crawler/discover_specs.py` dò URL bài từ trang giá hãng → trang giá mẫu (82/128 mẫu có bài; 34 trang mẫu không có bài, 12 mẫu không có trang riêng). Parser chịu nhiều bố cục: bỏ bảng giá/màu, gom bảng theo số cột, tiêu đề nhóm trong bảng, nhãn 2 tầng; khớp cột ↔ phiên bản bằng token (bỏ tên hãng/mẫu, 1.5L=1.5, 4x2, hybrid=hev), bài 1 cột áp cho mọi phiên bản. Thêm 10 tính năng an toàn cơ bản (ABS, EBD, cân bằng điện tử, khởi hành ngang dốc, áp suất lốp, camera lùi, cảm biến đỗ xe…); khoảng hợp lý cho số (ngoài khoảng → null, cảnh báo; vd. Atto 2 chiều dài cơ sở 1.675). Bỏ Peugeot 408 (bài 2019). Còn mở: **80 mẫu `checked: null`** (người cần mở bài, đối chiếu đời xe); ~20 cột không khớp phiên bản (bài cũ hơn bảng giá: Camry, K3, Fortuner…); túi khí chỉ ghi "Có" thì không có số. 127 test pass. |
| 2026-12-10 | Thông số chi tiết (thử với BYD Seal) | `crawler/sources/specs/oto_com_vn_specs.py`: bài thông số oto.com.vn (h2 + bảng, trải rowspan/colspan, nhãn 2 tầng) → `data/specs.json` (nhóm nguyên văn + `key_specs` + `safety` chuẩn hóa theo `crawler/spec_keys.py`). URL bài khai báo tay ở `data/config/spec_sources.json` (không có quy tắc URL). `python crawler/main.py --job specs`, workflow `specs.yml` thứ Hai 6h; mẫu lỗi giữ bản cũ. Web: ký hiệu kiểu dáng trong dải biển (không dùng ảnh: ảnh oto.com.vn/báo có bản quyền, ảnh chính hãng cần đọc điều khoản), Điểm nổi bật, lưới an toàn, bảng thông số thu gọn. 125 test pass. Còn mở: mở rộng `spec_sources.json` sang 127 mẫu còn lại (cần dò URL + kiểm đời xe từng mẫu), dùng `specs.json` trong bảng so sánh, quy tắc khóa cho xe xăng (công suất Hp/rpm, dung tích) chưa thử trên bài thật. |
| 2026-12-08 | +12 hãng phổ thông | Kia, Mazda, Mitsubishi, Ford, Suzuki, MG, BYD, Nissan, Peugeot, Subaru, Isuzu, Lexus: 76 mẫu mới → 360 phiên bản / 128 mẫu / 16 hãng, 0 tên chưa khớp, QA đạt. Parser: đơn vị giá suy từ độ lớn con số (tiêu đề cột nguồn hay sai: Isuzu, Lexus), bỏ hậu tố 'đ', dòng 'Liên hệ' không tính lỗi (Nissan), `skip_patterns` (xe dự án Mitsubishi, Super Carry), `require_brand` cho mẫu tên số (Mazda 2, MG 5, Peugeot 2008), màu 'N tông màu', bỏ ký tự trắng vô hình. `models.json` 76 mẫu nháp (verified=false). Web: hàng liên kết hãng trên trang chủ, kiểu dáng theo phiên bản (Mazda 2 Sedan/Hatchback). Còn mở: phiên bản chỉ khác năm (BYD MY2025/MY2026, Subaru VIN 2024/2025) đang là phiên bản riêng; Suzuki XL7 Hybrid nguồn ghi trùng '1 tông màu' (bỏ dòng 607,9 tr). 108 test pass. |
| 2026-12-08 | Bộ lọc trang chủ (MVP 7.1) | Ngân sách (dùng chung trang mẫu xe, xe vượt ≤10% vẫn hiện, gần ngân sách xếp trước, cột cây số) + kiểu dáng / phân khúc / nhiên liệu / số chỗ (chip `aria-pressed`, OR trong nhóm, AND giữa nhóm). URL `?kieu=&phan-khuc=&nhien-lieu=&cho=`. Chưa lọc: danh sách theo hãng render sẵn (SEO). Di động: khung lọc thu gọn. DESIGN.md thêm mục bộ lọc, sửa đường dẫn format.ts. Còn lại không bị chặn: trả góp, `/khuyen-mai`, sitemap/robots. |
| 2026-12-08 | Sửa Prado M | Bảng giá chính hãng toyota.com.vn 4/2026 (PDF, tr. 5): 3,46 tỷ = 'Land Cruiser Prado M (các màu khác)'. Thêm `name_fixes` trong aliases.json (sửa tên nguồn ghi sai, có lý do + bằng chứng; cảnh báo khi không còn khớp). `toyota-land-cruiser-cua-so-troi-don` → `toyota-land-cruiser-prado-m`. Land Cruiser giờ 4,58–4,71 tỷ. 80 test pass. |
| 2026-12-08 | Tách màu sơn | `crawler/colors.py` tách màu khỏi tên phiên bản ('1.8G (Trắng ngọc trai)', 'CVT Top Trắng ngọc trai', 'Đỏ, đen'); parser gộp dòng cùng phiên bản → `Variant.colors` [{name, msrp_vnd}], `msrp_vnd` = màu rẻ nhất; dòng chỉ ghi màu thuộc phiên bản ngay trên (Alphard). 164 → 128 phiên bản; id đổi (vd. `toyota-raize-base`, `toyota-corolla-altis-1-8g`). QA: msrp = màu rẻ nhất, phụ phí màu > 10% cảnh báo, so giá từng màu. Web: dòng 'Màu: … +8 tr', giá cao nhất của mẫu tính cả phụ phí màu. 77 test pass. |
| 2026-12-08 | Bước 6: chạy thử + polish | crawl trên Actions không bị chặn, QA đạt, tự deploy. Polish: thêm trang hãng `/gia-xe/{hang}/` (bảng giá mọi phiên bản, khoanh được, 2 cột từ md), breadcrumb thống nhất 'Giá xe › Hãng' có link, 404 tiếng Việt kèm danh sách mẫu, trang chủ thêm 'Giá tham khảo' + nguồn, placeholder ngân sách chữ thường, nút So sánh ẩn khi không có gợi ý. Detector sạch. |
| 2026-12-08 | Bước 6: workflows | Sửa nhỏ DESIGN.md (focus/hover, xóa ui thừa). `crawl.yml` 6h+12h: test, crawl (hãng lỗi giữ dữ liệu cũ, job đỏ), QA phải đạt mới commit, gọi `deploy.yml` qua workflow_call (push bằng GITHUB_TOKEN không kích hoạt workflow khác). `deploy.yml`: build với base_path từ configure-pages. Build thử basePath `/car`: canonical đúng, không sót link. 58 test pass. Chưa push. |
| 2026-12-07 | Bước 4: review + DESIGN.md | taste: sửa viền focus trên nền xanh, vùng chạm 44px, tương phản ≥7:1, skip link, og meta. Finish review: 7 điểm (thứ tự mobile, bộ chọn tỉnh thành radiogroup, 'CÒN' không dấu trừ, CTA thẳng cột, tỷ bỏ số 0 thừa / cột giữ 3 số lẻ, ưu đãi trong bảng so sánh, breadcrumb) + sửa crawler bỏ ô ưu đãi chỉ có '-'. Verdict: ship. |
| 2026-12-07 | Bước 4: dựng web | Next.js 16.5 (static export, tắt cacheComponents), Tailwind 4, shadcn (base-nova). Hướng 'biển chỉ dẫn': cột cây số chênh ngân sách, bộ chọn tỉnh dạng biển (lăn bánh 'Chưa tính' tới khi có fees.json), so sánh 2 xe đối xứng / 3 xe cột nhãn cố định, trục giá chung có vạch ngân sách. Ngân sách + xe khoanh lưu localStorage; `?ngan-sach=600` trên URL. |
| 2026-12-07 | Bước 4: thông số mẫu | `models.json` 52 mẫu: 30 mẫu có bằng chứng bonbanh, 22 mẫu nháp; tất cả chưa xác minh. Gắn vào prices.json; QA thêm kiểm tra thông số. 57 test pass. |
| 2026-12-07 | Bước 4 (bắt đầu) | Cài 2 skill UI, viết PRODUCT.md, shape vòng 1. Lưu ý: bước 3 (LLM khuyến mãi) chưa làm, đi trước sang giai đoạn 2 theo yêu cầu. |
| 2026-12-07 | Bước 2 + 2.5 (Toyota, Hyundai, Honda) | Parser viết lại: trải rowspan thành lưới, tự nhận đơn vị giá (VNĐ / triệu, dấu `.` hoặc `,`). 164 phiên bản / 52 mẫu, 0 tên chưa khớp. QA ĐẠT, 2 cảnh báo cùng giá (đúng theo nguồn). Còn mở: ~~màu sơn đang tách thành phiên bản riêng~~ (xong 08/12); ~~'Land Cruiser Cửa sổ trời đơn' có thể là Prado~~ (xong 08/12: là Prado M). 42 test pass. |
| 2026-12-07 | Bước 2.5 (VinFast) | `crawler/qa.py`: id trùng/gần giống, giá ngoài 100tr–20 tỷ, trường thiếu, dữ liệu cũ >2 ngày, so snapshot trước (`--compare`), mẫu đối chiếu tay (`--sample`). VinFast: 0 lỗi, 0 cảnh báo. 34 test pass. |
| 2026-12-07 | Bước 2 (VinFast) | `oto_com_vn.py`, `fetcher.py`, `schema.py`, `main.py`: 24 phiên bản VinFast, 27 test pass. Ưu đãi lưu thô ở `promo_raw` (có đợt đã hết hạn) → bước 3 tách + lọc. fuel/body/seats/segment để null, chờ nguồn thông số. |
| 2026-12-07 | Khởi tạo + Bước 1 | git init, khung thư mục, `normalize.py` + `aliases.json` (VinFast/Toyota/Hyundai/Honda), 17 test pass. Node chưa cài. |
