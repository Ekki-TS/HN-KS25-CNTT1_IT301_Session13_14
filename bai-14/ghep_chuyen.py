"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: (list cặp đã ghép theo thứ tự ghép, list khách còn chờ theo thứ tự đặt)."""
    # Ý tưởng: giữ MỘT list hàng chờ [(mã khách, tuyến)] theo thứ tự đặt; mỗi yêu cầu
    # mới duyệt tuần tự hàng chờ để tìm người cùng tuyến.
    # Độ phức tạp: thời gian O(n^2) (mỗi yêu cầu duyệt tới O(n) người chờ),
    # bộ nhớ phụ O(n) cho hàng chờ.
    pairs = []
    waiting = []                       # phần tử: (mã khách, tuyến)
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        found = -1
        for position in range(len(waiting)):
            if waiting[position][1] == route:      # một phép so sánh tuyến
                found = position
                break
        if found == -1:
            waiting.append((customer, route))      # chưa ai chờ tuyến này
        elif waiting[found][0] != customer:
            pairs.append((waiting[found][0], customer))
            del waiting[found]                     # tuyến hết người chờ
        # còn lại: chính khách đó gửi lại -> bỏ qua
    return pairs, [customer for customer, _ in waiting]


def match_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    # Ý tưởng: tra thẳng "tuyến -> khách đang chờ" bằng dict (bảng băm), không duyệt.
    # Mỗi tuyến có tối đa MỘT người chờ nên chỉ cần lưu một mã khách cho mỗi tuyến.
    # dict nhớ thứ tự chèn; khi xóa rồi chèn lại tuyến, nó nằm cuối, đúng thứ tự đặt.
    # Độ phức tạp: thời gian O(n) trung bình (mỗi yêu cầu O(1) trung bình),
    # bộ nhớ phụ O(n).
    pairs = []
    waiting_by_route = {}              # tuyến -> mã khách đang chờ
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        if route not in waiting_by_route:
            waiting_by_route[route] = customer
        elif waiting_by_route[route] != customer:
            pairs.append((waiting_by_route.pop(route), customer))
        # còn lại: chính khách đó gửi lại -> bỏ qua
    return pairs, list(waiting_by_route.values())


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối."""
    # Dùng giải pháp 2 (O(n)) vì giờ cao điểm có 100.000 yêu cầu, cần xong trong 1 giây.
    pairs, waiting = match_v2(requests)
    lines = ["Ghép " + first + " + " + second for first, second in pairs]
    if waiting:
        lines.append("Còn chờ: " + ", ".join(waiting))
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))