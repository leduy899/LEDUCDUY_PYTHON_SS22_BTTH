import logging
logging.basicConfig(
    level=logging.DEBUG, # Nhìn thấy toàn bộ luồng điều tra từ mức DEBUG trở lên
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def show_devices(devices_list):
    """Chức năng 1: Xem danh sách thiết bị giám sát"""
    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return
    
    print(f"{'MÃ THIẾT BỊ':<12} | {'VỊ TRÍ PHÂN XƯỞNG':<28} | {'CHỈ SỐ CŨ':>12} | {'CHỈ SỐ MỚI':>12} | {'TRẠNG THÁI':<12}")
    for device in devices_list:
        print(f"{device['id']:<12} | {device['location']:<28} | {device['old_index']:>12.2f} | {device['new_index']:>12.2f} | {device['status']:<12}")

def update_indices(devices_list):
    """Chức năng 2: Cập nhật chỉ số điện tiêu thụ (Check-in)"""
    logger.debug("Khởi chạy module cập nhật chỉ số điện.")

    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return
    
    device_id = input("Nhập mã thiết bị cần cập nhật chỉ số: ").strip().upper()
    check = None
    for device in devices_list:
        if device["id"] == device_id:
            check = device
            break
    
    if check is None:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        return
    
    while True:
        try:
            old_new = float(input("Nhập chỉ số cũ: ").strip())
            index_new = float(input("Nhập chỉ số mới: ").strip())
            
            if old_new < 0 or index_new < 0:
                logger.error("[Lỗi]: Kỹ thuật viên nhập số âm tại ô chỉ số điện.")
                print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                continue
                
            if index_new < old_new:
                logger.error(f"[Lỗi]: Chỉ số mới ({index_new}) nhỏ hơn chỉ số cũ ({old_new}).")
                print("[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                continue
                
            # Cập nhật vào memory
            device['old_index'] = old_new
            device['new_index'] = index_new
            
            logger.info(f"[Thành công]: Đã check-in số liệu cho thiết bị {device_id}")
            print(f"[Thành công]: Cập nhật số liệu cho thiết bị {device_id} hoàn tất.")
            break
            
        except ValueError:
            logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện.")
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hoặc bằng 0!")

def trigger_overload_alert(devices_list):
    """Chức năng 3: Kích hoạt trạng thái cảnh báo quá tải"""
    logger.debug("Khởi chạy module kiểm tra và kích hoạt cảnh báo.")
    
    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return
    
    device_id = input("Nhập mã thiết bị cần kiểm tra/cập nhật cảnh báo: ").strip().upper()

    check = None
    for device in devices_list:
        if device["id"] == device_id:
            check = device
            break
    
    if check is None:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        return

    consumption = device['new_index'] - device['old_index']

    if consumption > 5000:
        if device['status'] == "Overload":
            print("[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!")
        else:
            device['status'] = "Overload"
            logger.warning(f"[Cảnh báo]: Thiết bị {device_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
            print(f"[Thành công]: Thiết bị {device_id} đã được chuyển sang trạng thái OVERLOAD.")
    else:
        print(f"Thiết bị {device_id} đang hoạt động trong ngưỡng an toàn ({consumption:.2f} kWh).")

def calculate_energy_financials(devices_list):
    """Chức năng 4: Tính tổng lượng điện & Chi phí năng lượng"""
    logger.debug(f"Đang tính toán chi phí năng lượng cho {len(devices_list)} thiết bị")
    
    if not devices_list:
        return (0.0, 0.0, 0.0)
    
    total_kwh = 0.0
    for device in devices_list:
        consumption = device['new_index'] - device['old_index']
        total_kwh += consumption
        
    base_fee_per_kwh = 3000.0
    
    # Xét chiết khấu
    discount_percent = 3.0 if total_kwh >= 50000 else 0.0
    total_cost_before_discount = total_kwh * base_fee_per_kwh
    total_cost_after_discount = total_cost_before_discount * (1 - discount_percent / 100)
    
    return (float(total_kwh), float(discount_percent), float(total_cost_after_discount))

def main():
    devices = [

    {'id': 'M01', 'location': 'Mechanical Shop A', 'old_index': 1200, 'new_index': 4500, 'status': 'Normal'},

    {'id': 'M02', 'location': 'Assembly Line B', 'old_index': 2300, 'new_index': 8500, 'status': 'Overload'}

]
    while True:
        print("""
    ============================================
    SMART ENERGY MONITOR - PHÔNG CƠ ĐIỆN
    ============================================
    1. Xem danh sách thiêt bị giám sát
    2. Cập nhật chỉ sô điện tiêu thụ (Check-in)
    3. Kích hoạt trạng thái cảnh báo quá tải
    4. Tính tổng lượng điện & Chi phí năng lượng
    5. Thoát chương trình
    ============================================
    """)
        choice = input("Mời chọn chức năng (1-5): ").strip()
        match choice:
            case "1":
                show_devices(devices)
            case "2":
                update_indices(devices)
            case "3":
                trigger_overload_alert(devices)
            case "4":
                tong_kwh, phan_tram, tong_tien = calculate_energy_financials(devices)
                print("\n--- BÁO CÁO TÀI CHÍNH NĂNG LƯỢNG ---")
                print(f"Tổng điện tiêu thụ     : {tong_kwh:,.2f} kWh")
                print(f"Chiết khấu áp dụng     : {phan_tram}%")
                print(f"Tổng tiền thanh toán   : {tong_tien:,.0f} VND")
            case "5":
                print("END!!!!")
                break
            case _:
                logger.error("[Lỗi]: Người dùng nhập sai chức năng menu (Không phải số 1-5).")
                print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")

main()
