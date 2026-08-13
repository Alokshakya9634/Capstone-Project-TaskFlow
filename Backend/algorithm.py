from typing import List, Dict, Any, Optional

def insertion_sort(records: List[Dict[str, Any]], key: str) -> None:
    """Sorts a list of dictionaries in place by record[key]."""
    for i in range(1, len(records)):
        current = records[i]
        j = i - 1
        while j >= 0 and records[j][key] > current[key]:
            records[j + 1] = records[j]
            j -= 1
        records[j + 1] = current

def binary_search(sorted_records: List[Dict[str, Any]], target_value: Any, key: str) -> int:
    """Returns index of matching record in sorted_records, or -1 if absent."""
    low = 0
    high = len(sorted_records) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_records[mid][key]
        if mid_val == target_value:
            return mid
        elif mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1
    return -1

def linear_search(records: List[Dict[str, Any]], target_value: Any, key: str) -> int:
    """Returns index of first matching record, or -1 if absent."""
    for i, record in enumerate(records):
        if record[key] == target_value:
            return i
    return -1

# Benchmark Wrapper Functions
def insertion_sort_count(records: List[Dict[str, Any]], key: str) -> int:
    """Sorts records in place and returns the total comparison count."""
    comparisons = 0
    for i in range(1, len(records)):
        current = records[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if records[j][key] > current[key]:
                records[j + 1] = records[j]
                j -= 1
            else:
                break
        records[j + 1] = current
    return comparisons

def binary_search_count(sorted_records: List[Dict[str, Any]], target_value: Any, key: str) -> Dict[str, Any]:
    """Returns {'index': int, 'comparison_count': int}."""
    comparisons = 0
    low = 0
    high = len(sorted_records) - 1
    found_idx = -1

    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_records[mid][key]
        comparisons += 1
        if mid_val == target_value:
            found_idx = mid
            break
        elif mid_val < target_value:
            low = mid + 1
        else:
            high = mid - 1

    return {"index": found_idx, "comparison_count": comparisons}

def linear_search_count(records: List[Dict[str, Any]], target_value: Any, key: str) -> Dict[str, Any]:
    """Returns {'index': int, 'comparison_count': int}."""
    comparisons = 0
    found_idx = -1

    for i, record in enumerate(records):
        comparisons += 1
        if record[key] == target_value:
            found_idx = i
            break

    return {"index": found_idx, "comparison_count": comparisons}