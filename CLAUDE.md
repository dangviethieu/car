# CLAUDE.md: Web so sánh & chọn mua ô tô (thị trường Việt Nam)

## 1. Mục tiêu dự án
Website giúp người mua xe ở Việt Nam ra quyết định dựa trên **dữ liệu có cấu trúc theo thời gian**, không chỉ là bảng giá:
- So sánh các phiên bản xe: thông số, giá niêm yết, khuyến mãi hiện hành
- Ước tính **giá lăn bánh** theo tỉnh/thành
- **Lịch sử giá & khuyến mãi**, và **giá rao thực tế** so với niêm yết
- **Doanh số**, **triệu hồi**, **tin tức** gắn theo từng mẫu xe
- Thông báo khi xe đang theo dõi có thay đổi

Ngôn ngữ giao diện: tiếng Việt. Đơn vị tiền: VND.

**Lợi thế cạnh tranh:** báo chí viết bài theo tháng; trang này biến dữ liệu thành công cụ (biểu đồ, chỉ số, cảnh báo) mà báo không có.

## 2. Tech stack
| Phần | Công nghệ |
|---|---|
| Frontend | Next.js (static export, `output: "export"`), TypeScript, Tailwind CSS, shadcn/ui |
| PWA | Web App Manifest + Service Worker (cần cho Web Push trên iOS) |
| Biểu đồ | Recharts (hoặc Tremor) |
| Tìm kiếm | Fuse.js (chạy phía client) |
| Crawler | Python 3.11+, `httpx`, `selectolax`, `feedparser` (RSS), `pydantic`; Playwright chỉ dùng khi trang bắt buộc render JS |
| Đọc PDF | `pypdf` hoặc `pdfplumber` (chính sách khuyến mãi của hãng) |
| LLM | Trích xuất khuyến mãi, gắn thẻ tin tức. Key lưu trong GitHub Secrets `LLM_API_KEY` |
| Gửi push | `pywebpush` (VAPID), chạy trong GitHub Actions; hoặc dịch vụ OneSignal |
| Lịch chạy | GitHub Actions (cron) |
| Hosting | Giai đoạn 1: GitHub Pages; giai đoạn 2: Cloudflare Pages; giai đoạn 3: VPS (xem mục 13) |

## 3. Cấu trúc repo
```
repo/
├─ crawler/
│  ├─ sources/
│  │  ├─ prices/        # oto_com_vn.py, bonbanh.py, vinfast_pdf.py
│  │  ├─ listings/      # bonbanh_listings.py, chotot.py
│  │  ├─ news/          # vnexpress_rss.py, autopro_rss.py, dantri.py, thanhnien.py …
│  │  ├─ sales.py       # doanh số theo mẫu (từ tin hãng công bố / báo)
│  │  └─ recalls.py     # tin triệu hồi
│  ├─ extract/          # LLM: tách khuyến mãi, gắn thẻ tin, trích doanh số/triệu hồi
│  ├─ normalize.py      # chuẩn hóa tên hãng/mẫu/phiên bản → id thống nhất
│  ├─ notify.py         # so sánh snapshot cũ/mới → sinh sự kiện → gửi push/email
│  ├─ main.py           # entrypoint, chạy được cả trên Actions lẫn cron VPS
│  └─ requirements.txt
├─ data/
│  ├─ prices.json  listings.json  sales.json  recalls.json  news.json
│  ├─ history/YYYY-MM-DD.json
│  ├─ events/YYYY-MM-DD.json      # sự kiện đã sinh (giảm giá, KM mới, triệu hồi…)
│  └─ config/
│     ├─ fees.json                # phí lăn bánh theo tỉnh, có ngày hiệu lực
│     ├─ aliases.json             # ánh xạ tên xe khác nhau giữa các nguồn → id
│     └─ compare_pairs.json       # các cặp so sánh được tạo trang riêng (SEO)
├─ web/
│  ├─ public/manifest.webmanifest
│  ├─ public/sw.js
│  └─ …
├─ DESIGN.md
└─ .github/workflows/
   ├─ crawl.yml                   # giá, khuyến mãi, tin rao
   ├─ news.yml                    # tin tức (chạy dày hơn)
   └─ deploy.yml                  # build + deploy Pages sau khi data đổi
```

