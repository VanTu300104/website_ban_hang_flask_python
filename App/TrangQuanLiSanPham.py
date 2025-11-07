from flask import Flask, render_template, request, redirect, url_for, flash
from flask import Blueprint
from Database import get_database
import os
from flask import current_app
from werkzeug.utils import secure_filename

qlsp = Blueprint('qlsp', __name__)
conx = get_database()
cursor = conx.cursor()

@qlsp.route('/QuanLiSanPham')
def QuanLiSanPham():

    search = request.args.get('search_product')

    where_product = " where (sp.MaSP like 'db%' or sp.MaSP like 'no%' or sp.MaSP like 'oe%' or sp.MaSP like 'gd%' or sp.MaSP like 'xe%') "

    params = []
    if search:
        where_product += f"and sp.TenSanPham like ? "
        params.append(f"%{search}%")

    query = f""" 
    select sp.MaSP, img.Image_url, sp.TenSanPham, lsp.DanhMuc, ctsp.Gia, ctsp.SoLuong 
    from SanPham as sp 
    join ChiTietSanPham as ctsp on sp.MaSP = ctsp.MaSP
    join SanPham_Images as img on sp.MaSP = img.MaSP and img.Image_Main = 1
    join LoaiSanPham as lsp on sp.MaSP = lsp.MaSP 
    {where_product} """

    table_info = []
    for item in cursor.execute(query, params):
        table_info.append({
            'MaSP': item[0],
            'image': item[1],
            'TenSP': item[2],
            'DM': item[3],
            'Gia': item[4],
            'SoLuong': item[5]
        })

    return render_template('QuanLiSanPham.html', tables = table_info)


@qlsp.route('/XoaSanPham')
def XoaSanPham():

    delete_product = request.args.get('delete_product')
    params = []
    params.append(f"{delete_product}")

    cursor.execute('delete from ChiTietSanPham where MaSP = ?', params)
    cursor.execute('delete from LoaiSanPham where MaSP = ?', params)
    cursor.execute('delete from SanPham_Images where MaSP = ?', params)
    cursor.execute("delete from SanPham where MaSP = ?", params)

    conx.commit()
    flash("Xóa sản phẩm thành công ✅")
    return redirect(url_for('qlsp.QuanLiSanPham'))


