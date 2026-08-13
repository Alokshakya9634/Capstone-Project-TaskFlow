import sys
from Backend.database import SessionLocal, engine, Base
from Backend.models import User, Project, Task
from Backend.algorithm import insertion_sort_count, binary_search_count, linear_search_count

def run_benchmarks():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Clear existing tasks
    db.query(Task).delete()
    db.query(Project).delete()
    db.query(User).delete()

    user = User(name="Benchmarker", email="bench@blinkit.com", password="pass")
    db.add(user)
    db.commit()

    proj = Project(title="Benchmark Project", owner_id=user.id)
    db.add(proj)
    db.commit()

    sizes = [10, 500, 3000]
    results = {}

    print("=== TASKFLOW ALGORITHM BENCHMARK RESULTS ===")
    for size in sizes:
        # Generate items
        records = [
            {"id": i, "title": f"Task number {i:04d}", "priority": ["low", "medium", "high"][i % 3]}
            for i in range(size, 0, -1)
        ]

        # 1. Insertion Sort Count
        sort_records = [dict(r) for r in records]
        sort_comps = insertion_sort_count(sort_records, key="title")

        # Prep sorted array for search
        sorted_records = sorted([dict(r) for r in records], key=lambda x: x["title"])
        target = f"Task number {size // 2:04d}"

        # 2. Binary Search Count
        bin_res = binary_search_count(sorted_records, target_value=target, key="title")

        # 3. Linear Search Count
        lin_res = linear_search_count(records, target_value=target, key="title")

        results[size] = {
            "insertion_sort_comparisons": sort_comps,
            "binary_search_comparisons": bin_res["comparison_count"],
            "linear_search_comparisons": lin_res["comparison_count"]
        }

        print(f"\nSize {size} Task Records:")
        print(f"  - Insertion Sort Comparisons: {sort_comps}")
        print(f"  - Binary Search Comparisons:  {bin_res['comparison_count']}")
        print(f"  - Linear Search Comparisons:  {lin_res['comparison_count']}")

    db.close()

if __name__ == "__main__":
    run_benchmarks()