# Phân tích và thiết kế: ghép chuyến đi chung

## 1. Input / Output

Quy ước: tuyến chuẩn hóa bằng `route_of` thành tuple `(điểm đón, điểm đến)` (bỏ khoảng trắng hai đầu, chữ in hoa). Hai tuyến là **một** khi và chỉ khi tuple bằng nhau, nên `(X, Y)` và `(Y, X)` là hai tuyến khác nhau.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `match_v1` | `requests`: `list` các tuple `(mã khách: str, điểm đón: str, điểm đến: str)` | tuple `(pairs, waiting)`: `pairs` là list cặp `(khách chờ, khách mới)` theo thứ tự ghép; `waiting` là list mã khách còn chờ theo thứ tự đặt. Ví dụ mục 1 của đề: `([("KH01","KH03"), ("KH02","KH05")], ["KH04","KH06","KH07"])` | Bẫy 1 (ngược chiều): `[("A","X","Y"),("B","Y","X")]` -> `([], ["A","B"])`. Bẫy 2 (viết khác kiểu): `"mỹ đình "` và `"Mỹ Đình"` là một điểm nên được ghép. Bẫy 3 (tự ghép): `[("A","X","Y"),("A","x","y ")]` -> `([], ["A"])`. Bẫy 4: `[]` -> `([], [])` |
| `match_v2` | như `match_v1` | cùng kết quả với `match_v1` trên mọi đầu vào | như `match_v1` |
| `match_lines` | `requests`: như trên | list `str`: mỗi cặp một dòng `"Ghép KH01 + KH03"`, dòng cuối `"Còn chờ: KH04, KH06, KH07"` | Bẫy 4: không ai chờ -> dòng cuối `"Còn chờ: không có"`; danh sách rỗng -> `["Còn chờ: không có"]`. Bẫy 5: 100.000 yêu cầu xong trong 1 giây |

Không sửa list đầu vào (cả hai hàm chỉ đọc `requests`).

## 2. Giải pháp 1

Ý tưởng: giữ **một list hàng chờ** gồm các cặp `(mã khách, tuyến)` theo thứ tự đặt. Mỗi yêu cầu mới thì chuẩn hóa tuyến rồi **duyệt tuần tự** hàng chờ để tìm người cùng tuyến. Thấy thì ghép (khách chờ đứng trước) và xóa người đó khỏi hàng chờ; không thấy thì thêm khách mới vào cuối.

Minh họa trên ví dụ ở mục 1 (viết tắt MĐ = Mỹ Đình, NB = Nội Bài, HK = Hoàn Kiếm):

- KH01 (MĐ->NB): hàng chờ rỗng, không so sánh, thêm vào. Chờ: [KH01].
- KH02 (HK->NB): so với KH01 (khác tuyến), thêm vào. Chờ: [KH01, KH02].
- KH03 (`mỹ đình ` -> `nội bài` = MĐ->NB): so với KH01 thấy cùng tuyến, ghép (KH01, KH03). Chờ: [KH02].
- KH04 (NB->MĐ, ngược chiều): so với KH02 (khác), thêm vào. Chờ: [KH02, KH04].
- KH05 (HK->NB): so với KH02 cùng tuyến, ghép (KH02, KH05). Chờ: [KH04].
- KH06 (MĐ->NB): so với KH04 (khác), thêm vào. Chờ: [KH04, KH06].
- KH06 lần hai (MĐ->NB): so với KH04 (khác), so với KH06 (cùng tuyến nhưng cùng khách) nên **bỏ qua**. Chờ: [KH04, KH06].
- KH07 (Cầu Giấy->Hà Đông): so với KH04, KH06 (khác), thêm vào. Chờ: [KH04, KH06, KH07].

Mã giả:

```
pairs <- []; waiting <- []            # waiting: danh sách (khách, tuyến)
với mỗi (khách, đón, đến) trong requests:
    tuyến <- route_of(đón, đến)
    found <- -1
    với vị trí từ 0 đến len(waiting)-1:
        nếu waiting[vị trí].tuyến == tuyến:
            found <- vị trí; dừng vòng lặp
    nếu found == -1:
        thêm (khách, tuyến) vào cuối waiting
    nếu không, nếu waiting[found].khách != khách:
        thêm (waiting[found].khách, khách) vào pairs
        xóa waiting[found]
    # còn lại: cùng khách gửi lại -> bỏ qua
trả về (pairs, danh sách mã khách trong waiting)
```

## 3. Giải pháp 2