## 4. Nguồn dữ liệu
### 4.1 Giá & khuyến mãi
| Nguồn | Dùng cho | Ghi chú |
|---|---|---|
| oto.com.vn (`/bang-gia-xe-o-to-{hang}-moi-nhat`) | **Nguồn chính**: giá theo phiên bản + ưu đãi, phủ hầu hết các hãng | HTML tĩnh. Có ưu đãi đã hết hạn nằm lẫn, bắt buộc lọc theo ngày |
| bonbanh.com (`/gia-xe-oto-{hang}-{mau}`) | Thông số kỹ thuật | Bảng lăn bánh và khuyến mãi trên trang có lỗi/cũ, KHÔNG dùng |
| vinfastauto.com (PDF chính sách) | Xác minh khuyến mãi VinFast | Đọc PDF |
| Website chính hãng | Xác minh giá niêm yết, khuyến mãi tháng | Khảo sát dần từng hãng |

### 4.2 Giá rao thực tế
| Nguồn | Ghi chú |
|---|---|
| bonbanh.com (`/oto/{hang}-{mau}`, lọc theo tỉnh) | Danh sách HTML tĩnh: tên, giá, nơi bán |
| xe.chotot.com | Giá nằm trong thẻ meta `og:price:amount` |

Chỉ dùng tin **xe mới, đời hiện hành**. Lọc ngoại lai (giá < 50% hoặc > 120% giá niêm yết) trước khi tính trung vị.

### 4.3 Doanh số & triệu hồi
- **Doanh số:** VAMA và các hãng công bố hằng tháng (qua thông cáo/báo). Trích bằng LLM, lưu kèm link nguồn và kỳ báo cáo.
- **Triệu hồi:** Cục Đăng kiểm Việt Nam phê duyệt và công bố các đợt triệu hồi; báo chí đưa tin. Lưu: hãng, mẫu, đời xe, số lượng, lỗi, ngày, link.
- Từ 1/7/2026 xe thuộc diện triệu hồi chưa khắc phục có thể bị từ chối đăng kiểm, nên đây là thông tin có giá trị thực cho người mua xe cũ.

### 4.4 Tin tức
| Nguồn | Cách lấy |
|---|---|
| VnExpress Xe | RSS `https://vnexpress.net/rss/oto-xe-may.rss` |
| Autopro | RSS `https://autopro.com.vn/index.rss` (lọc mục ô tô) |
| Dân trí, Thanh Niên, Tiền Phong, Znews | Crawl trang chuyên mục (chưa thấy RSS) |

**KHÔNG crawl:** Facebook, Zalo, các trang yêu cầu đăng nhập.

### 4.5 Quy tắc crawl (bắt buộc)
- Kiểm tra `robots.txt` và điều khoản của từng nguồn trước khi bật module đó.
- Giới hạn tốc độ: tối đa ~1 request/2–3 giây mỗi domain. User-Agent rõ ràng, có cache, có retry với backoff.
- Lưu `source_url` và `fetched_at` cho mọi bản ghi. Giao diện luôn hiển thị "Cập nhật lúc…" và "Giá tham khảo".
- **Tin tức: chỉ lưu tiêu đề + tóm tắt 1–2 câu tự viết (bằng LLM, không chép câu gốc) + link bài gốc.** Không lưu toàn văn, không lưu ảnh của báo.
- Không lưu số điện thoại hay thông tin cá nhân của người đăng tin.

