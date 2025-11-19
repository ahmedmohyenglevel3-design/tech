from flask import Flask, request, jsonify, session
from flask_cors import CORS
from config import Config
from models import db, Admin, Product, Order


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, supports_credentials=True)
    db.init_app(app)

    with app.app_context():
        db.create_all()
        if not Admin.query.filter_by(username='admin').first():
            a = Admin(username='admin')
            a.set_password('12345')
            db.session.add(a)
        if not Admin.query.filter_by(username='ahmedmohyeldinmaths@gmailcom').first():
            a2 = Admin(username='ahmedmohyeldinmaths@gmailcom')
            a2.set_password('1575381')
            db.session.add(a2)
        db.session.commit()

    @app.route('/admin/login', methods=['POST'])
    def admin_login():
        data = request.json or {}
        username = data.get('username')
        password = data.get('password')
        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            session['admin_logged_in'] = True
            session['admin_id'] = admin.id
            return jsonify({'status':'success'})
        return jsonify({'status':'fail'}), 401

    @app.route('/admin/logout', methods=['POST'])
    def admin_logout():
        session.pop('admin_logged_in', None)
        session.pop('admin_id', None)
        return jsonify({'status':'success'})

    def require_admin():
        return bool(session.get('admin_logged_in'))

    @app.route('/products', methods=['GET','POST','PUT','DELETE'])
    def products():
        if request.method == 'GET':
            prods = Product.query.order_by(Product.created_at.desc()).all()
            return jsonify([[p.id,p.name,p.price,p.description,p.image] for p in prods])

        if not require_admin():
            return jsonify({'status':'fail','message':'Unauthorized'}), 401

        data = request.json or {}
        if request.method == 'POST':
            p = Product(
                name=data.get('name'),
                price=float(data.get('price') or 0),
                description=data.get('description'),
                image=data.get('image')
            )
            db.session.add(p)
            db.session.commit()
            return jsonify({'status':'success'})

        if request.method == 'PUT':
            pid = data.get('id')
            p = Product.query.get(pid)
            if not p:
                return jsonify({'status':'fail','message':'Not found'}), 404
            p.name = data.get('name')
            p.price = float(data.get('price') or p.price)
            p.description = data.get('description')
            p.image = data.get('image')
            db.session.commit()
            return jsonify({'status':'success'})

        if request.method == 'DELETE':
            pid = data.get('id')
            p = Product.query.get(pid)
            if p:
                db.session.delete(p)
                db.session.commit()
            return jsonify({'status':'success'})

    @app.route('/orders', methods=['GET','POST'])
    def orders():
        if request.method == 'GET':
            if not require_admin():
                return jsonify({'status':'fail','message':'Unauthorized'}), 401
            rows = Order.query.order_by(Order.created_at.desc()).all()
            return jsonify([[o.id,o.customer_name,o.email,o.address,o.product_id,o.quantity] for o in rows])

        data = request.json or {}
        o = Order(
            customer_name=data.get('customer_name'),
            email=data.get('email'),
            address=data.get('address'),
            product_id=int(data.get('product_id')),
            quantity=int(data.get('quantity') or 1)
        )
        db.session.add(o)
        db.session.commit()
        return jsonify({'status':'success'})

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000)
