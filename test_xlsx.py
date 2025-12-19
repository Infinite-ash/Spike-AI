import pandas as pd
import requests
import io

def test_xlsx():
    # Use the export=xlsx format
    url = "https://docs.google.com/spreadsheets/d/1zzf4ax_H2WiTBVrJigGjF2Q3Yz-qy2qMCbAMKvl6VEE/export?format=xlsx"
    
    print(f"Downloading XLSX from: {url}")
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        print("Download successful. Reading Excel file...")
        # sheet_name=None reads all sheets
        all_sheets = pd.read_excel(io.BytesIO(response.content), sheet_name=None)
        
        print(f"Found {len(all_sheets)} sheets:")
        for name, df in all_sheets.items():
            print(f"- {name}: {len(df)} rows, Cols: {list(df.columns)[:3]}...")
            
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    test_xlsx()
