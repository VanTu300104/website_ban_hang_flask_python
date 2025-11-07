from flask import Flask, render_template, request, redirect, url_for
from flask import Blueprint
from Database import get_database

db = Blueprint('MoHinhDragonBall', __name__)
conx = get_database()
cursor = conx.cursor()

@db.route('/MoHinhDragonBall')
def MoHinhDragonBall():
    page = int(request.args.get('page', 1))
    page_size = 8
    offset = (page - 1) * page_size

    # lấy yêu cầu của chuức năng lọc 
    filter_type = request.args.get('filter_type', 'popular')
    # lấy yêu cầu của chức năng tìm kiếm 
    search = request.args.get('search', '').strip()

    if filter_type == 'price-asc':
        sort = 'ORDER BY ct.Gia ASC'
    elif filter_type == 'price-desc':
        sort = 'ORDER BY ct.Gia DESC'
    else:
        sort = 'ORDER BY sp.MaSP'

    # lấy sản phẩm cần hiển thị 
    where_clause = "WHERE sp.MaSP LIKE 'db%'"
    params = []

    # khi có tìm kiếm thì lọc theo tên đã nhập trên thanh tìm kiếm 
    if search:
        where_clause += " AND sp.TenSanPham LIKE ?"
        params.append(f"%{search}%")

    #  Đếm tổng sản phẩm để tính số trang 
    count_query = f"""
        SELECT COUNT(*) 
        FROM SanPham AS sp 
        {where_clause}
    """
    cursor.execute(count_query, params)
    total_items = cursor.fetchone()[0]
     # Tính tổng số trang để chia ra tổng số sản phẩm
    total_pages = (total_items + page_size - 1) // page_size

    # Lấy dữ liệu sản phẩm
    query = f"""
        SELECT sp.TenSanPham, ct.Gia, img.Image_url, lsp.DanhMuc, sp.MaSP
        FROM SanPham AS sp 
        JOIN ChiTietSanPham AS ct ON sp.MaSP = ct.MaSP 
        JOIN LoaiSanPham AS lsp ON sp.MaSP = lsp.MaSP 
        JOIN SanPham_Images AS img ON sp.MaSP = img.MaSP AND img.Image_Main = 1 
        {where_clause}
        {sort}
        OFFSET ? ROWS FETCH NEXT ? ROWS ONLY
    """
    # chuyền biến vào truy vấn nếu có tên sản phẩm được nhập vào ô tìm kiếm 
    params += [offset, page_size]

    table_info = []
    for row in cursor.execute(query, params):
        table_info.append({
            'Ten': row[0],
            'Gia': row[1],
            'img': row[2],
            'DM': row[3],
            'MaSP': row[4]
        })

    outstanding_product_table = []
    for item in cursor.execute(""" 
        select lsp.DanhMuc, ctsp.SoLuong, img.Image_url 
        from LoaiSanPham as lsp 
        join ChiTietSanPham as ctsp on lsp.MaSP = ctsp.MaSP
        join SanPham_Images as img on lsp.MaSP = img.MaSP and img.Image_Main = 1
        where lsp.MaSP in ('db16', 'oe10', 'no22', 'gd25') """):
          outstanding_product_table.append({
                'TenSP': item[0],
                'SL': item[1],
                'image': item[2]
          })

    return render_template('MoHinhDragonBall.html', Table = table_info, page = page, total_pages = total_pages, filter_type = filter_type, Outstanding_Product_Table = outstanding_product_table, search = search)