## 5. Data model (JSON)
```jsonc
// prices.json
{
  "generated_at": "2026-12-07T06:00:00+07:00",
  "variants": [{
    "id": "vinfast-vf6-eco",
    "brand": "VinFast", "model": "VF 6", "variant": "Eco",
    "fuel": "ev",              // gasoline | diesel | hybrid | ev | reev
    "body": "suv", "seats": 5, "segment": "B",
    "msrp_vnd": 646000000,
    "promotions": [{
      "type": "percent_discount", // cash_discount | percent_discount | registration_fee_support | gift | financing | membership
      "value": 9, "unit": "%",
      "conditions": "…",
      "valid_from": null, "valid_to": "2026-12-31",
      "scope": "national",     // national | dealer | region
      "raw_text": "…",         // trích đoạn ngắn để đối chiếu
      "source_url": "…", "confidence": 0.8
    }],
    "sources": ["…"], "fetched_at": "…"
  }]
}

// listings.json (tổng hợp theo phiên bản, không lưu từng tin)
{ "variant_id": "vinfast-vf8-plus", "region": "national",
  "count": 18, "min_vnd": 834000000, "median_vnd": 852000000,
  "msrp_vnd": 1079000000, "deal_gap_pct": -21.0, "as_of": "2026-12-07" }

// sales.json
{ "model_id": "toyota-yaris-cross", "period": "2026-11", "units": 1328,
  "source_url": "…" }

// recalls.json
{ "id": "…", "brand": "…", "model_ids": ["…"], "model_years": "2023-2025",
  "units": 851, "defect": "…", "announced": "2026-…", "source_url": "…" }

// news.json
{ "id": "…", "title": "…", "summary": "…(tự viết)…", "url": "…",
  "source": "VnExpress", "published_at": "…",
  "tags": { "brands": ["Toyota"], "models": ["toyota-camry"],
            "type": "price" } }   // price | launch | recall | sales | review | policy
```
- Ưu đãi có `valid_to` < ngày hiện tại thì **loại khỏi snapshot**, nhưng vẫn giữ trong `history/`.
- Ưu đãi không rõ hạn: giữ lại, gắn cờ "chưa rõ thời hạn".
- LLM chỉ trích xuất theo schema. Validate bằng Pydantic, và không bao giờ để LLM tự bịa số liệu: thiếu thì để `null`.
- Mọi bản ghi dùng `variant_id` / `model_id` đã chuẩn hóa qua `config/aliases.json`.

## 6. Giá lăn bánh
- **Tự tính, không crawl** (các trang tổng hợp hay tính sai).
- `data/config/fees.json`: lệ phí trước bạ (% theo tỉnh), phí biển số theo khu vực, đăng kiểm, phí bảo trì đường bộ, bảo hiểm trách nhiệm dân sự. Mỗi mục có `effective_from` / `effective_to`.
- Hỗ trợ chính sách đặc biệt (miễn/giảm trước bạ cho xe điện, xe lắp ráp trong nước…) qua cờ trong config.
- ⚠️ Mọi tỷ lệ phí phải được xác minh từ văn bản chính thức trước khi đưa vào config. Không dùng con số từ trí nhớ hoặc từ trang tổng hợp.

## 7. Tính năng
### 7.1 MVP (giai đoạn 1)
- Danh sách xe + bộ lọc (ngân sách, phân khúc, kiểu dáng, nhiên liệu, số chỗ)
- So sánh 2–3 phiên bản song song
- Tính giá lăn bánh theo tỉnh
- Tính trả góp (lãi suất, trả trước, kỳ hạn)
- Biểu đồ lịch sử giá & khuyến mãi

