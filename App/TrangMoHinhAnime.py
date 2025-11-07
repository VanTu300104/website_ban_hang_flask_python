from flask import Flask, render_template, request
from flask import Blueprint
from Database import get_database

anime = Blueprint('blrMoHinhAnime', __name__)
conx = get_database()
cursor = conx.cursor()

@anime.route('/MoHinhAnime')
def MoHinhAnime():
    page = int(request.args.get('page', 1))
    page_size = 8
    offset = (page - 1) * page_size

    # lấy yêu cầu của chức năng lọc 
    filter_type = request.args.get('filter_type', 'popular')
    if filter_type == 'price-asc':
        sort = 'ct.Gia ASC'
    elif filter_type == 'price-desc':
        sort = 'ct.Gia DESC'
    else:
        sort = 'sp.MaSP'

    # # Đếm tổng sản phẩm để tính số trang 
    cursor.execute(""" select COUNT(*) from SanPham where MaSP in (
        select MaSP from SanPham where MaSP like 'db%'
        union 
        select MaSP from SanPham where MaSP like 'oe%'
        union 
        select MaSP from SanPham where MaSP like 'no%'
        ) """)
    total_items = cursor.fetchone()[0]

    # Tính tổng số trang để chia ra tổng số sản phẩm
    total_pages = (total_items + page_size - 1) // page_size

    query = f""" 
        WITH GroupDB AS (
        SELECT 
            sp.MaSP,
            sp.TenSanPham,
            ct.Gia,
            img.Image_url,
            lsp.DanhMuc,
            ROW_NUMBER() OVER (ORDER BY {sort}) AS rn
        FROM SanPham sp
        JOIN ChiTietSanPham ct ON sp.MaSP = ct.MaSP
        JOIN LoaiSanPham lsp ON sp.MaSP = lsp.MaSP
        JOIN SanPham_Images img ON sp.MaSP = img.MaSP AND img.Image_Main = 1
        WHERE sp.MaSP LIKE 'db%'
    ),
    GroupOE AS (
        SELECT 
            sp.MaSP,
            sp.TenSanPham,
            ct.Gia,
            img.Image_url,
            lsp.DanhMuc,
            ROW_NUMBER() OVER (ORDER BY {sort}) AS rn
        FROM SanPham sp
        JOIN ChiTietSanPham ct ON sp.MaSP = ct.MaSP
        JOIN LoaiSanPham lsp ON sp.MaSP = lsp.MaSP
        JOIN SanPham_Images img ON sp.MaSP = img.MaSP AND img.Image_Main = 1
        WHERE sp.MaSP LIKE 'oe%'
    ),
    GroupNO AS (
        SELECT 
            sp.MaSP,
            sp.TenSanPham,
            ct.Gia,
            img.Image_url,
            lsp.DanhMuc,
            ROW_NUMBER() OVER (ORDER BY {sort}) AS rn
        FROM SanPham sp
        JOIN ChiTietSanPham ct ON sp.MaSP = ct.MaSP
        JOIN LoaiSanPham lsp ON sp.MaSP = lsp.MaSP
        JOIN SanPham_Images img ON sp.MaSP = img.MaSP AND img.Image_Main = 1
        WHERE sp.MaSP LIKE 'no%'
    ),

    Merged AS (
        SELECT *, rn * 2 - 1 AS sort_order FROM GroupDB
        UNION ALL
        SELECT *, rn * 2 AS sort_order FROM GroupOE
        UNION ALL
        SELECT *, rn * 2 - 1 AS sort_order FROM GroupNO
    )
    SELECT 
        TenSanPham, Gia, Image_url, DanhMuc, MaSP
    FROM Merged
    ORDER BY sort_order 
    OFFSET {offset} ROWS FETCH NEXT {page_size} ROWS ONLY;
    """
    table_info = []
    for i in cursor.execute(query):
        table_info.append({
            'Ten': i[0],
            'Gia': i[1],
            'img': i[2],
            'DM' : i[3],
            'MaSP': i[4]
        })
    outstanding_product_table = []
    for item in cursor.execute(""" 
        select lsp.DanhMuc, ctsp.SoLuong, img.Image_url 
        from LoaiSanPham as lsp 
        join ChiTietSanPham as ctsp on lsp.MaSP = ctsp.MaSP
        join SanPham_Images as img on lsp.MaSP = img.MaSP and img.Image_Main = 1
        where lsp.MaSP in ('db05', 'oe01', 'no09', 'gd03') """):
          outstanding_product_table.append({
                'TenSP': item[0],
                'SL': item[1],
                'image': item[2]
          })

    return render_template('MoHinhAnime.html', Table = table_info, page = page, total_pages = total_pages, Outstanding_Product_Table = outstanding_product_table, filter_type = filter_type)
