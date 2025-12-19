import asyncio
import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from app.agents.seo_agent import seo_agent

async def main():
    print("Loading SEO Agent Data directly...")
    # Ensure data is loaded
    if seo_agent.df is None or seo_agent.df.empty:
        seo_agent._load_data()
    
    df = seo_agent.df
    print(f"✅ Loaded DataFrame with {len(df)} rows and {len(df.columns)} columns.")
    print("=" * 50)
    
    # 1. Indexability
    print("🔍 OBSERVATION 1: Indexability Status")
    if 'indexability' in df.columns:
        print(df['indexability'].value_counts())
    else:
        print("Column 'indexability' not found.")
    print("-" * 50)

    # 2. Status Code
    print("🔍 OBSERVATION 2: Status Codes")
    # Find status code column
    status_cols = [c for c in df.columns if 'status' in c and 'code' in c]
    for c in status_cols:
        print(f"Column: {c}")
        print(df[c].value_counts().head())
    print("-" * 50)
    
    # 3. Title Lengths
    print("🔍 OBSERVATION 3: Title Tags")
    title_len_col = next((c for c in df.columns if 'title' in c and 'length' in c), None)
    if title_len_col:
        print(f"Using column: {title_len_col}")
        long_titles = (df[title_len_col] > 60).sum()
        missing_titles = (df[title_len_col] == 0).sum()
        print(f"   - Titles > 60 chars: {long_titles}")
        print(f"   - Missing/Empty Titles: {missing_titles}")
    else:
        print("No title length column found.")
    print("-" * 50)
    
    # 4. Meta Descriptions
    print("🔍 OBSERVATION 4: Meta Descriptions")
    meta_len_col = next((c for c in df.columns if 'meta_description' in c and 'length' in c), None)
    if meta_len_col:
        print(f"Using column: {meta_len_col}")
        result = (df[meta_len_col] == 0).sum()
        print(f"   - Missing Meta Descriptions (Length 0): {result}")
    else:
        print("No meta description length column found.")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(main())
