"""
Invoice Model for ERP System
Handles invoice/billing information
"""

from datetime import datetime


class Invoice:
    """Invoice Model"""
    
    def __init__(self, data=None):
        if data is None:
            data = {}
        
        self.invoice_number = data.get('invoice_number')
        self.delivery_number = data.get('delivery_number')
        self.sales_order_ref = data.get('sales_order_ref')
        
        # Customer information
        self.customer = data.get('customer', {})
        
        # Addresses
        self.billing_address = data.get('billing_address', {})
        self.shipping_address = data.get('shipping_address', {})
        
        # Dates
        self.invoice_date = data.get('invoice_date')
        
        # Payment terms
        self.payment_terms = data.get('payment_terms', {})
        
        # Line items
        self.line_items = data.get('line_items', [])
        
        # Totals
        self.totals = data.get('totals', {
            'subtotal': 0,
            'total_discount': 0,
            'taxable_amount': 0,
            'cgst': 0,
            'sgst': 0,
            'grand_total': 0
        })
        
        # Notes
        self.notes = data.get('notes', '')
        
        # Bank details
        self.bank_details = data.get('bank_details', {})
        
        # Status
        self.status = data.get('status', 'Draft')
        
        # Metadata
        self.created_at = data.get('created_at', datetime.now())
        self.updated_at = data.get('updated_at', datetime.now())
        self.created_by = data.get('created_by', 'system')
    
    def to_dict(self):
        """Convert model to dictionary for MongoDB storage"""
        return {
            'invoice_number': self.invoice_number,
            'delivery_number': self.delivery_number,
            'sales_order_ref': self.sales_order_ref,
            'customer': self.customer,
            'billing_address': self.billing_address,
            'shipping_address': self.shipping_address,
            'invoice_date': self.invoice_date,
            'payment_terms': self.payment_terms,
            'line_items': self.line_items,
            'totals': self.totals,
            'notes': self.notes,
            'bank_details': self.bank_details,
            'status': self.status,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'created_by': self.created_by
        }
    
    @staticmethod
    def from_dict(data):
        """Create model instance from dictionary"""
        return Invoice(data)
    
    def is_valid(self):
        """Validate invoice data"""
        errors = []
        
        if not self.invoice_number:
            errors.append("Invoice number is required")
        if not self.customer:
            errors.append("Customer information is required")
        if not self.line_items:
            errors.append("At least one line item is required")
        if not self.totals.get('grand_total'):
            errors.append("Grand total is required")
        
        return errors
    
    def calculate_totals(self, line_items):
        """Calculate invoice totals from line items"""
        subtotal = 0
        total_discount = 0
        total_tax = 0
        
        for item in line_items:
            qty = float(item.get('quantity', 0))
            unit_price = float(item.get('unit_price', 0))
            discount_percent = float(item.get('discount_percent', 0))
            tax_rate = float(item.get('tax_rate', 18))
            
            line_base = qty * unit_price
            discount_amt = line_base * (discount_percent / 100)
            line_after_discount = line_base - discount_amt
            tax_amt = line_after_discount * (tax_rate / 100)
            
            subtotal += line_base
            total_discount += discount_amt
            total_tax += tax_amt
        
        taxable_amount = subtotal - total_discount
        grand_total = taxable_amount + total_tax
        
        self.totals = {
            'subtotal': round(subtotal, 2),
            'total_discount': round(total_discount, 2),
            'taxable_amount': round(taxable_amount, 2),
            'tax': round(total_tax, 2),
            'grand_total': round(grand_total, 2)
        }
        
        return self.totals
