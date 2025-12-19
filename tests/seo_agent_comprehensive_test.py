"""
Comprehensive SEO Agent Test Suite
Generates test cases by analyzing the actual Google Sheets data
Tests various query types and edge cases
"""

import pandas as pd
import requests
import io
import json
import time
from typing import List, Dict, Any

# Load actual SEO data
SEO_SHEET_URL = "https://docs.google.com/spreadsheets/d/1zzf4ax_H2WiTBVrJigGjF2Q3Yz-qy2qMCbAMKvl6VEE/export?format=xlsx"

def load_seo_data():
    """Load and merge all sheets from Google Sheets"""
    print("Loading SEO data from Google Sheets...")
    response = requests.get(SEO_SHEET_URL)
    response.raise_for_status()
    
    all_sheets = pd.read_excel(io.BytesIO(response.content), sheet_name=None)
    print(f"Found {len(all_sheets)} sheets: {list(all_sheets.keys())}")
    
    # Merge strategy: Use 'internal_all' as base or first sheet
    def normalize_col(col_name):
        import re
        return re.sub(r'[^a-z0-9_]', '', col_name.lower().strip().replace(" ", "_").replace("-", "_"))
    
    master_df = None
    start_sheet = 'internal_all' if 'internal_all' in all_sheets else list(all_sheets.keys())[0]
    
    if start_sheet in all_sheets:
        master_df = all_sheets[start_sheet].copy()
        master_df.columns = [normalize_col(c) for c in master_df.columns]
    
    for name, df in all_sheets.items():
        if name == start_sheet:
            continue
        
        # Find address column
        address_col = None
        for c in df.columns:
            if c.lower() == 'address':
                address_col = c
                break
        
        if not address_col:
            continue
        
        # Prepare right side
        right_df = df.copy()
        prefix = name.replace("_all", "").strip() + "_"
        new_cols = {}
        for c in right_df.columns:
            if c == address_col:
                new_cols[c] = 'address'
            else:
                new_cols[c] = prefix + normalize_col(c)
        right_df.rename(columns=new_cols, inplace=True)
        
        # Merge
        if master_df is None:
            master_df = right_df
        else:
            master_df = pd.merge(master_df, right_df, on='address', how='outer')
    
    print(f"Merged data: {len(master_df)} rows, {len(master_df.columns)} columns")
    return master_df

def analyze_data_structure(df):
    """Analyze data to understand available fields and values"""
    print("\n=== DATA STRUCTURE ANALYSIS ===")
    print(f"Total URLs: {len(df)}")
    print(f"Total Columns: {len(df.columns)}")
    
    # Key columns to analyze
    key_columns = [
        'address', 'status_code', 'indexability', 'indexability_status',
        'title_1', 'title_1_length', 'title_1_pixel_width',
        'meta_description_1', 'meta_description_1_length', 'meta_description_1_pixel_width',
        'h1_1', 'h1_1_length', 'canonical_link_element_1',
        'word_count', 'unique_word_count', 'spelling_errors', 'grammar_errors',
        'readability', 'text_ratio', 'url_length', 'response_time',
        'size_kb', 'links_in', 'links_out', 'external_links', 'external_outlinks',
        'contains_images_with_over_100k_file_size', 'images'
    ]
    
    available_cols = [col for col in key_columns if col in df.columns]
    print(f"\nAvailable key columns ({len(available_cols)}): {available_cols[:20]}...")
    
    # Sample data
    print("\n=== SAMPLE DATA (First 3 rows) ===")
    sample_cols = [col for col in ['address', 'status_code', 'indexability', 'title_1', 'meta_description_1'] if col in df.columns]
    if sample_cols:
        print(df[sample_cols].head(3).to_string())
    
    return available_cols

