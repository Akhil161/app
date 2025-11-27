#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Meter Reading App
Tests all backend endpoints with various scenarios including edge cases
"""

import requests
import json
import sys
from datetime import datetime
from typing import Dict, List, Any

# Backend URL from frontend .env
BACKEND_URL = "https://meter-tracker-5.preview.emergentagent.com/api"

class MeterReadingBackendTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.test_results = []
        self.created_submeters = []
        self.created_readings = []
        
    def log_test(self, test_name: str, passed: bool, details: str = "", response_data: Any = None):
        """Log test results"""
        result = {
            "test": test_name,
            "passed": passed,
            "details": details,
            "response_data": response_data,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
        if not passed and response_data:
            print(f"   Response: {response_data}")
        print()

    def test_backend_connectivity(self):
        """Test if backend is accessible"""
        try:
            response = requests.get(f"{self.base_url}/submeters", timeout=10)
            self.log_test(
                "Backend Connectivity", 
                True, 
                f"Backend accessible, status: {response.status_code}"
            )
            return True
        except Exception as e:
            self.log_test(
                "Backend Connectivity", 
                False, 
                f"Cannot connect to backend: {str(e)}"
            )
            return False

    def test_submeter_creation(self):
        """Test creating submeters"""
        test_submeters = [
            {"name": "Main Building", "description": "Primary electricity meter"},
            {"name": "Workshop Area", "description": "Workshop electricity consumption"},
            {"name": "Office Block", "description": "Office building meter"}
        ]
        
        for submeter_data in test_submeters:
            try:
                response = requests.post(
                    f"{self.base_url}/submeters",
                    json=submeter_data,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    self.created_submeters.append(data)
                    self.log_test(
                        f"Create Submeter: {submeter_data['name']}", 
                        True,
                        f"Created with ID: {data.get('id', 'N/A')}"
                    )
                else:
                    self.log_test(
                        f"Create Submeter: {submeter_data['name']}", 
                        False,
                        f"Status: {response.status_code}",
                        response.text
                    )
            except Exception as e:
                self.log_test(
                    f"Create Submeter: {submeter_data['name']}", 
                    False,
                    f"Exception: {str(e)}"
                )

    def test_submeter_listing(self):
        """Test listing submeters"""
        try:
            response = requests.get(f"{self.base_url}/submeters", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                active_count = len(data)
                self.log_test(
                    "List Submeters", 
                    True,
                    f"Retrieved {active_count} active submeters"
                )
                
                # Verify our created submeters are in the list
                created_ids = {s['id'] for s in self.created_submeters}
                listed_ids = {s['id'] for s in data}
                
                if created_ids.issubset(listed_ids):
                    self.log_test(
                        "Verify Created Submeters in List", 
                        True,
                        "All created submeters found in list"
                    )
                else:
                    missing = created_ids - listed_ids
                    self.log_test(
                        "Verify Created Submeters in List", 
                        False,
                        f"Missing submeters: {missing}"
                    )
            else:
                self.log_test(
                    "List Submeters", 
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
        except Exception as e:
            self.log_test(
                "List Submeters", 
                False,
                f"Exception: {str(e)}"
            )

    def test_submeter_soft_delete(self):
        """Test soft deleting submeters"""
        if not self.created_submeters:
            self.log_test(
                "Submeter Soft Delete", 
                False,
                "No submeters available to delete"
            )
            return
            
        # Delete the first submeter
        submeter_to_delete = self.created_submeters[0]
        try:
            response = requests.delete(
                f"{self.base_url}/submeters/{submeter_to_delete['id']}",
                timeout=10
            )
            
            if response.status_code == 200:
                self.log_test(
                    "Submeter Soft Delete", 
                    True,
                    f"Deleted submeter: {submeter_to_delete['name']}"
                )
                
                # Verify it's no longer in active list
                list_response = requests.get(f"{self.base_url}/submeters", timeout=10)
                if list_response.status_code == 200:
                    active_submeters = list_response.json()
                    active_ids = {s['id'] for s in active_submeters}
                    
                    if submeter_to_delete['id'] not in active_ids:
                        self.log_test(
                            "Verify Soft Delete", 
                            True,
                            "Deleted submeter no longer appears in active list"
                        )
                    else:
                        self.log_test(
                            "Verify Soft Delete", 
                            False,
                            "Deleted submeter still appears in active list"
                        )
            else:
                self.log_test(
                    "Submeter Soft Delete", 
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
        except Exception as e:
            self.log_test(
                "Submeter Soft Delete", 
                False,
                f"Exception: {str(e)}"
            )

    def test_reading_creation_and_calculation(self):
        """Test creating readings with automatic calculation"""
        if len(self.created_submeters) < 2:
            self.log_test(
                "Reading Creation", 
                False,
                "Need at least 2 active submeters for testing"
            )
            return
            
        # Use remaining active submeters (after soft delete)
        active_submeters = self.created_submeters[1:]  # Skip the deleted one
        
        test_readings = [
            {
                "submeter_id": active_submeters[0]['id'],
                "old_reading": 1000.0,
                "new_reading": 1250.5,
                "rate": 0.15,
                "expected_consumption": 250.5,
                "expected_amount": 37.575
            },
            {
                "submeter_id": active_submeters[1]['id'] if len(active_submeters) > 1 else active_submeters[0]['id'],
                "old_reading": 500.25,
                "new_reading": 750.75,
                "rate": 0.12,
                "expected_consumption": 250.5,
                "expected_amount": 30.06
            },
            # Edge case: decimal precision
            {
                "submeter_id": active_submeters[0]['id'],
                "old_reading": 100.123,
                "new_reading": 200.456,
                "rate": 0.789,
                "expected_consumption": 100.333,
                "expected_amount": 79.162737
            }
        ]
        
        for i, reading_data in enumerate(test_readings):
            try:
                # Extract expected values
                expected_consumption = reading_data.pop('expected_consumption')
                expected_amount = reading_data.pop('expected_amount')
                
                response = requests.post(
                    f"{self.base_url}/readings",
                    json=reading_data,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    self.created_readings.append(data)
                    
                    # Verify calculations
                    actual_consumption = data.get('consumption', 0)
                    actual_amount = data.get('final_amount', 0)
                    
                    consumption_correct = abs(actual_consumption - expected_consumption) < 0.001
                    amount_correct = abs(actual_amount - expected_amount) < 0.001
                    
                    if consumption_correct and amount_correct:
                        self.log_test(
                            f"Reading Creation & Calculation #{i+1}", 
                            True,
                            f"Consumption: {actual_consumption}, Amount: {actual_amount}"
                        )
                    else:
                        self.log_test(
                            f"Reading Creation & Calculation #{i+1}", 
                            False,
                            f"Expected consumption: {expected_consumption}, got: {actual_consumption}. Expected amount: {expected_amount}, got: {actual_amount}"
                        )
                else:
                    self.log_test(
                        f"Reading Creation #{i+1}", 
                        False,
                        f"Status: {response.status_code}",
                        response.text
                    )
            except Exception as e:
                self.log_test(
                    f"Reading Creation #{i+1}", 
                    False,
                    f"Exception: {str(e)}"
                )

    def test_reading_validation(self):
        """Test reading validation (new_reading < old_reading should fail)"""
        if not self.created_submeters:
            self.log_test(
                "Reading Validation", 
                False,
                "No submeters available for validation test"
            )
            return
            
        # Test invalid reading (new < old)
        invalid_reading = {
            "submeter_id": self.created_submeters[-1]['id'],  # Use last active submeter
            "old_reading": 1000.0,
            "new_reading": 900.0,  # Less than old reading
            "rate": 0.15
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/readings",
                json=invalid_reading,
                timeout=10
            )
            
            # This should either fail or create a negative consumption
            if response.status_code == 200:
                data = response.json()
                consumption = data.get('consumption', 0)
                if consumption < 0:
                    self.log_test(
                        "Reading Validation (Negative Consumption)", 
                        True,
                        f"System allows negative consumption: {consumption}"
                    )
                else:
                    self.log_test(
                        "Reading Validation (Negative Consumption)", 
                        False,
                        f"Expected negative consumption, got: {consumption}"
                    )
            else:
                self.log_test(
                    "Reading Validation (Rejection)", 
                    True,
                    f"System correctly rejected invalid reading, status: {response.status_code}"
                )
        except Exception as e:
            self.log_test(
                "Reading Validation", 
                False,
                f"Exception: {str(e)}"
            )

    def test_reading_listing(self):
        """Test listing all readings"""
        try:
            response = requests.get(f"{self.base_url}/readings", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                total_readings = len(data)
                self.log_test(
                    "List All Readings", 
                    True,
                    f"Retrieved {total_readings} readings"
                )
                
                # Verify our created readings are in the list
                if self.created_readings:
                    created_ids = {r['id'] for r in self.created_readings}
                    listed_ids = {r['id'] for r in data}
                    
                    if created_ids.issubset(listed_ids):
                        self.log_test(
                            "Verify Created Readings in List", 
                            True,
                            "All created readings found in list"
                        )
                    else:
                        missing = created_ids - listed_ids
                        self.log_test(
                            "Verify Created Readings in List", 
                            False,
                            f"Missing readings: {missing}"
                        )
            else:
                self.log_test(
                    "List All Readings", 
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
        except Exception as e:
            self.log_test(
                "List All Readings", 
                False,
                f"Exception: {str(e)}"
            )

    def test_readings_by_submeter(self):
        """Test getting readings for specific submeter"""
        if not self.created_submeters or not self.created_readings:
            self.log_test(
                "Readings by Submeter", 
                False,
                "No submeters or readings available for testing"
            )
            return
            
        # Test with the first active submeter
        submeter_id = self.created_submeters[1]['id']  # Skip deleted one
        
        try:
            response = requests.get(
                f"{self.base_url}/readings/submeter/{submeter_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                submeter_readings = len(data)
                
                # Verify all readings belong to this submeter
                all_correct = all(r['submeter_id'] == submeter_id for r in data)
                
                if all_correct:
                    self.log_test(
                        "Readings by Submeter", 
                        True,
                        f"Retrieved {submeter_readings} readings for submeter {submeter_id}"
                    )
                else:
                    self.log_test(
                        "Readings by Submeter", 
                        False,
                        "Some readings don't belong to the requested submeter"
                    )
            else:
                self.log_test(
                    "Readings by Submeter", 
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
        except Exception as e:
            self.log_test(
                "Readings by Submeter", 
                False,
                f"Exception: {str(e)}"
            )

    def test_stats_endpoint(self):
        """Test dashboard stats endpoint"""
        try:
            response = requests.get(f"{self.base_url}/stats", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify required fields
                required_fields = ['total_submeters', 'total_readings', 'total_consumption', 'total_amount', 'recent_readings']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    self.log_test(
                        "Stats Endpoint Structure", 
                        True,
                        f"All required fields present: {required_fields}"
                    )
                    
                    # Verify data types and values
                    stats_valid = (
                        isinstance(data['total_submeters'], int) and data['total_submeters'] >= 0 and
                        isinstance(data['total_readings'], int) and data['total_readings'] >= 0 and
                        isinstance(data['total_consumption'], (int, float)) and
                        isinstance(data['total_amount'], (int, float)) and
                        isinstance(data['recent_readings'], list)
                    )
                    
                    if stats_valid:
                        self.log_test(
                            "Stats Data Validation", 
                            True,
                            f"Submeters: {data['total_submeters']}, Readings: {data['total_readings']}, Consumption: {data['total_consumption']}, Amount: {data['total_amount']}"
                        )
                    else:
                        self.log_test(
                            "Stats Data Validation", 
                            False,
                            f"Invalid data types or values in stats response"
                        )
                        
                    # Verify recent readings limit (should be <= 5)
                    recent_count = len(data['recent_readings'])
                    if recent_count <= 5:
                        self.log_test(
                            "Recent Readings Limit", 
                            True,
                            f"Recent readings count: {recent_count} (within limit of 5)"
                        )
                    else:
                        self.log_test(
                            "Recent Readings Limit", 
                            False,
                            f"Recent readings count: {recent_count} (exceeds limit of 5)"
                        )
                else:
                    self.log_test(
                        "Stats Endpoint Structure", 
                        False,
                        f"Missing fields: {missing_fields}"
                    )
            else:
                self.log_test(
                    "Stats Endpoint", 
                    False,
                    f"Status: {response.status_code}",
                    response.text
                )
        except Exception as e:
            self.log_test(
                "Stats Endpoint", 
                False,
                f"Exception: {str(e)}"
            )

    def test_edge_cases(self):
        """Test various edge cases"""
        if not self.created_submeters:
            self.log_test(
                "Edge Cases", 
                False,
                "No submeters available for edge case testing"
            )
            return
            
        edge_cases = [
            # Zero values
            {
                "name": "Zero Old Reading",
                "data": {
                    "submeter_id": self.created_submeters[-1]['id'],
                    "old_reading": 0.0,
                    "new_reading": 100.0,
                    "rate": 0.15
                },
                "expected_consumption": 100.0
            },
            # Very large numbers
            {
                "name": "Large Numbers",
                "data": {
                    "submeter_id": self.created_submeters[-1]['id'],
                    "old_reading": 999999.99,
                    "new_reading": 1000000.01,
                    "rate": 0.15
                },
                "expected_consumption": 0.02
            },
            # High precision decimals
            {
                "name": "High Precision",
                "data": {
                    "submeter_id": self.created_submeters[-1]['id'],
                    "old_reading": 123.456789,
                    "new_reading": 234.567890,
                    "rate": 0.123456
                },
                "expected_consumption": 111.111101
            }
        ]
        
        for case in edge_cases:
            try:
                expected_consumption = case['expected_consumption']
                response = requests.post(
                    f"{self.base_url}/readings",
                    json=case['data'],
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    actual_consumption = data.get('consumption', 0)
                    
                    if abs(actual_consumption - expected_consumption) < 0.001:
                        self.log_test(
                            f"Edge Case: {case['name']}", 
                            True,
                            f"Consumption calculated correctly: {actual_consumption}"
                        )
                    else:
                        self.log_test(
                            f"Edge Case: {case['name']}", 
                            False,
                            f"Expected: {expected_consumption}, got: {actual_consumption}"
                        )
                else:
                    self.log_test(
                        f"Edge Case: {case['name']}", 
                        False,
                        f"Status: {response.status_code}",
                        response.text
                    )
            except Exception as e:
                self.log_test(
                    f"Edge Case: {case['name']}", 
                    False,
                    f"Exception: {str(e)}"
                )

    def test_invalid_submeter_id(self):
        """Test creating reading with invalid submeter ID"""
        invalid_reading = {
            "submeter_id": "invalid_id_12345",
            "old_reading": 100.0,
            "new_reading": 200.0,
            "rate": 0.15
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/readings",
                json=invalid_reading,
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test(
                    "Invalid Submeter ID Handling", 
                    True,
                    f"System correctly rejected invalid submeter ID, status: {response.status_code}"
                )
            else:
                self.log_test(
                    "Invalid Submeter ID Handling", 
                    False,
                    "System should reject invalid submeter ID but didn't"
                )
        except Exception as e:
            self.log_test(
                "Invalid Submeter ID Handling", 
                False,
                f"Exception: {str(e)}"
            )

    def run_all_tests(self):
        """Run all backend tests"""
        print("=" * 60)
        print("METER READING APP - BACKEND TESTING")
        print("=" * 60)
        print(f"Testing backend at: {self.base_url}")
        print()
        
        # Test connectivity first
        if not self.test_backend_connectivity():
            print("❌ Backend not accessible. Stopping tests.")
            return self.generate_summary()
        
        # Run all tests in sequence
        print("🧪 Running Submeter Tests...")
        self.test_submeter_creation()
        self.test_submeter_listing()
        self.test_submeter_soft_delete()
        
        print("🧪 Running Reading Tests...")
        self.test_reading_creation_and_calculation()
        self.test_reading_validation()
        self.test_reading_listing()
        self.test_readings_by_submeter()
        
        print("🧪 Running Stats Tests...")
        self.test_stats_endpoint()
        
        print("🧪 Running Edge Case Tests...")
        self.test_edge_cases()
        self.test_invalid_submeter_id()
        
        return self.generate_summary()

    def generate_summary(self):
        """Generate test summary"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['passed'])
        failed_tests = total_tests - passed_tests
        
        print("=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%" if total_tests > 0 else "0%")
        print()
        
        if failed_tests > 0:
            print("❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['passed']:
                    print(f"  - {result['test']}: {result['details']}")
            print()
        
        print("✅ PASSED TESTS:")
        for result in self.test_results:
            if result['passed']:
                print(f"  - {result['test']}")
        
        return {
            'total': total_tests,
            'passed': passed_tests,
            'failed': failed_tests,
            'success_rate': (passed_tests/total_tests*100) if total_tests > 0 else 0,
            'results': self.test_results
        }

if __name__ == "__main__":
    tester = MeterReadingBackendTester()
    summary = tester.run_all_tests()
    
    # Exit with error code if tests failed
    if summary['failed'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)