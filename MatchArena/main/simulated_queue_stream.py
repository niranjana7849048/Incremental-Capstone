
import random
import time
from concurrent.futures import ThreadPoolExecutor
from queue import Queue


class QueueJoinProducer:

    def __init__(
        self,
        event_queue,
        player_id,
        regions,
        events_per_player,
        min_skill_rating,
        max_skill_rating,
        min_interval,
        max_interval
    ):
        self.event_queue = event_queue
        self.player_id = player_id
        self.regions = regions
        self.events_per_player = events_per_player
        self.min_skill_rating = min_skill_rating
        self.max_skill_rating = max_skill_rating
        self.min_interval = min_interval
        self.max_interval = max_interval

    def produce(self):
        for _ in range(self.events_per_player):
            event = {
                "player_id": self.player_id,
                "region": random.choice(self.regions),
                "skill_rating": random.randint(
                    self.min_skill_rating,
                    self.max_skill_rating
                )
            }

            self.event_queue.put(event)

            time.sleep(
                random.uniform(
                    self.min_interval,
                    self.max_interval
                )
            )


def consume_queue_events(event_queue):
    while True:
        event = event_queue.get()

        try:
            if event is None:
                return

            print(
                "Processed queue event:",
                event
            )
        finally:
            event_queue.task_done()


def run_simulation(
    player_ids,
    regions,
    events_per_player,
    worker_count,
    queue_size,
    min_skill_rating,
    max_skill_rating,
    min_interval,
    max_interval
):
    event_queue = Queue(maxsize=queue_size)

    with ThreadPoolExecutor(max_workers=worker_count) as worker_pool:

        worker_futures = [
            worker_pool.submit(
                consume_queue_events,
                event_queue
            )
            for _ in range(worker_count)
        ]

        with ThreadPoolExecutor(max_workers=len(player_ids)) as producer_pool:

            producers = [
                QueueJoinProducer(
                    event_queue,
                    player_id,
                    regions,
                    events_per_player,
                    min_skill_rating,
                    max_skill_rating,
                    min_interval,
                    max_interval
                )
                for player_id in player_ids
            ]

            producer_futures = [
                producer_pool.submit(producer.produce)
                for producer in producers
            ]

            for future in producer_futures:
                future.result()

        for _ in range(worker_count):
            event_queue.put(None)

        event_queue.join()

        for future in worker_futures:
            future.result()


if __name__ == "__main__":
    run_simulation(
        player_ids=[1, 2, 3, 4, 5],
        regions=["Chennai", "Bangalore", "Hyderabad"],
        events_per_player=3,
        worker_count=2,
        queue_size=5,
        min_skill_rating=800,
        max_skill_rating=1600,
        min_interval=0.1,
        max_interval=0.5
    )
