# 09. Pipeline thư mục AgentTranslation — V2

## Trạng thái chuẩn

**ACTIVE:** `JA_JSON_TO_SEMANTIC_CHUNKS_TO_VI_JSON` (V2)

```text
dotabyss-translation-main/translations/novels/<scene_id>/ja.json
-> semantic chunks
-> staged partial outputs
-> merge + QA
-> dotabyss-translation-main/translations/novels/<scene_id>/vi.json
```

**ARCHIVED:** `JP_NOVELS_TO_EN_MATCHING_TO_VI_ASSET_TXT` (V1)

```text
Translation/vi/RedirectedResources/assets/unnamed_assetbundle/*.txt
```

Mọi đường dẫn trong tài liệu là đường dẫn tương đối từ repository root. `TRANSLATION_PROGRESS_VI.md` là nguồn quyết định active workflow và completion.

## Vai trò dữ liệu

### Scene JSON V2

Trong `dotabyss-translation-main/translations/novels/<scene_id>/`:

- `ja.json`: nguồn dịch chính và chuẩn cấu trúc;
- `en.json`: nguồn giải nghĩa phụ khi JP mơ hồ;
- `vi.json`: output V2 duy nhất có thể dùng để xét completion.

### Dữ liệu V1 đã lưu trữ

Các file dưới:

```text
Translation/en/RedirectedResources/assets/unnamed_assetbundle/
Translation/vi/RedirectedResources/assets/unnamed_assetbundle/
```

chỉ được đọc làm translation memory, đối chiếu thuật ngữ hoặc tham khảo giọng cũ. Không tạo/sửa chúng, không dùng chúng để bỏ qua scene, và không ưu tiên chúng hơn `ja.json`, trừ khi người dùng yêu cầu rõ workflow V1.

## Trạng thái scene

| Điều kiện | Trạng thái |
|---|---|
| Có `ja.json`, chưa có `vi.json` | `PENDING` |
| Có `vi.json`, chưa có bằng chứng đủ hai cổng QA | `NEEDS_QA` |
| Lệch cấu trúc hoặc còn lỗi dịch Blocker/Major cần sửa | `NEEDS_FIX` |
| Đang được batch sở hữu | `IN_PROGRESS` |
| Structural QA và Linguistic QA đều PASS | `COMPLETED` |
| Thiếu dữ liệu/ngữ cảnh bắt buộc | `BLOCKED` |

Ưu tiên: `NEEDS_FIX -> NEEDS_QA -> PENDING -> BLOCKED`.

## Xử lý một scene V2

### 1. Chọn và khóa phạm vi

- Đọc `TRANSLATION_PROGRESS_VI.md`.
- Quét `dotabyss-translation-main/translations/novels/**/ja.json`.
- Chọn scene theo ưu tiên trạng thái.
- Ghi owner/batch để tránh hai tiến trình xử lý cùng scene.

### 2. Đọc toàn scene

Parse toàn bộ `ja.json`. Nếu có `vi.json`, parse và so key trước khi sửa. Đọc `en.json` và asset V1 chỉ khi cần hỗ trợ nghĩa.

### 3. Chia semantic chunks

Chia theo mạch cảnh, lượt thoại và thay đổi người nói. Mỗi chunk có danh sách key path, context lân cận, glossary và addressing decisions. Không cắt theo số dòng cứng.

### 4. Dịch ra partial output

Translator chỉ ghi partial output staging được giao; không ghi trực tiếp `vi.json`. Partial output phải có key path rõ, không có lời giải thích và bảo toàn tag/placeholder/escape.

### 5. Merge một lần

Chỉ agent chính merge theo key path và thứ tự của `ja.json`. Từ chối merge nếu thiếu/thừa/trùng key, sai type, sai tag hoặc response không đúng schema.

### 6. QA

Chạy Structural QA trước, rồi Linguistic QA theo `docs/workflow-v2/linguistic-qa-contract.md`. Sau mọi patch ngôn ngữ, chạy lại kiểm tra cấu trúc liên quan và regression review.

### 7. Ghi output và trạng thái

Chỉ ghi/duyệt `vi.json` cuối khi không còn marker nội bộ và cả hai cổng QA PASS. Agent có quyền sở hữu `TRANSLATION_PROGRESS_VI.md` mới cập nhật tiến độ; tài liệu này không trao quyền ghi chéo file.

## Điều cấm của V2

- Không sửa key của `ja.json` hoặc `vi.json`.
- Không coi `vi.json` hiện hữu là `COMPLETED` nếu chưa QA.
- Không cho nhiều agent cùng sửa output cuối.
- Không chèn `[[CẦN NGỮ CẢNH]]`, QA note hoặc giải thích vào value cuối.
- Không chạy script chuyên V1 hay ghi asset TXT nếu không có yêu cầu rõ.
- Không dùng thống kê V1 làm completion source of truth.