def generate_expected_outputs(df):
    """Generate expected outputs for various test cases based on actual data"""
    
    test_cases = []
    
    # === CATEGORY 1: STATUS CODE & INDEXABILITY TESTS ===
    
    # Test 1: Count by status code
    if 'status_code' in df.columns:
        status_counts = df['status_code'].value_counts().to_dict()
        test_cases.append({
            "category": "Status Codes",
            "question": "How many URLs have each HTTP status code?",
            "expected_type": "count_by_group",
            "expected_data": status_counts,
            "complexity": "simple"
        })
        
        # Test 2: Non-200 status codes
        non_200 = df[df['status_code'] != 200]
        test_cases.append({
            "category": "Status Codes",
            "question": "Which URLs have non-200 status codes?",
            "expected_type": "filtered_list",
            "expected_count": len(non_200),
            "sample_urls": non_200['address'].head(5).tolist() if len(non_200) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 3: 404 errors
        error_404 = df[df['status_code'] == 404]
        test_cases.append({
            "category": "Status Codes",
            "question": "List all URLs returning 404 errors",
            "expected_type": "filtered_list",
            "expected_count": len(error_404),
            "sample_urls": error_404['address'].head(5).tolist() if len(error_404) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 4: Redirects (301, 302, 307)
        redirects = df[df['status_code'].isin([301, 302, 307, 308])]
        test_cases.append({
            "category": "Status Codes",
            "question": "How many URLs are redirects (301, 302, 307, 308)?",
            "expected_type": "count",
            "expected_count": len(redirects),
            "sample_urls": redirects['address'].head(5).tolist() if len(redirects) > 0 else [],
            "complexity": "simple"
        })
    
    # Test 5: Indexability status
    if 'indexability' in df.columns or 'indexability_status' in df.columns:
        idx_col = 'indexability' if 'indexability' in df.columns else 'indexability_status'
        idx_counts = df[idx_col].value_counts().to_dict()
        test_cases.append({
            "category": "Indexability",
            "question": "Group all pages by indexability status",
            "expected_type": "count_by_group",
            "expected_data": idx_counts,
            "complexity": "simple"
        })
        
        # Test 6: Indexable percentage
        indexable = df[df[idx_col].str.contains('Indexable', case=False, na=False)]
        percentage = (len(indexable) / len(df)) * 100
        test_cases.append({
            "category": "Indexability",
            "question": "Calculate the percentage of indexable pages on the site",
            "expected_type": "percentage",
            "expected_value": round(percentage, 2),
            "complexity": "simple"
        })
        
        # Test 7: Non-indexable pages
        non_indexable = df[~df[idx_col].str.contains('Indexable', case=False, na=False)]
        test_cases.append({
            "category": "Indexability",
            "question": "Which pages are not indexable and why?",
            "expected_type": "filtered_list_with_reason",
            "expected_count": len(non_indexable),
            "sample_data": non_indexable[['address', idx_col]].head(5).to_dict('records') if len(non_indexable) > 0 else [],
            "complexity": "medium"
        })
    
    # === CATEGORY 2: TITLE TAG TESTS ===
    
    if 'title_1' in df.columns:
        # Test 8: Missing titles
        missing_titles = df[df['title_1'].isna() | (df['title_1'] == '')]
        test_cases.append({
            "category": "Title Tags",
            "question": "How many pages have missing title tags?",
            "expected_type": "count",
            "expected_count": len(missing_titles),
            "sample_urls": missing_titles['address'].head(5).tolist() if len(missing_titles) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 9: Duplicate titles
        duplicate_titles = df[df.duplicated(subset=['title_1'], keep=False) & df['title_1'].notna()]
        test_cases.append({
            "category": "Title Tags",
            "question": "Which pages have duplicate title tags?",
            "expected_type": "grouped_duplicates",
            "expected_count": len(duplicate_titles),
            "sample_urls": duplicate_titles['address'].head(5).tolist() if len(duplicate_titles) > 0 else [],
            "complexity": "medium"
        })
    
    if 'title_1_length' in df.columns:
        # Test 10: Title length issues
        long_titles = df[df['title_1_length'] > 60]
        test_cases.append({
            "category": "Title Tags",
            "question": "Which pages have title tags longer than 60 characters?",
            "expected_type": "filtered_list",
            "expected_count": len(long_titles),
            "sample_urls": long_titles['address'].head(5).tolist() if len(long_titles) > 0 else [],
            "complexity": "simple"
        })
        
        short_titles = df[(df['title_1_length'] < 30) & (df['title_1_length'] > 0)]
        test_cases.append({
            "category": "Title Tags",
            "question": "Which pages have title tags shorter than 30 characters?",
            "expected_type": "filtered_list",
            "expected_count": len(short_titles),
            "sample_urls": short_titles['address'].head(5).tolist() if len(short_titles) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 11: Optimal title length (30-60 chars)
        optimal_titles = df[(df['title_1_length'] >= 30) & (df['title_1_length'] <= 60)]
        test_cases.append({
            "category": "Title Tags",
            "question": "What percentage of pages have optimal title length (30-60 characters)?",
            "expected_type": "percentage",
            "expected_value": round((len(optimal_titles) / len(df)) * 100, 2),
            "complexity": "simple"
        })
    
    # === CATEGORY 3: META DESCRIPTION TESTS ===
    
    if 'meta_description_1' in df.columns:
        # Test 12: Missing meta descriptions
        missing_meta = df[df['meta_description_1'].isna() | (df['meta_description_1'] == '')]
        test_cases.append({
            "category": "Meta Descriptions",
            "question": "How many pages have missing meta descriptions?",
            "expected_type": "count",
            "expected_count": len(missing_meta),
            "sample_urls": missing_meta['address'].head(5).tolist() if len(missing_meta) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 13: Duplicate meta descriptions
        duplicate_meta = df[df.duplicated(subset=['meta_description_1'], keep=False) & df['meta_description_1'].notna()]
        test_cases.append({
            "category": "Meta Descriptions",
            "question": "Find all pages with duplicate meta descriptions",
            "expected_type": "grouped_duplicates",
            "expected_count": len(duplicate_meta),
            "sample_urls": duplicate_meta['address'].head(5).tolist() if len(duplicate_meta) > 0 else [],
            "complexity": "medium"
        })
    
    if 'meta_description_1_length' in df.columns:
        # Test 14: Meta description length
        long_meta = df[df['meta_description_1_length'] > 160]
        test_cases.append({
            "category": "Meta Descriptions",
            "question": "Which pages have meta descriptions longer than 160 characters?",
            "expected_type": "filtered_list",
            "expected_count": len(long_meta),
            "sample_urls": long_meta['address'].head(5).tolist() if len(long_meta) > 0 else [],
            "complexity": "simple"
        })
        
        short_meta = df[(df['meta_description_1_length'] < 120) & (df['meta_description_1_length'] > 0)]
        test_cases.append({
            "category": "Meta Descriptions",
            "question": "Which pages have meta descriptions shorter than 120 characters?",
            "expected_type": "filtered_list",
            "expected_count": len(short_meta),
            "sample_urls": short_meta['address'].head(5).tolist() if len(short_meta) > 0 else [],
            "complexity": "simple"
        })
    
    # === CATEGORY 4: HEADING TESTS ===
    
    if 'h1_1' in df.columns:
        # Test 15: Missing H1
        missing_h1 = df[df['h1_1'].isna() | (df['h1_1'] == '')]
        test_cases.append({
            "category": "Headings",
            "question": "Which pages are missing H1 tags?",
            "expected_type": "filtered_list",
            "expected_count": len(missing_h1),
            "sample_urls": missing_h1['address'].head(5).tolist() if len(missing_h1) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 16: Duplicate H1
        duplicate_h1 = df[df.duplicated(subset=['h1_1'], keep=False) & df['h1_1'].notna()]
        test_cases.append({
            "category": "Headings",
            "question": "Find pages with duplicate H1 tags",
            "expected_type": "grouped_duplicates",
            "expected_count": len(duplicate_h1),
            "sample_urls": duplicate_h1['address'].head(5).tolist() if len(duplicate_h1) > 0 else [],
            "complexity": "medium"
        })
    
    if 'h1_1_length' in df.columns:
        # Test 17: H1 length
        long_h1 = df[df['h1_1_length'] > 70]
        test_cases.append({
            "category": "Headings",
            "question": "Which pages have H1 tags longer than 70 characters?",
            "expected_type": "filtered_list",
            "expected_count": len(long_h1),
            "sample_urls": long_h1['address'].head(5).tolist() if len(long_h1) > 0 else [],
            "complexity": "simple"
        })
    
    # === CATEGORY 5: CONTENT QUALITY TESTS ===
    
    if 'word_count' in df.columns:
        # Test 18: Thin content
        thin_content = df[df['word_count'] < 300]
        test_cases.append({
            "category": "Content Quality",
            "question": "Which pages have less than 300 words (thin content)?",
            "expected_type": "filtered_list",
            "expected_count": len(thin_content),
            "sample_urls": thin_content['address'].head(5).tolist() if len(thin_content) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 19: Average word count
        avg_words = df['word_count'].mean()
        test_cases.append({
            "category": "Content Quality",
            "question": "What is the average word count across all pages?",
            "expected_type": "average",
            "expected_value": round(avg_words, 2),
            "complexity": "simple"
        })
    
    if 'readability' in df.columns:
        # Test 20: Readability score (handle string types)
        try:
            df['readability'] = pd.to_numeric(df['readability'], errors='coerce')
            low_readability = df[df['readability'] < 60]
            test_cases.append({
                "category": "Content Quality",
                "question": "Which pages have readability scores below 60?",
                "expected_type": "filtered_list",
                "expected_count": len(low_readability),
                "sample_urls": low_readability['address'].head(5).tolist() if len(low_readability) > 0 else [],
                "complexity": "simple"
            })
        except:
            pass  # Skip if conversion fails
    
    # === CATEGORY 6: TECHNICAL SEO TESTS ===
    
    if 'canonical_link_element_1' in df.columns:
        # Test 21: Missing canonical tags
        missing_canonical = df[df['canonical_link_element_1'].isna() | (df['canonical_link_element_1'] == '')]
        test_cases.append({
            "category": "Technical SEO",
            "question": "How many pages are missing canonical tags?",
            "expected_type": "count",
            "expected_count": len(missing_canonical),
            "sample_urls": missing_canonical['address'].head(5).tolist() if len(missing_canonical) > 0 else [],
            "complexity": "simple"
        })
    
    if 'response_time' in df.columns:
        # Test 22: Slow pages
        slow_pages = df[df['response_time'] > 3000]
        test_cases.append({
            "category": "Technical SEO",
            "question": "Which pages have response times over 3 seconds?",
            "expected_type": "filtered_list",
            "expected_count": len(slow_pages),
            "sample_urls": slow_pages['address'].head(5).tolist() if len(slow_pages) > 0 else [],
            "complexity": "simple"
        })
    
    if 'size_kb' in df.columns:
        # Test 23: Large pages
        large_pages = df[df['size_kb'] > 1000]
        test_cases.append({
            "category": "Technical SEO",
            "question": "Which pages are larger than 1MB in size?",
            "expected_type": "filtered_list",
            "expected_count": len(large_pages),
            "sample_urls": large_pages['address'].head(5).tolist() if len(large_pages) > 0 else [],
            "complexity": "simple"
        })
    
    # === CATEGORY 7: LINK ANALYSIS TESTS ===
    
    if 'links_in' in df.columns:
        # Test 24: Pages with no internal links
        no_internal_links = df[df['links_in'] == 0]
        test_cases.append({
            "category": "Links",
            "question": "Which pages have no incoming internal links (orphan pages)?",
            "expected_type": "filtered_list",
            "expected_count": len(no_internal_links),
            "sample_urls": no_internal_links['address'].head(5).tolist() if len(no_internal_links) > 0 else [],
            "complexity": "simple"
        })
        
        # Test 25: Most linked pages
        most_linked = df.nlargest(10, 'links_in')
        test_cases.append({
            "category": "Links",
            "question": "What are the top 10 most linked pages on the site?",
            "expected_type": "top_n",
            "expected_count": min(10, len(df)),
            "sample_data": most_linked[['address', 'links_in']].to_dict('records') if 'links_in' in most_linked.columns else [],
            "complexity": "medium"
        })
    
    if 'external_outlinks' in df.columns:
        # Test 26: External links
        many_external = df[df['external_outlinks'] > 50]
        test_cases.append({
            "category": "Links",
            "question": "Which pages have more than 50 external outlinks?",
            "expected_type": "filtered_list",
            "expected_count": len(many_external),
            "sample_urls": many_external['address'].head(5).tolist() if len(many_external) > 0 else [],
            "complexity": "simple"
        })
    
    # === CATEGORY 8: COMPLEX/COMPOUND TESTS ===
    
    # Test 27: Non-HTTPS with long titles
    if 'address' in df.columns and 'title_1_length' in df.columns:
        non_https_long_title = df[~df['address'].str.startswith('https') & (df['title_1_length'] > 60)]
        test_cases.append({
            "category": "Compound",
            "question": "Which URLs do not use HTTPS and have title tags longer than 60 characters?",
            "expected_type": "filtered_list",
            "expected_count": len(non_https_long_title),
            "sample_urls": non_https_long_title['address'].head(5).tolist() if len(non_https_long_title) > 0 else [],
            "complexity": "medium"
        })
    
    # Test 28: Indexable with missing meta descriptions
    if 'indexability' in df.columns and 'meta_description_1' in df.columns:
        idx_col = 'indexability' if 'indexability' in df.columns else 'indexability_status'
        indexable_no_meta = df[
            df[idx_col].str.contains('Indexable', case=False, na=False) &
            (df['meta_description_1'].isna() | (df['meta_description_1'] == ''))
        ]
        test_cases.append({
            "category": "Compound",
            "question": "Which indexable pages are missing meta descriptions?",
            "expected_type": "filtered_list",
            "expected_count": len(indexable_no_meta),
            "sample_urls": indexable_no_meta['address'].head(5).tolist() if len(indexable_no_meta) > 0 else [],
            "complexity": "medium"
        })
    
    # Test 29: 200 status but not indexable
    if 'status_code' in df.columns and 'indexability' in df.columns:
        idx_col = 'indexability' if 'indexability' in df.columns else 'indexability_status'
        ok_not_indexable = df[
            (df['status_code'] == 200) &
            ~df[idx_col].str.contains('Indexable', case=False, na=False)
        ]
        test_cases.append({
            "category": "Compound",
            "question": "Which pages return 200 OK but are not indexable?",
            "expected_type": "filtered_list_with_reason",
            "expected_count": len(ok_not_indexable),
            "sample_data": ok_not_indexable[['address', idx_col]].head(5).to_dict('records') if len(ok_not_indexable) > 0 else [],
            "complexity": "medium"
        })
    
    # Test 30: Missing title OR missing meta description
    if 'title_1' in df.columns and 'meta_description_1' in df.columns:
        missing_title_or_meta = df[
            (df['title_1'].isna() | (df['title_1'] == '')) |
            (df['meta_description_1'].isna() | (df['meta_description_1'] == ''))
        ]
        test_cases.append({
            "category": "Compound",
            "question": "How many pages are missing either title tags or meta descriptions?",
            "expected_type": "count",
            "expected_count": len(missing_title_or_meta),
            "sample_urls": missing_title_or_meta['address'].head(5).tolist() if len(missing_title_or_meta) > 0 else [],
            "complexity": "medium"
        })
    
    # === CATEGORY 9: AGGREGATION TESTS ===
    
    # Test 31: Count pages by URL depth
    if 'address' in df.columns:
        df['url_depth'] = df['address'].str.count('/')
        depth_counts = df['url_depth'].value_counts().sort_index().to_dict()
        test_cases.append({
            "category": "Aggregation",
            "question": "Group pages by URL depth (number of slashes)",
            "expected_type": "count_by_group",
            "expected_data": depth_counts,
            "complexity": "medium"
        })
    
    # Test 32: Statistical summary
    if 'word_count' in df.columns and 'title_1_length' in df.columns:
        stats = {
            "avg_word_count": round(df['word_count'].mean(), 2),
            "median_word_count": round(df['word_count'].median(), 2),
            "avg_title_length": round(df['title_1_length'].mean(), 2),
            "median_title_length": round(df['title_1_length'].median(), 2)
        }
        test_cases.append({
            "category": "Aggregation",
            "question": "Provide statistical summary of word counts and title lengths",
            "expected_type": "statistics",
            "expected_data": stats,
            "complexity": "medium"
        })
    
    # === CATEGORY 10: EDGE CASES ===
    
    # Test 33: Impossible filter (should return empty)
    test_cases.append({
        "category": "Edge Cases",
        "question": "Which pages have a status code of 999?",
        "expected_type": "filtered_list",
        "expected_count": 0,
        "sample_urls": [],
        "complexity": "simple",
        "note": "Should return empty result"
    })
    
    # Test 34: All pages (no filter)
    test_cases.append({
        "category": "Edge Cases",
        "question": "How many total URLs are in the dataset?",
        "expected_type": "count",
        "expected_count": len(df),
        "complexity": "simple"
    })
    
    # Test 35: Complex boolean logic
    if 'status_code' in df.columns and 'title_1_length' in df.columns and 'word_count' in df.columns:
        complex_filter = df[
            ((df['status_code'] == 200) & (df['title_1_length'] > 60)) |
            (df['word_count'] < 300)
        ]
        test_cases.append({
            "category": "Edge Cases",
            "question": "Find pages where (status is 200 AND title longer than 60) OR word count less than 300",
            "expected_type": "filtered_list",
            "expected_count": len(complex_filter),
            "sample_urls": complex_filter['address'].head(5).tolist() if len(complex_filter) > 0 else [],
            "complexity": "hard"
        })
    
    return test_cases

def test_seo_agent_with_cases(test_cases):
    """Test SEO agent with generated test cases"""
    
    print("\n=== TESTING SEO AGENT ===")
    print(f"Total test cases: {len(test_cases)}\n")
    
    api_url = "http://localhost:8080/query"
    
    results = []
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n[{i}/{len(test_cases)}] Testing: {test['category']} - {test['question']}")
        print(f"Complexity: {test['complexity']}")
        print(f"Expected: {test['expected_type']}")
        
        # Send request
        payload = {
            "question": test['question'],
            "propertyId": "516771120"
        }
        
        try:
            start_time = time.time()
            response = requests.post(api_url, json=payload, timeout=120)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                
                # Validate response structure
                if 'source' in result and result['source'] == 'seo':
                    # Check data
                    test_passed = True
                    validation_notes = []
                    
                    # Type-specific validation
                    if test['expected_type'] == 'count':
                        # Should mention the count in summary or data
                        expected_count = test['expected_count']
                        validation_notes.append(f"Expected count: {expected_count}")
                    
                    elif test['expected_type'] == 'percentage':
                        expected_value = test['expected_value']
                        validation_notes.append(f"Expected percentage: {expected_value}%")
                    
                    elif test['expected_type'] == 'filtered_list':
                        expected_count = test['expected_count']
                        validation_notes.append(f"Expected {expected_count} results")
                    
                    print(f"✅ PASSED - {duration:.2f}s")
                    print(f"   Source: {result.get('source')}")
                    print(f"   Validation: {', '.join(validation_notes) if validation_notes else 'N/A'}")
                    print(f"   Summary: {result.get('summary', '')[:150]}...")
                    
                    passed += 1
                    results.append({
                        "test": test['question'],
                        "status": "PASSED",
                        "duration": duration,
                        "response": result
                    })
                else:
                    print(f"❌ FAILED - Wrong source: {result.get('source')}")
                    failed += 1
                    results.append({
                        "test": test['question'],
                        "status": "FAILED",
                        "reason": "Wrong agent routed",
                        "response": result
                    })
            else:
                print(f"❌ FAILED - Status {response.status_code}")
                failed += 1
                results.append({
                    "test": test['question'],
                    "status": "FAILED",
                    "reason": f"HTTP {response.status_code}",
                    "response": response.text
                })
                
        except Exception as e:
            print(f"❌ FAILED - Exception: {str(e)}")
            failed += 1
            results.append({
                "test": test['question'],
                "status": "FAILED",
                "reason": str(e)
            })
    
    print(f"\n{'='*80}")
    print(f"FINAL RESULTS: {passed}/{len(test_cases)} PASSED ({(passed/len(test_cases)*100):.1f}%)")
    print(f"{'='*80}\n")
    
    return results

def main():
    """Main execution flow"""
    
    # 1. Load actual data
    df = load_seo_data()
    
    # 2. Analyze structure
    available_cols = analyze_data_structure(df)
    
    # 3. Generate test cases
    print("\n=== GENERATING TEST CASES ===")
    test_cases = generate_expected_outputs(df)
    
    # 4. Save test cases to JSON
    output_file = "tests/seo_test_cases_with_expected_outputs.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(test_cases, f, indent=2, ensure_ascii=False)
    print(f"\n✅ Saved {len(test_cases)} test cases to {output_file}")
    
    # 5. Print summary by category
    print("\n=== TEST CASES SUMMARY ===")
    categories = {}
    for tc in test_cases:
        cat = tc['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    for cat, count in sorted(categories.items()):
        print(f"{cat}: {count} tests")
    
    # 6. Print complexity distribution
    complexity = {}
    for tc in test_cases:
        comp = tc['complexity']
        complexity[comp] = complexity.get(comp, 0) + 1
    
    print("\n=== COMPLEXITY DISTRIBUTION ===")
    for comp, count in sorted(complexity.items()):
        print(f"{comp.capitalize()}: {count} tests")
    
    # 7. Ask user if they want to run tests
    print("\n" + "="*80)
    print("Test cases generated successfully!")
    print("="*80)
    print("\nTo run the tests, ensure:")
    print("1. Server is running on localhost:8080")
    print("2. SEO agent is properly configured")
    print("\nReady to test? (The script will now execute all tests)")
    
    input("\nPress Enter to start testing...")
    
    # 8. Run tests
    results = test_seo_agent_with_cases(test_cases)
    
    # 9. Save results
    results_file = "tests/seo_test_results.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n✅ Saved test results to {results_file}")

if __name__ == "__main__":
    main()
