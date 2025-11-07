from flask import Flask, render_template, request, session, flash, redirect, url_for
from flask import Blueprint
from Database import get_database
import datetime
import random
conx = get_database()
cursor = conx.cursor()


tt = Blueprint('tt', __name__)

# tạo mã tự động
def tao_ma(prefix, length=6):
    return prefix + str(random.randint(10**(length-1), 10**length - 1))

@tt.route('/ThanhToan', methods = ['POST', 'GET'])
def ThanhToan():

    cart = session.get('cart', [])
    
    if not cart:
        return redirect(url_for('gh.GioHang', message='Giỏ hàng đang trống, vui lòng thêm sản phẩm trước khi thanh toán.'))

    if request.method == 'POST':
        # Lấy thông tin từ form
        ten = request.form['fullName']
        sdt = request.form['phoneNumber']
        email = request.form.get('email', '')
        dia_chi = request.form['address']
        tinh_tp = request.form['province']
        ghi_chu = request.form.get('notes', '')
        dia_chi_day_du = f"{dia_chi}, {tinh_tp}"
        thoi_diem = datetime.date.today().strftime('%Y-%m-%d')
        phi_ship = 30000

        # lấy riêng mã người dùng để kiểm tra đăng nhập và thông tin tài khoản người mua  
        user_info = session.get('user_info')
        ma_nd = user_info['ID'] if user_info and user_info['LoaiTaiKhoan'] == 'nguoidung' else None

        if not ma_nd:
            return render_template('DangNhap.html', message = 'Bạn chưa đăng nhập hãy đăng nhập để tiếp tục mua hàng')

        thanh_tien = sum(int(item['SoLuong']) * float(item['Gia']) for item in cart)
        ma_hd = tao_ma('HD')

        # Thêm hóa đơn
        cursor.execute("""
            INSERT INTO HoaDon (MaHD, ThanhTien, PhiShip, DiaChiGiaoHang, GhiChu, ThoiDiemDatHang, MaND, TenKH, Emai, SDT)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (ma_hd, thanh_tien, phi_ship, dia_chi_day_du, ghi_chu, thoi_diem, ma_nd, ten, email, sdt))

        # Thêm chi tiết hóa đơn
        for item in cart:
            ma_cthd = tao_ma('CTHD')
            cursor.execute("""
                INSERT INTO ChiTietHoaDon (MaCTHD, SoLuong, GiaChiTietHoaDon, MaHD, Ma_CTSP, Ma_Images)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (ma_cthd, int(item['SoLuong']), float(item['Gia']), ma_hd, item['Ma_CTSP'], item['image']))
        conx.commit()
        session.pop('cart', None)  # Xóa giỏ hàng
        return redirect(url_for('hd.HoaDon', ma_hd=ma_hd))  # chuyển tới xem hóa đơn

    return render_template('DiaChiThanhToan.html')