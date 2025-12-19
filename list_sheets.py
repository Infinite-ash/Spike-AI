import gspread
from google.oauth2.service_account import Credentials
import structlog

def list_sheets():
    scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = Credentials.from_service_account_file('credentials.json', scopes=scopes)
    client = gspread.authorize(creds)

    sheet_url = "https://docs.google.com/spreadsheets/d/1zzf4ax_H2WiTBVrJigGjF2Q3Yz-qy2qMCbAMKvl6VEE/edit?gid=1438203274#gid=1438203274"
    
    try:
        sh = client.open_by_url(sheet_url)
        print(f"Spreadsheet: {sh.title}")
        print("-" * 30)
        for worksheet in sh.worksheets():
            print(f"Title: {worksheet.title} | ID: {worksheet.id}")
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error accessing sheet: {repr(e)}")
        # If SA doesn't have access, we might print a message to user
        if "403" in str(e):
             print("\nNOTE: Service Account needs to be 'Editor' or 'Viewer' on the Sheet.")

if __name__ == "__main__":
    list_sheets()
