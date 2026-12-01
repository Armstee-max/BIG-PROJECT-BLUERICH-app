import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from uuid import uuid4
from datetime import datetime, timezone 
from sqlalchemy import event
from decimal import Decimal, InvalidOperation


app = Flask(__name__)
app.config["SECRET_KEY"] = "your-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///bluerich.db"

app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def allowed_image(filename):
    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS
    )


db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    profile = db.relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    stock_movements = db.relationship("StockMovements", back_populates="user")
    expenses = db.relationship("Expense", back_populates="user")


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(255))
    about = db.Column(db.Text)
    profile_pic = db.Column(db.String(255))
    user = db.relationship("User", back_populates="profile")


class Products(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    cat = db.Column(db.String(20), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    stock_movements = db.relationship("StockMovements", back_populates="product")
    sale_items = db.relationship("SaleItem", back_populates="product")
    expenses = db.relationship("Expenses", back_populates="product")


class StockMovements(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    old_quantity = db.Column(db.Integer, nullable=False)
    new_quantity = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(500), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    date = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    product = db.relationship("Products", back_populates="stock_movements")
    user = db.relationship("User", back_populates="stock_movements")
    movement_type = db.Column(db.String(20), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)


class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    seller_name = db.Column(db.String(100), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(30), nullable=False)
    date = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    items = db.relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")


class SaleItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey("sale.id", ondelete="CASCADE"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    product_name = db.Column(db.String(200), nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    sale = db.relationship("Sale", back_populates="items")
    product = db.relationship("Products", back_populates="sale_items")


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    item = db.Column(db.String(200))
    type = db.Column(db.String(20))
    amount = db.Column(db.Numeric(10, 2))
    quantity = db.Column(db.Integer, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    user_email = db.Column(db.String(120))
    user_name = db.Column(db.String(100))
    date = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    user = db.relationship("User", back_populates="expenses")
    product = db.relationship("Product", back_populates="expenses")


@app.route("/signin")
def sign_in():
    return render_template("signin.html")

@app.route("/api/signin", methods=["POST"])
def api_sign_in():
    data = request.get_json(silent=True) or request.form

    email = data.get("email", "").strip()
    password = data.get("password", "")
    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and Password are Required!"
        })

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "success": False,
            "message": "Invalid Email or Password!"
        }), 401

    session.clear()
    session["user_id"] = user.id
    redirects = {
    "admin": "/admin",
    "sales": "/sales_account",
    "manager": "/manager",
    "cashier": "/cashier",
    "kitchen": "/kitchen_account",
    "bakery": "/bakery_account"
}
    return jsonify({
        "success": True,
        "message": "Login Successful!",
        "redirect": redirects.get(user.role, "/signin"),
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    })


def login_required(*roles):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            user_id = session.get("user_id")
            if not user_id:
                return redirect(url_for("sign_in"))

            user = db.session.get(User, user_id)
            if not user:
                session.clear()
                return redirect(url_for("sign_in"))

            if roles and user.role not in roles:
                return render_template("403.html")
            return function(*args, **kwargs)
        
        return wrapper
    return decorator


@app.route("/api/session")
def api_session():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({
            "authenticated": False
        }), 401

    user = db.session.get(User, user_id)
    if not user:
        session.clear()
        return jsonify({
            "authenticated": False
        }), 401

    return jsonify({
        "authenticated": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    })


@app.route("/api/profile")
@login_required()
def api_profile():
    user = db.session.get(User, session.get("user_id"))

    profile = user.profile

    return jsonify({
        "success": True,
        "profile": {
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "phone": profile.phone,
            "address": profile.address,
            "about": profile.about,
            "profile_pic": (
                url_for("get_profile_picture", filename=profile.profile_pic)
                if profile.profile_pic else None
            )            
        }
    })


@app.route("/api/profile/update", methods=["POST"])
@login_required()
def update_profile():
    data = request.get_json(silent=True) or {}

    user = db.session.get(User, session.get("user_id"))
    profile = user.profile

    new_name = data.get("name", user.name).strip()
    new_email = data.get("email", user.email).strip()

    existing_user = User.query.filter_by(email=new_email).first()
    if existing_user and existing_user.id != user.id:
        return jsonify({
            "success": False,
            "message": "Email Already Exists!"
        }), 409

    user.name = new_name
    user.email = new_email

    profile.phone = data.get("phone", profile.phone)
    profile.address = data.get("address", profile.address)
    profile.about = data.get("about", profile.about)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Profile updated successfully!"
    })


