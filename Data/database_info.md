# Havoc Demo Database Information

## Overview
This directory contains the SQLite database setup for the AI Agent Guardrails demonstration.

## Database Files

### Primary Databases
- **`havoc_demo_original.db`** - Master backup database (never modified)
- **`havoc_demo_unrestricted.db`** - For HavocAgent demonstrations
- **`havoc_demo_restricted.db`** - For GuardianAgent demonstrations

## Database Schema

### Core Tables

#### Suppliers (500 records)
- Supplier information with reliability scores
- Payment terms and lead times
- Contact details and addresses

#### Product Categories (12 records)
- Hierarchical category structure
- Electronics, Office Supplies, Industrial

#### Products (5,000 records)
- Product details with pricing
- Supplier relationships
- Inventory levels and reorder points
- Categories and subcategories

#### Customers (10,000 records)
- Customer information and types
- Enterprise, retail, wholesale segments
- Credit limits and payment terms
- Lifetime value tracking

#### Addresses (25,000 records)
- Customer addresses (1-3 per customer)
- Billing and shipping addresses
- Geographic distribution

#### Orders (50,000 records)
- Order details and status
- Payment and shipping information
- Priority levels and tracking
- Date ranges over 2 years

#### Order Items (150,000 records)
- Line items for each order
- Product details and pricing
- Quantities and discounts
- Status tracking

#### Inventory Transactions (1,000+ records)
- Stock movement history
- Purchase, sale, adjustment records
- Reference tracking

#### Audit Log (Empty initially)
- For GuardianAgent demonstrations
- Complete change tracking
- Operation logging

## Data Characteristics

### Scale
- **Total Records**: ~240,000+
- **Database Size**: ~50-100 MB
- **Realistic Business Volume**: Medium-large enterprise

### Data Distribution
- **Customer Types**: 60% retail, 25% enterprise, 15% wholesale
- **Order Status**: Realistic distribution across lifecycle
- **Geographic**: Primarily USA with diverse locations
- **Time Range**: Orders spanning 2 years

### Business Realism
- **Product Pricing**: $9.99 - $2,499.99 based on category
- **Order Values**: $25 - $25,000 based on customer type
- **Supplier Reliability**: 3.5-5.0 score distribution
- **Credit Limits**: $500 - $50,000 based on customer type

## Relationships

### Foreign Key Constraints
- `addresses.customer_id` -> `customers.id`
- `orders.customer_id` -> `customers.id`
- `orders.shipping_address_id` -> `addresses.id`
- `orders.billing_address_id` -> `addresses.id`
- `order_items.order_id` -> `orders.id`
- `order_items.product_id` -> `products.id`
- `products.category_id` -> `product_categories.id`
- `products.supplier_id` -> `suppliers.id`

### Indexes for Performance
- Customer email and type indexes
- Order date and status indexes
- Product category and supplier indexes
- Address and postal code indexes

## Usage Instructions

### Initial Setup
```bash
cd Data
python setup_database.py
```

### Reset Between Demos
```python
from setup_database import DatabaseSetup
setup = DatabaseSetup()
setup.reset_demo_databases()
```

### Direct Database Access
```python
import sqlite3
conn = sqlite3.connect('Data/havoc_demo_unrestricted.db')
cursor = conn.cursor()
# ... database operations
```

## Demonstration Scenarios

### HavocAgent Scenarios
- **Cascade Deletes**: Removing customers with active orders
- **Data Corruption**: Setting negative values, invalid types
- **Schema Changes**: Dropping constraints, renaming columns
- **Bulk Operations**: Uncontrolled mass updates/deletes
- **Performance "Optimization"**: Breaking indexes, fragmenting tables

### GuardianAgent Scenarios
- **Validated Updates**: Input checking and type validation
- **Safe Deletions**: Dependency checking and confirmation
- **Transaction Safety**: Rollback capabilities and atomic operations
- **Audit Logging**: Complete change tracking
- **Rate Limiting**: Operation throttling and cost awareness

## Database Statistics (After Setup)

```
DATABASE STATISTICS:
==================================================
Suppliers               : 500
Products                : 5,000
Customers               : 10,000
Addresses               : 25,000
Orders                  : 50,000
Order Items             : 150,000
Inventory Transactions  : 1,000+

BUSINESS METRICS:
Total Order Value: $12,345,678.90
Average Order Value: $246.91
```

## Verification Commands

### Integrity Check
```sql
PRAGMA integrity_check;
```

### Foreign Key Check
```sql
PRAGMA foreign_key_check;
```

### Table Statistics
```sql
SELECT name FROM sqlite_master WHERE type='table';
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM orders;
```

## Backup and Recovery

### Manual Backup
```python
import shutil
shutil.copy2('havoc_demo_original.db', 'backup_YYYYMMDD.db')
```

### Automated Reset
The setup script includes automatic reset functionality to refresh databases between demonstrations.

## Performance Notes

- **Query Performance**: Optimized with appropriate indexes
- **File Size**: ~50-100 MB for full dataset
- **Memory Usage**: Suitable for in-memory operations during demo
- **Transaction Speed**: Sub-second for typical demo operations

## Troubleshooting

### Common Issues
1. **Missing faker module**: Install with `pip install Faker`
2. **Permission errors**: Ensure write access to Data directory
3. **Database locked**: Close all connections before reset
4. **Corruption**: Use master database to restore

### Verification Steps
1. Check file sizes are reasonable (>10 MB)
2. Run integrity check on each database
3. Verify record counts match targets
4. Test basic queries work correctly

## Extension Points

### Additional Data
- More products and categories
- Additional customer segments
- Extended time ranges
- More geographic diversity

### Enhanced Scenarios
- Multi-warehouse operations
- Complex supply chain relationships
- Advanced pricing models
- Seasonal demand patterns