Ý tưởng: dùng **bảng băm (dict) `tuyến -> khách đang chờ`**. Vì mỗi tuyến chỉ có tối đa **một** người chờ (có người thứ hai là ghép ngay), mỗi tuyến chỉ cần lưu một mã khách. Tra "ai đang chờ trên tuyến này" thành **một lần tra bảng băm O(1) trung bình**, không phải duyệt hàng chờ. `dict` của Python nhớ thứ tự chèn; khi tuyến bị ghép thì xóa khóa, nếu sau đó có người chờ tuyến đó lại thì khóa được chèn lại ở **cuối**, đúng thứ tự đặt, nên `list(dict.values())` chính là danh sách `waiting` theo thứ tự đặt.

Minh họa trên ví dụ ở mục 1 (bảng `tuyến -> khách`):

- KH01: MĐ->NB chưa có, lưu. {MĐ->NB: KH01}.
- KH02: HK->NB chưa có, lưu. {MĐ->NB: KH01, HK->NB: KH02}.
- KH03: MĐ->NB có KH01, ghép (KH01, KH03), xóa khóa. {HK->NB: KH02}.
- KH04: NB->MĐ chưa có, lưu. {HK->NB: KH02, NB->MĐ: KH04}.
- KH05: HK->NB có KH02, ghép (KH02, KH05). {NB->MĐ: KH04}.
- KH06: MĐ->NB chưa có, lưu. {NB->MĐ: KH04, MĐ->NB: KH06}.
- KH06 lần hai: MĐ->NB có KH06, cùng khách nên bỏ qua. Không đổi.
- KH07: Cầu Giấy->Hà Đông chưa có, lưu. {NB->MĐ: KH04, MĐ->NB: KH06, CG->HĐ: KH07}.

Mã giả:

```
pairs <- []; waiting_by_route <- {}   # bảng băm: tuyến -> khách chờ
với mỗi (khách, đón, đến) trong requests:
    tuyến <- route_of(đón, đến)
    nếu tuyến không có trong waiting_by_route:
        waiting_by_route[tuyến] <- khách
    nếu không, nếu waiting_by_route[tuyến] != khách:
        thêm (waiting_by_route[tuyến], khách) vào pairs
        xóa khóa tuyến khỏi waiting_by_route
    # còn lại: cùng khách gửi lại -> bỏ qua
trả về (pairs, danh sách các giá trị của waiting_by_route theo thứ tự chèn)
```

## 4. Đo thời gian và số thao tác

Dữ liệu đo: n yêu cầu trên n tuyến khác nhau (`("K%d" % i, "P%d" % i, "D")`), không ai được ghép: trường hợp xấu nhất khi duyệt hàng chờ. Thời gian lấy bằng `timeit.repeat` (lấy giá trị nhỏ nhất của 3 lần; giải pháp 2 đo 5 lần gọi rồi chia trung bình). "Số thao tác" là số phép so sánh tuyến ở giải pháp 1 (đếm bằng biến đếm trong bản sao có đếm của hàm), còn ở giải pháp 2 là số lần tra bảng băm (mỗi yêu cầu đúng 1 lần).

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| 2.000 | 0,0621 | 0,000364 | 1.999.000 | 2.000 |
| 4.000 | 0,2508 | 0,000778 | 7.998.000 | 4.000 |
| 8.000 | 0,9425 | 0,001761 | 31.996.000 | 8.000 |

Nhận xét: gấp đôi n thì giải pháp 1 chậm khoảng 4 lần (0,062 -> 0,251 -> 0,943 giây) và số so sánh tăng gần 4 lần (đúng bằng n(n-1)/2: 8.000 x 7.999 / 2 = 31.996.000), phù hợp O(n^2). Giải pháp 2 chỉ tăng khoảng 2 lần (0,36 -> 0,78 -> 1,76 ms), phù hợp O(n).

Phiên bản Python và máy đo: Python 3.13.18, Linux 6.18 x86_64, CPU Intel Xeon 2,10 GHz, 2 nhân (môi trường chạy của bài; số giây trên máy khác sẽ khác, nhưng tỉ lệ tăng theo n thì giữ nguyên).

