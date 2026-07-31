# Hợp đồng Linguistic QA — Workflow V2

## 1. Mục đích và quyền ưu tiên

Hợp đồng này định nghĩa cổng Linguistic QA bắt buộc cho workflow V2 `JA_JSON_TO_SEMANTIC_CHUNKS_TO_VI_JSON`. Nó áp dụng cho mọi `vi.json` dùng để đề xuất trạng thái `COMPLETED`.

- Nguồn ngôn ngữ chính: `dotabyss-translation-main/translations/novels/<scene_id>/ja.json`.
- Bản EN và asset TXT V1: tham khảo phụ, không được lấn át JP.
- Structural QA là điều kiện cần nhưng không thay thế Linguistic QA.
- Hợp đồng không phụ thuộc model/provider.

## 2. Đầu vào bắt buộc

Reviewer phải có:

1. `ja.json` và `vi.json` cùng scene, đều parse được;
2. toàn bộ scene hoặc đủ context để hiểu mạch cảnh;
3. key path/order để định vị chính xác issue;
4. glossary, character registry và addressing decisions liên quan;
5. `en.json`/translation memory nếu đã dùng trong quá trình dịch;
6. kết quả Structural QA gần nhất.

Thiếu đầu vào làm thay đổi kết luận thì trả `BLOCKED`, không đoán.

## 3. Nguyên tắc review

- Review **value theo key trong ngữ cảnh**, không review câu cô lập.
- Đối chiếu trực tiếp JP; dùng EN để gợi ý, không dùng làm chuẩn cuối.
- Không sửa key hoặc cấu trúc JSON.
- Vòng review đầu là read-only. Issue phải được ghi trước khi fixer sửa.
- PASS cuối phải do reviewer không trực tiếp dịch batch đó cấp. Nếu không thể bố trí reviewer độc lập, kết quả giữ `BLOCKED` cho tới khi người có thẩm quyền chấp nhận ngoại lệ và ghi rõ ngoại lệ trong báo cáo.
- Không chèn QA note, marker hoặc lời giải thích vào `vi.json`.

## 4. Các trục chất lượng bắt buộc

### 4.1 Accuracy — Đúng nghĩa

- đúng ai làm gì với ai;
- đúng phủ định, điều kiện, thời gian, quan hệ nhân quả;
- đúng mức chắc chắn, ý định và hàm ý;
- không thêm lore, hành động, cảm xúc hoặc giải thích không có trong nguồn.

### 4.2 Completeness — Đủ nghĩa

- không bỏ mệnh đề, chủ thể quan trọng, punchline hoặc chỉ dẫn;
- không lặp ý do merge;
- không để tiếng Nhật sót ngoài ngoại lệ có chủ ý được ghi nhận.

### 4.3 Naturalness — Tự nhiên tiếng Việt

- câu đọc thành tiếng tự nhiên, không bê cú pháp Nhật;
- nhịp, dấu câu và register phù hợp cảnh;
- không dùng Hán Việt nặng, đại từ thừa hoặc dịch từng chữ nếu nguồn không yêu cầu.

### 4.4 Terminology và names

- tên riêng theo glossary;
- `Commander` trong vai trò nhân vật chính là `Chỉ Huy`;
- thuật ngữ, địa danh, tổ chức, skill/vật phẩm và cách gọi đặc biệt nhất quán;
- không sửa đồng loạt khi cùng từ có nghĩa khác theo ngữ cảnh.

### 4.5 Addressing và character voice

- đúng người nói/người nghe;
- tự xưng và gọi đối phương đúng registry/scene override;
- mức trang trọng, catchphrase và cá tính ổn định;
- quy tắc mặc định không được ghi đè bằng suy đoán khi context cho thấy ngoại lệ.

### 4.6 Tone, lore và nội dung nhạy cảm

- giữ cường độ cảm xúc, hài hước, đe dọa và quan hệ quyền lực;
- không đổi lore hoặc logic timeline;
- không tăng/giảm mức trực diện của nội dung H-18;
- không thay đổi consent, do dự, từ chối hoặc quyền chủ động;
- nội dung tình dục chỉ được xử lý khi nhân vật được xác định là người trưởng thành.

### 4.7 Presentation risk

- không tạo câu dài bất thường hoặc ngắt nhịp vô lý;
- tag/ngắt dòng phải nằm ở vị trí hợp nghĩa sau khi Structural QA xác nhận số lượng/cú pháp;
- rủi ro UI chưa kiểm chứng phải được ghi log, không tự bẻ nghĩa để rút ngắn.

