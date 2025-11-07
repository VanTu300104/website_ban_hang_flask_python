from flask import Flask, render_template, redirect, url_for, request
from flask import Blueprint


search = Blueprint('search', __name__)


# điều hướng tìm kiếm 
@search.route('/Search')
def Search ():
    keyword = request.args.get('search', ' ')

    if 'naruto' in keyword or 'sakura' in keyword or 'sasuke' in keyword or 'chibi' in keyword or 'Naruto' in keyword or 'Nakura' in keyword or 'Nasuke' in keyword:
        return redirect(url_for('blpMoHinhNaruto.MoHinhNaruto', search = keyword))
    elif 'goku' in keyword or 'vegeta' in keyword or 'trunks' in keyword or 'chibi' in keyword or 'Goku' in keyword or 'Vegeta' in keyword or 'Trunks' in keyword:
        return redirect(url_for('MoHinhDragonBall.MoHinhDragonBall', search = keyword))
    elif 'luffy' in keyword or 'zoro' in keyword or 'nami' in keyword or 'sanji' in keyword or \
        'usopp' in keyword or 'robin' in keyword or 'chopper' in keyword or 'franky' in keyword or \
        'brook' in keyword or 'jinbe' in keyword or 'Luffy' in keyword or 'Zoro' in keyword or \
        'Nami' in keyword or 'Sanji' in keyword or 'Usopp' in keyword or 'Robin' in keyword or \
        'Chopper' in keyword or 'Franky' in keyword or 'Brook' in keyword or 'Jinbe' in keyword:
        return redirect(url_for('blpMoHinhOnePiece.MoHinhOnePiece', search = keyword))
    elif 'gundam' in keyword or 'Gundam' in keyword or 'GunDam' in keyword or 'GUNDAM' in keyword:
        return redirect(url_for('blpMoHinhGunDam.MoHinhGunDam',search = keyword))
    elif 'xe' in keyword or 'Xe' in keyword or 'XE' in keyword:
        return redirect(url_for('blpMoHinhXe.MoHinhXe', search = keyword))

    return render_template('Result_search.html')