### 7.2 Giai đoạn 2 (dữ liệu khác biệt)
- **Chỉ số "giá này tốt không":** so giá rao xe mới (min/trung vị) với giá niêm yết, kèm biểu đồ theo thời gian
- **Doanh số theo mẫu:** biểu đồ tháng, xếp hạng trong phân khúc
- **Triệu hồi:** nhãn "từng bị triệu hồi" trên trang mẫu xe, danh sách các đợt
- **Tin tức theo mẫu xe:** mỗi trang mẫu xe có khối "Tin mới về xe này"
- **Đối thủ cùng phân khúc:** tự gợi ý 3–4 xe cùng phân khúc/tầm giá để so sánh

### 7.3 Giai đoạn 3
- Chi phí sở hữu 5 năm (nhiên liệu/điện, bảo dưỡng, khấu hao ước tính từ giá xe cũ)
- Quiz "chọn xe phù hợp"
- Lịch xe sắp ra mắt
- Bản đồ đại lý
- Cổng cho đại lý tự đăng khuyến mãi, tài khoản người dùng (cần backend → VPS)

## 8. Thông báo đẩy & theo dõi xe
### 8.1 Sự kiện
`notify.py` so sánh snapshot mới với snapshot trước và sinh sự kiện:
| Sự kiện | Điều kiện |
|---|---|
| `price_drop` | Giá niêm yết giảm, hoặc trung vị giá rao giảm ≥ 2% |
| `promo_new` | Xuất hiện ưu đãi mới còn hiệu lực |
| `promo_expiring` | Ưu đãi hết hạn trong ≤ 3 ngày |
| `recall` | Đợt triệu hồi mới cho mẫu đang theo dõi |
| `news` | Tin mới gắn thẻ mẫu đang theo dõi (gộp tối đa 1 thông báo/ngày/mẫu) |

### 8.2 Kênh
1. **Web Push** (Push API + Service Worker + VAPID): khóa riêng lưu trong GitHub Secrets.
   - Giai đoạn 1 (trang tĩnh): đăng ký theo **chủ đề** (topic = `model_id`). Lưu subscription qua OneSignal (miễn phí) hoặc Supabase, vì trang tĩnh không có backend.
   - ⚠️ **iOS:** chỉ từ iOS 16.4+, và chỉ khi web đã được **thêm vào màn hình chính** và mở từ biểu tượng đó. Yêu cầu quyền **chỉ được gọi khi người dùng bấm nút**. Cần trang hướng dẫn "Thêm vào màn hình chính" riêng cho iPhone/iPad.
   - Safari không cho push ẩn: luôn hiển thị notification ngay khi service worker nhận được, nếu không sẽ bị thu hồi quyền.
2. **Email:** bản tin tuần + cảnh báo (Resend hoặc tương đương)
3. **Telegram channel:** đăng tự động sự kiện nổi bật (dễ làm, không cần backend)
4. **Zalo OA:** giai đoạn sau, cần đăng ký tài khoản doanh nghiệp

### 8.3 Nguyên tắc
- Không xin quyền thông báo ngay khi vào trang. Chỉ hỏi sau khi người dùng bấm "Theo dõi xe này".
- Mỗi người dùng tối đa ~1 thông báo/ngày (gộp sự kiện). Có trang quản lý/hủy theo dõi.

## 9. Tin tức
- Pipeline: lấy tin (RSS/crawl) → loại trùng (URL + tiêu đề gần giống) → LLM gắn thẻ hãng/mẫu/loại tin + viết tóm tắt 1–2 câu bằng lời của mình → `news.json`.
- Hiển thị: trang `/tin-tuc` (lọc theo hãng/loại) + khối tin trên trang mẫu xe.
- Mọi tin đều link về bài gốc, ghi rõ tên báo. Không đăng toàn văn, không dùng ảnh của báo.
- Tin loại `recall` / `sales` / `price` là đầu vào để cập nhật `recalls.json`, `sales.json` (có người duyệt nếu `confidence` thấp).

