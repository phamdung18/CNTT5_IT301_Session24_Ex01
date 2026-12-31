# Phân tích và thiết kế — Ahamove Batch Import CLI

## 1. Mô hình dữ liệu và input/output

Chương trình giữ ba cấu trúc song song:

- `stock`: list mã theo thứ tự nhập, dùng để in toàn bộ mã và bảo toàn thứ tự.
- `known`: set mã đã có, dùng kiểm tra mã đã gặp trong `O(1)` trung bình.
- `positions`: dict ánh xạ mã chuẩn hóa sang vị trí 1-based, dùng tra một mã
  mà không phải duyệt `stock`.

`normalize(raw)` nhận chuỗi, bỏ khoảng trắng ngoài, đổi thành chữ hoa và chỉ
chấp nhận mẫu `AH` theo sau đúng 6 chữ số. Mã sai ném
`ValueError("Mã đơn không hợp lệ: <chuỗi đã nhập>")`.

| Chức năng/hàm | Input | Output thường | Bẫy và xử lý |
|---|---|---|---|
| Xem mã | `stock` | từng `<stt>. <mã>` và `Có n mã` | Sổ ban đầu có 5 mã |
| `first_duplicate` | list mã thô | `(j, i, mã)` cho lần lặp đầu tiên hoặc `None` | chuẩn hóa trước; lô rỗng/sai báo lỗi |
| Kiểm tra lô | chuỗi mã ngăn bởi dấu phẩy | không có lặp hoặc vị trí lặp đầu tiên | không thay đổi hệ thống |
| `import_batch` | `stock`, lô mã, các index | số thêm và list mã bị bỏ | mã trùng hệ thống/lô bị bỏ theo thứ tự; lô sai không thêm gì |
| Tra mã | mã thô | vị trí 1-based hoặc `Chưa có mã` | mã sai báo lỗi; khác hoa/thường vẫn cùng mã |
| Thoát | không có | `Hệ thống có n mã. Tạm biệt!` | kết thúc chương trình |

Lô rỗng báo `Lỗi: Lô không có mã nào`. Nếu chỉ một mã trong lô sai dạng,
toàn bộ lô bị từ chối và không có mã nào được thêm. Khi lô có mã viết thường,
`normalize` chuyển mã đó thành chữ hoa trước khi kiểm tra trùng.

## 2. Luồng chương trình

1. Tạo `stock` bằng `make_stock`, sau đó dựng `known` và `positions` một lần.
2. Đọc lựa chọn menu và gọi đúng nghiệp vụ.
3. Với kiểm tra lô, chuẩn hóa toàn bộ mã, ghi nhớ vị trí xuất hiện đầu tiên
   trong dict; gặp mã đã có trong dict thì trả ngay lần lặp đầu.
4. Với nhập lô, chuẩn hóa và kiểm tra toàn bộ trước; sau đó tra `known` từng
   mã. Mã mới được nối vào `stock`, thêm vào `known` và ghi vị trí vào
   `positions`. Mã trùng được đưa vào list bị bỏ.
5. Với tra một mã, chuẩn hóa rồi kiểm tra `known` và lấy vị trí từ `positions`.
6. Bắt lỗi từng thao tác, in sau `Lỗi:` và quay lại menu; không dừng chương
   trình vì dữ liệu người dùng sai.

## 3. Giải thuật `first_duplicate`

Các bước:

1. Kiểm tra lô không rỗng và chuẩn hóa mọi mã. Bước này làm cho lô sai bị từ
   chối nguyên tử, không xử lý dở dang.
2. Tạo dict `first_positions` rỗng.
3. Duyệt từng mã với vị trí bắt đầu từ 1.
4. Nếu mã đã có trong dict, trả `(vị trí hiện tại, vị trí đầu tiên, mã)` ngay.
5. Nếu chưa có, ghi `first_positions[mã] = vị trí` và tiếp tục.
6. Duyệt hết mà không gặp lại thì trả `None`.

