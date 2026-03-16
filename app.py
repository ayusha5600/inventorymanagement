from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from io import BytesIO, StringIO
import csv
import os
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from functools import wraps
import json

# Initialize Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('invoices', exist_ok=True)
os.makedirs('reports', exist_ok=True)

# Initialize database
db = SQLAlchemy(app)

# ==================== DATABASE MODELS ====================

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(100), nullable=False)
    product_code = db.Column(db.String(50), unique=True, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    cost_price = db.Column(db.Float, nullable=False)
    selling_price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)
    supplier = db.Column(db.String(100))
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_name': self.product_name,
            'product_code': self.product_code,
            'category': self.category,
            'cost_price': self.cost_price,
            'selling_price': self.selling_price,
            'quantity': self.quantity,
            'supplier': self.supplier,
            'date_added': self.date_added.strftime('%Y-%m-%d'),
            'stock_value': self.quantity * self.cost_price
        }

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), unique=True)
    customer_name = db.Column(db.String(100), nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_amount = db.Column(db.Float, default=0)
    items = db.relationship('SaleItem', backref='sale', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'invoice_number': self.invoice_number,
            'customer_name': self.customer_name,
            'sale_date': self.sale_date.strftime('%Y-%m-%d %H:%M:%S'),
            'total_amount': self.total_amount,
            'items_count': len(self.items)
        }

class SaleItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sale.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    product = db.relationship('Product')

class LetterPad(db.Model):
    id = db.Column(db.Integer, primary_key=True, default=1)
    filename = db.Column(db.String(255))
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'upload_date': self.upload_date.strftime('%Y-%m-%d'),
            'has_letterpad': self.filename is not None
        }

# ==================== ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')

# ==================== DASHBOARD ====================

@app.route('/api/dashboard')
def get_dashboard():
    total_products = Product.query.count()
    total_inventory_value = db.session.query(db.func.sum(Product.quantity * Product.cost_price)).scalar() or 0
    
    # Today's sales
    today = datetime.utcnow().date()
    today_sales = db.session.query(db.func.sum(Sale.total_amount)).filter(
        db.func.date(Sale.sale_date) == today
    ).scalar() or 0
    
    # Weekly sales (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    weekly_sales = db.session.query(db.func.sum(Sale.total_amount)).filter(
        Sale.sale_date >= week_ago
    ).scalar() or 0
    
    # Monthly sales (last 30 days)
    month_ago = datetime.utcnow() - timedelta(days=30)
    monthly_sales = db.session.query(db.func.sum(Sale.total_amount)).filter(
        Sale.sale_date >= month_ago
    ).scalar() or 0
    
    # Low stock alert (quantity < 10)
    low_stock = Product.query.filter(Product.quantity < 10).all()
    
    return jsonify({
        'total_products': total_products,
        'total_inventory_value': round(total_inventory_value, 2),
        'today_sales': round(today_sales, 2),
        'weekly_sales': round(weekly_sales, 2),
        'monthly_sales': round(monthly_sales, 2),
        'low_stock_count': len(low_stock),
        'low_stock_items': [{'id': p.id, 'product_name': p.product_name, 'quantity': p.quantity} for p in low_stock]
    })

# ==================== PRODUCT ROUTES ====================

