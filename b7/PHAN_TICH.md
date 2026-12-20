# PHÂN TÍCH - Vexere Route Search CLI

## Mô hình dữ liệu

`Station.trips` là danh sách `Trip` theo thứ tự chuyến; mỗi chuyến có mã, điểm đi, điểm đến và số chỗ còn lại. `route_key()` cắt khoảng trắng hai đầu và chuẩn hóa tên điểm bằng `casefold()`, nên tìm kiếm không phân biệt hoa thường.

Quầy mẫu có sáu chuyến:

| Mã | Tuyến | Chỗ ban đầu |
|---|---|---:|
| VX101 | Hà Nội → Sa Pa | 4 |
| VX102 | Hà Nội → Lào Cai | 10 |
| VX103 | Hà Nội → Sa Pa | 0 |
| VX104 | Hà Nội → Sa Pa | 12 |
| VX105 | Sa Pa → Hà Nội | 6 |
| VX106 | Hải Phòng → Hà Nội | 8 |

Sau khi tạo quầy, chỉ mục V2 có dạng rút gọn:

```text
by_id:
  VX101 -> Trip(4 chỗ)   VX102 -> Trip(10 chỗ)
  VX103 -> Trip(0 chỗ)   VX104 -> Trip(12 chỗ)
  VX105 -> Trip(6 chỗ)   VX106 -> Trip(8 chỗ)

available_by_route:
  ("hà nội", "sa pa")       -> {VX101, VX104}
  ("hà nội", "lào cai")     -> {VX102}
  ("sa pa", "hà nội")       -> {VX105}
  ("hải phòng", "hà nội")   -> {VX106}
```

VX103 vẫn tra được khi giữ chỗ để báo số chỗ còn, nhưng không có trong chỉ mục tuyến khả dụng.

## Input/Output và các trường hợp biên

| Chức năng | Input | Output thường | Trường hợp lỗi / bẫy |
|---|---|---|---|
| 1. Tìm chuyến | Điểm đi, điểm đến | Danh sách chuyến còn chỗ theo thứ tự; ví dụ Hà Nội → Sa Pa: `VX101 (4 chỗ), VX104 (12 chỗ)` | Tên điểm bỏ khoảng trắng đầu/cuối, không phân biệt hoa thường. Chuyến 0 chỗ bị loại. Chiều Sa Pa → Hà Nội là tuyến khác. Không có kết quả in `Không có chuyến còn chỗ từ <đi> đến <đến>`. |
| 2. Giữ chỗ | Mã chuyến, số vé | Giảm số chỗ và in số còn lại | Mã không tồn tại báo `Không tìm thấy chuyến <MÃ>`. Số vé không phải số nguyên hoặc ngoài 1–5 báo `Số vé phải từ 1 đến 5`. Thiếu chỗ báo `Chuyến <MÃ> chỉ còn <SỐ> chỗ` và không đổi dữ liệu. Mã chuyến không phân biệt hoa thường. |
| 3. Chọn giải pháp | SearchV1, SearchV2 hoặc quay lại | Đổi đối tượng xử lý yêu cầu tiếp theo | Hai giải pháp cùng dùng một `Station` và các đối tượng `Trip`; số chỗ đã giữ được giữ nguyên. Lựa chọn khác báo `Lựa chọn không hợp lệ.` |
| 4. Đo | Lựa chọn chức năng 4 | Bảng thời gian tìm kiếm tại n = 2.000, 4.000, 8.000 | Đo trên dữ liệu riêng, không thay đổi quầy của người dùng. |
| 5. Thoát | Lựa chọn 5 | Kết thúc vòng lặp | Lựa chọn menu chính sai báo `Lựa chọn không hợp lệ.` rồi tiếp tục. EOF cũng kết thúc gọn. |

## Luồng chương trình

1. Tạo một quầy mẫu và hai đối tượng SearchV1/SearchV2 trỏ đến chính quầy đó.
2. In menu; đọc lựa chọn, xử lý lỗi đầu vào mà không dừng ứng dụng.
3. Tìm: gọi `find(đi, đến)` của giải pháp hiện tại; in các chuyến có chỗ hoặc thông báo không có kết quả.
4. Giữ: chuyển số vé thành số nguyên, gọi `book(mã, số vé)`; in kết quả hoặc lỗi nghiệp vụ.
5. Chọn giải pháp: thay đối tượng đang hoạt động, không tạo lại quầy.
6. Đo: tạo workload độc lập, đo n lượt tìm trên n chuyến cho từng giải pháp.
7. Chỉ thoát khi chọn 5 hoặc đầu vào kết thúc.