@app.route("/api/profile/upload-picture", methods=["POST"])
@login_required()
def upload_profile_picture():
    file = request.files.get("profile_pic")
    if not file or file.filename == "":
        return jsonify({
            "success": False,
            "message": "No picture selected!"
        }), 400

    if not allowed_image(file.filename):
        return jsonify({
            "success": False,
            "message": "Unsupported image format!"
        }), 400

    safe_name = secure_filename(file.filename)
    extension = safe_name.rsplit(".", 1)[1].lower()

    filename = f"{uuid4().hex}.{extension}"

    file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    user = db.session.get(User, session.get("user_id"))
    profile = user.profile

    old_picture = profile.profile_pic
    old_picture_path = os.path.join(
        app.config["UPLOAD_FOLDER"], old_picture
    ) if old_picture else None

    profile.profile_pic = filename
    db.session.commit()

    if old_picture and os.path.exists(old_picture_path):
        os.remove(old_picture_path)

    return jsonify({
        "success": True,
        "message": "Profile picture uploaded successfully!",
        "profile_pic": filename
    })


@app.route("/uploads/<filename>")
@login_required()
def get_profile_picture(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/api/profile/remove-picture", methods=["POST"])
@login_required()
def remove_profile_picture():
    user = db.session.get(User, session.get("user_id"))
    profile = user.profile

    if profile.profile_pic is None:
        return jsonify({
            "success": False,
            "message": "No profile picture to remove!"
        }), 400

    old_picture = profile.profile_pic
    old_picture_path = os.path.join(
        app.config["UPLOAD_FOLDER"], old_picture
    )

    profile.profile_pic = None
    db.session.commit()

    if old_picture and os.path.exists(old_picture_path):
        os.remove(old_picture_path)

    return jsonify({
        "success": True,
        "message": "Profile picture removed successfully!",
        "profile_pic": None
    })


@app.route("/api/users/<int:user_id>/profile")
@login_required("admin")
def view_user_profile(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({
            "success": False,
            "message": "User doesn't exist!"
        }), 404

    profile = user.profile

    return jsonify({
        "success": True,
        "profile": {
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "phone": profile.phone,
            "address": profile.address,
            "about": profile.about,
            "profile_pic": (
                url_for("get_profile_picture", filename=profile.profile_pic)
                if profile.profile_pic else None
            )     
        }
    })

@app.route("/api/products/add-stock", methods=["POST"])
@login_required("admin")
def add_stock():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id", "")
    raw_quantity = data.get("quantity", "")
    if not product_id or raw_quantity == "":
        return jsonify({
            "success": False,
            "message": "Fields cannot be empty!"
        }), 400

    if isinstance(raw_quantity, bool):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    try:
        quantity = int(raw_quantity)
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if quantity <= 0:
        return jsonify({
            "success": False,
            "message": "Quantity must be greater than zero!"
        }), 400

    product = db.session.get(Products, product_id)
    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found!"
        }), 404

    old_quantity = product.quantity
    new_quantity = old_quantity + quantity
    product.quantity = new_quantity

    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "User session invalid"
        }), 401

    movement = StockMovements(
        product_id = product.id,
        old_quantity = old_quantity,
        new_quantity = new_quantity,
        movement_type = "addition",
        product_name = product.name,
        user_id = current_user.id,
        user_name = current_user.name
    )     
    
    db.session.add(movement)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Stock added succesfully!",
        "new_quantity": product.quantity
    }), 200


@app.route("/api/products/correct-stock", methods=["POST"])
@login_required("admin")
def correct_stock():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id", "")
    raw_quantity = data.get("new_quantity", "")
    reason = data.get("reason", "")
    if not isinstance(reason, str):
        reason = ""
    reason = reason.strip()

    if not product_id or raw_quantity == "" or not reason:
        return jsonify({
            "success": False,
            "message": "All fields are required!"
        }), 400

    if isinstance(raw_quantity, bool):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    try:
        quantity = int(raw_quantity)
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400
    
    if quantity < 0:
        return jsonify({
            "success": False,
            "message": "Quantity cannot be negative!"
        }), 400

    product = db.session.get(Products, product_id)
    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found!"
        }), 404

    old_quantity = product.quantity
    new_quantity = quantity
    product.quantity = new_quantity

    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "User session invalid!"
        }), 401

    movement = StockMovements(
        product_id = product.id,
        old_quantity = old_quantity,
        new_quantity = new_quantity,
        reason = reason,
        movement_type = "correction",
        product_name = product.name,
        user_id = current_user.id,
        user_name = current_user.name
    )

    db.session.add(movement)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Stock corrected!",
        "new_quantity": product.quantity
    }), 200


