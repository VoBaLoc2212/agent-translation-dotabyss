# 08. Ghi chú lịch sử/provider-specific: Nemotron 3 Ultra miễn phí

> **HISTORICAL / PROVIDER-SPECIFIC — không phải hợp đồng workflow V2.**
>
> Tài liệu này lưu kinh nghiệm vận hành endpoint `nvidia/nemotron-3-ultra-550b-a55b:free` tại thời điểm thử nghiệm. Tên model, khả năng endpoint, tham số sinh và giới hạn có thể thay đổi. V2 không phụ thuộc model/provider này; nếu nội dung ở đây mâu thuẫn với `TRANSLATION_PROGRESS_VI.md`, các docs V2 hoặc hợp đồng QA, quy tắc V2 được ưu tiên.

## Khi nào được tham khảo

Chỉ dùng khi provider thực tế là endpoint trên hoặc có hành vi tương tự. Không dùng tài liệu này để:

- chọn workflow output;
- hạ tiêu chuẩn QA;
- quyết định scene `COMPLETED`;
- ghi asset TXT V1;
- thay thế semantic chunking dựa trên mạch nghĩa bằng giới hạn dòng cứng.

## Kinh nghiệm vận hành lịch sử

Endpoint miễn phí từng có thể chậm, quá tải hoặc ngắt giữa lô. Vì vậy request nên có khả năng tiếp tục mà không dịch lại dữ liệu đã xác minh.

Các kích thước lô từng dùng để khởi điểm:

- 20–40 dòng hội thoại thường;
- 10–25 dòng lore;
- 10–20 dòng cảnh cần sắc thái cao;
- giảm lô khi nhiều người nói hoặc nhiều tag.

Đây chỉ là số liệu kinh nghiệm. Trong V2, ranh giới semantic chunk và an toàn merge quan trọng hơn số dòng.

## Prompt contract gợi ý cho provider này

Mỗi request có thể sắp theo thứ tự:

1. vai trò;
2. luật bất biến JSON;
3. context scene;
4. character registry trích yếu;
5. glossary liên quan;
6. input với key path;
7. định dạng partial output;
8. checklist im lặng.

Dòng chặn lan man từng hữu ích:

```text
Chỉ xuất dữ liệu đã dịch đúng định dạng. Không giải thích, không dùng code fence.
```

Nếu response có giải thích hoặc sai schema, không merge vào output; chạy lại chunk hoặc chuyển provider.

## Hai lượt và carry-over

- **Translation:** dịch chunk, giữ key path và thành phần kỹ thuật.
- **Review:** đưa JP + VI + context vào lượt riêng, yêu cầu issue hoặc bản sửa có cấu trúc.

Batch mới chỉ cần mang phần ngữ cảnh liên quan, glossary/voice delta và unresolved items; không cần mang toàn bộ lịch sử chat.

## Resume manifest lịch sử

```text
scene_id
chunk_id
key_paths
status
partial_output_path
qa_status
provider
model
timestamp
```

Không đánh dấu chunk thành công trước khi response được parse và kiểm tra đủ key.

## Tham số sinh provider-specific

Khi endpoint từng hỗ trợ, temperature khoảng `0.2–0.4` thường được dùng để tăng tính nhất quán. Đây không phải yêu cầu chuẩn và không bảo đảm chất lượng. Chọn tham số theo provider hiện tại và luôn xác nhận bằng Structural QA + Linguistic QA của V2.
