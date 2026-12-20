"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: (list cặp đã ghép theo thứ tự ghép, list khách còn chờ theo thứ tự đặt)."""
    pairs = []
    waiting = []
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        found = -1
        for position in range(len(waiting)):
            if waiting[position][1] == route:
                found = position
                break
        if found == -1:
            waiting.append((customer, route))
        elif waiting[found][0] != customer:
            pairs.append((waiting[found][0], customer))
            del waiting[found]
    return pairs, [customer for customer, _ in waiting]


def match_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    pairs = []
    waiting_by_route = {}
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        if route not in waiting_by_route:
            waiting_by_route[route] = customer
        elif waiting_by_route[route] != customer:
            pairs.append((waiting_by_route.pop(route), customer))
    return pairs, list(waiting_by_route.values())


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối."""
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