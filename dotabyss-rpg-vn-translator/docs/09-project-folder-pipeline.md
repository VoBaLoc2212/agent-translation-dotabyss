# 09. Pipeline thư mục AgentTranslation

## Mục tiêu

Workflow hiện hành dịch trực tiếp từng scene từ:

```text
AgentTranslation\dotabyss-translation-main\translations\novels\<scene_id>\ja.json
```

sang:

```text
AgentTranslation\dotabyss-translation-main\translations\novels\<scene_id>\vi.json
```

Quy trình asset bundle `.txt` cũ đã được lưu trữ. Các file trong:

```text
AgentTranslation\Translation\vi\RedirectedResources\assets\unnamed_assetbundle
```

chỉ là dữ liệu tham khảo hoặc translation memory, không phải output cuối của workflow hiện hành.

Tất cả đường dẫn trong skill phải là đường dẫn tương đối, không gắn ổ đĩa như `E:` hoặc `D:`.

## Source of Truth

Trước khi xử lý, agent phải đọc:

```text
AgentTranslation\TRANSLATION_PROGRESS_VI.md
```

Frontmatter của file này quyết định workflow đang hoạt động, trạng thái workflow cũ và tiêu chí hoàn thành. Nếu tài liệu khác mâu thuẫn với `active_workflow`, ưu tiên `TRANSLATION_PROGRESS_VI.md`.

## Vai trò của từng thư mục

### `dotabyss-translation-main\translations\novels`

Đây là nguồn chính của workflow hiện hành. Mỗi thư mục scene có thể chứa:

```text
ja.json
en.json
vi.json
```

`ja.json` là nguồn dịch chính. `en.json` chỉ dùng để giải nghĩa phụ hoặc đối chiếu khi câu Nhật mơ hồ. `vi.json` là output cuối sau khi merge và QA.

### Asset bundle EN/VI

Các thư mục:

```text
AgentTranslation\Translation\en\RedirectedResources\assets\unnamed_assetbundle
AgentTranslation\Translation\vi\RedirectedResources\assets\unnamed_assetbundle
```

thuộc workflow cũ `JP novels -> EN matching -> VI asset TXT`. Chỉ đọc các file này khi cần tham khảo bản dịch cũ, thuật ngữ hoặc chuỗi đã từng xuất hiện. Không dùng chúng để quyết định scene nào đã hoàn thành.

## Quy trình xử lý một scene

Ví dụ:

```text
hmr_10010100011
```

### Bước 1 - Chọn scene

Quét:

```text
AgentTranslation\dotabyss-translation-main\translations\novels\**\ja.json
```

Phân loại:

| Điều kiện | Trạng thái |
|---|---|
| Có `ja.json`, chưa có `vi.json` | `PENDING` |
| Có `vi.json`, chưa có kết quả QA | `NEEDS_QA` |
| `vi.json` lệch key, lỗi tag hoặc còn lỗi dịch blocker | `NEEDS_FIX` |
| Đang xử lý trong batch | `IN_PROGRESS` |
| Đã qua Structural QA và Linguistic QA | `COMPLETED` |
| Thiếu dữ liệu bắt buộc | `BLOCKED` |

Ưu tiên xử lý:

```text
NEEDS_FIX -> NEEDS_QA -> PENDING -> BLOCKED
```

### Bước 2 - Đọc dữ liệu scene

Đọc `ja.json` toàn bộ. Nếu có `en.json`, chỉ dùng làm tham khảo. Nếu có `vi.json`, parse và so cấu trúc với `ja.json` trước khi quyết định sửa.

Không dịch từng key cô lập. Phải xác định:

- scene/event;
- thứ tự hội thoại;
- người nói/người nghe nếu suy ra được;
- tag, placeholder và escape sequence;
- cụm thoại cần giữ liền ngữ cảnh.

### Bước 3 - Tạo semantic chunks

Chia scene thành các chunk theo mạch nghĩa:

- không cắt ngang đoạn hội thoại liên tục;
- giữ 5-10 dòng ngữ cảnh trước/sau khi cần;
- mỗi chunk có danh sách key nguồn rõ ràng;
- mỗi chunk có glossary và quy tắc xưng hô liên quan.

Sub-agent hoặc batch dịch chỉ được ghi partial output riêng. Không cho nhiều tiến trình cùng sửa trực tiếp `vi.json`.

### Bước 4 - Dịch

Nguồn chính là `ja.json`. Bản dịch phải:

- giữ nguyên key JSON;
- giữ nguyên tag như `<br>`, `<size=...>`, placeholder, escape sequence;
- giữ đúng sắc thái, quan hệ và mức thân mật;
- dùng `Chỉ Huy` cho Commander;
- giữ tên riêng theo glossary;
- không thêm giải thích ngoài nội dung game.

### Bước 5 - Merge

Agent chính merge các partial output theo đúng key path của `ja.json`. Output staging phải có đúng cùng tập key và thứ tự key với nguồn.

Không ghi `vi.json` cuối nếu:

- thiếu key;
- thừa key;
- key sai thứ tự;
- JSON parse lỗi;
- tag/placeholder bị mất hoặc đổi;
- còn tiếng Nhật sót không chủ ý;
- có mục bị đánh dấu `[[CẦN NGỮ CẢNH]]`.

### Bước 6 - QA

Chạy Structural QA trước Linguistic QA:

1. Parse `ja.json` và `vi.json`.
2. So tập key và thứ tự key.
3. So loại dữ liệu.
4. So tag, placeholder và escape sequence.
5. Quét tiếng Nhật/CJK sót trong value bản dịch.
6. Kiểm tra xưng hô, thuật ngữ, giọng nhân vật và độ tự nhiên.

Nếu có lỗi, sửa theo key cụ thể rồi chạy lại QA.

### Bước 7 - Cập nhật tiến trình

Sau khi QA hoàn tất, cập nhật `TRANSLATION_PROGRESS_VI.md`:

- `last_updated`;
- `current_batch`;
- `next_pending_ids` nếu đã chọn batch mới;
- thống kê scan nếu vừa rà soát lại;
- trạng thái scene nếu có bảng trạng thái chi tiết.

Không đánh dấu `COMPLETED` chỉ vì file `vi.json` tồn tại.

## Quy tắc dùng asset `.txt` cũ

Asset `.txt` cũ được phép dùng để:

- tham khảo bản dịch đã từng có;
- đối chiếu thuật ngữ;
- lấy ví dụ giọng văn;
- tạo translation memory.

Asset `.txt` không được dùng để:

- bỏ qua một `ja.json`;
- ghi đè `vi.json`;
- ưu tiên hơn nguyên văn Nhật;
- làm output cuối của workflow hiện hành;
- chạy lại pipeline cũ nếu người dùng không yêu cầu.
