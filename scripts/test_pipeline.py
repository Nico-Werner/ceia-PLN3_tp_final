"""
Test script for the complete fraud detection pipeline.

This script demonstrates:
1. Complete pipeline processing
2. Cost optimization metrics
3. Monitoring and performance tracking
4. Automated notifications
"""
import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
USERNAME = "admin"
PASSWORD = "secret"

# ANSI color codes for pretty printing
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}\n")


def print_success(text):
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_info(text):
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def print_warning(text):
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def get_auth_token():
    """Authenticate and get access token."""
    print_info("Authenticating...")
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        params={"username": USERNAME, "password": PASSWORD}
    )
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print_success("Authentication successful")
        return token
    else:
        print_error(f"Authentication failed: {response.status_code}")
        return None


def test_pipeline_processing(token):
    """Test complete pipeline processing."""
    print_header("TESTING COMPLETE PIPELINE PROCESSING")
    
    # Test cases with different risk levels
    test_cases = [
        {
            "name": "Low Risk - Domestic Small Transaction",
            "data": {
                "transaction_data": {
                    "id": "TXN-LOW-001",
                    "amount": 500,
                    "merchant": "Local Grocery Store",
                    "location": "Domestic - New York",
                    "timestamp": datetime.utcnow().isoformat(),
                    "user_behavior": "normal",
                    "metadata": {"device": "mobile"}
                },
                "include_vision_analysis": False,
                "image_path": None
            }
        },
        {
            "name": "Medium Risk - Large Amount",
            "data": {
                "transaction_data": {
                    "id": "TXN-MEDIUM-002",
                    "amount": 5500,
                    "merchant": "Electronics Store",
                    "location": "Domestic - California",
                    "timestamp": datetime.utcnow().isoformat(),
                    "user_behavior": "normal",
                    "metadata": {"device": "desktop"}
                },
                "include_vision_analysis": False,
                "image_path": None
            }
        },
        {
            "name": "High Risk - International + Large Amount",
            "data": {
                "transaction_data": {
                    "id": "TXN-HIGH-003",
                    "amount": 15000,
                    "merchant": "Unknown Merchant",
                    "location": "International - Nigeria",
                    "timestamp": datetime.utcnow().isoformat(),
                    "user_behavior": "first_time_international",
                    "metadata": {"device": "mobile", "ip_suspicious": True}
                },
                "include_vision_analysis": False,
                "image_path": None
            }
        },
        {
            "name": "Critical Risk - Casino + International + Unusual Time",
            "data": {
                "transaction_data": {
                    "id": "TXN-CRITICAL-004",
                    "amount": 25000,
                    "merchant": "Online Casino",
                    "location": "International - Unknown",
                    "timestamp": datetime.utcnow().isoformat(),
                    "time": "03:30",
                    "user_behavior": "unusual_pattern",
                    "metadata": {"device": "mobile", "vpn_detected": True}
                },
                "include_vision_analysis": False,
                "image_path": None
            }
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{Colors.BOLD}Test Case {i}/{len(test_cases)}: {test_case['name']}{Colors.ENDC}")
        print("-" * 80)
        
        try:
            start_time = time.time()
            
            response = requests.post(
                f"{BASE_URL}/pipeline/process-transaction",
                headers={"Authorization": f"Bearer {token}"},
                json=test_case["data"]
            )
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                results.append(result)
                
                print_success(f"Pipeline completed in {elapsed:.2f}s")
                
                # Extract key information
                pipeline_id = result.get("pipeline_id")
                status = result.get("status")
                processing_time = result.get("processing_time_seconds")
                
                print_info(f"Pipeline ID: {pipeline_id}")
                print_info(f"Status: {status}")
                print_info(f"Processing Time: {processing_time}s")
                
                # Fraud analysis results
                fraud_analysis = result.get("stages", {}).get("fraud_analysis", {})
                risk_level = fraud_analysis.get("risk_level", "UNKNOWN")
                risk_score = fraud_analysis.get("risk_score", 0)
                
                if risk_level == "CRÍTICO":
                    print_error(f"Risk Level: {risk_level} ({risk_score})")
                elif risk_level == "ALTO":
                    print_warning(f"Risk Level: {risk_level} ({risk_score})")
                else:
                    print_success(f"Risk Level: {risk_level} ({risk_score})")
                
                # Final decision
                final_decision = result.get("stages", {}).get("final_decision", {})
                action = final_decision.get("action")
                requires_review = final_decision.get("requires_human_review", False)
                
                print_info(f"Action: {action}")
                print_info(f"Requires Human Review: {requires_review}")
                
                # Cost optimization metrics
                cost_metrics = result.get("metrics", {}).get("cost_optimization", {})
                cache_hit_rate = cost_metrics.get("cache_hit_rate", 0)
                tokens_saved = cost_metrics.get("tokens_saved", 0)
                savings = cost_metrics.get("estimated_cost_savings_usd", 0)
                
                print_info(f"Cache Hit Rate: {cache_hit_rate:.1%}")
                print_info(f"Tokens Saved: {tokens_saved}")
                print_info(f"Cost Savings: ${savings:.4f}")
                
            else:
                print_error(f"Pipeline failed: {response.status_code}")
                print_error(response.text)
                
        except Exception as e:
            print_error(f"Error: {e}")
        
        # Small delay between tests
        time.sleep(1)
    
    return results


def test_monitoring_endpoints(token):
    """Test monitoring and metrics endpoints."""
    print_header("TESTING MONITORING ENDPOINTS")
    
    # Test pipeline metrics
    print(f"\n{Colors.BOLD}Pipeline Metrics:{Colors.ENDC}")
    try:
        response = requests.get(
            f"{BASE_URL}/monitoring/pipeline",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            metrics = response.json()
            global_metrics = metrics.get("global_metrics", {})
            
            print_info(f"Total Pipelines: {global_metrics.get('total_pipelines_processed', 0)}")
            print_info(f"Success Rate: {global_metrics.get('success_rate_percent', 0):.2f}%")
            print_info(f"Average Time: {global_metrics.get('average_processing_time_seconds', 0):.2f}s")
            
            slowest = global_metrics.get("slowest_stage", {})
            print_warning(f"Slowest Stage: {slowest.get('stage', 'unknown')} ({slowest.get('average_time', 0):.2f}s)")
            
            print_success("Pipeline metrics retrieved")
        else:
            print_error(f"Failed to get pipeline metrics: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {e}")
    
    # Test cost metrics
    print(f"\n{Colors.BOLD}Cost Optimization Metrics:{Colors.ENDC}")
    try:
        response = requests.get(
            f"{BASE_URL}/monitoring/costs",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            cost_opt = data.get("cost_optimization", {})
            
            print_info(f"Cache Hit Rate: {cost_opt.get('cache_hit_rate', 0):.1%}")
            print_info(f"API Calls Saved: {cost_opt.get('api_calls_saved', 0)}")
            print_info(f"Tokens Saved: {cost_opt.get('tokens_saved', 0)}")
            print_info(f"Lightweight Model Uses: {cost_opt.get('lightweight_model_uses', 0)}")
            print_info(f"Full Model Uses: {cost_opt.get('full_model_uses', 0)}")
            print_success(f"Total Savings: ${cost_opt.get('estimated_cost_savings_usd', 0):.4f}")
            
        else:
            print_error(f"Failed to get cost metrics: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {e}")
    
    # Test active pipelines
    print(f"\n{Colors.BOLD}Active Pipelines:{Colors.ENDC}")
    try:
        response = requests.get(
            f"{BASE_URL}/monitoring/active-pipelines",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            active = data.get("active_pipelines", [])
            
            print_info(f"Active Pipelines Count: {len(active)}")
            
            for pipeline in active[:3]:  # Show first 3
                print_info(f"  - {pipeline.get('pipeline_id')}: {pipeline.get('current_stage')}")
            
        else:
            print_error(f"Failed to get active pipelines: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {e}")


def test_notification_system(token):
    """Test notification system."""
    print_header("TESTING NOTIFICATION SYSTEM")
    
    # Get notification stats
    print(f"\n{Colors.BOLD}Notification Configuration:{Colors.ENDC}")
    try:
        response = requests.get(
            f"{BASE_URL}/notifications/stats",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            stats = response.json().get("notification_stats", {})
            
            smtp = "✓" if stats.get("smtp_configured") else "✗"
            webhook = "✓" if stats.get("webhook_configured") else "✗"
            slack = "✓" if stats.get("slack_configured") else "✗"
            
            print_info(f"SMTP Configured: {smtp}")
            print_info(f"Webhook Configured: {webhook}")
            print_info(f"Slack Configured: {slack}")
            print_info(f"Notifications Enabled: {stats.get('notifications_enabled', False)}")
            
        else:
            print_error(f"Failed to get notification stats: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {e}")
    
    # Test email notification
    print(f"\n{Colors.BOLD}Testing Email Notification:{Colors.ENDC}")
    try:
        response = requests.post(
            f"{BASE_URL}/notifications/test?notification_type=email",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Email test: {result.get('status')}")
            print_info(f"Message: {result.get('message')}")
        else:
            print_warning(f"Email test skipped or failed: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {e}")
    
    # Test webhook notification
    print(f"\n{Colors.BOLD}Testing Webhook Notification:{Colors.ENDC}")
    try:
        response = requests.post(
            f"{BASE_URL}/notifications/test?notification_type=webhook",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Webhook test: {result.get('status')}")
            print_info(f"Message: {result.get('message')}")
        else:
            print_warning(f"Webhook test skipped or failed: {response.status_code}")
            
    except Exception as e:
        print_error(f"Error: {e}")


def main():
    """Main test function."""
    print_header("FRAUD DETECTION PIPELINE - COMPREHENSIVE TEST")
    
    # 1. Authenticate
    token = get_auth_token()
    if not token:
        print_error("Cannot proceed without authentication")
        return
    
    # 2. Test health
    print_info("\nChecking system health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            health = response.json()
            if health.get("status") == "healthy":
                print_success("System is healthy")
            else:
                print_warning(f"System status: {health.get('status')}")
        else:
            print_error("Health check failed")
    except Exception as e:
        print_error(f"Health check error: {e}")
    
    # 3. Test pipeline processing
    results = test_pipeline_processing(token)
    
    # 4. Test monitoring
    test_monitoring_endpoints(token)
    
    # 5. Test notifications
    test_notification_system(token)
    
    # Final summary
    print_header("TEST SUMMARY")
    print_success(f"Processed {len(results)} test cases")
    print_info("Check the monitoring endpoints for detailed metrics")
    print_info("Review logs/external_events.log for notification logs")
    
    print(f"\n{Colors.OKGREEN}All tests completed!{Colors.ENDC}\n")


if __name__ == "__main__":
    main()
