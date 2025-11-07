from flask import Flask, redirect, url_for, render_template, request, session
from Database import get_database
from datetime import timedelta
from TrangMoHinhDragonBall import db
from TrangMoHinhAnime import anime
from TrangMoHinhNaruto import no
from TrangMoHinhOnePiece import oe
from TrangMoHinhGunDam import gd
from TrangMoHinhXe import xe
from SearchProduct import search
from TrangChiTietSanPham import dept
from TrangChiTietSanPhamXe import deptxe
from TrangDangNhap import dn
from TrangDangKy import dk
from TrangHoaDon import hd
from TrangGioHang import gh
from TrangThanhToan import tt
from TrangQuanLiNguoiDung import qlnd
from TrangQuanLiSanPham import qlsp
from TrangChiTietNguoiDung import ctnd

app = Flask(__name__)


# khóa mã hóa session để bảo vệ session
app.config['SECRET_KEY'] = 'tovantu300104'
# thời gian sống của session nếu đặt là 1 ngày thì trong vòng 1 ngày  
app.permanent_session_lifetime = timedelta(hours=3)

conx = get_database()
cursor = conx.cursor()
app.register_blueprint(no)
app.register_blueprint(db)
app.register_blueprint(anime)
app.register_blueprint(oe)
app.register_blueprint(gd)
app.register_blueprint(xe)
app.register_blueprint(search)
app.register_blueprint(dept)
app.register_blueprint(deptxe)
app.register_blueprint(dn)
app.register_blueprint(dk)
app.register_blueprint(hd)
app.register_blueprint(gh)
app.register_blueprint(tt)
app.register_blueprint(qlnd)
app.register_blueprint(qlsp)
app.register_blueprint(ctnd)



@app.route('/')
def Trang_chu():
    table_info = []
    for i in cursor.execute(""" 
    select sp.TenSanPham, ct.Gia, img.Image_url, sp.MaSP
    from SanPham as sp 
    join ChiTietSanPham as ct on sp.MaSP = ct.MaSP 
    join SanPham_Images as img on sp.MaSP = img.MaSP and img.Image_Main = 1 
    where sp.MaSP in ('db01', 'no02', 'oe01', 'db02', 'no02', 'oe02', 'gd01', 'xe01', 'no04') """):
        table_info.append(
        {
            'Ten': i[0],
            'Gia': i[1],
            'img': i[2],
            'MaSP': i[3]
        })
    return render_template('index.html', Table = table_info)



@app.route('/GioiThieu')
def GioiThieu():
    return render_template('GioiThieu.html')

@app.route('/KhuyenMai')
def KhuyenMai():
    return render_template('KhuyenMai.html')

@app.route('/LienHe')
def LienHe():
    return render_template('LienHe.html')

@app.route('/Admin')
def Admin():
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

    return render_template('admin.html', user=user_count, product=product_count, product_db = product_db, product_oe = product_oe, product_gd = product_gd, product_no = product_no, product_xe = product_xe, product_Anime = product_Anime)


@app.route('/ThemSanPham')
def ThemSanPham():
    return render_template('ThemSanPham.html')



if __name__=='__main__':
    app.run(debug=True)