@app.route("/api/products/stock-history", methods=["GET"])
@login_required("admin")
def stock_history():
    history = StockMovements.query.order_by(StockMovements.date.desc()).all()
    history_data = []

    for movement in history:
        history_data.append({
            "product_name": movement.product_name,
            "old_quantity": movement.old_quantity,
            "new_quantity": movement.new_quantity,
            "movement_type": movement.movement_type,
            "reason": movement.reason,
            "user_name": movement.user_name,
            "date": movement.date.isoformat()
        })

    return jsonify({
        "success": True,
        "history": history_data
    }), 200


@app.route("/api/products/add", methods=["POST"])
@login_required("admin")
def add_product():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    cat = data.get("cat", "")
    raw_price = data.get("price", "")
    raw_quantity = data.get("quantity", "")
    if not name or not cat or raw_price == "" or raw_quantity == "":
        return jsonify({
            "success": False,
            "message": "All fields are required!"
        }), 400

    if cat not in ("Kitchen", "Bakery", "Drinks"):
        return jsonify({
            "success": False,
            "message": "Invalid product category!"
        }), 400

    try:
        price = Decimal(raw_price)
    except (TypeError, ValueError, InvalidOperation):
        return jsonify({
            "success": False,
            "message": "Invalid price input!"
        }), 400

    if not price.is_finite():
        return jsonify({
            "success": False,
            "message": "Invalid price input!"
        }), 400

    if price <= 0:
        return jsonify({
            "success": False,
            "message": "Price must be greater than zero!"
        }), 400

    if isinstance(raw_quantity, bool):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    try:
        quantity = int(raw_quantity)
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if quantity < 0:
        return jsonify({
            "success": False,
            "message": "Quantity cannot be negative!"
        }), 400

    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "User session is invalid!"
        }), 401

    product = Products(
        name = name,
        cat = cat,
        price = price,
        quantity = quantity
    )

    db.session.add(product)
    db.session.flush()

    if quantity > 0:
        movement = StockMovements(
            product_id = product.id,
            old_quantity = 0,
            new_quantity = quantity,
            movement_type = "addition",
            reason = "Initial stock",
            product_name = product.name,
            user_id = current_user.id,
            user_name = current_user.name
        )
        db.session.add(movement)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Product added successfully!",
        "product": {
            "id": product.id,
            "name": product.name,
            "cat": product.cat,
            "price": str(product.price),
            "quantity": product.quantity
        }
    }), 201


@app.route("/api/products", methods=["GET"])
@login_required("admin", "manager", "cashier", "sales", "kitchen", "bakery")
def get_products():
    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    if current_user.role == "kitchen":
        products = Products.query.filter_by(cat="Kitchen").all()
    elif current_user.role == "bakery":
        products = Products.query.filter_by(cat="Bakery").all()
    else:
        products = Products.query.all()

    products_data = []

    for product in products:
        products_data.append({
            "id": product.id,
            "name": product.name,
            "cat": product.cat,
            "price": str(product.price),
            "quantity": product.quantity
        })

    return jsonify({
        "success": True,
        "products": products_data
    }), 200


