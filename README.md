# Inventory Management System (IMS)

A complete, lightweight inventory management system built with Flask, SQLite, and vanilla JavaScript. Run locally on your Windows machine with a single command.

## Features

- **Dashboard**: View total inventory, sales metrics, and low stock alerts
- **Product Management**: Add, edit, delete, and manage products with categories
- **Sales & Invoicing**: Create invoices, track sales, and reduce inventory automatically
- **PDF Invoices**: Generate professional invoices with optional company letterpad background
- **Reports**: Generate inventory and sales reports (daily, weekly, monthly)
- **Excel/CSV Export**: Export inventory and sales data to CSV format
- **Search & Filters**: Search products by name/code, filter by category and date
- **Responsive Design**: Works on desktop and mobile devices
- **Custom Letterpad**: Upload your company letterpad PDF to be used as invoice background

## Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **PDF Generation**: ReportLab
- **No external dependencies on frontend** ✓

## System Requirements

- Python 3.7 or higher
- Windows (or any OS that supports Python)
- ~100MB disk space
- Modern web browser (Chrome, Firefox, Edge, Safari)

## Installation & Setup

### Step 1: Extract Files
Make sure all files are in a folder like: `C:\Users\YourName\Downloads\inventory management\`

### Step 2: Install Python Dependencies

Open Command Prompt (cmd) and navigate to the project folder:

```bash
cd C:\Users\YourName\Downloads\inventory management
```

Install required Python packages:

```bash
pip install flask flask-sqlalchemy reportlab
```

Or use the requirements file if provided:
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application

**Run with single command:**

```bash
python app.py
```

You should see output like:
```
 * Running on http://localhost:5000
 * Debug mode: on
```

### Step 4: Open in Browser

Open your web browser and go to:
```
http://localhost:5000
```

Your Inventory Management System is now running!

## How to Use

### Dashboard
- View key metrics: total products, inventory value, daily/weekly/monthly sales
- See low stock alerts at a glance

### Products
1. Click "Products" in the sidebar
2. **Add Product**: Click "Add Product" button, fill in details, save
3. **Edit Product**: Click "Edit" button next to a product
4. **Delete Product**: Click "Delete" button (requires confirmation)
5. **Search**: Use the search box to find products by name or code
6. **Filter**: Use category dropdown to filter by category

### Sales
1. Click "Sales" in the sidebar
2. **Create Sale**: Click "New Sale" button
3. **Add Items**: Select product, quantity, and click "Add Item"
4. **Complete Sale**: Enter customer name and click "Complete Sale"
5. **Inventory**: Product quantities automatically reduce after sale
6. **View Invoice**: Click "View" to see invoice details, "PDF" to download

### Reports
1. Click "Reports" in the sidebar
2. **Inventory Report**: See all products, quantities, and stock values
3. **Sales Reports**: View daily, weekly, or monthly sales
4. **CSV Export**: Download data as CSV files for Excel/Sheets

### Settings
1. Click "Settings" in the sidebar
2. **Upload Letterpad**: Upload a PDF of your company letterpad
3. This PDF will be used as background for all invoices and reports

## Key Keyboard Shortcuts

- `Ctrl+A`: Focus on "Add Product" button
- `Ctrl+S`: When in product modal, save the product
- Press `Esc`: Close any modal dialog

## Database

The system uses SQLite for data storage. The database file (`inventory.db`) is automatically created in the project folder on first run.

### Data Location
- `inventory.db` - Main database file
- `invoices/` - Generated invoice PDFs
- `reports/` - Generated report PDFs
- `uploads/` - Company letterpad PDF

## Field Requirements

### Product Fields
- **Product Name**: Required (text)
- **Product Code**: Required, unique (text)
- **Category**: Required (text)
- **Cost Price**: Required (decimal)
- **Selling Price**: Required (decimal)
- **Quantity**: Optional (number)
- **Supplier**: Optional (text)

### Sale Fields
- **Customer Name**: Required (text)
- **Items**: At least one item required
- Automatically calculates totals

## Features Overview

### 1. Dashboard
- **Real-time metrics** showing total products, inventory value
- **Sales tracking** for today, this week, this month
- **Low stock alerts** for items with quantity < 10
- Quick overview of business health

### 2. Product Management
- **CRUD operations**: Create, Read, Update, Delete products
- **Search functionality**: Find products by name or code
- **Category filtering**: Organize products by category
- **Stock tracking**: Monitor inventory levels
- **Supplier tracking**: Keep supplier information
- **Cost/Selling price**: Track profitability

### 3. Sales System
- **Invoice creation**: Multi-item invoices in one transaction
- **Inventory sync**: Automatically reduces stock after sale
- **Auto-calculation**: Total prices calculated on the fly
- **Customer tracking**: Keep customer names
- **PDF download**: Professional invoices

### 4. Reporting
- **Inventory reports**: Full product listing with values
- **Sales reports**: Period-based (daily, weekly, monthly)
- **CSV export**: Use data in Excel
- **Professional layout**: Clean, printable documents

### 5. PDF Features
- **Professional design**: Clean table format
- **Black & white**: Print-friendly
- **Custom letterpad**: Add your company header/footer
- **Company info**: Customizable company details

## Troubleshooting

### Port 5000 Already in Use
If you get "Address already in use" error:
1. Close any other Flask apps
2. Or modify the port in `app.py` line 203:
   ```python
   app.run(debug=True, host='localhost', port=5001)
   ```
3. Then access at `http://localhost:5001`