Lưu đồ:

```text
Bắt đầu
   |
Chuẩn hóa lô -- rỗng/sai --> ValueError
   |
dict vị trí đầu tiên = {}
   |
Lấy mã tiếp theo
   |
mã đã có trong dict? -- có --> trả vị trí lặp, vị trí đầu, mã
   |
  không
ghi vị trí đầu tiên
   |
còn mã? -- có --> lặp lại
   |
  không
trả None --> Kết thúc
```

Chạy tay với lô `201, 202, 203, 202, 201` (viết đầy đủ mã `AH000201`, ...):

| Vị trí | Mã chuẩn hóa | Dict trước khi xử lý | Kết quả |
|---:|---|---|---|
| 1 | AH000201 | `{}` | ghi 201 -> 1 |
| 2 | AH000202 | `{201: 1}` | ghi 202 -> 2 |
| 3 | AH000203 | `{201: 1, 202: 2}` | ghi 203 -> 3 |
| 4 | AH000202 | `{201: 1, 202: 2, 203: 3}` | lặp mã thứ 2, trả ngay |

Mã thứ 5 không được xét vì yêu cầu lấy **lần lặp gặp đầu tiên**.

## 4. Vai trò và cập nhật ba cấu trúc

| Cấu trúc | Câu hỏi trả lời | Cập nhật khi |
|---|---|---|
| `stock` | In tất cả mã theo thứ tự nào? | Mỗi mã mới được chấp nhận thì `append` cuối list |
| `known` | Mã này đã có/trùng chưa? | Thêm mã mới ngay sau khi append; mã trùng không đổi |
| `positions` | Mã nằm ở vị trí nào? | Ghi vị trí `len(stock)` sau khi append mã mới |

Giữ cả ba cấu trúc là có chủ đích: list phù hợp cho hiển thị tuần tự, set cho
kiểm tra tồn tại và dict cho tra vị trí. Nếu chỉ dùng list, kiểm tra hoặc tra
mã phải duyệt nhiều phần tử.

## 5. Độ phức tạp

Với lô `m` mã và sổ có `n` mã:

| Thao tác | Cách cũ dùng list | Cách mới dùng set/dict |
|---|---:|---:|
| Kiểm tra lô | `O(m²)` nếu so từng mã với mọi mã trước | `O(m)` trung bình |
| Nhập lô | `O(mn + m²)` nếu mỗi mã quét list | `O(m)` trung bình, ngoài chi phí append |
| Tra một mã | `O(n)` | `O(1)` trung bình |

Với 200.000 mã không lặp, cách cũ so với mọi mã đứng trước khoảng

```text
200000 × 199999 / 2 = 19.999.900.000 phép so sánh
```

Cách mới chỉ khoảng 200.000 lần tra set và 200.000 lần ghi set/dict, đều tuyến
tính theo kích thước lô. Bộ nhớ phụ là `O(m)` cho các mã đã gặp; `positions`
là `O(n)` cho sổ hiện tại.

## 6. Đối chiếu các bẫy

- **Bẫy 1:** `ah000201` được chuẩn hóa thành `AH000201`, nên bị xem là cùng mã
  với dạng viết hoa.
- **Bẫy 2:** dict lưu vị trí đầu tiên, vì vậy lô 201, 202, 203, 202, 201 trả
  mã thứ 4 lặp mã thứ 2; không chờ đến mã thứ 5.
- **Bẫy 3:** mỗi mã mới chỉ append một lần; mã trùng hệ thống và mã lặp trong
  lô đều được ghi vào list bỏ theo đúng thứ tự gặp.
- **Bẫy 4:** chuẩn hóa toàn bộ trước khi nhập, nên lô có mã sai không làm thay
  đổi `stock`, `known` hoặc `positions`.
- **Bẫy 5:** các thao tác trên set/dict trung bình `O(1)` mỗi mã, nên toàn lô
  200.000 mã là `O(m)`, không có vòng lặp lồng nhau hoặc tra list.