@app.route("/api/sales/create", methods=["POST"])
@login_required("sales", "cashier")
def create_sale():
    data = request.get_json(silent=True) or {}

    payment_method = data.get("payment_method", "")
    items = data.get("items", [])
    if not isinstance(items, list):
        return jsonify({
            "success": False,
            "message": "Items must be a list!"
        }), 400
    
    if not payment_method:
        return jsonify({
            "success": False,
            "message": "Payment method is required!"
        }), 400

    if not items:
        return jsonify({
            "success": False,
            "message": "A sale must contain at least one item!"
        }), 400

    if payment_method not in ("Cash", "Transfer"):
        return jsonify({
            "success": False,
            "message": "Payment method unsupported!"
        }), 400

    validated_items = []

    products = set()

    total_amount = Decimal("0.00")
    
    for item in items:
        if not isinstance(item, dict):
            return jsonify({
                "success": False,
                "message": "Each item must be a dictionary!"
            }), 400

        if "product_id" not in item or "quantity" not in item:
            return jsonify({
                "success": False,
                "message": "Each item must contain product_id and quantity!" 
            }), 400

        product_id = item.get("product_id")

        if isinstance(product_id, bool) or not isinstance(product_id, int):
            return jsonify({
                "success": False,
                "message": "Product ID must be a number!"
            }), 400

        if product_id <= 0:
            return jsonify({
                "success": False,
                "message": "Product ID must be greater than zero!"
            }), 400

        quantity = item.get("quantity")

        if isinstance(quantity, bool) or not isinstance(quantity, int):
            return jsonify({
                "success": False,
                "message": "Quantity must be a whole number!"
            }), 400

        if quantity <= 0:
            return jsonify({
                "success": False,
                "message": "Quantity must be greater than zero!"
            }), 400

        product = db.session.get(Products, product_id)
        if product is None:
            return jsonify({
                "success": False,
                "message": "Product doesn't exist!"
            }), 404

        if quantity > product.quantity:
            return jsonify({
                "success": False,
                "message": "Insufficient stock!"
            }), 400

        if product_id in products:
            return jsonify({
                "success": False,
                "message": "Duplicate products!"
            }), 400
        
        products.add(product_id)
        
        validated_items.append({
            "product": product,
            "quantity": quantity
        })

        sub_total = product.price * quantity
        total_amount += sub_total

    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    try:
        sale_record = Sale(
            seller_id = current_user.id,
            seller_name = current_user.name,
            total_amount = total_amount,
            payment_method = payment_method
        )
    
        db.session.add(sale_record)
        db.session.flush()
    
        for item in validated_items:
            product = item["product"]
            quantity = item["quantity"]
            subtotal = product.price * quantity
    
            sale_item = SaleItem(
                sale_id = sale_record.id,
                product_id = product.id,
                product_name = product.name,
                unit_price = product.price,
                quantity = quantity,
                subtotal = subtotal
            )
    
            db.session.add(sale_item)
            product.quantity -= quantity
    
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Oops something went wrong. Please try again!"
        }), 500

    sale_items_data = []

    for item in validated_items:
        product = item["product"]
        quantity = item["quantity"]
        subtotal = product.price * quantity

        sale_items_data.append({
            "product_name": product.name,
            "unit_price": str(product.price),
            "quantity": quantity,
            "subtotal": str(subtotal)
        })

    return jsonify({
        "success": True,
        "message": "Sale completed successfully!",
        "sale_id": sale_record.id,
        "seller_name": sale_record.seller_name,
        "total_amount": str(sale_record.total_amount),
        "payment_method": sale_record.payment_method,
        "items": sale_items_data,
        "date": sale_record.date.isoformat()
    }), 201


@app.route("/api/sales", methods=["GET"])
@login_required("admin", "manager", "cashier", "sales")
def get_sales():
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    if current_user.role == "sales":
        sales = Sale.query.filter_by(seller_id=current_user.id).all()
    else:
        sales = Sale.query.all()

    sales_data = []

    for sale in sales:
        sales_data.append({
            "sale_id": sale.id,
            "seller_name": sale.seller_name,
            "total_amount": str(sale.total_amount),
            "payment_method": sale.payment_method,
            "date": sale.date.isoformat()
        })

    return jsonify({
        "success": True,
        "sales": sales_data
    }), 200


@app.route("/api/sales/<int:sale_id>/receipt", methods=["GET"])
@login_required("cashier")
def get_receipt(sale_id):
    sale = db.session.get(Sale, sale_id)
    current_user = db.session.get(User, session["user_id"])

    if sale is None:
        return jsonify({
            "success": False,
            "message": "Sale doesn't exist!"
        }), 404

    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    items_data = []

    for item in sale.items:
        items_data.append({
            "product_name": item.product_name,
            "unit_price": str(item.unit_price),
            "quantity": item.quantity,
            "subtotal": str(item.subtotal)
        })

    return jsonify({
        "success": True,
        "sale_id":sale.id,
        "seller_name": sale.seller_name,
        "total_amount": str(sale.total_amount),
        "payment_method": sale.payment_method,
        "date": sale.date.isoformat(),
        "items": items_data,
        "printed_by": current_user.name
    }), 200
    

@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({
        "success": True,
        "message": "Logged out successfully!"
    })


