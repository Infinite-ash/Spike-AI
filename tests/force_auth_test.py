"""
Force Auth Test
===============
Directly tests the Authenticated Download path of SeoAgent, bypassing the public fallback.
This confirms that the Service Account and Google Sheets API are working correctly.
"""
import sys
import os
sys.path.append(os.getcwd())

from app.agents.seo_agent import SeoAgent, logger
import structlog

# Configure simple logger to see output
structlog.configure(
    processors=[structlog.processors.JSONRenderer()],
    logger_factory=structlog.PrintLoggerFactory(),
)

def test_forced_auth():
    print("=" * 60)
    print("TESTING AUTHENTICATED ACCESS (FORCED)")
    print("=" * 60)
    
    # Manually configure the user's URL to test the normalization + auth
    raw_url = "https://docs.google.com/spreadsheets/d/12CzrQImudcuTzzVR-Sobh9vU2AoAYVlL0CFYZKocr-I/edit?gid=0#gid=0"
    print(f"User Provided URL: {raw_url}")
    
    # Initialize agent (this triggers normalization in __init__ if we patch settings, but here we call internal items)
    agent = SeoAgent()
    
    # Override URL manually to test normalization logic specifically
    normalized_url = agent._normalize_sheet_url(raw_url)
    print(f"Normalized Export URL: {normalized_url}")
    
    try:
        # Directly call the internal auth method with the NEW URL
        print("\nAttempting to download using Service Account Credentials...")
        content = agent._get_authenticated_content(normalized_url)
        
        print(f"\n[SUCCESS] Downloaded {len(content)} bytes using Auth credentials.")
        
        # Parse content to show user what's inside
        import pandas as pd
        import io
        xls = pd.read_excel(io.BytesIO(content), sheet_name=None)
        print(f"\n[INFO] Sheet Content Summary:")
        print(f"   Found {len(xls)} sheets: {list(xls.keys())}")
        
        for name, df in xls.items():
            print(f"\n   [Sheet: {name}] - {len(df)} rows")
            print(f"   Columns: {list(df.columns)[:5]}...")
            if not df.empty:
                print(f"   First row: {df.iloc[0].to_dict()}")
                
    except Exception as e:
        print(f"\n[FAILED]: {e}")
        print("Please ensure:")
        print("1. Google Sheets API is enabled.")
        print("2. SHARE THIS SHEET with the Service Account Email:")
        # Print email from internal creds logic if possible, or just reminder
        print("   spike-hackathon-sa@spike-ai-481610.iam.gserviceaccount.com")

if __name__ == "__main__":
    # Prevent auto-load in init from cluttering log (it will run Public load, which is fine)
    test_forced_auth()