## 10. SEO
### 10.1 Cấu trúc URL (cố định, cập nhật nội dung, không đổi URL theo tháng)
```
/gia-xe/{hang}                     # bảng giá hãng
/gia-xe/{hang}/{mau}               # trang mẫu xe: giá, KM, lịch sử, lăn bánh (bộ chọn tỉnh), doanh số, triệu hồi, tin
/so-sanh/{mau-a}-vs-{mau-b}        # CHỈ các cặp trong config/compare_pairs.json
/khuyen-mai                        # tổng hợp KM đang hiệu lực
/doanh-so/{yyyy-mm}                # bảng xếp hạng doanh số tháng
/trieu-hoi                         # danh sách triệu hồi
/tin-tuc
```
- Tiêu đề trang cập nhật theo tháng (vd. "Giá xe Toyota Vios tháng 12/2026…") nhưng **URL giữ nguyên**.

### 10.2 Tránh spam theo chính sách Google
- ⚠️ **KHÔNG** sinh hàng loạt trang kiểu "giá lăn bánh {xe} tại {tỉnh}" × 63 tỉnh, hay "so sánh" mọi cặp xe. Google coi việc tạo nhiều trang chủ yếu để thao túng thứ hạng là spam (scaled content abuse / doorway), dù làm bằng máy hay bằng người.
- Lăn bánh theo tỉnh: **một trang mỗi mẫu xe + bộ chọn tỉnh**.
- Trang so sánh: chỉ tạo cho cặp xe cùng phân khúc, có nhu cầu tìm kiếm thật, và có đủ dữ liệu để so sánh.
- Mỗi trang phải có giá trị riêng (dữ liệu, biểu đồ, công cụ). Không tạo trang chỉ có văn bản do LLM viết.

### 10.3 Kỹ thuật
- Structured data (JSON-LD): `Product`/`Car` + `Offer`, `BreadcrumbList`, `FAQPage` (chỉ khi FAQ hiển thị thật trên trang)
- `sitemap.xml` sinh khi build, có `lastmod` lấy từ `fetched_at`
- Hiển thị rõ "Cập nhật lúc…" và nguồn dữ liệu (tăng độ tin cậy)
- Liên kết nội bộ: hãng ↔ mẫu ↔ phiên bản ↔ đối thủ cùng phân khúc ↔ tin tức
- Core Web Vitals: tận dụng lợi thế trang tĩnh; ảnh tối ưu, lazy-load biểu đồ
- Open Graph image tự sinh cho trang mẫu xe/so sánh (chia sẻ Zalo/Facebook đẹp)
- Gắn Google Search Console ngay khi có tên miền

### 10.4 Nội dung tạo lợi thế
Thứ báo chí không có: biểu đồ lịch sử giá, chênh lệch giá rao so với niêm yết, xếp hạng doanh số trong phân khúc, lịch sử triệu hồi theo mẫu. Ưu tiên làm tốt những trang này hơn là tăng số lượng trang.

## 11. Thiết kế UI
Dùng 2 skill cộng đồng (cài trong repo, đọc code trước khi cài):
```bash
npx skills add https://github.com/pbakaus/impeccable --skill impeccable
npx skills add https://github.com/Leonxlnx/taste-skill --skill design-taste-frontend
```
- **impeccable**: quy trình và kiểm tra chất lượng (`shape`, `document`, `audit`, `polish`)
- **design-taste-frontend**: định hướng thẩm mỹ, chống UI rập khuôn
- **Không** dùng thêm `frontend-design` (trùng lặp với impeccable).
- Thứ tự ưu tiên khi xung đột: **DESIGN.md > taste-skill > impeccable**.

Quy trình:
1. Chạy `/impeccable shape` cho trang so sánh xe và trang mẫu xe
2. Code giao diện với taste-skill định hướng
3. Chạy `/impeccable document` để tạo/cập nhật DESIGN.md
4. Chạy `/impeccable polish` trước mỗi lần deploy

