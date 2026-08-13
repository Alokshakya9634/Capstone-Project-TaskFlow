import sys
from Backend.algorithm import (
    insertion_sort, binary_search, linear_search,
    insertion_sort_count, binary_search_count, linear_search_count
)

def run_checks():
    passed = True

    # Case 1: insertion_sort on empty list
    empty_list = []
    insertion_sort(empty_list, "key")
    if empty_list == []:
        print("PASS: insertion_sort on empty list")
    else:
        print(f"FAIL: insertion_sort on empty list — expected [], got {empty_list}")

    # Case 2: insertion_sort on single-element list
    single = [{"a": 1}]
    insertion_sort(single, "a")
    if single == [{"a": 1}]:
        print("PASS: insertion_sort on single-element list")
    else:
        print(f"FAIL: insertion_sort on single-element list — expected [{ {'a': 1} }], got {single}")

    # Case 3: binary_search first, middle, last
    sorted_data = [{"k": 10}, {"k": 20}, {"k": 30}, {"k": 40}, {"k": 50}]
    idx_first = binary_search(sorted_data, 10, "k")
    idx_mid = binary_search(sorted_data, 30, "k")
    idx_last = binary_search(sorted_data, 50, "k")
    if idx_first == 0 and idx_mid == 2 and idx_last == 4:
        print("PASS: binary_search boundary locations (first, middle, last)")
    else:
        print(f"FAIL: binary_search boundaries — got first={idx_first}, mid={idx_mid}, last={idx_last}")

    # Case 4: binary_search absent value
    idx_absent = binary_search(sorted_data, 99, "k")
    if idx_absent == -1:
        print("PASS: binary_search absent target returns -1")
    else:
        print(f"FAIL: binary_search absent target — expected -1, got {idx_absent}")

    # Case 5: insertion_sort_count mutates and returns int > 0
    unsorted = [{"k": 3}, {"k": 1}, {"k": 2}]
    comps = insertion_sort_count(unsorted, "k")
    if unsorted == [{"k": 1}, {"k": 2}, {"k": 3}] and type(comps) == int and comps > 0:
        print("PASS: insertion_sort_count correctness and int return type")
    else:
        print(f"FAIL: insertion_sort_count — sorted={unsorted}, comps={comps}")

    # Case 6: binary_search_count present value
    bin_dict = binary_search_count(sorted_data, 30, "k")
    if bin_dict["index"] == 2 and type(bin_dict["comparison_count"]) == int and bin_dict["comparison_count"] > 0:
        print("PASS: binary_search_count structure and count validity")
    else:
        print(f"FAIL: binary_search_count — got {bin_dict}")

    # Case 7: linear_search_count absent value
    lin_dict = linear_search_count(sorted_data, 99, "k")
    if lin_dict["index"] == -1 and lin_dict["comparison_count"] == len(sorted_data):
        print("PASS: linear_search_count absent value comparisons equal length")
    else:
        print(f"FAIL: linear_search_count — got {lin_dict}")

if __name__ == "__main__":
    run_checks()