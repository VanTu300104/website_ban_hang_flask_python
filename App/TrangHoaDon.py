from flask import Flask, render_template, redirect, url_for, request, session
from flask import Blueprint
from Database import get_database

conx = get_database()
cursor = conx.cursor()

hd = Blueprint('hd', __name__)

@hd.route('/HoaDon/<ma_hd>')
def HoaDon(ma_hd):
    cursor.execute("SELECT * FROM HoaDon WHERE MaHD = ?", (ma_hd,))
    hoa_don = cursor.fetchone()

    if not hoa_don:
        return "Không tìm thấy hóa đơn"

    cursor.execute("""
        SELECT sp.TenSanPham, cthd.SoLuong, cthd.GiaChiTietHoaDon, cthd.Ma_images
        FROM ChiTietHoaDon as cthd
        JOIN ChiTietSanPham as ctsp ON cthd.Ma_CTSP = ctsp.Ma_CTSP
        JOIN SanPham sp ON ctsp.MaSP = sp.MaSP
        WHERE cthd.MaHD = ? """, (ma_hd,))
    
    # trả về thông tin về các cột trong kết quả truy vấn 
    columns = [col[0] for col in cursor.description]
    rows = cursor.fetchall()
    chi_tiet = [dict(zip(columns, row)) for row in rows]


    tam_tinh = sum(row["SoLuong"] * row["GiaChiTietHoaDon"] for row in chi_tiet)
    tong_cong = tam_tinh + hoa_don.PhiShip

    return render_template("HoaDon.html", hoa_don=hoa_don, chi_tiet=chi_tiet, tam_tinh=tam_tinh, tong_cong=tong_cong, message = 'Thanh Toán Thành Công')