from len_may_bay import (MSG_NO_WAITING, check_in, format_order, invite,
                         make_passengers)

MAIN_MENU = """===== VIETJET AIR - THỨ TỰ LÊN MÁY BAY =====
1. Xem thứ tự lên máy bay
2. Check-in hành khách
3. Mời khách lên máy bay
4. Thoát"""
BAD_MAIN = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."


def view(passengers):
    for line in format_order(passengers):
        print(line)


def do_check_in(passengers):
    ticket = input("Mã vé: ")
    group = input("Nhóm (Hỗ trợ đặc biệt / SkyBoss / Thường): ")
    seat = input("Ghế: ")
    print(f"Đã check-in {check_in(passengers, ticket, group, seat)}")


def do_invite(passengers):
    if not passengers:
        print(MSG_NO_WAITING)
        return
    invited = invite(passengers, input("Số khách cần mời: "))
    print("Mời lên máy bay: " + ", ".join(invited))


def main():
    passengers = make_passengers()
    first = True
    while True:
        if not first:
            print()
        first = False
        print(MAIN_MENU)
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            match choice:
                case "1":
                    view(passengers)
                case "2":
                    do_check_in(passengers)
                case "3":
                    do_invite(passengers)
                case "4":
                    print("Tạm biệt!")
                    return
                case _:
                    print(BAD_MAIN)
        except ValueError as error:          # mọi lỗi dữ liệu: in ra, không dừng chương trình
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()
