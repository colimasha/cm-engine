"""
Output parsers for different tool formats
Converts tool outputs to standardized formats
"""

import json
import csv
import logging
from typing import Any, Dict, List
from io import StringIO

logger = logging.getLogger(__name__)


def parse_json_output(output: str, tool_name: str = "tool") -> Dict[str, Any]:
    """Parse JSON output from a tool"""
    try:
        return json.loads(output)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON from {tool_name}: {e}")
        return {"error": f"Invalid JSON from {tool_name}"}


def parse_csv_output(output: str, tool_name: str = "tool") -> List[Dict[str, Any]]:
    """Parse CSV output from a tool"""
    try:
        reader = csv.DictReader(StringIO(output))
        return list(reader) if reader else []
    except Exception as e:
        logger.error(f"Failed to parse CSV from {tool_name}: {e}")
        return []


def parse_newline_output(output: str) -> List[str]:
    """Parse newline-separated output (one result per line)"""
    return [line.strip() for line in output.strip().split('\n') if line.strip()]


def merge_results(
    results: List[Dict[str, Any]], dedup_key: str = None
) -> List[Dict[str, Any]]:
    """
    Merge results from multiple tools
    
    Args:
        results: List of result dicts from different tools
        dedup_key: Key to deduplicate on (e.g., 'url', 'email')
        
    Returns:
        Deduplicated merged results
    """
    if not dedup_key:
        return results

    seen = set()
    merged = []
    
    for result in results:
        key_value = result.get(dedup_key)
        if key_value and key_value not in seen:
            seen.add(key_value)
            merged.append(result)
        elif not key_value:
            merged.append(result)

    return merged