## 5. Severity

### BLOCKER

Lỗi ngăn review/ship an toàn: sai scene/người nói diện rộng, dữ liệu không đủ để xác minh phần trọng yếu, nội dung H-18 chưa xác nhận trưởng thành, hoặc lỗi cấu trúc phát hiện trong lúc Linguistic QA. Chuyển lại Structural QA khi lỗi thuộc cấu trúc.

### MAJOR

Lỗi làm sai hoặc thiếu nghĩa, thêm nội dung, sai xưng hô/thuật ngữ đã khóa, đổi lore/tone/consent, giọng nhân vật sai hệ thống, hoặc tiếng Nhật sót không chủ ý.

### MINOR

Lỗi cục bộ về độ tự nhiên, nhịp, dấu câu, lặp từ, register hoặc rủi ro UI không làm đổi nghĩa.

Severity dựa trên tác động. Nhiều Minor cùng mẫu có thể nâng thành Major hệ thống.

## 6. Schema issue bắt buộc

Lượt đầu chỉ tạo `work/vi_pipeline/<scene_id>/reports/linguistic-qa.json` và không sửa staging. Mỗi issue phải có đúng contract tối thiểu:

```json
{
  "key": "Câu Nhật",
  "current_translation": "Bản dịch hiện tại",
  "issue_type": "ADDRESSING",
  "severity": "MAJOR",
  "explanation": "Giải thích lỗi dựa trên nguồn/ngữ cảnh",
  "suggested_direction": "Hướng sửa, không phải lệnh rewrite mù",
  "context_keys": []
}
```

`issue_type` có thể là `ACCURACY`, `COMPLETENESS`, `NATURALNESS`, `TERMINOLOGY`, `ADDRESSING`, `VOICE`, `TONE`, `LORE`, `SENSITIVE_CONTENT` hoặc `PRESENTATION`. Báo cáo cấp scene còn phải ghi `scene_id`, source/VI hash, reviewer và timestamp. `ACCEPTED_RISK` cho Blocker/Major cần quyết định rõ của người có thẩm quyền; reviewer không tự miễn.

## 7. Quy trình QA

1. Xác nhận Structural QA hiện tại là PASS.
2. Đọc toàn scene và tài liệu ngữ cảnh.
3. Review lần lượt từng key value theo các trục ở mục 4.
4. Review chéo theo nhân vật và thuật ngữ để tìm lỗi hệ thống.
5. Xuất issue list và kết luận `PASS`, `FAIL` hoặc `BLOCKED`.
6. Fixer tạo patch có guard theo key cụ thể; không rewrite mù toàn file.
7. Parent áp dụng patch rồi reviewer kiểm tra lại issue và các dòng lân cận.
8. Chạy lại Structural QA sau patch, rồi ghi kết luận cuối.
9. Tối đa ba vòng tự sửa cho cùng một blocker. Sau ba vòng vẫn lỗi, dừng sửa ngẫu nhiên, đặt scene `BLOCKED` và ghi vấn đề vào progress.

## 8. Điều kiện kết luận

### PASS

- 0 Blocker mở;
- 0 Major mở;
- Minor còn lại đã ghi log và không tạo lỗi hệ thống;
- mọi issue FIXED đã được regression review;
- Structural QA sau sửa vẫn PASS;
- không còn marker nội bộ hoặc điểm thiếu ngữ cảnh trọng yếu.

### FAIL

Còn ít nhất một Blocker/Major có thể sửa với dữ liệu hiện có, hoặc regression làm hỏng bản dịch.

### BLOCKED

Thiếu nguồn, context, xác nhận nhân vật trưởng thành hoặc quyết định có thẩm quyền khiến không thể đánh giá đúng. Phải ghi rõ dữ liệu/quyết định cần bổ sung.

Không dùng `PASS WITH MAJOR`, “gần đạt” hoặc trạng thái mơ hồ khác.

## 9. Báo cáo tối thiểu theo scene

```yaml
scene_id: <scene_id>
review_scope: full|key_paths
source_revision: <commit/hash nếu có>
vi_revision: <commit/hash nếu có>
structural_qa: PASS|FAIL|UNKNOWN
linguistic_qa: PASS|FAIL|BLOCKED
issue_counts:
  blocker: 0
  major: 0
  minor: 0
open_issue_ids: []
reviewer: <id/tên>
reviewed_at: <ISO-8601>
notes: <ngắn gọn>
```

Scene chỉ được đề xuất `COMPLETED` khi `structural_qa: PASS` và `linguistic_qa: PASS` trên revision hiện hành.