@app.route('/api/products', methods=['GET'])
def get_products():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = Product.query
    
    if search:
        query = query.filter(
            (Product.product_name.ilike(f'%{search}%')) | 
            (Product.product_code.ilike(f'%{search}%'))
        )
    
    if category:
        query = query.filter(Product.category == category)
    
    products = query.paginate(page=page, per_page=10)
    
    return jsonify({
        'items': [p.to_dict() for p in products.items],
        'total': products.total,
        'pages': products.pages,
        'current_page': page
    })

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    
    # Check if product code already exists
    existing = Product.query.filter_by(product_code=data['product_code']).first()
    if existing:
        return jsonify({'error': 'Product code already exists'}), 400
    
    product = Product(
        product_name=data['product_name'],
        product_code=data['product_code'],
        category=data['category'],
        cost_price=float(data['cost_price']),
        selling_price=float(data['selling_price']),
        quantity=int(data.get('quantity', 0)),
        supplier=data.get('supplier', '')
    )
    
    db.session.add(product)
    db.session.commit()
    
    return jsonify(product.to_dict()), 201

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.json
    
    product.product_name = data.get('product_name', product.product_name)
    product.category = data.get('category', product.category)
    product.cost_price = float(data.get('cost_price', product.cost_price))
    product.selling_price = float(data.get('selling_price', product.selling_price))
    product.quantity = int(data.get('quantity', product.quantity))
    product.supplier = data.get('supplier', product.supplier)
    
    db.session.commit()
    
    return jsonify(product.to_dict())

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return '', 204

@app.route('/api/categories')
def get_categories():
    categories = db.session.query(Product.category).distinct().all()
    return jsonify([c[0] for c in categories if c[0]])

# ==================== SALES & INVOICING ====================

def generate_invoice_number():
    last_sale = Sale.query.order_by(Sale.id.desc()).first()
    number = (last_sale.id + 1) if last_sale else 1
    return f"INV-{datetime.utcnow().strftime('%Y%m%d')}-{number:04d}"

@app.route('/api/sales', methods=['GET'])
def get_sales():
    page = request.args.get('page', 1, type=int)
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    query = Sale.query
    
    if start_date:
        query = query.filter(db.func.date(Sale.sale_date) >= start_date)
    if end_date:
        query = query.filter(db.func.date(Sale.sale_date) <= end_date)
    
    sales = query.order_by(Sale.sale_date.desc()).paginate(page=page, per_page=10)
    
    return jsonify({
        'items': [s.to_dict() for s in sales.items],
        'total': sales.total,
        'pages': sales.pages,
        'current_page': page
    })

@app.route('/api/sales', methods=['POST'])
def create_sale():
    data = request.json
    
    # Create invoice
    sale = Sale(
        invoice_number=generate_invoice_number(),
        customer_name=data['customer_name']
    )
    
    total_amount = 0
    items_data = data.get('items', [])
    
    for item in items_data:
        product = Product.query.get(item['product_id'])
        if not product:
            return jsonify({'error': f'Product {item["product_id"]} not found'}), 404
        
        quantity = int(item['quantity'])
        
        # Check stock
        if product.quantity < quantity:
            return jsonify({'error': f'Insufficient stock for {product.product_name}'}), 400
        
        unit_price = float(item.get('unit_price', product.selling_price))
        total_price = quantity * unit_price
        
        # Create sale item
        sale_item = SaleItem(
            product_id=product.id,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price
        )
        sale.items.append(sale_item)
        total_amount += total_price
        
        # Reduce inventory
        product.quantity -= quantity
    
    sale.total_amount = total_amount
    db.session.add(sale)
    db.session.commit()
    
    return jsonify(sale.to_dict()), 201

@app.route('/api/sales/<int:sale_id>')
def get_sale(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    result = sale.to_dict()
    result['items'] = [
        {
            'id': item.id,
            'product_name': item.product.product_name,
            'product_code': item.product.product_code,
            'quantity': item.quantity,
            'unit_price': item.unit_price,
            'total_price': item.total_price
        }
        for item in sale.items
    ]
    return jsonify(result)

# ==================== PDF GENERATION ====================

def get_letterpad_path():
    letterpad = LetterPad.query.filter_by(id=1).first()
    if letterpad and letterpad.filename:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], letterpad.filename)
        if os.path.exists(filepath):
            return filepath
    return None

