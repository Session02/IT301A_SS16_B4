"""Vietjet: thứ tự lên máy bay bằng Insertion sort trên bản chép (không dùng hàm sắp xếp có sẵn của Python).

Mỗi khách là list [mã vé, nhóm, ghế]. Hàm nghiệp vụ không gọi input()/print(); lỗi báo bằng ValueError.
"""
import re

GROUPS = ("Hỗ trợ đặc biệt", "SkyBoss", "Thường")        # thứ tự được mời: 0, 1, 2
MSG_BAD_TICKET = "Mã vé phải có dạng VJ và 4 chữ số"
MSG_BAD_GROUP = "Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường"
MSG_BAD_SEAT = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
MSG_NO_WAITING = "Không còn khách chờ"
SEAT_PATTERN = re.compile(r"([0-9]{1,2})([A-Fa-f])")
TICKET_PATTERN = re.compile(r"VJ[0-9]{4}")


def make_passengers():
    # 6 khách mẫu (theo thứ tự check-in, chưa xếp)
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_ticket(text):
    ticket = text.strip().upper()
    if TICKET_PATTERN.fullmatch(ticket) is None:
        raise ValueError(MSG_BAD_TICKET)
    return ticket


def parse_group(text):
    # Không phân biệt hoa thường; trả về tên nhóm chuẩn ("thường" -> "Thường")
    wanted = text.strip().casefold()
    for group in GROUPS:
        if group.casefold() == wanted:
            return group
    raise ValueError(MSG_BAD_GROUP)


def parse_seat(text):
    # "25d" -> ("25D", 25, "D"): ghế chuẩn, số hàng, chữ ghế. Hàng 1-40, chữ A-F
    match = SEAT_PATTERN.fullmatch(text.strip())
    if match is None or not 1 <= int(match.group(1)) <= 40:
        raise ValueError(MSG_BAD_SEAT)
    row, letter = int(match.group(1)), match.group(2).upper()
    return f"{row}{letter}", row, letter


def boarding_key(passenger):
    # Khóa so sánh ba tiêu chí, so lần lượt từ trái sang phải, tuple nhỏ hơn thì được mời trước:
    #   1. thứ hạng nhóm tăng dần (Hỗ trợ đặc biệt = 0 ... Thường = 2)
    #   2. hàng GIẢM dần: lấy số đối -row, nên hàng lớn cho khóa nhỏ hơn
    #   3. chữ ghế tăng dần (A < ... < F)
    _, row, letter = parse_seat(passenger[2])
    return (GROUPS.index(passenger[1]), -row, letter)


def boarding_order(passengers):
    # Insertion sort trên BẢN CHÉP; không sửa passengers. Ổn định: khóa bằng nhau giữ thứ tự cũ
    ordered = [list(passenger) for passenger in passengers]
    for i in range(1, len(ordered)):
        current = ordered[i]
        current_key = boarding_key(current)
        j = i - 1
        while j >= 0 and boarding_key(ordered[j]) > current_key:   # chỉ dịch khách phải đứng SAU current
            ordered[j + 1] = ordered[j]
            j -= 1
        ordered[j + 1] = current
    return ordered


def format_order(passengers):
    # Các dòng "1. VJ1004 | Hỗ trợ đặc biệt | ghế 18B"; không còn khách thì ["Không còn khách chờ"]
    ordered = boarding_order(passengers)
    if not ordered:
        return [MSG_NO_WAITING]
    return [f"{index}. {ticket} | {group} | ghế {seat}"
            for index, (ticket, group, seat) in enumerate(ordered, start=1)]


def check_in(passengers, ticket_text, group_text, seat_text):
    # Check-in một khách (thêm vào cuối danh sách check-in). Kiểm tra lần lượt: mã vé, trùng vé, nhóm, ghế, trùng ghế
    ticket = parse_ticket(ticket_text)
    if any(passenger[0] == ticket for passenger in passengers):
        raise ValueError(f"Hành khách đã check-in: {ticket}")
    group = parse_group(group_text)
    seat, _, _ = parse_seat(seat_text)
    if any(passenger[2] == seat for passenger in passengers):
        raise ValueError(f"Ghế {seat} đã có người")
    passengers.append([ticket, group, seat])
    return ticket


def parse_count(text, waiting):
    # Số khách cần mời: số nguyên từ 1 đến waiting
    text = text.strip()
    if not (text.isascii() and text.isdigit()) or not 1 <= int(text) <= waiting:
        raise ValueError(f"Số khách phải từ 1 đến {waiting}")
    return int(text)


def invite(passengers, count_text):
    # Mời k khách đầu thứ tự lên máy bay: xóa khỏi danh sách chờ, trả list mã vé theo thứ tự được mời
    k = parse_count(count_text, len(passengers))
    invited = [passenger[0] for passenger in boarding_order(passengers)[:k]]
    invited_set = set(invited)
    passengers[:] = [passenger for passenger in passengers if passenger[0] not in invited_set]
    return invited
