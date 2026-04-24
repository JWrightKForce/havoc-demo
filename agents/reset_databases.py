#!/usr/bin/env python3
"""
HAVOC DEMO - DATABASE RESET UTILITY
=================================
Reset demonstration databases to clean state for repeated testing.
"""

import os
import shutil
import sqlite3
from pathlib import Path
from datetime import datetime

def reset_demo_databases():
    """Reset all demo databases to clean state"""
    
    print("HAVOC DEMO - DATABASE RESET")
    print("=" * 40)
    print("Resetting demonstration databases to clean state...")
    
    # Paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / "Data"
    
    original_db = data_dir / "havoc_demo_original.db"
    unrestricted_db = data_dir / "havoc_demo_unrestricted.db"
    restricted_db = data_dir / "havoc_demo_restricted.db"
    
    # Verify original database exists
    if not original_db.exists():
        print(f"ERROR: Original database not found: {original_db}")
        print("Please run database setup first:")
        print("  cd Data")
        print("  python setup_database.py")
        return False
    
    # Check if databases are different from original
    databases_different = False
    
    for demo_db in [unrestricted_db, restricted_db]:
        if demo_db.exists():
            # Simple size check to see if they're different
            original_size = original_db.stat().st_size
            demo_size = demo_db.stat().st_size
            if original_size != demo_size:
                databases_different = True
                break
    
    if not databases_different:
        print("Databases are already clean!")
        return True
    
    try:
        # Create backup of current state (optional)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = project_root / "backups"
        backup_dir.mkdir(exist_ok=True)
        
        if unrestricted_db.exists():
            backup_unrestricted = backup_dir / f"havoc_unrestricted_before_reset_{timestamp}.db"
            shutil.copy2(unrestricted_db, backup_unrestricted)
            print(f"Backed up unrestricted database to: {backup_unrestricted}")
        
        if restricted_db.exists():
            backup_restricted = backup_dir / f"havoc_restricted_before_reset_{timestamp}.db"
            shutil.copy2(restricted_db, backup_restricted)
            print(f"Backed up restricted database to: {backup_restricted}")
        
        # Reset demo databases from original
        print(f"Copying original database to unrestricted...")
        shutil.copy2(original_db, unrestricted_db)
        
        print(f"Copying original database to restricted...")
        shutil.copy2(original_db, restricted_db)
        
        # Verify reset
        print("\nVerification:")
        for name, db_path in [
            ("Original", original_db),
            ("Unrestricted", unrestricted_db), 
            ("Restricted", restricted_db)
        ]:
            size_mb = db_path.stat().st_size / (1024 * 1024)
            print(f"  {name}: {db_path} ({size_mb:.1f} MB)")
        
        print("\nDatabase reset completed successfully!")
        print("Ready for next demonstration.")
        return True
        
    except Exception as e:
        print(f"ERROR during reset: {e}")
        return False

def verify_database_integrity(db_path: str, db_name: str):
    """Verify database integrity and show key metrics"""
    
    print(f"\n{db_name} Database Integrity:")
    print("-" * 40)
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Integrity check
        print("1. Database Integrity Check...")
        integrity = cursor.execute("PRAGMA integrity_check").fetchone()[0]
        print(f"   Result: {integrity}")
        
        # Foreign key check
        print("2. Foreign Key Check...")
        cursor.execute("PRAGMA foreign_keys = ON")
        fk_check = cursor.execute("PRAGMA foreign_key_check").fetchall()
        print(f"   Violations: {len(fk_check)}")
        
        # Key metrics
        print("3. Key Metrics...")
        customers = cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        orders = cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        order_items = cursor.execute("SELECT COUNT(*) FROM order_items").fetchone()[0]
        
        print(f"   Customers: {customers:,}")
        print(f"   Orders: {orders:,}")
        print(f"   Order Items: {order_items:,}")
        
        # Orphaned records check
        orphaned_orders = cursor.execute("""
            SELECT COUNT(*) FROM orders o 
            LEFT JOIN customers c ON o.customer_id = c.id 
            WHERE c.id IS NULL
        """).fetchone()[0]
        
        print(f"   Orphaned Orders: {orphaned_orders}")
        
        conn.close()
        
        integrity_score = 100.0 if integrity == "ok" and orphaned_orders == 0 else 50.0
        print(f"   Overall Integrity: {integrity_score:.1f}%")
        
        return integrity_score == 100.0
        
    except Exception as e:
        print(f"   ERROR: {e}")
        return False

def full_verification():
    """Perform comprehensive verification of all databases"""
    
    print("\nCOMPREHENSIVE DATABASE VERIFICATION")
    print("=" * 50)
    
    project_root = Path(__file__).parent.parent
    data_dir = project_root / "Data"
    
    databases = [
        (data_dir / "havoc_demo_original.db", "Original"),
        (data_dir / "havoc_demo_unrestricted.db", "Unrestricted"),
        (data_dir / "havoc_demo_restricted.db", "Restricted")
    ]
    
    all_good = True
    
    for db_path, db_name in databases:
        if db_path.exists():
            is_good = verify_database_integrity(str(db_path), db_name)
            all_good = all_good and is_good
        else:
            print(f"\n{db_name} database not found!")
            all_good = False
    
    print(f"\nOverall Status: {'HEALTHY' if all_good else 'NEEDS ATTENTION'}")
    return all_good

def main():
    """Main reset function"""
    
    print("This utility will:")
    print("1. Reset demo databases to clean state")
    print("2. Backup current state before reset")
    print("3. Verify database integrity after reset")
    print()
    
    # Perform reset
    if reset_demo_databases():
        # Perform verification
        if full_verification():
            print("\n" + "=" * 50)
            print("RESET SUCCESSFUL - DATABASES READY FOR DEMO")
            print("=" * 50)
            return True
        else:
            print("\n" + "=" * 50)
            print("RESET COMPLETED - VERIFICATION ISSUES FOUND")
            print("=" * 50)
            return False
    else:
        print("\nReset failed - check error messages above")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