Ngoại suy cho 100.000 yêu cầu khác tuyến: giải pháp 1 cần khoảng n^2/2 = 5 x 10^9 phép so sánh, tức hàng chục đến cả trăm giây, không đạt giới hạn 1 giây; giải pháp 2 cần 100.000 lần tra bảng, khoảng vài chục mili giây.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n^2) xấu nhất: yêu cầu thứ i duyệt tới i-1 người chờ, tổng n(n-1)/2 | O(n) trung bình: mỗi yêu cầu một lần tra/ghi/xóa bảng băm O(1) trung bình |
| Bộ nhớ phụ (Big-O) | O(n): list hàng chờ | O(n): bảng băm (hằng số lớn hơn list một chút) |
| Kết quả đo | n = 8.000: 0,94 giây, 31,99 triệu phép so sánh | n = 8.000: 1,76 ms, 8.000 lần tra (khoảng 535 lần nhanh hơn) |
| Dễ đọc, dễ bảo trì | Dễ hiểu ngay (vòng lặp tìm kiếm quen thuộc) nhưng dài hơn, có chỉ số `found`, xóa giữa list O(n) | Ngắn, ý "tra tuyến -> người chờ" nói đúng nghiệp vụ; cần hiểu bảng băm và việc `dict` giữ thứ tự chèn |
| Phù hợp với bối cảnh | Không: giờ cao điểm 100.000 yêu cầu trên hàng chục nghìn tuyến, hàng chờ dài hàng chục nghìn người, khách sẽ chờ ghép quá lâu | Có: tìm người chờ "gần như tức thì" kể cả khi hàng chờ rất dài, đạt giới hạn 1 giây |

Giải pháp được chọn và lý do: **giải pháp 2** cho `match_lines`. Dựa vào bảng: đề yêu cầu 100.000 yêu cầu xong trong 1 giây; giải pháp 1 có O(n^2) (đo thực tế 0,94 giây chỉ với 8.000 yêu cầu và tăng gấp 4 mỗi khi n gấp đôi), còn giải pháp 2 O(n) mất khoảng 1,8 ms cho 8.000 yêu cầu. Bối cảnh nghiệp vụ cũng đòi tìm người chờ gần như tức thì, đó chính là bài toán "tra theo khóa" mà bảng băm giải quyết. Giải pháp 1 vẫn giữ lại làm bản đối chiếu: nó đơn giản nên khó sai, và test so sánh hai giải pháp trên 200 danh sách ngẫu nhiên giúp bắt lỗi của giải pháp 2.

## 6. Chạy tay

Tám yêu cầu của kịch bản. "Số so sánh" là số lần so tuyến của yêu cầu đó (giải pháp 1) hoặc số lần tra bảng băm (giải pháp 2). Hàng chờ đo **sau** khi xử lý yêu cầu.

| Yêu cầu | Giải pháp 1 (hàng chờ) | Giải pháp 2 (hàng chờ) | Cặp đã ghép |
|---|---|---|---|
| 1. KH01 MĐ->NB | [KH01]; 0 so sánh | {MĐ->NB: KH01}; 1 tra | (chưa có) |
| 2. KH02 HK->NB | [KH01, KH02]; 1 so sánh | {MĐ->NB: KH01, HK->NB: KH02}; 1 tra | (chưa có) |
| 3. KH03 `mỹ đình ` -> `nội bài` | [KH02]; 1 so sánh (khớp ngay KH01) | {HK->NB: KH02}; 1 tra | (KH01, KH03) |
| 4. KH04 NB->MĐ | [KH02, KH04]; 1 so sánh | {HK->NB: KH02, NB->MĐ: KH04}; 1 tra | (KH01, KH03) |
| 5. KH05 HK->NB | [KH04]; 1 so sánh (khớp ngay KH02) | {NB->MĐ: KH04}; 1 tra | (KH01, KH03), (KH02, KH05) |
| 6. KH06 MĐ->NB | [KH04, KH06]; 1 so sánh | {NB->MĐ: KH04, MĐ->NB: KH06}; 1 tra | (KH01, KH03), (KH02, KH05) |
| 7. KH06 MĐ->NB (gửi lại) | [KH04, KH06]; 2 so sánh (khớp KH06 nhưng cùng khách, bỏ qua) | không đổi; 1 tra (thấy KH06, cùng khách, bỏ qua) | (không đổi) |
| 8. KH07 CG->HĐ | [KH04, KH06, KH07]; 2 so sánh | {NB->MĐ: KH04, MĐ->NB: KH06, CG->HĐ: KH07}; 1 tra | (KH01, KH03), (KH02, KH05) |

Số phép so sánh: giải pháp 1 là 0 + 1 + 1 + 1 + 1 + 1 + 2 + 2 = **9**, giải pháp 2 là 8 lần tra bảng băm (1 lần mỗi yêu cầu) = **8**. (Với 8 yêu cầu hai con số gần nhau; khác biệt chỉ lộ rõ khi hàng chờ dài, như bảng đo ở mục 4.) Kết quả cuối của cả hai: `([("KH01","KH03"), ("KH02","KH05")], ["KH04","KH06","KH07"])`, khớp với kịch bản chạy thử.