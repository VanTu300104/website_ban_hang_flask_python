from flask import Flask, render_template, redirect, url_for, request, session, jsonify
from flask import Blueprint
from Database import get_database

conx = get_database()
cursor = conx.cursor()


gh = Blueprint('gh', __name__)

@gh.app_template_filter('tofloat')
def tofloat(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0



@gh.route('/ThemGioHang', methods = ['POST'])
def ThemGioHang():

    # xử lý giá đúng định dạng
    gia_raw = request.form['Gia'].replace('.', '').replace(',', '')  # "189.000" => "189000"
    try:
        gia_float = float(gia_raw)
    except ValueError:
        gia_float = 0

    item = {
        'Ten': request.form['Ten'],
        'Gia': gia_float,
        'DM': request.form['DM'],
        'image': request.form['image'],
        'SoLuong': request.form['SoLuong'],
        'Ma_CTSP': request.form['Ma_CTSP']
    }
    # tạo giỏ hàng nếu chưa có 
    if 'cart' not in session:
        session['cart'] = []

    # thêm vào giỏ hàng 
    cart  = session['cart']
    cart.append(item)
    session['cart'] = cart

    return redirect(url_for('gh.GioHang'))


@gh.route('/GioHang')
def GioHang():
    cart = session.get('cart', [])
    TamTinh = 0
    for item in cart:
        Gia = float(item['Gia'])
        SoLuong = int(item.get('SoLuong', 1))  # nếu không có thì mặt định là 1 
        TamTinh += Gia * SoLuong
    
    free_ship = 30000
    TongTien = TamTinh + free_ship
    
    # tính tổng số lượng đơn hàng có trong giỏ hàng 
    SumCart = len(cart)
    message = request.args.get('message')
    return render_template('GioHang.html', cart = cart, TamTinh = TamTinh, free_ship = free_ship, TongTien = TongTien, SumCart = SumCart, message = message)



@gh.route('/XoaGioHang/<int:index>', methods = ['POST'])
def XoaGioHang(index):
    # lấy giỏ hàng tại vị trí index nếu không có thì trả về rỗng
    cart = session.get('cart', [])

    if 0 <= index < len(cart):
        del cart[index]
        # cập nhật lại session
        session['cart'] = cart
        # session đã thay đổi ghi lại thay đổi.
        session.modified = True
    return redirect(url_for('gh.GioHang'))