## Hai giải pháp

### SearchV1 — danh sách tuần tự

Lưu danh sách chuyến theo thứ tự ban đầu. Để tránh chuẩn hóa lại chuỗi trong mỗi vòng lặp, V1 chuẩn bị một danh sách gồm chuyến, khóa tuyến chuẩn hóa và mã chuẩn hóa khi khởi tạo; mỗi thao tác vẫn duyệt danh sách này.

```text
find(đi, đến):
  chuẩn hóa tuyến cần tìm
  duyệt toàn bộ các chuyến theo thứ tự:
    thêm vào kết quả nếu tuyến khớp và còn chỗ
  trả kết quả

book(mã, số vé):
  kiểm tra số vé 1..5
  duyệt danh sách đến khi gặp mã:
    nếu không đủ chỗ: báo lỗi, không đổi dữ liệu
    trừ số chỗ và trả chuyến
  báo không tìm thấy mã
```

Nếu có n chuyến, `find` duyệt n chuyến. `book` duyệt tối đa n chuyến (trung bình khoảng n/2 với mã phân bố đều). `snapshot` duyệt n chuyến để tạo bản sao.

### SearchV2 — chỉ mục dict

Lưu `by_id[mã] -> Trip` cho giữ chỗ và `available_by_route[tuyến] -> dict[mã, Trip]` cho tìm kiếm. Dict tuyến giữ thứ tự chèn, do đó kết quả giữ đúng thứ tự chuyến. Khi giữ chuyến đến 0 chỗ, xóa mã khỏi dict tuyến trong O(1); đối tượng chuyến vẫn còn trong `by_id`.

```text
find(đi, đến):
  lấy dict chuyến khả dụng theo khóa tuyến
  trả các chuyến trong dict theo thứ tự

book(mã, số vé):
  kiểm tra số vé 1..5
  lấy chuyến trực tiếp từ by_id
  kiểm tra đủ chỗ; trừ số chỗ
  nếu hết chỗ: xóa mã khỏi dict tuyến
```

`find` không duyệt mọi chuyến; nó chỉ đọc dict của tuyến được hỏi và tạo kết quả (O(k), với k là số chuyến còn chỗ trên tuyến, không thể thấp hơn nếu cần trả về k chuyến). `book` tra mã và xóa khỏi chỉ mục trung bình O(1), không duyệt danh sách chuyến. `snapshot` vẫn O(n), vì phải sao chép toàn bộ chuyến theo hợp đồng.

## So sánh và đo

Đo bằng CPython 3.14.2 trên máy hiện tại. Mỗi hàng tạo n chuyến với n tuyến khác nhau, sau đó thực hiện n lần tìm; thời gian không gồm khởi tạo dữ liệu và đối tượng tìm kiếm. Thời gian thay đổi theo máy và tải hệ thống.

| n | SearchV1 (ms) | SearchV2 (ms) |
|---:|---:|---:|
| 2.000 | 342.0 | 1.6 |
| 4.000 | 1.292.4 | 2.8 |
| 8.000 | 4.854.8 | 6.0 |

| Tiêu chí | SearchV1 | SearchV2 |
|---|---|---|
| Tốc độ | Tìm/giữ chỗ O(n); chậm khi danh sách lớn | Tìm O(k), giữ chỗ trung bình O(1); phù hợp tải lớn |
| Bộ nhớ | O(n), chỉ lưu danh sách và khóa chuẩn hóa | O(n), thêm hai chỉ mục dict nên tốn bộ nhớ hơn |
| Độ dễ đọc | Rất trực tiếp, dễ hiểu với người mới | Có thêm bước tạo và cập nhật chỉ mục |
| Dễ bảo trì | Cấu trúc đơn giản nhưng dễ chậm khi tăng dữ liệu | Phải giữ chỉ mục khả dụng đồng bộ với chỗ; quy tắc xóa được gom trong `book` |
| Phù hợp bối cảnh | Tốt cho quầy nhỏ, minh họa cách duyệt list | Tốt cho hàng trăm nghìn chuyến và nhiều lượt tìm/giữ chỗ |

Chọn SearchV2 cho tải thực tế vì tránh quét toàn bộ dữ liệu ở từng lần tìm/giữ chỗ; SearchV1 vẫn được giữ để đối chiếu thuật toán. Trên máy hiện tại, tạo 100.000 chuyến, dựng chỉ mục và thực hiện 100.000 lượt tìm cùng giữ chỗ mất khoảng 0,3 giây; `kiem_tra.py` kiểm tra toàn bộ giai đoạn này dưới 2 giây.