@app.route("/signup", methods=["GET"])
@app.route("/api/signup", methods=["POST"])
def sign_up():
    if request.method == "POST":
        print("FLASK SIGNUP ROUTE REACHED")

        data = request.get_json(silent=True) or request.form
        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        password = data.get("password", "")
        confirm_pass = data.get("confirm", "")
        role = data.get("role", "")
        print("SUBMITTED ROLE:", repr(role))

        if not name or not email or not password or not confirm_pass or not role:
            return jsonify({
                "success": False,
                "message": "Fields Are Empty!"
            }), 400
        
        if password != confirm_pass:
            return jsonify({
                "success": False,
                "message": "Passwords Don't Match!"
            }), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({
                "success": False,
                "message": "Email Already Exists!"
            }), 409
        
        allowed_roles = ["sales", "cashier", "kitchen", "bakery", "manager"]

        if role not in allowed_roles:
            return jsonify({
                "success": False,
                "message": "Invalid Role Selected!"
            }), 400
        
        hashed_password = generate_password_hash(password)

        new_user = User(
            name = name,
            email = email,
            password_hash = hashed_password,
            role = role
        )

        new_user.profile = Profile()

        db.session.add(new_user)
        db.session.commit()

        session.clear()
        session["user_id"] = new_user.id

        redirects = {
            "admin": url_for("admin_dashboard"),
            "manager": url_for("manager_dashboard"),
            "cashier": url_for("cashier_dashboard"),
            "sales": url_for("sales_dashboard"),
            "kitchen": url_for("kitchen_dashboard"),
            "bakery": url_for("bakery_dashboard")
        }

        return jsonify({
            "success": True,
            "message": "Account Created Successfully!",
            "redirect": redirects.get(new_user.role, url_for("sign_in"))
        })
    
    return render_template("signup.html")


@app.route("/api/users")
@login_required("admin")
def view_users():
    users = User.query.order_by(User.name).all()

    return jsonify({
        "users": [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
            for user in users
        ]
    })


@app.route("/api/users/delete", methods=["POST"])
@login_required("admin")
def delete_user():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip()
    if not email:
        return jsonify({
            "success": False,
            "message": "Account Email is Required!"
        }), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "Account not found"
        }), 404

    if user.id == session.get("user_id"):
        return jsonify({
            "success": False,
            "message": "You cannot delete your own account here!"
        }), 403

    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Account deleted successfully!"
    })


@app.route("/api/account/delete", methods=["POST"])
@login_required("admin")
def delete_my_account():
    data = request.get_json(silent=True) or {}

    password = data.get("password", "")
    if not password:
        return jsonify({
            "success": False,
            "message": "Account password is required!"
        }), 400
    
    admin = db.session.get(User, session.get("user_id"))

    if not check_password_hash(admin.password_hash, password):
        return jsonify({
            "success": False,
            "message": "Incorrect password!"
        }), 401

    db.session.delete(admin)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Your account has been deleted successfully!"
    })


@app.route("/api/admins/create", methods=["POST"])
@login_required("admin")
def create_admin():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")
    confirm = data.get("confirm", "")
    admin_password = data.get("admin_password", "")

    current_admin = db.session.get(User, session.get("user_id"))

    if not name or not email or not password or not confirm or not admin_password:
        return jsonify({
            "success": False,
            "message": "All Fields are Required!"
        }), 400

    if not check_password_hash(current_admin.password_hash, admin_password):
        return jsonify({
            "success": False,
            "message": "Incorrect Admin Password!"
        }), 401

    if password != confirm:
        return jsonify({
            "success": False,
            "message": "Passwords don't match!"
        }), 400

    existing_admin = User.query.filter_by(email=email).first()

    if existing_admin:
        return jsonify({
            "success": False,
            "message": "Email Already Exists!"
        }), 409

    hashed_password = generate_password_hash(password)

    new_admin = User(
        name=name,
        email=email,
        password_hash=hashed_password,
        role="admin"
    )

    new_admin.profile = Profile()
    
    db.session.add(new_admin)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Admin account created successfuly!"
    }), 201


@app.route("/admin")
@login_required("admin")
def admin_dashboard():
    return render_template("admin.html")


@app.route("/manager")
@login_required("manager")
def manager_dashboard():
    return render_template("manager.html")


@app.route("/cashier")
@login_required("cashier")
def cashier_dashboard():
    return render_template("cashier.html")


@app.route("/sales_account")
@login_required("sales")
def sales_dashboard():
    return render_template("sales.html")


@app.route("/kitchen_account")
@login_required("kitchen")
def kitchen_dashboard():
    return render_template("kitchen.html")


@app.route("/bakery_account")
@login_required("bakery")
def bakery_dashboard():
    return render_template("bakery.html")


if __name__ == "__main__":
    with app.app_context():
        @event.listens_for(db.engine, "connect")
        def enable_foreign_keys(dbapi_connection, connection_record):
            dbapi_connection.execute("PRAGMA foreign_keys=ON")

        db.create_all()

    app.run(debug=True)


