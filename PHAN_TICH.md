# Phân tích: Vietjet Boarding CLI (Insertion sort ba khóa)

> Đề không kèm file mẫu nên tên hàm (`boarding_order`, `check_in`, `invite`, `boarding_key`, ...) và các thông báo đề không ghi chữ (check-in xong đã có, câu nhắc nhập số khách, mời khi không còn ai) do mình tự đặt. Có thể khác bản của thầy.

## 1. Input / Output

| Chức năng | Vào | Ra (thường) | Bẫy |
|---|---|---|---|
| 1. Xem thứ tự | không | `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B` ... mỗi khách một dòng | không còn ai: `Không còn khách chờ`; bẫy 5: chỉ xếp **bản chép**, danh sách check-in không đổi |
| 2. Check-in | mã vé, nhóm, ghế | `Đã check-in VJ1007` | bẫy 2: `vj1007`, `thường`, `25d` hợp lệ, lưu `VJ1007`, `Thường`, `25D`; lỗi theo thứ tự kiểm tra: `Mã vé phải có dạng VJ và 4 chữ số` → `Hành khách đã check-in: <mã>` → `Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường` → `Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F` → `Ghế <ghế> đã có người` (bẫy 3; kể cả `31f`); lỗi thì danh sách không đổi |
| 3. Mời k khách | k | `Mời lên máy bay: VJ1004, VJ1002` và bỏ k khách đó khỏi danh sách chờ | bẫy 4: k = 0, k lớn hơn số khách chờ, chữ, số âm, số thập phân → `Lỗi: Số khách phải từ 1 đến <n>`; mời hết thì danh sách trống; danh sách trống: `Không còn khách chờ` |
| 4. Thoát | | `Tạm biệt!` | menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

```
passengers = make_passengers()        # list [mã vé, nhóm, ghế] theo thứ tự check-in
lặp: in menu, đọc lựa chọn (match-case)
  1 -> in format_order(passengers)    # xếp bản chép bằng Insertion sort rồi đánh số
  2 -> đọc mã vé, nhóm, ghế (cả ba) ; check_in kiểm tra lần lượt, đúng hết mới append
  3 -> nếu trống: "Không còn khách chờ" ; đọc k ; kiểm tra 1..n ;
       lấy k khách đầu của boarding_order ; xóa khỏi passengers ; in mã
  4 -> thoát ;  khác -> báo menu sai
mọi ValueError in thành "Lỗi: <thông báo>", chương trình chạy tiếp
```

## 3. Thiết kế khóa so sánh ba tiêu chí

Mỗi khách đổi thành một **tuple** `(thứ hạng nhóm, -hàng, chữ ghế)`; Python so sánh tuple từ trái sang phải, tiêu chí sau chỉ xét khi các tiêu chí trước bằng nhau:
1. thứ hạng nhóm: Hỗ trợ đặc biệt = 0, SkyBoss = 1, Thường = 2 (tăng dần);
2. **hàng giảm dần**: lấy **số đối** `-hàng`. Hàng 31 cho −31, hàng 12 cho −12, mà −31 < −12 nên hàng 31 đứng trước (tiêu chí vẫn so "tăng dần" nhưng đã đảo dấu);
3. chữ ghế tăng dần: `"A" < "B" < ... < "F"`, nên `31A` trước `31F`.

Ví dụ: `31A → (2, -31, "A")`, `31F → (2, -31, "F")`, `12C → (2, -12, "C")`, thứ tự khóa là 31A, 31F, 12C. Hai khách khóa bằng nhau không xảy ra vì ghế không trùng.

## 4. Giải thuật Insertion sort (trên bản chép)

```
ordered = bản chép của passengers
với i từ 1 đến n-1:
    current = ordered[i]
    j = i - 1
    trong khi j >= 0 và khóa(ordered[j]) > khóa(current):
        ordered[j+1] = ordered[j]      # dịch khách phải đứng sau sang phải
        j = j - 1
    ordered[j+1] = current             # đặt vào ô trống
trả ordered
```
Lưu đồ:
```
bắt đầu -> chép danh sách -> i = 1
   +-> i < n ? --không--> trả danh sách đã xếp -> kết thúc
   |     | có
   |  current = ordered[i], j = i-1
   |     v
   |  j >= 0 và khóa(ordered[j]) > khóa(current) ? --có--> ordered[j+1] = ordered[j]; j = j-1 --+
   |     | không                                                                                |
   |     v  <-----------------------------------------------------------------------------------+
   |  ordered[j+1] = current ; i = i + 1
   +-----+
```
Dùng `>` nghiêm ngặt nên khóa bằng nhau không bị dịch (ổn định).

## 5. Chạy tay trên 6 khách mẫu

Danh sách check-in và khóa: VJ1001 `(2,-12,C)`; VJ1002 `(1,-2,A)`; VJ1003 `(2,-31,F)`; VJ1004 `(0,-18,B)`; VJ1005 `(2,-31,A)`; VJ1006 `(1,-1,C)`.

| i | current | So sánh (khóa phần tử trước > khóa current?) | Danh sách sau lượt | Số so sánh |
|---|---|---|---|---|
| 1 | VJ1002 | VJ1001 `(2,..)` > `(1,..)` có, dịch; hết list | 1002, 1001, 1003, 1004, 1005, 1006 | 1 |
| 2 | VJ1003 | VJ1001 `(2,-12,C)` > `(2,-31,F)` có (−12 > −31); VJ1002 `(1,..)` > `(2,..)` không, dừng | 1002, 1003, 1001, 1004, 1005, 1006 | 2 |
| 3 | VJ1004 | 1001 có; 1003 có; 1002 `(1,..)` > `(0,..)` có; hết list | 1004, 1002, 1003, 1001, 1005, 1006 | 3 |
| 4 | VJ1005 | 1001 có; 1003 `(2,-31,F)` > `(2,-31,A)` có (F > A); 1002 không, dừng | 1004, 1002, 1005, 1003, 1001, 1006 | 3 |
| 5 | VJ1006 | 1001 có; 1003 có; 1005 có; 1002 `(1,-2,A)` > `(1,-1,C)` không (−2 > −1 sai), dừng | **1004, 1002, 1006, 1005, 1003, 1001** | 4 |

Kết quả khớp màn hình mẫu: VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001. Tổng 13 phép so sánh.

## 6. Độ phức tạp

- Insertion sort: O(n²) xấu nhất (danh sách xếp ngược), **O(n)** khi gần xếp sẵn (mỗi khách chỉ so 1 hoặc vài lần): hợp với danh sách check-in liên tục. Bộ nhớ phụ O(n) cho bản chép.
- Mỗi lần so sánh tính lại khóa: O(1) (ghế chỉ vài ký tự).
- `check_in`: O(n) (duyệt kiểm tra trùng mã vé và ghế); `invite`: O(n²) cho xếp, cộng O(n) để xóa k khách.

## 7. Kiểm tra

`python3 kiem_tra.py`: 37 mục (khóa và thứ tự, so với `sorted()` trên 300 danh sách ngẫu nhiên *chỉ trong test*, mã nguồn không gọi `sort`/`sorted`, check-in và các lỗi, mời khách, chạy `main.py` với màn hình mẫu, dữ liệu sai, menu sai, hết input). Tất cả đạt.
