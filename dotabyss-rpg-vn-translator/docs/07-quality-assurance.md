# 07. Kiểm tra chất lượng

## Hai cổng độc lập của V2

Một scene V2 chỉ `COMPLETED` khi cùng đạt:

1. **Structural QA PASS** — file hợp lệ và cấu trúc bất biến.
2. **Linguistic QA PASS** — bản dịch đúng nghĩa, tự nhiên và nhất quán.

Sự tồn tại của `vi.json`, Structural QA PASS hoặc nhận xét “đọc ổn” riêng lẻ đều chưa đủ. Tiêu chí Linguistic QA chuẩn nằm tại `docs/workflow-v2/linguistic-qa-contract.md`.

## Mức độ lỗi

### Blocker

- JSON không parse được;
- thiếu/thừa/đổi key, type hoặc phần tử array;
- mất/đổi tag, placeholder hay escape sequence;
- ghi sai scene/file hoặc thay key nguồn;
- thiếu/trùng nội dung khiến không thể đối chiếu;
- nội dung H-18 có nhân vật chưa được xác định là người trưởng thành.

### Major

- sai, đảo hoặc bỏ ý quan trọng;
- thêm thông tin không có trong nguồn;
- sai người nói/người nghe, xưng hô hoặc thuật ngữ đã khóa;
- sai lore làm thay đổi cách hiểu cảnh;
- đổi cảm xúc, mức chắc chắn, quan hệ quyền lực hoặc consent;
- giọng nhân vật sai có hệ thống;
- tiếng Nhật sót không chủ ý trong value.

### Minor

- câu cứng, lặp từ hoặc dấu câu chưa tự nhiên;
- lựa chọn từ chưa tối ưu nhưng không đổi nghĩa;
- độ dài có rủi ro UI nhưng chưa chứng minh gây hỏng;
- sai lệch nhỏ, cục bộ về giọng hoặc register.

Severity theo tác động, không theo số ký tự sửa.

## Structural QA

- Parse cả `ja.json` và `vi.json`.
- So key path và thứ tự key.
- So kiểu value, cấu trúc và độ dài array.
- So tag, placeholder và escape sequence.
- Kiểm tra empty/missing value và marker nội bộ.
- Quét tiếng Nhật/CJK **trong value**, rồi phân loại ngoại lệ hợp lệ.
- Review diff để chắc chắn chỉ value thuộc phạm vi thay đổi.

Structural QA phải chạy lại sau mọi patch ngôn ngữ có thể chạm format.

## Linguistic QA

Reviewer kiểm tra theo key trong ngữ cảnh toàn scene:

- đúng và đủ nghĩa so với JP;
- EN chỉ là nguồn phụ, không được lấn át JP;
- tự nhiên khi đọc thành tiếng;
- thuật ngữ và tên riêng đúng glossary;
- xưng hô, người nói/nghe và giọng nhân vật đúng;
- mức trang trọng, cảm xúc, hài hước, lore và consent không bị đổi;
- không có ảo tưởng, giải thích thêm hoặc dịch từng chữ.

Không duyệt bằng cách chỉ đọc `vi.json`; phải có `ja.json`, context lân cận và tài liệu nhân vật liên quan.

## Tính độc lập và bằng chứng

- PASS cuối do reviewer không trực tiếp dịch batch đó cấp. Nếu chưa có reviewer độc lập, kết quả giữ `BLOCKED` trừ khi người có thẩm quyền chấp nhận và ghi rõ ngoại lệ.
- Reviewer vòng đầu ở chế độ read-only và ghi issue theo key path.
- Fixer sửa bằng patch/phạm vi key cụ thể; sau sửa phải regression review issue và các dòng lân cận.
- Mọi Major/Blocker phải có nguồn JP, bản dịch hiện tại, lý do và đề xuất hoặc hướng xử lý.

## QA log tối thiểu

```text
issue_id:
scene_id:
key_path:
category:
severity: BLOCKER | MAJOR | MINOR
source_ja:
current_vi:
evidence/context:
proposed_vi:
status: OPEN | FIXED | ACCEPTED_RISK | NOT_AN_ISSUE
reviewer:
```

Không đặt ghi chú QA hay marker nội bộ vào `vi.json`.

## Tiêu chí PASS

- **Structural PASS:** không còn Blocker cấu trúc.
- **Linguistic PASS:** 0 Blocker, 0 Major mở; Minor còn lại đã được ghi log và không tạo lỗi hệ thống.
- `ACCEPTED_RISK` cho Major/Blocker cần quyết định rõ của người có thẩm quyền, không do reviewer tự miễn.
- Sau fix, Structural QA vẫn PASS và không phát sinh regression.

Kết quả QA phải là `PASS`, `FAIL` hoặc `BLOCKED`; không dùng trạng thái mơ hồ như “gần xong”.
