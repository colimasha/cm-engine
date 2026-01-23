"""
Business logic vulnerability testing
Custom tests for workflow, pricing, and authorization flaws
"""

import logging
from typing import Dict, Any, List
import httpx

logger = logging.getLogger(__name__)


class BusinessLogicTester:
    """Tests for business logic vulnerabilities"""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.Client()
        self.results = []

    def test_price_manipulation(self, product_endpoint: str, price_param: str = "price") -> Dict[str, Any]:
        """
        Test for price manipulation vulnerabilities
        
        Args:
            product_endpoint: Endpoint for product purchase
            price_param: Parameter name for price
            
        Returns:
            Test results
        """
        logger.info(f"Testing price manipulation: {product_endpoint}")

        test_result = {
            "test": "Price Manipulation",
            "endpoint": product_endpoint,
            "vulnerable": False,
            "details": [],
        }

        try:
            # Test payloads
            payloads = {
                "negative_price": {price_param: "-100"},
                "zero_price": {price_param: "0"},
                "decimal_bypass": {price_param: "0.01"},
                "string_price": {price_param: "abc"},
                "null_price": {price_param: None},
            }

            for payload_type, params in payloads.items():
                try:
                    response = self.client.post(
                        f"{self.base_url}{product_endpoint}",
                        json=params,
                        follow_redirects=True,
                    )

                    if response.status_code == 200:
                        test_result["vulnerable"] = True
                        test_result["details"].append(
                            {
                                "payload": payload_type,
                                "status": response.status_code,
                                "description": f"System accepted {payload_type}",
                            }
                        )

                except Exception as e:
                    logger.debug(f"Payload {payload_type} error: {e}")

        except Exception as e:
            logger.error(f"Error testing price manipulation: {e}")
            test_result["error"] = str(e)

        return test_result

    def test_workflow_bypass(self, workflow_steps: List[str]) -> Dict[str, Any]:
        """
        Test for workflow bypass vulnerabilities
        
        Args:
            workflow_steps: List of endpoints in workflow order
            
        Returns:
            Bypass vulnerabilities
        """
        logger.info("Testing workflow bypass")

        test_result = {
            "test": "Workflow Bypass",
            "workflow": workflow_steps,
            "vulnerable": False,
            "bypass_paths": [],
        }

        try:
            # Test skipping steps
            for i, step in enumerate(workflow_steps):
                # Try accessing step i without completing steps 0 to i-1
                try:
                    response = self.client.get(
                        f"{self.base_url}{step}", follow_redirects=True
                    )

                    if response.status_code == 200:
                        test_result["vulnerable"] = True
                        test_result["bypass_paths"].append(
                            {
                                "skipped_steps": workflow_steps[:i],
                                "accessed_step": step,
                                "description": f"Can access step {i} without completing previous steps",
                            }
                        )

                except Exception as e:
                    logger.debug(f"Error testing step {i}: {e}")

        except Exception as e:
            logger.error(f"Error testing workflow: {e}")
            test_result["error"] = str(e)

        return test_result

    def test_idor(self, endpoint_template: str, id_param: str = "id", id_range: tuple = (1, 100)) -> Dict[str, Any]:
        """
        Test for Insecure Direct Object Reference
        
        Args:
            endpoint_template: Endpoint with {id} placeholder
            id_param: Parameter name for ID
            id_range: Tuple of (start, end) for ID iteration
            
        Returns:
            IDOR findings
        """
        logger.info(f"Testing IDOR: {endpoint_template}")

        test_result = {
            "test": "Insecure Direct Object Reference (IDOR)",
            "endpoint": endpoint_template,
            "vulnerable": False,
            "accessed_ids": [],
        }

        try:
            start, end = id_range
            for test_id in range(start, min(end, start + 20)):  # Limit to 20 tests
                try:
                    endpoint = endpoint_template.replace("{id}", str(test_id))
                    response = self.client.get(f"{self.base_url}{endpoint}")

                    if response.status_code == 200:
                        test_result["vulnerable"] = True
                        test_result["accessed_ids"].append(
                            {
                                "id": test_id,
                                "status": response.status_code,
                                "content_length": len(response.text),
                            }
                        )

                except Exception as e:
                    logger.debug(f"Error testing ID {test_id}: {e}")

        except Exception as e:
            logger.error(f"Error testing IDOR: {e}")
            test_result["error"] = str(e)

        return test_result

    def run_all_tests(self) -> Dict[str, Any]:
        """
        Run all business logic tests
        
        Returns:
            Summary of all test results
        """
        logger.info("Running comprehensive business logic tests")

        all_results = {
            "target": self.base_url,
            "tests": [],
        }

        # These are templates - customize for your target
        # Example endpoints to test
        test_configs = [
            {
                "test": "price_manipulation",
                "endpoint": "/api/purchase",
                "price_param": "price",
            },
            {
                "test": "idor",
                "endpoint": "/api/users/{id}/profile",
                "id_param": "id",
            },
        ]

        for config in test_configs:
            if config["test"] == "price_manipulation":
                result = self.test_price_manipulation(
                    config["endpoint"], config.get("price_param", "price")
                )
            elif config["test"] == "idor":
                result = self.test_idor(config["endpoint"])

            all_results["tests"].append(result)

        return all_results
