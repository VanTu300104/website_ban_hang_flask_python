from flask import Flask, render_template, request, session, redirect, url_for, flash
from flask import Blueprint
from Database import get_database
from werkzeug.utils import secure_filename
import os

conx = get_database()
cursor = conx.cursor()

ctnd = Blueprint('ctnd', __name__)

@ctnd.route('/ChiTietNguoiDung')
def ChiTietNguoiDung():
    user = session.get('user_info')
    return render_template('ChiTietKhachHang.html', user = user)


@ctnd.route('/SuaChiTietKhachHang')
def SuaChiTietKhachHang():

    MaND = request.args.get('MaND')

    query = """ 
    SELECT MaND, TenNguoiDung, SoDienThoai, Email, TenDangNhap, MatKhau, Avatar, LoaiTK
    FROM NguoiDung WHERE MaND = ? """
    cursor.execute(query, MaND)
    data = cursor.fetchone()

    if data:
        user = {
            'MaND': data[0],
            'TenND': data[1],
            'SDT': data[2],
            'Email': data[3],
            'TenDN': data[4],
            'MatKhau': data[5],
            'Avatar': data[6],
            'LoaiTK': data[7],
        }
    return render_template('SuaChiTietKhachHang.html', user = user)

@ctnd.route('/LuuSuaKhachHang', methods = ['POST'])
def LuuSuaKhachHang():
    MaND = request.form['MaND']
    TenND = request.form['TenND']
    TenDN = request.form['TenDN']
    phone = request.form['SDT']
    email = request.form['Email']
    LoaiTK = request.form['LoaiTK']
    avatar = request.files['avatar']

    avatar_path = None
    if avatar and avatar.filename != '':
        filename = secure_filename(avatar.filename)
        upload_folder = os.path.join('static', 'assets', 'Avarta_KH')
        os.makedirs(upload_folder, exist_ok=True)
        full_path = os.path.join(upload_folder, filename)
        avatar.save(full_path)
        avatar_path = f"assets/Avarta_KH/{filename}"

    if avatar_path:
        query = """ 
        UPDATE NguoiDung 
        SET TenNguoiDung=?, SoDienThoai=?, Email=?, TenDangNhap=?, Avatar=?, LoaiTK=?
        WHERE MaND=? """
        params = (TenND, phone, email, TenDN, avatar_path, LoaiTK, MaND)
    else:
        query = """ 
        UPDATE NguoiDung 
        SET TenNguoiDung=?, SoDienThoai=?, Email=?, TenDangNhap=?, LoaiTK=?
        WHERE MaND=? """
        params = (TenND, phone, email, TenDN, LoaiTK, MaND)

    cursor.execute(query, params)
    conx.commit()

      # Cập nhật lại session
    cursor.execute("""
        SELECT MaND, TenNguoiDung, SoDienThoai, Email, TenDangNhap, Avatar, LoaiTK
        FROM NguoiDung WHERE MaND = ?
    """, MaND)
    data = cursor.fetchone()

    if data:
        session['user_info'] = {
            'ID': data[0],
            'TenND': data[1],
            'SDT': data[2],
            'Email': data[3],
            'TenDN': data[4],
            'Avatar': data[5],
            'LoaiTaiKhoan': data[6],
        }
    flash("Sửa thông tin thành công ✅")
    return redirect(url_for('ctnd.ChiTietNguoiDung'))


@ctnd.route('/XemHoaDon')
def XemHoaDon():
    ma_nd = request.args.get('MaND')

    cursor.execute("SELECT * FROM HoaDon WHERE MaND = ?", (ma_nd,))
    hoa_don_list = cursor.fetchall()

    if not hoa_don_list:
        return "Người dùng chưa có hóa đơn nào."

    danh_sach_hoa_don = []

    for hoa_don in hoa_don_list:
        ma_hd = hoa_don.MaHD  

        # Lấy chi tiết sản phẩm cho từng hóa đơn
        cursor.execute("""
            SELECT sp.TenSanPham, cthd.SoLuong, cthd.GiaChiTietHoaDon, cthd.Ma_Images
            FROM ChiTietHoaDon as cthd
            JOIN ChiTietSanPham as ctsp ON cthd.Ma_CTSP = ctsp.Ma_CTSP
            JOIN SanPham sp ON ctsp.MaSP = sp.MaSP
            WHERE cthd.MaHD = ? """, (ma_hd,))
        
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()
        chi_tiet = [dict(zip(columns, row)) for row in rows]

        tam_tinh = sum(row["SoLuong"] * row["GiaChiTietHoaDon"] for row in chi_tiet)
        tong_cong = tam_tinh + hoa_don.PhiShip  

        danh_sach_hoa_don.append({
            'hoa_don': hoa_don,
            'chi_tiet': chi_tiet,
            'tam_tinh': tam_tinh,
            'tong_cong': tong_cong
        })

    return render_template("XemHoaDon.html", danh_sach_hoa_don=danh_sach_hoa_don)