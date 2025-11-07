from flask import Flask, render_template, request, session, flash, redirect, url_for
from flask import Blueprint
from Database import get_database

conx = get_database()
cursor = conx.cursor()

dk = Blueprint('dk', __name__)

@dk.route('/DangKy', methods = ['POST', 'GET'])
def DangKy():
    
    if request.method == 'POST':
        HoTen = request.form['fullname']
        id_user = request.form['id_user']
        user_name = request.form['user_name']
        password = request.form['password']
        email = request.form['email']
        Phone = request.form['phone']

        # Avatar mặc định
        avatar_path = 'assets/Avarta_KH/default_avatar.webp'

        query = """ 
        insert into NguoiDung (MaND, TenNguoiDung, SoDienThoai, Email, TenDangNhap, MatKhau, LoaiTK, Avatar) values
        (?, ?, ?, ?, ?, ?, 'nguoidung', ?) """

        cursor.execute(query, id_user, HoTen, Phone, email, user_name, password,  avatar_path)
        conx.commit()
        return render_template('DangNhap.html', message = 'Đăng ký tài khoản thành công đăng nhập tài khoản của bạn')

    return render_template('DangKy.html')