### Module Not Found Error
If you get "No module named Flask":
```bash
pip install flask flask-sqlalchemy reportlab
```

### Database Issues
To reset the database, delete `inventory.db` and restart the app.

### Permission Denied (Windows)
Run Command Prompt as Administrator, then run `python app.py`

## File Structure

```
inventory-system/
├── app.py                 # Main Flask application
├── inventory.db          # SQLite database (auto-created)
├── templates/
│   ├── base.html         # Base template
│   └── index.html        # Main page
├── static/
│   ├── css/
│   │   └── style.css     # Styling
│   └── js/
│       ├── main.js       # Main navigation
│       ├── dashboard.js  # Dashboard functionality
│       ├── products.js   # Product management
│       ├── sales.js      # Sales & invoicing
│       ├── reports.js    # Report generation
│       └── settings.js   # Settings & upload
├── invoices/             # Generated invoices (PDFs)
├── reports/              # Generated reports (PDFs)
└── uploads/              # Company letterpad file
```

## Tips for Better Use

1. **Organize with Categories**: Use consistent category names for better filtering
2. **Update Prices**: Keep selling prices updated for accurate reporting
3. **Track Suppliers**: Use supplier names for easier reordering
4. **Regular Backups**: Copy `inventory.db` regularly for backup
5. **Letterpad Setup**: Upload your company letterpad early for professional invoices
6. **Mobile Access**: Open on mobile devices using your computer's IP address

## API Endpoints (for developers)

### Products
- `GET /api/products` - List products with pagination
- `POST /api/products` - Create new product
- `GET /api/products/<id>` - Get product details
- `PUT /api/products/<id>` - Update product
- `DELETE /api/products/<id>` - Delete product
- `GET /api/categories` - Get all categories

### Sales
- `GET /api/sales` - List sales
- `POST /api/sales` - Create new sale
- `GET /api/sales/<id>` - Get sale details
- `GET /api/invoices/<id>/pdf` - Download invoice

### Reports
- `GET /api/reports/inventory` - Inventory report PDF
- `GET /api/reports/sales` - Sales report PDF
- `GET /api/export/inventory` - CSV export
- `GET /api/export/sales` - Sales CSV export

### Dashboard
- `GET /api/dashboard` - Dashboard metrics

### Settings
- `POST /api/letterpad` - Upload letterpad
- `GET /api/letterpad` - Get letterpad info

## Support & Troubleshooting

**Application won't start:**
1. Check Python is installed: `python --version`
2. Verify dependencies: `pip list | findstr flask`
3. Check port 5000 is free: `netstat -ano | findstr 5000`

**Database errors:**
1. Delete `inventory.db` to reset
2. Restart the application
3. Check write permissions in folder

**Invoice PDFs not generating:**
1. Check `invoices/` folder exists
2. Verify ReportLab is installed: `pip install reportlab`
3. Check disk space

## Security Notes

- This system is designed for local/LAN use
- In production, add authentication and https
- Regular database backups recommended
- Keep Python and dependencies updated

## Browser Compatibility

- Chrome/Edge: ✓ Full support
- Firefox: ✓ Full support
- Safari: ✓ Full support
- IE: Not supported (use Edge)

## Performance

- Handles 1000+ products efficiently
- 10,000+ sales history supported
- Local SQLite database is very fast for this scale
- Pagination: 10 items per page for optimal performance

---

**Version**: 1.0
**Last Updated**: 2026
**License**: Open Source

Enjoy your Inventory Management System! 📦
