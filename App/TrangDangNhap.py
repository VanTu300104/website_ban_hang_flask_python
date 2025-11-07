from flask import Flask, render_template, request, session, flash, redirect, url_for
from flask import Blueprint
from Database import get_database

conx = get_database()
cursor = conx.cursor()

dn = Blueprint('dn', __name__)



@dn.route('/DangNhap', methods = ['POST', 'GET'])
def DangNhap():
    if request.method == 'POST':
        user_name = request.form['tentaikhoan']
        password = request.form['password']
        is_admin = request.form.get('rememberAdmin')  # nếu checkbox được chọn


        if is_admin:
            # Nếu chọn đăng nhập với quyền Admin
            query_admin = """
                SELECT TenQuanTri, SoDienThoai, Email, Avatar, MaQT, LoaiTK
                FROM QuanTri
                WHERE TenDangNhap = ? AND MatKhau = ?
            """
            cursor.execute(query_admin, (user_name, password))
            row = cursor.fetchone()

            if row:
                tables_info = {
                    'TenND': row[0],
                    'SDT': row[1],
                    'Email': row[2],
                    'Avatar': row[3],
                    'ID': row[4],
                    'LoaiTaiKhoan': row[5]
                }
                session.permanent = True
                session['user_info'] = tables_info
                
                cursor.execute("SELECT COUNT(*) FROM NguoiDung")
                user_count = cursor.fetchone()[0]     

                cursor.execute("SELECT COUNT(*) FROM SanPham")
                product_count = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM SanPham WHERE (MaSP LIKE 'db%' OR MaSP LIKE 'no%' OR MaSP LIKE 'oe%')")
                product_Anime = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM SanPham WHERE MaSP LIKE 'db%'")
                product_db = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM SanPham WHERE MaSP LIKE 'oe%'")
                product_oe = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM SanPham WHERE MaSP LIKE 'no%'")
                product_no = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM SanPham WHERE MaSP LIKE 'xe%'")
                product_xe = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM SanPham WHERE MaSP LIKE 'gd%'")
                product_gd = cursor.fetchone()[0]

                return render_template('admin.html', message='Đăng nhập với quyền Admin thành công', user = user_count, product = product_count, product_db = product_db, product_oe = product_oe, product_gd = product_gd, product_no = product_no, product_xe = product_xe, product_Anime = product_Anime)
            else:
                # Không có trong bảng admin thử kiểm tra bảng người dùng
                query_user = """
                    SELECT TenNguoiDung, SoDienThoai, Email, Avatar, MaND, LoaiTK
                    FROM NguoiDung
                    WHERE TenDangNhap = ? AND MatKhau = ?
                """
                cursor.execute(query_user, (user_name, password))
                user_row = cursor.fetchone()

                if user_row:
                    # Nếu đúng tài khoản người dùng nhưng lại chọn quyền admin
                    return render_template('DangNhap.html', message='Tài khoản này không có quyền quản trị viên. Vui lòng đăng nhập như người dùng thông thường.')
                else:
                    return render_template('DangNhap.html', message='Sai tài khoản hoặc mật khẩu')

        else:
            # Đăng nhập người dùng thông thường
            query_user = """
                SELECT TenNguoiDung, SoDienThoai, Email, Avatar, MaND, LoaiTK, TenDangNhap
                FROM NguoiDung
                WHERE TenDangNhap = ? AND MatKhau = ?
            """
            cursor.execute(query_user, (user_name, password))
            row = cursor.fetchone()

            if row:
                tables_info = {
                    'TenND': row[0],
                    'SDT': row[1],
                    'Email': row[2],
                    'Avatar': row[3],
                    'ID': row[4],
                    'LoaiTaiKhoan': row[5],
                    'TenDN': row[6]
                }
                session.permanent = True
                session['user_info'] = tables_info
                
                flash("Đăng nhập thành công ✅")
                return redirect(url_for('Trang_chu'))
            else:
                return render_template('DangNhap.html', message='Sai tài khoản hoặc mật khẩu')

    return render_template('DangNhap.html')


@dn.route('/DangXuat')
def DangXuat():
    session.pop('user_info', None)
    return redirect(url_for('dn.DangNhap'))



@dn.route('/QuenMK', methods = ['POST'])
def QuenMK():
    if request.method == 'POST':
        TenDN = request.form['TenDN']
        newpassword = request.form['newpassword']

        cursor.execute("select MaND from NguoiDung where TenDangNhap = ?", (TenDN))
        user = cursor.fetchone()

        if user:
            cursor.execute("update NguoiDung set MatKhau = ? where MaND = ?", (newpassword, user[0]))
            conx.commit()
            return render_template('DangNhap.html', message='Đặt lại mật khẩu thành công. Vui lòng đăng nhập.')
        else:
            return render_template('QuenMK.html', message = 'Đặt lại mật khẩu không thành công')
        


@dn.route('/FormQuenMK')
def FormQuenMK():
    return render_template('QuenMK.html') 

    