@qlsp.route('/ThemSanPham', methods = ['POST'])
def ThemSanPham():

    if request.method == 'POST':
        MaSP = request.form['MaSP']
        MaCTSP = request.form['MaCTSP']
        MaLSP = request.form['MaLSP']
        TenSP = request.form['TenSP']
        DanhMuc = request.form['DanhMuc']
        Gia = request.form['Gia']
        ChieuCao = request.form['ChieuCao']
        TrongLuong = request.form['TrongLuong']
        ChatLieu = request.form['ChatLieu']
        PhuKien = request.form['PhuKien']
        VoHop = request.form['VoHop']
        TinhTrang = request.form['TinhTrang']
        SanXuat = request.form['SanXuat']
        Kieu = request.form['Kieu']
        TenNhanVat = request.form['TenNhanVat']
        SoLuong = request.form['SoLuong']
        ThuongHieu = request.form['ThuongHieu']
        Loai = request.form['Loai']
        TiLe = request.form['TiLe']
        Maimg = request.form['Maimg']
        
        main_img = request.files['mainImage']
        extra_imgs = request.files.getlist('extraImages')

        # Đường dẫn thư mục lưu ảnh
        image_folder = os.path.join(current_app.root_path, 'static', 'assets', 'images', 'image_temp')
        os.makedirs(image_folder, exist_ok=True)

        # Lưu ảnh chính
        main_img_filename = secure_filename(main_img.filename)
        main_img_path = os.path.join(image_folder, main_img_filename)
        main_img.save(main_img_path)
        main_img_url = f"assets/images/image_temp/{main_img_filename}"

        # Insert dữ liệu vào các bảng
        cursor.execute("INSERT INTO SanPham (MaSP, TenSanPham) VALUES (?, ?)", (MaSP, TenSP))
        cursor.execute("INSERT INTO LoaiSanPham (MaLoai, DanhMuc, MaSP) VALUES (?, ?, ?)", (MaLSP, DanhMuc, MaSP))
        cursor.execute("""
            INSERT INTO ChiTietSanPham 
            (Ma_CTSP, Gia, ChieuCao, TrongLuong, ChatLieu, PhuKien, VoHop, TinhTrang, SanXuat, Kieu, ThuongHieu, Loai, TiLe, TenNhanVat, SoLuong, MaSP) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (MaCTSP, Gia, ChieuCao, TrongLuong, ChatLieu, PhuKien, VoHop, TinhTrang, SanXuat, Kieu, ThuongHieu, Loai, TiLe, TenNhanVat, SoLuong, MaSP))

        # Thêm ảnh chính
        cursor.execute("INSERT INTO SanPham_Images (Ma_Images, Image_url, Image_Main, MaSP) VALUES (?, ?, ?, ?)",
                       (Maimg, main_img_url, 1, MaSP))

        # Thêm ảnh phụ
        for idx, img in enumerate(extra_imgs):
            if img.filename == '':
                continue
            extra_filename = secure_filename(img.filename)
            extra_img_path = os.path.join(image_folder, extra_filename)
            img.save(extra_img_path)
            extra_url = f"assets/images/image_temp/{extra_filename}"
            cursor.execute("INSERT INTO SanPham_Images (Ma_Images, Image_url, Image_Main, MaSP) VALUES (?, ?, ?, ?)",
                           (f"{Maimg}{idx}", extra_url, 0, MaSP))

        conx.commit()
        flash("Thêm sản phẩm thành công ✅")
        return redirect(url_for('qlsp.QuanLiSanPham'))

    return render_template('ThemSanPham.html')


@qlsp.route('/FormSuaThongTinSanPham')
def FormSuaThongTinSanPham():
    MaSP = request.args.get('MaSP')

    query = """ 
    SELECT SP.MaSP, sp.TenSanPham, LSP.MaLoai, LSP.DanhMuc, CTSP.Ma_CTSP, CTSP.Gia, CTSP.ChieuCao, CTSP.TrongLuong, CTSP.ChatLieu, CTSP.PhuKien, CTSP.VoHop, CTSP.TinhTrang, CTSP.SanXuat, CTSP.Kieu, CTSP.ThuongHieu, CTSP.Loai, CTSP.TiLe, CTSP.TenNhanVat, CTSP.SoLuong
    FROM SanPham AS SP
    JOIN ChiTietSanPham AS CTSP ON SP.MaSP = CTSP.MaSP
    JOIN LoaiSanPham AS LSP ON SP.MaSP = LSP.MaSP
    WHERE SP.MaSP = ? """

    cursor.execute(query, MaSP)
    data = cursor.fetchone()

    # lấy ảnh chính
    cursor.execute("SELECT Ma_Images, Image_url FROM SanPham_Images WHERE MaSP = ? AND Image_Main = 1", (MaSP,))
    main_image = cursor.fetchone()

    # lấy danh sách ảnh phụ
    cursor.execute("SELECT Ma_Images, Image_url FROM SanPham_Images WHERE MaSP = ? AND Image_Main = 0", (MaSP,))
    extra_images = cursor.fetchall()

    if data:
        product = {
            'MaSP': data[0],
            'TenSP': data[1],
            'MaLSP': data[2],
            'DM': data[3],
            'MaCTSP': data[4],
            'Gia': data[5],
            'ChieuCao': data[6],
            'TrongLuong': data[7],
            'ChatLieu': data[8],
            'PhuKien': data[9],
            'VoHop': data[10],
            'TinhTrang': data[11],
            'SanXuat': data[12],
            'Kieu': data[13],
            'ThuongHieu': data[14],
            'Loai': data[15],
            'TiLe': data[16],
            'TenNV': data[17],
            'SL': data[18],
            'MaIMG': main_image[0] if main_image else '',
            'ImgUrl': main_image[1] if main_image else ''
        }
        return render_template('SuaSanPham.html', product = product, extra_images=extra_images)
    else:
        return redirect(url_for('qlsp.QuanLiSanPham'))
    

@qlsp.route('/SuaSanPham', methods=['POST'])
def SuaSanPham():
    MaSP = request.form['MaSP']
    MaCTSP = request.form['MaCTSP']
    MaLSP = request.form['MaLSP']
    TenSP = request.form['TenSP']
    DanhMuc = request.form['DanhMuc']
    Gia = request.form['Gia']
    ChieuCao = request.form['ChieuCao']
    TrongLuong = request.form['TrongLuong']
    ChatLieu = request.form['ChatLieu']
    PhuKien = request.form['PhuKien']
    VoHop = request.form['VoHop']
    TinhTrang = request.form['TinhTrang']
    SanXuat = request.form['SanXuat']
    Kieu = request.form['Kieu']
    TenNhanVat = request.form['TenNhanVat']
    SoLuong = request.form['SoLuong']
    ThuongHieu = request.form['ThuongHieu']
    Loai = request.form['Loai']
    TiLe = request.form['TiLe']
    Maimg = request.form['Maimg']

    main_img = request.files.get('mainImage')
    extra_imgs = request.files.getlist('extraImages')

    # Đường dẫn thư mục lưu ảnh
    image_folder = os.path.join(current_app.root_path, 'static', 'assets', 'images', 'image_temp')
    os.makedirs(image_folder, exist_ok=True)

    # Nếu có ảnh chính mới
    if main_img and main_img.filename != '':
        main_img_filename = secure_filename(main_img.filename)
        main_img_path = os.path.join(image_folder, main_img_filename)
        main_img.save(main_img_path)
        main_img_url = f"assets/images/image_temp/{main_img_filename}"

        # Cập nhật ảnh chính (Image_Main = 1)
        cursor.execute("""
            UPDATE SanPham_Images 
            SET Image_url = ? 
            WHERE MaSP = ? AND Image_Main = 1
        """, (main_img_url, MaSP))

    # Cập nhật bảng SanPham
    cursor.execute("""
        UPDATE SanPham 
        SET TenSanPham = ?
        WHERE MaSP = ?
    """, (TenSP, MaSP))

    # Cập nhật bảng LoaiSanPham
    cursor.execute("""
        UPDATE LoaiSanPham 
        SET MaLoai = ?, DanhMuc = ?
        WHERE MaSP = ?
    """, (MaLSP, DanhMuc, MaSP))

    # Cập nhật bảng ChiTietSanPham
    cursor.execute("""
        UPDATE ChiTietSanPham 
        SET Ma_CTSP = ?, Gia = ?, ChieuCao = ?, TrongLuong = ?, ChatLieu = ?, PhuKien = ?, VoHop = ?, 
            TinhTrang = ?, SanXuat = ?, Kieu = ?, ThuongHieu = ?, Loai = ?, TiLe = ?, TenNhanVat = ?, SoLuong = ?
        WHERE MaSP = ?
    """, (MaCTSP, Gia, ChieuCao, TrongLuong, ChatLieu, PhuKien, VoHop,
          TinhTrang, SanXuat, Kieu, ThuongHieu, Loai, TiLe, TenNhanVat, SoLuong, MaSP))

    # Xử lý ảnh phụ mới
    for idx, img in enumerate(extra_imgs):  # lấy chỉ số idx 0 1 2 để tạo mã ảnh không trùng nhau.

        if img and img.filename != '':
            extra_filename = secure_filename(img.filename)
            extra_img_path = os.path.join(image_folder, extra_filename)
            img.save(extra_img_path)
            extra_img_url = f"assets/images/image_temp/{extra_filename}"

            # Thêm ảnh phụ mới Image_Main = 0
            cursor.execute("""
                INSERT INTO SanPham_Images (Ma_Images, Image_url, Image_Main, MaSP)
                VALUES (?, ?, 0, ?)
            """, (f"{Maimg}_new{idx}", extra_img_url, MaSP))

    conx.commit()
    flash("Sửa sản phẩm thành công ✅")
    return redirect(url_for('qlsp.QuanLiSanPham'))
