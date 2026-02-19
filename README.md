# ERP Purchase Order Lifecycle System

A full-stack Flask web application implementing an ERP-style Purchase Order lifecycle for a manufacturing company.

## Architecture

```
purchase_order/
├── backend/
│   ├── __init__.py
│   ├── app.py                          # Flask app factory
│   ├── models/                         # Domain models
│   │   ├── vendor.py
│   │   ├── purchase_order.py
│   │   ├── approval.py
│   │   └── po_history.py
│   ├── repositories/                   # Repository pattern (in-memory storage)
│   │   ├── base.py                     # Abstract interfaces
│   │   ├── vendor_repository.py
│   │   ├── purchase_order_repository.py
│   │   ├── approval_repository.py
│   │   └── po_history_repository.py
│   ├── services/                       # Business logic layer
│   │   ├── vendor_service.py
│   │   ├── purchase_order_service.py
│   │   └── po_history_service.py
│   ├── routes/                         # Flask blueprints
│   │   ├── vendor_routes.py
│   │   ├── po_routes.py
│   │   └── dashboard_routes.py
│   └── templates/                      # HTML templates
│       ├── base.html
│       ├── dashboard.html
│       ├── timeline.html
│       ├── vendor/
│       │   ├── list.html
│       │   ├── form.html
│       │   └── detail.html
│       └── po/
│           ├── list.html
│           ├── create.html
│           ├── detail.html
│           ├── submit.html
│           └── timeline.html
├── run.py                              # Entry point
├── wsgi.py                             # Production WSGI
└── requirements.txt
```

## Key Features

### 1. Vendor Master Module
- Create, read, update, delete vendors
- Duplicate prevention by vendor name
- Flexible vendor attributes:
  - Contact information (person, email, phone)
  - Address and purchasing group (region)
  - Delivery terms (Incoterm)
  - Communication method (Email or Electronic/EDI)
  - Status (Active/Inactive)

### 2. Purchase Order Lifecycle
- **Creation**: Auto-generate PO numbers, validate vendors
- **Approval Workflow**: 
  - Single-level: < $100,000
  - Two-level: $100,000 - $500,000
  - Three-level: > $500,000
- **Statuses**: CREATED → UNDER_APPROVAL → APPROVED → SUBMITTED
- **Submission**: Send to vendor via Email or Electronic method

### 3. PO History & Tracking
- Complete event timeline for each PO
- Event types: CREATED, UNDER_APPROVAL, APPROVED, REJECTED, SUBMITTED, ACKNOWLEDGED, SHIPPED, INVOICE_RECEIVED, COMPLETED
- Vendor acknowledgement tracking
- Shipment information (tracking number, expected delivery)
- Invoice tracking
- Filters by vendor, date range, status

### 4. Clean Architecture
- **Repository Pattern**: In-memory storage with abstract interfaces
- **Service Layer**: Business logic separated from routes
- **Blueprint Structure**: Modular Flask app
- **No Database**: Uses in-memory storage - ready for MongoDB replacement

## Setup & Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python run.py
```
or
```bash
python -m backend.app
```

The app will be available at: **http://127.0.0.1:5000**

## Usage

### Dashboard
- View summary statistics
- Quick access to recent POs
- Navigation to all modules

### Vendor Management
- **View**: `/vendors` - List all vendors
- **Create**: `/vendors/create` - Add new vendor
- **Detail**: `/vendors/<vendor_id>` - View vendor profile
- **Edit**: `/vendors/<vendor_id>/edit` - Update vendor
- **Delete**: `/vendors/<vendor_id>/delete` - Remove vendor

### Purchase Orders
- **View All**: `/purchase-orders` - List with status filters
- **Create**: `/purchase-orders/create` - Create new PO
- **Detail**: `/purchase-orders/<po_id>` - PO details and approval form
- **Approve**: `/purchase-orders/<po_id>/approve/<level>` - Approve at specific level
- **Reject**: `/purchase-orders/<po_id>/reject/<level>` - Reject at specific level
- **Submit**: `/purchase-orders/<po_id>/submit` - Submit to vendor
- **Timeline**: `/purchase-orders/<po_id>/timeline` - View complete history

### Timeline & Tracking
- **Full Timeline**: `/timeline` - Cross-PO event history
- **Filters**: By vendor, date range
- **Event Actions**: Record acknowledgement, shipment, invoice, completion

## Sample Data

The application comes with seeded sample data:

### Vendors
1. **TechSupply Corp** (North America, Email)
2. **Global Components Ltd** (Europe, Electronic)
3. **Asia Manufacturing Co** (Asia Pacific, Electronic)
4. **Premium Metals Inc** (Latin America, Email)

### Purchase Orders
1. **PO-2026-001** - $50,000 (Single-level approval) → APPROVED
2. **PO-2026-002** - $250,000 (Two-level approval) → APPROVED
3. **PO-2026-003** - $75,000 (Single-level approval) → UNDER_APPROVAL

## API Endpoints

### JSON Endpoints
- `GET /vendors/api/active` - Get active vendors as JSON
- `GET /purchase-orders/api/by-vendor/<vendor_id>` - Get POs for a vendor

## Repository Pattern for Future MongoDB Integration

### Current Implementation (In-Memory)
```python
vendor_repo = InMemoryVendorRepository()
po_repo = InMemoryPurchaseOrderRepository()
approval_repo = InMemoryApprovalRepository()
history_repo = InMemoryPOHistoryRepository()
```

### Future MongoDB Implementation
Simply create MongoDB repository classes implementing the abstract interfaces:
```python
class MongoVendorRepository(VendorRepository):
    def create(self, vendor):
        # MongoDB insert
        ...
    
    def get_by_id(self, vendor_id):
        # MongoDB query
        ...
    # ... other methods
```

Then in `app.py`, swap repositories without changing UI or routes:
```python
# Instead of:
vendor_repo = InMemoryVendorRepository()
# Use:
vendor_repo = MongoVendorRepository()
```

## Business Logic Highlights

### Approval Workflow Automation
When a PO is created, the service automatically:
1. Validates the vendor exists
2. Determines approval levels based on amount
3. Creates approval records for each level
4. Updates PO status to UNDER_APPROVAL
5. Records creation event

### PO Submission Rules
- Only APPROVED POs can be submitted
- Submission records timestamp
- Selects communication method based on vendor preference
- Simulates sending (logs for Email, EDI placeholder for Electronic)

### Event Tracking
Every significant action is recorded:
- Creation events
- Approval/rejection at each level
- Submission to vendor
- Vendor acknowledgement
- Shipment tracking
- Invoice receipt
- PO completion

## Technology Stack

- **Backend**: Flask 2.3.3
- **Frontend**: HTML + Bootstrap 5.3
- **Storage**: In-memory dictionaries (ready for MongoDB)
- **Architecture**: Repository Pattern + Service Layer

## Future Enhancements

1. **MongoDB Integration**: Replace in-memory repositories
2. **PDF Generation**: Auto-generate PO PDFs for printing
3. **Email Integration**: Actually send emails and EDI submissions
4. **User Authentication**: Role-based access control
5. **Audit Logging**: Track all modifications
6. **Notifications**: Real-time approval notifications
7. **Analytics**: Dashboard charts and reports
8. **Advanced Search**: Full-text search and filters

## Notes

- No MongoDB implementation per requirements
- No database connections anywhere in code
- All data is stored in-memory (resets on app restart)
- Repository interfaces make future persistence trivial
- UI and routes require no changes for MongoDB swap
- Sample data auto-seeded on startup
- All operations logged to console

## License

Internal ERP System