def create_pdf_with_background(filename, elements, letterpad_path=None):
    filepath = os.path.join('invoices', filename)
    
    if letterpad_path:
        # Create PDF with background image
        doc = SimpleDocTemplate(filepath, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    else:
        doc = SimpleDocTemplate(filepath, pagesize=A4)
    
    # Build PDF
    doc.build(elements)
    return filepath

@app.route('/api/invoices/<int:sale_id>/pdf')
def generate_invoice_pdf(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    
    letterpad_path = get_letterpad_path()
    
    # Create document
    filename = f"Invoice-{sale.invoice_number}.pdf"
    filepath = os.path.join('invoices', filename)
    doc = SimpleDocTemplate(filepath, pagesize=A4, topMargin=1*inch, bottomMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Header
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#000000'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Company info (placeholder - user can customize)
    company_name = Paragraph("YOUR COMPANY NAME", header_style)
    elements.append(company_name)
    
    company_info = Paragraph(
        "Address | Phone | Email<br/>",
        ParagraphStyle('info', parent=styles['Normal'], alignment=TA_CENTER, fontSize=10)
    )
    elements.append(company_info)
    elements.append(Spacer(1, 0.3*inch))
    
    # Invoice details
    invoice_header = Paragraph(f"<b>INVOICE</b>", ParagraphStyle('header', parent=styles['Heading2'], fontSize=16))
    elements.append(invoice_header)
    
    # Invoice info table
    invoice_data = [
        ['Invoice Number:', sale.invoice_number, 'Date:', sale.sale_date.strftime('%Y-%m-%d')],
        ['Customer Name:', sale.customer_name, '', '']
    ]
    
    invoice_table = Table(invoice_data, colWidths=[2*inch, 2*inch, 1.5*inch, 1.5*inch])
    invoice_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(invoice_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Items table
    items_data = [['Product', 'Quantity', 'Unit Price', 'Total']]
    
    for item in sale.items:
        items_data.append([
            item.product.product_name,
            str(item.quantity),
            f"${item.unit_price:.2f}",
            f"${item.total_price:.2f}"
        ])
    
    items_table = Table(items_data, colWidths=[3*inch, 1.2*inch, 1.5*inch, 1.5*inch])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
    ]))
    elements.append(items_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Total
    total_data = [
        ['', '', 'TOTAL:', f"${sale.total_amount:.2f}"]
    ]
    total_table = Table(total_data, colWidths=[3*inch, 1.2*inch, 1.5*inch, 1.5*inch])
    total_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (3, 0), (3, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (3, 0), (3, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ]))
    elements.append(total_table)
    
    # Build PDF
    doc.build(elements)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

# ==================== REPORTS ====================

@app.route('/api/reports/inventory')
def inventory_report():
    products = Product.query.all()
    
    filename = f"Inventory_Report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join('reports', filename)
    
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph("INVENTORY REPORT", ParagraphStyle('title', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER))
    elements.append(title)
    elements.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}", 
                             ParagraphStyle('date', parent=styles['Normal'], alignment=TA_CENTER, fontSize=10)))
    elements.append(Spacer(1, 0.3*inch))
    
    # Table data
    table_data = [['Product Code', 'Product Name', 'Category', 'Quantity', 'Cost Price', 'Stock Value']]
    
    total_value = 0
    for product in products:
        stock_value = product.quantity * product.cost_price
        total_value += stock_value
        table_data.append([
            product.product_code,
            product.product_name,
            product.category,
            str(product.quantity),
            f"${product.cost_price:.2f}",
            f"${stock_value:.2f}"
        ])
    
    table_data.append(['', '', '', '', 'TOTAL:', f"${total_value:.2f}"])
    
    table = Table(table_data, colWidths=[1.2*inch, 2*inch, 1.5*inch, 1*inch, 1.2*inch, 1.2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))
    elements.append(table)
    
    doc.build(elements)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

