# 01. Quy trình dịch thuật

## Trạng thái workflow

Tài liệu này mô tả **workflow V2 đang hoạt động**:

```text
dotabyss-translation-main/translations/novels/<scene_id>/ja.json
-> phân tích toàn scene
-> semantic chunks
-> partial output ở staging
-> merge một lần
-> Structural QA
-> Linguistic QA
-> dotabyss-translation-main/translations/novels/<scene_id>/vi.json
```

Workflow V1 `JP novels -> EN matching -> VI asset TXT` đã **ARCHIVED**. Dữ liệu dưới `Translation/vi/RedirectedResources/assets/unnamed_assetbundle/` chỉ là nguồn tham khảo/translation memory; không phải output và không quyết định trạng thái hoàn thành của V2.

Nguồn quyết định workflow và tiến độ là frontmatter của `TRANSLATION_PROGRESS_VI.md`.

## Giai đoạn A — Chọn scene và bảo vệ dữ liệu

1. Đọc `TRANSLATION_PROGRESS_VI.md`; xác nhận `active_workflow.version: 2` và `status: ACTIVE`.
2. Quét `dotabyss-translation-main/translations/novels/**/ja.json` và phân loại scene.
3. Ưu tiên `NEEDS_FIX -> NEEDS_QA -> PENDING -> BLOCKED`.
4. Không sửa `ja.json`. Không cho nhiều agent cùng ghi `vi.json`.
5. Mỗi translator chỉ ghi partial output được giao; agent chính chịu trách nhiệm merge.

Nếu `vi.json` đã tồn tại, parse và so cấu trúc trước khi sửa. Không xem sự tồn tại của file là bằng chứng `COMPLETED`.

**Điều kiện hoàn tất:** scene, trạng thái, phạm vi key, staging path và quyền ghi đã rõ.

## Giai đoạn B — Nhận diện cấu trúc JSON

Với `ja.json`, phải xác định:

- cấu trúc object/array và thứ tự key;
- key path được dịch;
- kiểu value;
- tag, placeholder, escape sequence và xuống dòng trong value;
- encoding/newline khi công cụ ghi file có thể làm thay đổi chúng.

Key JSON là bất biến, kể cả khi key là nguyên văn tiếng Nhật hoặc trông bất thường. Chỉ dịch string value được xác định là nội dung người dùng nhìn thấy; giữ nguyên number, boolean, null và dữ liệu kỹ thuật.

**Điều kiện hoàn tất:** có manifest key path và snapshot cấu trúc nguồn.

## Giai đoạn C — Nạp ngữ cảnh và chia semantic chunks

Đọc toàn bộ scene trước khi chia chunk. Mỗi chunk phải có:

- ID scene và danh sách key path;
- các câu liền trước/sau cần thiết;
- người nói, người nghe và quan hệ nếu xác định được;
- glossary, character registry và quyết định xưng hô liên quan;
- bản dịch gần nhất của cùng nhân vật;
- unresolved items được gắn cờ ngoài output.

Không cắt ngang một lượt thoại liên tục chỉ để đạt số dòng cố định. Kích thước chunk phụ thuộc mạch nghĩa, không phụ thuộc model/provider.

## Giai đoạn D — Dịch và review từng chunk

### Pass 1 — Trung thành

- giữ đủ ý, chủ thể, sắc thái và mức chắc chắn;
- giữ nguyên key, tag, placeholder và escape sequence;
- dùng JP trong `ja.json` làm nguồn chính;
- chỉ dùng `en.json` hoặc asset V1 làm tham khảo phụ.

### Pass 2 — Tiếng Việt tự nhiên

- Việt hóa trật tự câu;
- sửa nhịp hội thoại và dấu câu;
- đồng bộ thuật ngữ, xưng hô và giọng nhân vật;
- không thêm lore, hành động hoặc lời giải thích.

Dòng thiếu ngữ cảnh phải vào QA log; không chèn `[[CẦN NGỮ CẢNH]]` vào `vi.json` cuối.

## Giai đoạn E — Merge

Agent chính merge partial output theo đúng key path và thứ tự của `ja.json`. Không ghi output cuối khi:

- JSON không parse được;
- thiếu/thừa/đổi thứ tự key;
- value type hoặc độ dài array thay đổi;
- mất/đổi tag, placeholder hoặc escape sequence;
- còn marker nội bộ, lời giải thích hoặc tiếng Nhật sót không chủ ý.

## Giai đoạn F — Hai cổng QA

1. **Structural QA:** parse JSON, key path/order, type, array, tag, placeholder, escape, empty/missing value.
2. **Linguistic QA:** độ đúng nghĩa, đầy đủ, tự nhiên, thuật ngữ, xưng hô, giọng nhân vật, lore và mức độ nội dung.

Linguistic QA tuân theo `docs/workflow-v2/linguistic-qa-contract.md`. Structural QA phải PASS trước khi scene được duyệt Linguistic QA cuối.

## Giai đoạn G — Bàn giao

Bàn giao gồm:

- `vi.json` đã qua cả hai cổng QA;
- diff chỉ thay đổi value hợp lệ;
- QA report và unresolved items;
- glossary/character decisions cần cập nhật;
- trạng thái scene đề xuất.

Chỉ đánh dấu `COMPLETED` khi mọi tiêu chí V2 trong `TRANSLATION_PROGRESS_VI.md` được đáp ứng. Việc cập nhật file tiến độ thuộc agent có quyền sở hữu file đó, không thuộc tài liệu này.
