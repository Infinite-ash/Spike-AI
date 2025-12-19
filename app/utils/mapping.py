
# Allowlist for GA4 Data API
# Maps English concepts to API identifiers

GA4_METRICS = {
    # Basic
    "active_users": "activeUsers",
    "users": "activeUsers",
    "visitors": "activeUsers",
    "sessions": "sessions",
    "visits": "sessions",
    "page_views": "screenPageViews",
    "views": "screenPageViews",
    "pageviews": "screenPageViews",
    "event_count": "eventCount",
    "events": "eventCount",
    "new_users": "newUsers",
    "engaged_sessions": "engagedSessions",
    "bounce_rate": "bounceRate",
    "engagement_rate": "engagementRate",
    "average_session_duration": "averageSessionDuration",
    "avg_session_duration": "averageSessionDuration",
}

GA4_DIMENSIONS = {
    # Time
    "date": "date",
    "day": "date",
    "month": "month",
    "year": "year",
    "day_of_week": "dayOfWeek",
    "hour": "hour",
    
    # Page / Screen
    "page_path": "pagePath",
    "page": "pagePath",
    "url": "pagePath",
    "page_title": "pageTitle",
    "title": "pageTitle",
    "hostname": "hostName",
    
    # Geo
    "country": "country",
    "city": "city",
    "region": "region",
    
    # Tech
    "device_category": "deviceCategory",
    "device": "deviceCategory",
    "browser": "browser",
    "os": "operatingSystem",
    
    # Acquisition
    "source": "sessionSource",
    "medium": "sessionMedium",
    "campaign": "sessionCampaign",
    "channel_group": "sessionDefaultChannelGroup",
}

def get_metric_api_name(alias: str) -> str | None:
    # 1. Try direct lookup (english -> api)
    mapped = GA4_METRICS.get(alias.lower().replace(" ", "_"))
    if mapped:
        return mapped
        
    # 2. Try identifying if it IS the api name already
    # (e.g. LLM output "screenPageViews" directly)
    if alias in GA4_METRICS.values():
        return alias
        
    return None

def get_dimension_api_name(alias: str) -> str | None:
    # 1. Try direct lookup (english -> api)
    mapped = GA4_DIMENSIONS.get(alias.lower().replace(" ", "_"))
    if mapped:
        return mapped
        
    # 2. Try identifying if it IS the api name already
    # (e.g. LLM output "pagePath" or "pageTitle" directly)
    if alias in GA4_DIMENSIONS.values():
        return alias
        
    return None