@app.route('/api/reports/sales')
def sales_report():
    period = request.args.get('period', 'monthly')  # daily, weekly, monthly
    
    filename = f"Sales_Report_{period}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join('reports', filename)
    
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph(f"SALES REPORT - {period.upper()}", 
                     ParagraphStyle('title', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER))
    elements.append(title)
    elements.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}", 
                             ParagraphStyle('date', parent=styles['Normal'], alignment=TA_CENTER, fontSize=10)))
    elements.append(Spacer(1, 0.3*inch))
    
    # Get sales data based on period
    now = datetime.utcnow()
    if period == 'daily':
        start_date = now.date()
    elif period == 'weekly':
        start_date = (now - timedelta(days=7)).date()
    else:  # monthly
        start_date = (now - timedelta(days=30)).date()
    
    sales = Sale.query.filter(db.func.date(Sale.sale_date) >= start_date).order_by(Sale.sale_date.desc()).all()
    
    # Table data
    table_data = [['Invoice #', 'Date', 'Customer', 'Amount']]
    
    total_sales = 0
    for sale in sales:
        total_sales += sale.total_amount
        table_data.append([
            sale.invoice_number,
            sale.sale_date.strftime('%Y-%m-%d'),
            sale.customer_name,
            f"${sale.total_amount:.2f}"
        ])
    
    table_data.append(['', '', 'TOTAL:', f"${total_sales:.2f}"])
    
    table = Table(table_data, colWidths=[2*inch, 1.5*inch, 2*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))
    elements.append(table)
    
    doc.build(elements)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

# ==================== CSV EXPORT ====================

@app.route('/api/export/inventory')
def export_inventory_csv():
    products = Product.query.all()
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Product Code', 'Product Name', 'Category', 'Cost Price', 'Selling Price', 'Quantity', 'Stock Value', 'Supplier', 'Date Added'])
    
    for product in products:
        writer.writerow([
            product.product_code,
            product.product_name,
            product.category,
            product.cost_price,
            product.selling_price,
            product.quantity,
            product.quantity * product.cost_price,
            product.supplier,
            product.date_added.strftime('%Y-%m-%d')
        ])
    
    output.seek(0)
    return send_file(BytesIO(output.getvalue().encode()), as_attachment=True, 
                    download_name=f"inventory_{datetime.utcnow().strftime('%Y%m%d')}.csv", 
                    mimetype='text/csv')

@app.route('/api/export/sales')
def export_sales_csv():
    sales = Sale.query.all()
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Invoice Number', 'Date', 'Customer', 'Total Amount'])
    
    for sale in sales:
        writer.writerow([
            sale.invoice_number,
            sale.sale_date.strftime('%Y-%m-%d %H:%M:%S'),
            sale.customer_name,
            sale.total_amount
        ])
    
    output.seek(0)
    return send_file(BytesIO(output.getvalue().encode()), as_attachment=True, 
                    download_name=f"sales_{datetime.utcnow().strftime('%Y%m%d')}.csv", 
                    mimetype='text/csv')

# ==================== LETTERPAD UPLOAD ====================

@app.route('/api/letterpad', methods=['POST'])
def upload_letterpad():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.endswith('.pdf'):
        return jsonify({'error': 'Only PDF files allowed'}), 400
    
    # Save file
    filename = f"letterpad_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    # Update database
    letterpad = LetterPad.query.filter_by(id=1).first()
    if not letterpad:
        letterpad = LetterPad(id=1, filename=filename)
        db.session.add(letterpad)
    else:
        # Delete old file
        if letterpad.filename:
            old_path = os.path.join(app.config['UPLOAD_FOLDER'], letterpad.filename)
            if os.path.exists(old_path):
                os.remove(old_path)
        letterpad.filename = filename
    
    db.session.commit()
    
    return jsonify(letterpad.to_dict()), 201

@app.route('/api/letterpad')
def get_letterpad():
    letterpad = LetterPad.query.filter_by(id=1).first()
    if letterpad:
        return jsonify(letterpad.to_dict())
    return jsonify({'id': 1, 'filename': None, 'has_letterpad': False})

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    db.session.rollback()
    return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    # Listen to PORT environment variable for Render deployment
    port = int(os.environ.get("PORT", 10000))
    app.run(debug=False, host='0.0.0.0', port=port)
