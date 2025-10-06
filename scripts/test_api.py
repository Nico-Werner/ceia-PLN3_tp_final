#!/usr/bin/env python3
"""
Test script for the Fraud Detection Agent API.
"""
import requests
import json
import time
from typing import Dict, Any

# API Configuration
BASE_URL = "http://localhost:8000"
USERNAME = "analyst"
PASSWORD = "analyst123"

class APITester:
    """Test client for the Fraud Detection API."""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token = None
        self.session = requests.Session()
    
    def login(self, username: str, password: str) -> bool:
        """Login and get access token."""
        try:
            response = self.session.post(
                f"{self.base_url}/auth/login",
                data={"username": username, "password": password}
            )
            
            if response.status_code == 200:
                token_data = response.json()
                self.token = token_data["access_token"]
                self.session.headers.update({
                    "Authorization": f"Bearer {self.token}"
                })
                print(f"✅ Login successful for user: {username}")
                return True
            else:
                print(f"❌ Login failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def test_health_check(self) -> bool:
        """Test health check endpoint."""
        try:
            response = self.session.get(f"{self.base_url}/health")
            
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ Health check passed: {health_data['overall_health']}")
                return True
            else:
                print(f"❌ Health check failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False
    
    def test_transaction_analysis(self, transaction_data: Dict[str, Any]) -> bool:
        """Test transaction analysis endpoint."""
        try:
            payload = {
                "transaction_data": transaction_data,
                "include_vision_analysis": False
            }
            
            response = self.session.post(
                f"{self.base_url}/analyze/transaction",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = result["analysis_result"]
                print(f"✅ Transaction analysis completed:")
                print(f"   Transaction ID: {analysis['transaction_id']}")
                print(f"   Risk Level: {analysis['risk_level']}")
                print(f"   Recommendations: {', '.join(analysis['recommendations'])}")
                return True
            else:
                print(f"❌ Transaction analysis failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Transaction analysis error: {e}")
            return False
    
    def test_analysis_verification(self, analysis_data: Dict[str, Any]) -> bool:
        """Test analysis verification endpoint."""
        try:
            payload = {
                "analysis_data": analysis_data,
                "additional_context": "Verificación adicional requerida"
            }
            
            response = self.session.post(
                f"{self.base_url}/verify/analysis",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                verification = result["verification_result"]
                print(f"✅ Analysis verification completed:")
                print(f"   Decision: {verification['decision']}")
                print(f"   Accuracy Score: {verification['accuracy_score']}/10")
                print(f"   Completeness Score: {verification['completeness_score']}/10")
                return True
            else:
                print(f"❌ Analysis verification failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Analysis verification error: {e}")
            return False
    
    def test_document_search(self, query: str) -> bool:
        """Test document search endpoint."""
        try:
            params = {
                "query": query,
                "document_type": "fraud_pattern",
                "top_k": 3
            }
            
            response = self.session.get(
                f"{self.base_url}/documents/search",
                params=params
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Document search completed:")
                print(f"   Query: {result['query']}")
                print(f"   Results found: {result['total_results']}")
                for i, doc in enumerate(result['results'][:2]):
                    print(f"   Result {i+1}: {doc['content'][:100]}...")
                return True
            else:
                print(f"❌ Document search failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Document search error: {e}")
            return False
    
    def test_agents_status(self) -> bool:
        """Test agents status endpoint."""
        try:
            response = self.session.get(f"{self.base_url}/agents/status")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Agents status retrieved:")
                for agent in result['agents']:
                    print(f"   {agent['name']}: {agent['status']}")
                return True
            else:
                print(f"❌ Agents status failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Agents status error: {e}")
            return False
    
    def test_system_info(self) -> bool:
        """Test system info endpoint."""
        try:
            response = self.session.get(f"{self.base_url}/system/info")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ System info retrieved:")
                print(f"   Application: {result['application']['name']} v{result['application']['version']}")
                print(f"   Initialized: {result['application']['initialized']}")
                return True
            else:
                print(f"❌ System info failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ System info error: {e}")
            return False
    
    def test_llm_connection(self) -> bool:
        """Test LLM connection endpoint."""
        try:
            response = self.session.get(f"{self.base_url}/system/test-llm")
            
            if response.status_code == 200:
                result = response.json()
                llm_test = result["llm_test"]
                print(f"✅ LLM connection test completed:")
                print(f"   Status: {llm_test['status']}")
                if llm_test['status'] == 'success':
                    print(f"   Response: {llm_test['response'][:100]}...")
                else:
                    print(f"   Error: {llm_test['message']}")
                return True
            else:
                print(f"❌ LLM connection test failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ LLM connection test error: {e}")
            return False
    
    def run_comprehensive_test(self):
        """Run comprehensive API tests."""
        print("🚀 Starting comprehensive API tests...")
        print("=" * 50)
        
        # Test 1: Login
        print("\n1. Testing authentication...")
        if not self.login(USERNAME, PASSWORD):
            print("❌ Cannot proceed without authentication")
            return False
        
        # Test 2: Health check
        print("\n2. Testing health check...")
        if not self.test_health_check():
            print("❌ Health check failed, application may not be ready")
            return False
        
        # Test 3: System info
        print("\n3. Testing system info...")
        self.test_system_info()
        
        # Test 4: LLM connection test
        print("\n4. Testing LLM connection...")
        self.test_llm_connection()
        
        # Test 5: Agents status
        print("\n5. Testing agents status...")
        self.test_agents_status()
        
        # Test 5: Document search
        print("\n5. Testing document search...")
        self.test_document_search("transacciones de alto monto")
        
        # Test 6: Transaction analysis
        print("\n6. Testing transaction analysis...")
        sample_transaction = {
            "id": "TEST_001",
            "amount": 25000.00,
            "merchant": "Casino Online",
            "location": "International",
            "time": "03:15",
            "user_id": "TEST_USER",
            "user_behavior": "Primera transacción con este comercio"
        }
        
        if self.test_transaction_analysis(sample_transaction):
            # Test 7: Analysis verification
            print("\n7. Testing analysis verification...")
            sample_analysis = {
                "transaction_id": "TEST_001",
                "analysis": "Transacción de alto monto en horario inusual con comercio de alto riesgo",
                "risk_level": "ALTO",
                "recommendations": ["Verificar identidad", "Bloquear temporalmente"]
            }
            self.test_analysis_verification(sample_analysis)
        
        print("\n" + "=" * 50)
        print("✅ Comprehensive API tests completed!")
        return True

def main():
    """Main test function."""
    print("Fraud Detection Agent API Tester")
    print("=" * 50)
    
    # Wait for application to start
    print("⏳ Waiting for application to start...")
    time.sleep(5)
    
    # Run tests
    tester = APITester()
    tester.run_comprehensive_test()

if __name__ == "__main__":
    main()
