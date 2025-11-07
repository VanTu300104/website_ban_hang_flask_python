from flask import Flask, render_template, request
from flask import Blueprint
from Database import get_database

conx = get_database()
cursor = conx.cursor()

deptxe = Blueprint('deptxe', __name__)

@deptxe.route('/ChiTietSanPhamXe/<masp>')
def ChiTietSanPhamXe(masp):

    query = f""" 
    SELECT sp.TenSanPham, ct.Gia, ct.ChatLieu, ct.ChieuCao, ct.Kieu, ct.PhuKien, ct.SanXuat, ct.TiLe, ct.TinhTrang, ct.TrongLuong, ct.VoHop, lsp.DanhMuc, ct.ThuongHieu, img.Image_url, ct.Ma_CTSP
    FROM SanPham AS sp 
    JOIN ChiTietSanPham AS ct ON sp.MaSP = ct.MaSP 
    JOIN LoaiSanPham AS lsp ON sp.MaSP = lsp.MaSP 
    JOIN SanPham_Images AS img ON sp.MaSP = img.MaSP    
    where sp.MaSP = '{masp}' and img.Image_Main = 1 """


    cursor.execute(query)
    # lấy kết quả dòng đầu tiên 
    rows = cursor.fetchone()

    tables_info = {
        'Ten': rows[0],
        'Gia': rows[1],
        'ChatLieu': rows[2],
        'ChieuCao': rows[3],
        'Kieu': rows[4],
        'PhuKien': rows[5],
        'SanXuat': rows[6],
        'TiLe': rows[7],
        'TinhTrang': rows[8],
        'TrongLuong': rows[9],
        'VoHop': rows[10],
        'DM': rows[11],
        'ThuongHieu': rows[12],
        'image': rows[13],
        'Ma_CTSP': rows[14]
    }


    query_images = "select img.Image_url from SanPham_Images as img where img.MaSP = ?"
    cursor.execute(query_images, masp)
    image_list = [row[0] for row in cursor.fetchall()]


    outstanding_product_table = []
    for item in cursor.execute(""" 
        select lsp.DanhMuc, ctsp.Gia, img.Image_url, lsp.MaSP 
        from LoaiSanPham as lsp 
        join ChiTietSanPham as ctsp on lsp.MaSP = ctsp.MaSP
        join SanPham_Images as img on lsp.MaSP = img.MaSP and img.Image_Main = 1
        where lsp.MaSP in ('db16', 'oe10', 'no22', 'gd25') """):
          outstanding_product_table.append({
                'TenSP': item[0],
                'Gia': item[1],
                'image': item[2],
                'MaSP': item[3]
          })

    return render_template('ChiTietSanPhamXe.html', tables = tables_info, images = image_list, Outstanding_Product_Table = outstanding_product_table)