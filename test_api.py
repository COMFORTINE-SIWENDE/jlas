#!/usr/bin/env python3
"""Test script for the Insurance Incentive Analytics Engine API."""

import pandas as pd
import sys

def test_report(filename):
    """Test the generated Excel report."""
    print(f"\n📊 Testing report: {filename}\n")
    
    try:
        # Read all sheets
        excel_file = pd.ExcelFile(filename)
        print(f"✓ Found {len(excel_file.sheet_names)} sheets:")
        for sheet in excel_file.sheet_names:
            print(f"  - {sheet}")
        
        # Test Sheet 1: Agent Weekly Summary
        print("\n📋 Sheet 1: Agent Weekly Summary")
        df1 = pd.read_excel(filename, sheet_name="Agent Weekly Summary")
        print(f"  Rows: {len(df1)}")
        print(f"  Columns: {list(df1.columns)}")
        if len(df1) > 0:
            print(f"  Total Incentives: ${df1['Total Incentive'].sum():,.2f}")
            print(f"  Top Agent: {df1.iloc[0]['Agent Code']} with ${df1.iloc[0]['Total Incentive']:,.2f}")
        
        # Test Sheet 2: Leadership Board
        print("\n🏆 Sheet 2: Leadership Board")
        df2 = pd.read_excel(filename, sheet_name="Leadership Board")
        print(f"  Rows: {len(df2)}")
        
        # Test Sheet 3: SM Summary
        print("\n👔 Sheet 3: SM Summary")
        df3 = pd.read_excel(filename, sheet_name="SM Summary")
        print(f"  Rows: {len(df3)}")
        if len(df3) > 0:
            print(f"  Total SM Incentives: ${df3['Incentive'].sum():,.2f}")
            tier_counts = df3['Tier'].value_counts()
            print(f"  Tier Distribution: {dict(tier_counts)}")
        
        # Test Sheet 4: HOA Summary
        print("\n🏢 Sheet 4: HOA Summary")
        df4 = pd.read_excel(filename, sheet_name="HOA Summary")
        print(f"  Rows: {len(df4)}")
        if len(df4) > 0:
            print(f"  Total NOP: {df4['Total NOP'].sum()}")
            print(f"  Total ANP: ${df4['Total ANP'].sum():,.2f}")
        
        # Test Sheet 5: Raw Aggregation
        print("\n🔍 Sheet 5: Raw Aggregation")
        df5 = pd.read_excel(filename, sheet_name="Raw Aggregation")
        print(f"  Rows: {len(df5)}")
        print(f"  Date Range: {df5['Date'].min()} to {df5['Date'].max()}")
        
        print("\n✅ All tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) > 1 else "test_weekly_report.xlsx"
    success = test_report(filename)
    sys.exit(0 if success else 1)
