
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime


def aggregate_region(region, entries, now):
    wait_times = [
        (now - entry.joined_at).total_seconds()
        for entry in entries
    ]

    average_wait = (
        sum(wait_times) / len(wait_times)
        if wait_times
        else 0
    )

    return {
        "region": region,
        "queue_depth": len(entries),
        "average_wait_seconds": round(average_wait, 2)
    }


def get_regional_queue_aggregation(entries):
    now = datetime.now()
    regional_entries = {}

    for entry in entries:
        regional_entries.setdefault(entry.region, []).append(entry)

    with ThreadPoolExecutor() as executor:
        futures = {
            executor.submit(
                aggregate_region,
                region,
                region_entries,
                now
            ): region
            for region, region_entries in regional_entries.items()
        }

        results = {}

        for future in futures:
            region = futures[future]
            results[region] = future.result()

    return results
