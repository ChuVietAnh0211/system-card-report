# system-card-report

Skill cho [Claude Code](https://claude.com/claude-code) để viết và xuất báo cáo đánh giá dài, trang trọng theo cách trình bày của các "System Card" PDF mà Anthropic công bố. Bạn đưa dữ liệu và kết quả đánh giá, skill dựng thành một file PDF gồm:

- bìa, tóm tắt điều hành, mục lục có số trang thật
- các phần đánh số kiểu thập phân (1, 1.1, 1.1.1)
- bảng nền đầu đen, số tốt nhất in đậm, tốt nhì gạch chân, kèm sai số `± …`
- biểu đồ cột dạng small multiples, mỗi đối tượng một màu cố định xuyên suốt báo cáo
- chú thích hình `[Figure X.Y.A]` mở đầu bằng một câu kết luận in đậm
- giọng văn thận trọng ("chúng tôi cho rằng"), phần giới hạn và kết luận riêng

![Bìa, tóm tắt điều hành và hai trang kết quả của báo cáo mẫu tiếng Anh](docs/preview.png)

Xem trọn báo cáo mẫu 14 trang (tiếng Anh): [docs/sample-report.pdf](docs/sample-report.pdf). Ứng dụng "Lumen 2.0", "Example Co." và mọi số liệu trong đó đều là giả lập. Báo cáo viết theo ngôn ngữ của yêu cầu: nhờ bằng tiếng Việt thì ra tiếng Việt, kể cả dấu thập phân (`0,19%`).

Repo này không liên quan tới Anthropic. Skill chỉ mượn cách trình bày; nó không bao giờ đặt tên, logo của Anthropic hay chữ "System Card" lên bìa báo cáo của bạn.

## Khi nào skill tự chạy

Claude dùng skill khi bạn nhờ viết báo cáo "giống system card", "format báo cáo như Anthropic", "báo cáo đánh giá", evaluation report, model/product card, benchmark report, đánh giá rủi ro, hoặc một bản review có từ 2 phần đánh giá trở lên so với một mốc so sánh.

Skill không dùng cho memo ngắn, review một trang, cập nhật tiến độ, slide, dashboard hay chấm điểm bản nháp.

## Cài đặt

```bash
git clone https://github.com/ChuVietAnh0211/system-card-report.git ~/.claude/skills/system-card-report
```

Cần có trên máy:

| Công cụ | Dùng để | Ghi chú |
|---|---|---|
| Python 3 | chạy hai script | không cần thư viện ngoài |
| Google Chrome hoặc Chromium ≥ 131 | in HTML ra PDF | đặt `CHROME=/đường/dẫn/chrome` nếu script không tự tìm thấy |
| poppler-utils (`pdftotext`, `pdftoppm`) | dò số trang cho mục lục, xuất ảnh trang để kiểm tra | `sudo apt install poppler-utils` hoặc `brew install poppler` |

Font Lora và Poppins tải từ Google Fonts; khi không có mạng, PDF vẫn xuất được nhưng dùng font dự phòng.

## Cách dùng

Trong Claude Code, chỉ cần nói ví dụ:

> Viết báo cáo đánh giá giống system card từ dữ liệu trong `ket-qua.xlsx`, so sánh bản 2.0 với 1.4.

Skill đi qua 8 bước:

1. **Thu thập dữ liệu.** Thiếu dữ liệu cốt lõi thì dừng lại hỏi; thiếu ngày hay tên tổ chức thì hỏi một lần, sau đó đánh dấu `[TBD: …]`.
2. **Lập dàn ý.** Gửi dàn ý và bảng màu vào chat; quá 4 phần đánh giá thì chờ bạn đồng ý.
3. **Dựng HTML** từ `assets/template.html`.
4. **Viết nội dung**, viết phần tóm tắt sau cùng.
5. **Vẽ biểu đồ** bằng `scripts/bar_chart.py`.
6. **Xuất PDF** bằng `scripts/build_pdf.py`.
7. **Kiểm tra từng trang** và đối chiếu mọi con số với nguồn.
8. **Báo lại** đường dẫn file, các mục `[TBD]`, những gì chưa kiểm được và những số skill tự tính.

Một trang kết quả điển hình: kết luận đứng trước, rồi bảng và biểu đồ, mỗi hình có chú thích mở đầu bằng câu kết luận in đậm.

<img src="docs/page-results.png" alt="Trang kết quả: tóm tắt, cách đo và biểu đồ độ trễ p95 theo khu vực" width="560">

Báo cáo được lưu trong `report/` ở thư mục đang làm việc. Nếu thư mục đó chứa dữ liệu nguồn (ví dụ một vault Obsidian hay git repo) thì báo cáo chuyển sang `~/Documents/reports/<tên>/`, trừ khi bạn đồng ý lưu ngay tại đó sau một lần cảnh báo.

Báo cáo dưới 8 trang dùng bản ngắn, bỏ mục lục và phụ lục. Muốn ra Word hoặc Google Docs thì skill giữ nguyên khung và chuyển việc tạo file cho skill docx/docs.

## Dùng hai script riêng

Hai script chạy độc lập, không cần Claude.

**Xuất PDF có mục lục:**

```bash
python3 scripts/build_pdf.py bao-cao.html bao-cao.pdf
```

Script in HTML hai lượt: lượt đầu để biết mỗi tiêu đề nằm ở trang nào, lượt sau điền số trang thật vào `<nav id="toc"></nav>`. Nếu HTML không có thẻ `<nav>` đó thì script bỏ qua mục lục. Đặt `TOC_DEPTH=3` để mục lục chỉ lấy tới cấp 3.

**Vẽ biểu đồ cột ra SVG:**

```bash
python3 scripts/bar_chart.py hinh-2-1.json hinh-2-1.svg
```

```json
{
  "series": ["Bản 1.3", "Bản 1.4", "Bản 2.0"],
  "y_label": "Điểm (↓ tốt hơn)",
  "columns": 3,
  "decimals": 2,
  "panels": [
    {"title": "Gian lận", "values": [1.12, 1.09, 1.10], "errors": [0.02, 0.02, 0.03],
     "y_min": 1.0, "y_max": 1.15, "y_step": 0.05}
  ]
}
```

Dán SVG thẳng vào trong `<figure>` của HTML, không dùng `<img>` (sẽ mất font). Với số đếm, đặt `y_step` là số nguyên để trục không hiện số lẻ. Danh sách khoá đầy đủ nằm ở docstring đầu file `bar_chart.py`.

## Cấu trúc repo

```
SKILL.md                          hướng dẫn cho Claude: 8 bước, quy tắc khi xung đột, các biến thể
references/structure-and-voice.md khung báo cáo, mẫu tóm tắt, cách đánh số, chú thích, giọng văn, checklist
assets/template.html              toàn bộ CSS và một ví dụ tiếng Anh cho mỗi thành phần (bìa, bảng, hình, transcript, chú thích)
scripts/build_pdf.py              HTML → PDF, điền số trang mục lục
scripts/bar_chart.py              JSON → biểu đồ cột SVG
docs/                             ảnh minh hoạ và báo cáo mẫu cho README (skill không dùng tới)
```
