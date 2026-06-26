import time
import sys
import os
import requests

# Ensure we can import from backend database models if needed
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

API_URL = "http://127.0.0.1:8000"

def print_result(name, success, details=""):
    status = "\033[92m[PASS]\033[0m" if success else "\033[91m[FAIL]\033[0m"
    print(f"{status} {name}")
    if details:
        print(f"       -> {details}")

def run_tests():
    headers = {"X-Test-Bypass": "integration-test-bypass"}
    print("="*60)
    print("STARTING DEEP INTEGRATION TEST SUITE FOR LEADSPHERE")
    print("="*60)
    
    # Check if backend server is online
    try:
        r = requests.get(f"{API_URL}/")
        if r.status_code != 200:
            print(f"Error: API is online but returned status code {r.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print(f"Error: Backend server is not running on {API_URL}.")
        print("Please run 'python -m uvicorn backend.main:app' first.")
        return

    # Keep track of a test token for telemetry checks
    test_token = None
    
    # ----------------------------------------------------
    # TEST 1: Lead Ingestion & Database Persistence
    # ----------------------------------------------------
    lead_payload = {
        "full_name": "Integration Test User",
        "email": f"test.user_{int(time.time())}@example.com",
        "phone": "+1 555-123-4567",
        "company": "Test Analytics Ltd",
        "requirement": "We need a dashboard system with analytics tracking tool."
    }
    
    try:
        r = requests.post(f"{API_URL}/api/leads", json=lead_payload, headers=headers)
        if r.status_code == 200:
            data = r.json()
            assert data["full_name"] == "Integration Test User"
            assert data["category"] == "Data Analytics" # fallback categorizer check
            print_result("Test 1: Lead capture & schema mapping", True, f"Lead ID: {data['id']}, Category: {data['category']}")
        else:
            print_result("Test 1: Lead capture & schema mapping", False, f"Returned status: {r.status_code}")
    except Exception as e:
        print_result("Test 1: Lead capture & schema mapping", False, str(e))

    # ----------------------------------------------------
    # TEST 2: Duplicate Ingestion Block
    # ----------------------------------------------------
    try:
        # Submit identical payload again
        r = requests.post(f"{API_URL}/api/leads", json=lead_payload, headers=headers)
        if r.status_code == 400:
            print_result("Test 2: Prevent duplicate lead submissions", True, f"Blocked successfully (HTTP 400: {r.json()['detail']})")
        else:
            print_result("Test 2: Prevent duplicate lead submissions", False, f"Expected 400, got: {r.status_code}")
    except Exception as e:
        print_result("Test 2: Prevent duplicate lead submissions", False, str(e))

    # ----------------------------------------------------
    # TEST 3: XSS Input Sanitization
    # ----------------------------------------------------
    malicious_payload = {
        "full_name": "<script>alert('xss')</script>John Safe",
        "email": f"xss.test_{int(time.time())}@example.com",
        "phone": "9998887776",
        "company": "<b>Attack Corp</b>",
        "requirement": "Need chatbot automation <img src=x onerror=alert(1)>"
    }
    try:
        r = requests.post(f"{API_URL}/api/leads", json=malicious_payload, headers=headers)
        if r.status_code == 200:
            data = r.json()
            # The database response should have escaped characters
            name_safe = "&lt;script&gt;alert('xss')&lt;/script&gt;John Safe" in data["full_name"] or "John Safe" in data["full_name"]
            req_safe = "onerror" not in data["requirement"] or "&lt;img" in data["requirement"]
            if name_safe and req_safe:
                print_result("Test 3: XSS input escaping & sanitization", True, f"Escaped Name: {data['full_name']}")
            else:
                print_result("Test 3: XSS input escaping & sanitization", False, f"Payload was not escaped properly: {data}")
        else:
            print_result("Test 3: XSS input escaping & sanitization", False, f"Returned status: {r.status_code}")
    except Exception as e:
        print_result("Test 3: XSS input escaping & sanitization", False, str(e))

    # ----------------------------------------------------
    # TEST 4: Input Validation Rules (Email & Phone errors)
    # ----------------------------------------------------
    invalid_payload = {
        "full_name": "Invalid User",
        "email": "not-an-email", # invalid email format
        "phone": "123",          # phone too short
        "requirement": "Web chatbot"
    }
    try:
        r = requests.post(f"{API_URL}/api/leads", json=invalid_payload, headers=headers)
        if r.status_code == 422:
            print_result("Test 4: Schema validation rules (Email/Phone format)", True, "Incorrect format blocked (HTTP 422 Unprocessable Entity)")
        else:
            print_result("Test 4: Schema validation rules (Email/Phone format)", False, f"Expected 422, got: {r.status_code}")
    except Exception as e:
        print_result("Test 4: Schema validation rules (Email/Phone format)", False, str(e))

    # ----------------------------------------------------
    # TEST 5: AI Categorizer Rule Mapping
    # ----------------------------------------------------
    ai_mapping_payload = {
        "full_name": "AI Automation Buyer",
        "email": f"ai.buyer_{int(time.time())}@example.com",
        "phone": "+91 99999 88888",
        "requirement": "I need custom bot agent built with gpt LLMs for office task automations."
    }
    try:
        r = requests.post(f"{API_URL}/api/leads", json=ai_mapping_payload, headers=headers)
        if r.status_code == 200:
            data = r.json()
            if data["category"] == "AI Automation":
                print_result("Test 5: AI keyword fallback routing", True, "Successfully categorized as 'AI Automation'")
            else:
                print_result("Test 5: AI keyword fallback routing", False, f"Categorized as: {data['category']}")
        else:
            print_result("Test 5: AI keyword fallback routing", False, f"Returned status: {r.status_code}")
    except Exception as e:
        print_result("Test 5: AI keyword fallback routing", False, str(e))

    # ----------------------------------------------------
    # TEST 6 & 7: Dashboard Telemetry opens and click redirects
    # ----------------------------------------------------
    # We submit a lead to get a clean tracking token
    telemetry_lead = {
        "full_name": "Telemetry Subject",
        "email": f"telemetry_{int(time.time())}@example.com",
        "phone": "+1 555-908-1111",
        "company": "Telemetry Inc",
        "requirement": "We need customized crm software system."
    }
    try:
        r = requests.post(f"{API_URL}/api/leads", json=telemetry_lead, headers=headers)
        # Fetch the token by checking the dashboard recently submitted leads / activity feed
        dash_res = requests.get(f"{API_URL}/api/dashboard").json()
        
        # We need to scan activities to find the token. Let's query db directly or search recent files
        # Since we use sandbox email storage, we can fetch the token from the filesystem
        emails_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sent_emails")
        html_files = sorted(
            [os.path.join(emails_dir, f) for f in os.listdir(emails_dir) if f.endswith(".html")],
            key=os.path.getmtime,
            reverse=True
        )
        
        if html_files:
            latest_email = html_files[0]
            with open(latest_email, "r", encoding="utf-8") as f:
                first_line = f.readline()
                # Line format: <!-- TO: email | TOKEN: token -->
                if "TOKEN:" in first_line:
                    test_token = first_line.split("TOKEN:")[1].split("-->")[0].strip()
                    
        if test_token:
            # Check 6: Open Tracking Pixel
            pixel_url = f"{API_URL}/api/open/{test_token}"
            open_res = requests.get(pixel_url)
            assert open_res.status_code == 200
            assert open_res.headers.get("Content-Type") == "image/gif"
            print_result("Test 6: Telemetry Open Tracker Pixel", True, f"GIF received. Token: {test_token}")
            
            # Check 7: Click Link Redirection
            click_url = f"{API_URL}/api/click/{test_token}"
            click_res = requests.get(click_url, allow_redirects=False)
            assert click_res.status_code == 307
            assert click_res.headers.get("Location") == "https://example.com"
            print_result("Test 7: Telemetry Click Tracker Redirects", True, f"Redirect to: {click_res.headers.get('Location')}")
        else:
            print_result("Test 6 & 7: Telemetry tests", False, "Could not find a valid email tracking token in sandbox files.")
    except Exception as e:
        print_result("Test 6 & 7: Telemetry tests", False, str(e))

    # ----------------------------------------------------
    # TEST 8: Engagement Deduplication check
    # ----------------------------------------------------
    if test_token:
        try:
            # Query db details from dashboard statistics first
            old_stats = requests.get(f"{API_URL}/api/dashboard").json()
            old_opens = old_stats["total_emails_opened"]
            old_clicks = old_stats["total_link_clicks"]
            
            # Trigger another open and click on same token
            requests.get(f"{API_URL}/api/open/{test_token}")
            requests.get(f"{API_URL}/api/click/{test_token}", allow_redirects=False)
            
            # Query stats again
            new_stats = requests.get(f"{API_URL}/api/dashboard").json()
            
            # Counts should remain exactly the same (duplicate filter check)
            if new_stats["total_emails_opened"] == old_opens and new_stats["total_link_clicks"] == old_clicks:
                print_result("Test 8: Engagement counts deduplication (Only first count counts)", True, f"Opened counts unchanged: {old_opens}, Click counts: {old_clicks}")
            else:
                print_result(
                    "Test 8: Engagement counts deduplication", 
                    False, 
                    f"Engagement counts grew. Opens: {old_opens}->{new_stats['total_emails_opened']}, Clicks: {old_clicks}->{new_stats['total_link_clicks']}"
                )
        except Exception as e:
            print_result("Test 8: Engagement counts deduplication", False, str(e))

    # ----------------------------------------------------
    # TEST 9: Dashboard statistics accuracy
    # ----------------------------------------------------
    try:
        r = requests.get(f"{API_URL}/api/dashboard")
        if r.status_code == 200:
            stats = r.json()
            assert "total_leads" in stats
            assert "open_rate" in stats
            assert "click_rate" in stats
            assert "timeline_data" in stats
            assert "category_counts" in stats
            assert "recent_activity" in stats
            print_result("Test 9: Control Center Analytics Schema Check", True, f"Total Leads: {stats['total_leads']}, Open Rate: {stats['open_rate']}%, Click Rate: {stats['click_rate']}%")
        else:
            print_result("Test 9: Control Center Analytics Schema Check", False, f"Returned status: {r.status_code}")
    except Exception as e:
        print_result("Test 9: Control Center Analytics Schema Check", False, str(e))

    # ----------------------------------------------------
    # TEST 10: In-Memory Client Rate Limiter
    # ----------------------------------------------------
    try:
        print("Executing rapid submissions to test rate limiter...")
        rate_limit_triggered = False
        rate_limit_payload = {
            "full_name": "Spammer Bot",
            "email": "spam@bot.com",
            "phone": "+1 555-555-5555",
            "requirement": "Spam message requirement."
        }
        
        # Fire 15 requests rapidly
        for i in range(15):
            r = requests.post(f"{API_URL}/api/leads", json=rate_limit_payload)
            if r.status_code == 429:
                rate_limit_triggered = True
                break
                
        if rate_limit_triggered:
            print_result("Test 10: Client IP rate limiting protection", True, "Too many requests blocked successfully (HTTP 429: Too Many Requests)")
        else:
            print_result("Test 10: Client IP rate limiting protection", False, "Fired 15 rapid POST requests without rate limit trigger.")
    except Exception as e:
        print_result("Test 10: Client IP rate limiting protection", False, str(e))

    print("="*60)
    print("INTEGRATION TEST RUN COMPLETED")
    print("="*60)

if __name__ == "__main__":
    run_tests()
