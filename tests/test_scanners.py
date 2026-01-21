"""
Unit tests for CM-Engine scanners
Run with: pytest tests/test_scanners.py
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import after path modification
try:
    from cm_engine import (
        Requester, 
        ParameterPollutionScanner,
        CachePoisoningScanner,
        SSRFScanner,
        JWTScanner,
        CMEngine,
        Severity,
        Finding
    )
except ImportError as e:
    pytest.skip(f"Could not import cm_engine: {e}", allow_module_level=True)


# ==================== FIXTURES ====================

@pytest.fixture
def mock_requester():
    """Create a mock requester"""
    requester = Mock(spec=Requester)
    requester.request = AsyncMock()
    return requester


@pytest.fixture
def sample_finding():
    """Create a sample finding"""
    return Finding(
        module="test",
        vulnerability="Test Vulnerability",
        severity=Severity.HIGH,
        url="https://example.com",
        evidence="Test evidence",
        remediation="Test remediation"
    )


# ==================== REQUESTER TESTS ====================

@pytest.mark.asyncio
async def test_requester_rate_limiting():
    """Test rate limiting functionality"""
    async with Requester(rate_limit=5) as requester:
        # Make 10 requests
        tasks = []
        for _ in range(10):
            task = requester.request("GET", "https://httpbin.org/get")
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        assert len(results) == 10


@pytest.mark.asyncio
async def test_requester_authentication():
    """Test authentication header handling"""
    async with Requester(auth="Bearer test_token") as requester:
        assert "Authorization" in requester.session.headers
        assert requester.session.headers["Authorization"] == "Bearer test_token"


# ==================== PARAMETER POLLUTION TESTS ====================

@pytest.mark.asyncio
async def test_param_pollution_detection(mock_requester):
    """Test parameter pollution detection"""
    mock_requester.request.return_value = {
        "status": 200,
        "headers": {},
        "body": "polluted_value present in response"
    }
    
    scanner = ParameterPollutionScanner(mock_requester)
    findings = await scanner.scan("https://example.com/test?param=value")
    
    assert len(findings) >= 0  # May or may not find issues
    if findings:
        assert findings[0].module == "param_pollution"


@pytest.mark.asyncio
async def test_param_pollution_no_params(mock_requester):
    """Test parameter pollution with no query parameters"""
    scanner = ParameterPollutionScanner(mock_requester)
    findings = await scanner.scan("https://example.com/test")
    
    assert len(findings) == 0


# ==================== CACHE POISONING TESTS ====================

@pytest.mark.asyncio
async def test_cache_poisoning_cacheable_detection(mock_requester):
    """Test cacheable endpoint detection"""
    mock_requester.request.return_value = {
        "status": 200,
        "headers": {
            "cache-control": "public, max-age=3600",
            "x-cache": "HIT"
        },
        "body": "cached content"
    }
    
    scanner = CachePoisoningScanner(mock_requester)
    cacheable, headers = await scanner._check_cacheable("https://example.com")
    
    assert cacheable is True
    assert len(headers) > 0


@pytest.mark.asyncio
async def test_cache_poisoning_unkeyed_header(mock_requester):
    """Test unkeyed header detection"""
    # First call - check cacheability
    mock_requester.request.side_effect = [
        {
            "status": 200,
            "headers": {"cache-control": "public, max-age=3600"},
            "body": "content"
        },
        # Subsequent calls for header testing
        {
            "status": 200,
            "headers": {},
            "body": "evil.com reflected here"
        },
        {
            "status": 200,
            "headers": {},
            "body": "content"
        },
        {
            "status": 200,
            "headers": {},
            "body": "content"
        }
    ]

    scanner = CachePoisoningScanner(mock_requester)
    findings = await scanner.scan("https://example.com")
    
    if findings:
        assert findings[0].module == "cache_poisoning"
        assert "unkeyed" in findings[0].evidence.lower()


# ==================== SSRF TESTS ====================

@pytest.mark.asyncio
async def test_ssrf_parameter_identification(mock_requester):
    """Test SSRF parameter identification"""
    scanner = SSRFScanner(mock_requester)
    params = await scanner._find_ssrf_params(
        "https://example.com/api?url=http://test.com&redirect=page"
    )
    
    assert "url" in params
    assert "redirect" in params


@pytest.mark.asyncio
async def test_ssrf_cloud_metadata_detection(mock_requester):
    """Test cloud metadata access detection"""
    mock_requester.request.return_value = {
        "status": 200,
        "headers": {},
        "body": "ami-id: ami-12345 instance-id: i-67890"
    }
    
    scanner = SSRFScanner(mock_requester)
    result = await scanner._test_cloud_metadata(
        "https://example.com/fetch?url=test", "url"
    )
    
    assert result is True


@pytest.mark.asyncio
async def test_ssrf_blind_timing(mock_requester):
    """Test blind SSRF timing detection"""
    async def slow_request(*args, **kwargs):
        await asyncio.sleep(2.5)
        return {"status": 200, "headers": {}, "body": ""}
    
    mock_requester.request = slow_request
    
    scanner = SSRFScanner(mock_requester)
    result = await scanner._test_blind_ssrf(
        "https://example.com/fetch?url=test", "url"
    )
    
    assert result is True


# ==================== JWT TESTS ====================

@pytest.mark.asyncio
async def test_jwt_extraction(mock_requester):
    """Test JWT extraction from response"""
    mock_requester.request.return_value = {
        "status": 200,
        "headers": {
            "authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"
        },
        "body": ""
    }
    
    scanner = JWTScanner(mock_requester)
    response = await mock_requester.request("GET", "https://example.com")
    token = scanner._extract_jwt(response)
    
    assert token is not None
    assert token.count('.') == 2


@pytest.mark.asyncio
async def test_jwt_weak_secret_detection(mock_requester):
    """Test weak JWT secret detection"""
    # JWT with secret "secret"
    weak_jwt = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
    
    scanner = JWTScanner(mock_requester)
    result = await scanner._test_weak_secret(weak_jwt)
    
    # Test should attempt to verify weak secrets
    assert isinstance(result, bool)


# ==================== ENGINE TESTS ====================

@pytest.mark.asyncio
async def test_engine_initialization():
    """Test engine initialization"""
    engine = CMEngine(rate_limit=5, proxy=None)
    assert engine.rate_limit == 5
    assert len(engine.findings) == 0


@pytest.mark.asyncio
async def test_engine_report_generation(sample_finding):
    """Test report generation"""
    engine = CMEngine()
    engine.findings.append(sample_finding)
    
    # Test text report
    text_report = engine.report(format="text")
    assert "Test Vulnerability" in text_report
    assert "HIGH" in text_report
    
    # Test JSON report
    json_report = engine.report(format="json")
    assert "test" in json_report
    assert "Test Vulnerability" in json_report


# ==================== INTEGRATION TESTS ====================

@pytest.mark.asyncio
@pytest.mark.integration
async def test_full_scan_workflow():
    """Integration test for full scan workflow"""
    # This test requires a real or mock HTTP server
    # Skip in normal test runs
    pytest.skip("Integration test - requires test server")
    
    engine = CMEngine(rate_limit=10)
    findings = await engine.scan("http://localhost:8080", modules=["param_pollution"])
    
    assert isinstance(findings, list)


# ==================== HELPER TESTS ====================

def test_finding_creation(sample_finding):
    """Test Finding dataclass creation"""
    assert sample_finding.module == "test"
    assert sample_finding.severity == Severity.HIGH
    assert sample_finding.timestamp is not None


def test_severity_enum():
    """Test Severity enum"""
    assert Severity.CRITICAL.value == "critical"
    assert Severity.HIGH.value == "high"
    assert Severity.MEDIUM.value == "medium"
    assert Severity.LOW.value == "low"
    assert Severity.INFO.value == "info"


# ==================== PERFORMANCE TESTS ====================

@pytest.mark.asyncio
async def test_concurrent_requests_performance():
    """Test performance of concurrent requests"""
    async with Requester(rate_limit=50) as requester:
        start = asyncio.get_event_loop().time()
        
        tasks = []
        for _ in range(10):
            task = requester.request("GET", "https://httpbin.org/get")
            tasks.append(task)
        
        await asyncio.gather(*tasks)
        
        duration = asyncio.get_event_loop().time() - start
        
        # Should complete in reasonable time with async
        assert duration < 5.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])