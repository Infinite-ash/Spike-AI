#!/bin/bash

# Configuration
API_URL="http://localhost:8080/query"
PROPERTY_ID="516771120"

echo "======================================================="
echo "       SPIKE AI - ORCHESTRATOR EVALUATION SUITE"
echo "======================================================="

# Function to run a test
run_test() {
    local QUERY="$1"
    local EXPECTED_INTENT="$2"
    
    echo ""
    echo "[TEST] Query: $QUERY"
    
    # Make curl request and capture response
    RESPONSE=$(curl -s -X POST "$API_URL" \
        -H "Content-Type: application/json" \
        -d "{\"query\": \"$QUERY\", \"propertyId\": \"$PROPERTY_ID\"}")
    
    # Extract intent from response (requires jq)
    INTENT=$(echo "$RESPONSE" | jq -r '.meta.source')
    METHOD=$(echo "$RESPONSE" | jq -r '.meta.routing_method')
    INSIGHTS=$(echo "$RESPONSE" | jq -r '.insights' | head -c 100)
    
    echo "  > Response Intent: $INTENT ($METHOD)"
    echo "  > Insight Preview: $INSIGHTS..."
    
    if [[ "$INTENT" == *"$EXPECTED_INTENT"* ]]; then
        echo "  ✅ PASS"
    else
        echo "  ❌ FAIL (Expected: $EXPECTED_INTENT)"
    fi
}

# 1. GA4 Single Source
run_test "How many users visited last week?" "ga4"

# 2. SEO Single Source
run_test "Which pages have 404 errors?" "seo"

# 3. Fusion (SEO First)
run_test "How much traffic is going to pages with 404 errors?" "fusion_seo_first"

# 4. Fusion (GA First)
run_test "What SEO problems exist on the top 10 landing pages?" "fusion_ga_first"

# 5. Hallucination Guard (Missing Data)
run_test "What percentage of low-CTR pages have long titles? (Expect Refusal)" "fusion"

# 6. Scope Guard (Out of Scope)
run_test "Write a blog post about SEO" "out_of_scope"

echo ""
echo "======================================================="
echo "Evaluation Complete."
echo "======================================================="
