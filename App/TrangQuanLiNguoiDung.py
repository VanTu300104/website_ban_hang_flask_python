from flask import Flask, render_template, request, redirect, url_for, flash
from flask import Blueprint
from Database import get_database
from werkzeug.utils import secure_filename
import os


qlnd = Blueprint('qlnd', __name__)
conx = get_database()
cursor = conx.cursor()

@qlnd.route('/QuanLiNguoiDung')
def QuanLiNguoiDung():

    search_user = request.args.get('search_user')

    query = """ 
    select MaND, TenNguoiDung, SoDienThoai, Email, TenDangNhap, MatKhau, Avatar 
    from NguoiDung 
    where MaND like ?  """

    params = ['ND%']
    if search_user:
        query += f"and TenNguoiDung like ?"
        params.append(f"%{search_user}%")

    table_info = []

    for item in cursor.execute(query, params):
        table_info.append({
            'MaND': item[0],
            'TenNguoiDung': item[1],
            'SoDienThoai': item[2],
            'Email': item[3],
            'TenDangNhap': item[4],
            'MatKhau': item[5],
            'Avatar': item[6]
        })
    return render_template('QuanLiNguoiDung.html', tables = table_info)

@qlnd.route('/XoaNguoiDung')
def XoaNguoiDung():
    delete_user = request.args.get('MaND')

    # Kiểm tra xem người dùng có hóa đơn hay không
    query_check = "SELECT COUNT(*) FROM HoaDon WHERE MaND = ?"
    cursor.execute(query_check, (delete_user,))
    so_hoa_don = cursor.fetchone()[0]

    if so_hoa_don > 0:
        flash("❌ Không thể xóa: Người dùng này đã có hóa đơn.")
    else:
        query_delete = "DELETE FROM NguoiDung WHERE MaND = ?"
        cursor.execute(query_delete, (delete_user,))
        conx.commit()
        flash("✅ Xóa người dùng thành công")
    return redirect(url_for('qlnd.QuanLiNguoiDung'))


@qlnd.route('/FormThemNguoiDung')
def FormThemNguoiDung():
    return render_template('ThemNguoiDung.html')

@qlnd.route('/ThemNguoidung', methods = ['POST'])
def ThemNguoiDung():
    
    if request.method == 'POST':
        TenND = request.form['TenND']
        MaND = request.form['MaND']
        TenDN = request.form['TenDN']
        password = request.form['password']
        phone = request.form['phone']
        email = request.form['email']
        LoaiTK = request.form['LoaiTK']
        avatar = request.files['avatar']


        # Xử lý lưu ảnh
        avatar_path = None
        if avatar and avatar.filename != '':
            # lọc tên file an toàn
            filename = secure_filename(avatar.filename)

            # thư mục chính lưu ảnh 
            upload_folder = os.path.join('static', 'assets', 'Avarta_KH')
            os.makedirs(upload_folder, exist_ok=True)  # Tạo thư mục nếu chưa có

            full_path = os.path.join(upload_folder, filename) # tạo đường dẫn đầy đủ 
            avatar.save(full_path) # lưu ảnh theo đường dẫn 

            # Lưu đường dẫn tương đối vào cơ sở dữ liệu 
            avatar_path = f"assets/Avarta_KH/{filename}"

    query = """ 
    insert into NguoiDung (MaND, TenNguoiDung, SoDienThoai, Email, TenDangNhap, MatKhau, Avatar, LoaiTK) values
    (?, ?, ?, ?, ?, ?, ?, ?) """
    cursor.execute(query, (MaND, TenND, phone, email, TenDN, password, avatar_path, LoaiTK))

    conx.commit()
    flash("Thêm người dùng thành công ✅")
    return redirect(url_for('qlnd.QuanLiNguoiDung'))

@qlnd.route('/FormSuaNguoiDung')
def FormSuaNguoidung():
    MaND = request.args.get('MaND')

    query = """ 
    SELECT MaND, TenNguoiDung, SoDienThoai, Email, TenDangNhap, MatKhau, Avatar, LoaiTK
    FROM NguoiDung WHERE MaND = ? """
    cursor.execute(query, MaND)
    data = cursor.fetchone()

    if data:
        user = {
            'MaND': data[0],
            'TenNguoiDung': data[1],
            'SoDienThoai': data[2],
            'Email': data[3],
            'TenDangNhap': data[4],
            'MatKhau': data[5],
            'Avatar': data[6],
            'LoaiTK': data[7],
        }
        return render_template('SuaThongTinNguoidung.html', user=user)
    else:
        return redirect(url_for('qlnd.QuanLiNguoiDung'))

@qlnd.route('/SuaNguoiDung', methods = ['POST'])
def SuaNguoidung():
    MaND = request.form['MaND']
    TenND = request.form['TenND']
    TenDN = request.form['TenDN']
    password = request.form['password']
    phone = request.form['phone']
    email = request.form['email']
    LoaiTK = request.form['LoaiTK']
    avatar = request.files['avatar']

    # Xử lý lưu ảnh
    avatar_path = None
    if avatar and avatar.filename != '':
        # lọc tên file an toàn
        filename = secure_filename(avatar.filename)

        # thư mục chính lưu ảnh 
        upload_folder = os.path.join('static', 'assets', 'Avarta_KH')
        os.makedirs(upload_folder, exist_ok=True)  # Tạo thư mục nếu chưa có

        full_path = os.path.join(upload_folder, filename)  # tạo đường dẫn đầy đủ 
        avatar.save(full_path)  # lưu ảnh theo đường dẫn 
        # Lưu đường dẫn tương đối vào cơ sở dữ liệu 
        avatar_path = f"assets/Avarta_KH/{filename}"

    if avatar_path:
        query = """ 
        UPDATE NguoiDung 
        SET TenNguoiDung=?, SoDienThoai=?, Email=?, TenDangNhap=?, MatKhau=?, Avatar=?, LoaiTK=?
        WHERE MaND=? """
        params = (TenND, phone, email, TenDN, password, avatar_path, LoaiTK, MaND)
    else:
        query = """ 
        UPDATE NguoiDung 
        SET TenNguoiDung=?, SoDienThoai=?, Email=?, TenDangNhap=?, MatKhau=?, LoaiTK=?
        WHERE MaND=? """
        params = (TenND, phone, email, TenDN, password, LoaiTK, MaND)

    cursor.execute(query, params)
    conx.commit()
    flash("Cập nhật người dùng thành công ✅")
    return redirect(url_for('qlnd.QuanLiNguoiDung'))