Yêu cầu tối thiểu: ưu tiên mobile (đa số người dùng Việt Nam), hỗ trợ bàn phím, tôn trọng `prefers-reduced-motion`, đủ tương phản màu, copy tiếng Việt rõ ràng. Nút theo dõi ghi rõ "Theo dõi giá xe này".

## 12. Workflows
| Workflow | Lịch (giờ VN) | Việc |
|---|---|---|
| `crawl.yml` | 6h & 12h (`0 23,5 * * *` UTC) | giá, khuyến mãi, tin rao → `notify.py` |
| `news.yml` | mỗi 2 giờ, 6h–22h | tin tức, triệu hồi, doanh số → `notify.py` |
| `deploy.yml` | khi `data/` thay đổi | build Next.js + deploy |

- Bot commit vào `data/`. Có `workflow_dispatch` để chạy tay.
- Crawler **fail rõ ràng** khi cấu trúc trang nguồn đổi, giữ dữ liệu cũ, không ghi đè bằng dữ liệu rỗng. Gửi cảnh báo cho admin (Telegram).

## 13. Deploy & lộ trình hạ tầng
1. **GitHub Pages + Actions**: miễn phí, dùng để thử nghiệm.
2. **Cloudflare Pages**: khi có traffic/quảng cáo (GitHub Pages không dành cho web thương mại).
3. **VPS**: khi cần backend (tài khoản, quản lý subscription, cổng đại lý), PostgreSQL, hoặc crawl từ IP Việt Nam.

Thiết kế để dễ chuyển ngay từ đầu:
- Gắn tên miền riêng ngay từ đầu (giữ SEO khi đổi host)
- Crawler/notify độc lập, chạy được cả trên Actions lẫn cron VPS
- Định dạng JSON ổn định, sau này nạp thẳng vào PostgreSQL được

## 14. Quy ước code
- Code sạch, đúng phong cách của ngôn ngữ, sẵn sàng production. Ghi rõ phiên bản ngôn ngữ (Python 3.11+, Node 20+).
- Mọi dependency bên ngoài phải được ghi trong `requirements.txt` / `package.json`.
- Mỗi module crawler có: `fetch()`, `parse()`, unit test với HTML/RSS mẫu lưu trong `tests/fixtures/`.
- Secrets (LLM key, VAPID private key, token Telegram) chỉ nằm trong GitHub Secrets, không commit.
- Viết tắt lần đầu phải kèm từ đầy đủ.

## 15. Rủi ro & việc cần làm trước
- [ ] Kiểm tra robots.txt / điều khoản: oto.com.vn, bonbanh, chợ tốt, các báo
- [ ] Chạy thử workflow trên GitHub Actions xem có bị chặn IP không
- [ ] Chọn nhà cung cấp LLM và đặt ngưỡng chi phí/tháng
- [ ] Thu thập văn bản chính thức về phí lăn bánh để lập `fees.json`
- [ ] Mua tên miền, gắn Google Search Console
- [ ] Chọn cách lưu push subscription ở giai đoạn tĩnh (OneSignal hay Supabase)
- [ ] Test Web Push thật trên iPhone (đã thêm vào màn hình chính) và Android

## 16. Thứ tự bắt đầu
1. `normalize.py` + `aliases.json` (nền tảng cho mọi nguồn)
2. Crawler oto.com.vn → `prices.json` (VinFast trước, sau đó Toyota, Hyundai, Honda)
3. Module LLM tách khuyến mãi + lọc theo ngày hiệu lực
4. Khung Next.js: trang hãng, trang mẫu xe, trang so sánh
5. Tính lăn bánh + trả góp
6. `crawl.yml` + `deploy.yml`, lên GitHub Pages
7. Tin rao (bonbanh, chợ tốt) → chỉ số giá
8. Tin tức RSS → `news.json` + khối tin trên trang mẫu xe
9. PWA + Web Push + `notify.py`
10. Doanh số, triệu hồi, SEO nâng cao (structured data, OG image)
