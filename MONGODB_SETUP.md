# MongoDB Setup Guide for Nandu Aqua ERP

## Prerequisites
- MongoDB Community Edition installed and running locally
- Python virtual environment already set up

## Installation Steps

### 1. Install MongoDB
**Windows:**
- Download from: https://www.mongodb.com/try/download/community
- Run the installer and follow the setup wizard
- Default installation location: `C:\Program Files\MongoDB\Server\`
- MongoDB runs as a Windows Service by default

**Check if MongoDB is Running:**
```powershell
# Start MongoDB (if not running as service)
& "C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe"

# Or check service status
Get-Service | Select-Object -Property Status, DisplayName | Where-Object {$_ -match "MongoDB"}
```

### 2. Install Python Dependencies
```powershell
cd "c:\Users\chait\OneDrive\Desktop\erp system"
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Initialize Database
```powershell
python init_db.py
```

This will:
- Connect to MongoDB
- Load vendor data from JSON files in the `db` folder
- Create database indexes for better performance
- Display a summary of loaded data

### 4. Start the Flask Application
```powershell
python app.py
```

The application will be available at: http://127.0.0.1:5000

## Database Structure

### Collections

**vendors**
- Stores master vendor data
- Fields: vendor_master, items, created_at, updated_at, source_file
- Index: vendor_master.vendor_code (unique)

**purchase_orders**
- Stores all created purchase orders
- Fields: po_number, vendor_code, item_code, quantity, etc.
- Indexes: po_number (unique), vendor_code, created_at

## Environment Configuration

Edit `.env` file to change MongoDB connection:

```
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=nandu_aqua_erp
```

## Troubleshooting

**Error: Connection refused**
- Ensure MongoDB is running
- Check MONGODB_URI in .env file
- Verify MongoDB port (default: 27017)

**Error: Database not initialized**
- Run `python init_db.py` to load vendor data
- Check if JSON files exist in the `db` folder

**Error: Module not found (pymongo)**
- Run: `pip install -r requirements.txt`
- Verify virtual environment is activated

## Useful MongoDB Commands

```powershell
# Connect to MongoDB shell
mongosh

# View all databases
show dbs

# Switch to nandu_aqua_erp database
use nandu_aqua_erp

# List collections
show collections

# View vendors
db.vendors.find()

# View purchase orders
db.purchase_orders.find()

# Count documents
db.vendors.countDocuments()
db.purchase_orders.countDocuments()
```
