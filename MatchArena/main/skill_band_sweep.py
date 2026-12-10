
import threading
from datetime import datetime


class ScheduledSkillBandWideningSweep:
    def __init__(
        self,
        queue_entries,
        skill_bands,
        wait_threshold,
        widening_amount,
        interval=10
    ):
        self.queue_entries = queue_entries
        self.skill_bands = skill_bands
        self.wait_threshold = wait_threshold
        self.widening_amount = widening_amount
        self.interval = interval
        self.stop_event = threading.Event()
        self.worker = None

    def run_sweep(self):
        now = datetime.now()

        for entry in self.queue_entries:
            wait_time = now - entry.joined_at

            if wait_time >= self.wait_threshold:
                player_id = entry.player_id
                self.skill_bands[player_id] = (
                    self.skill_bands.get(player_id, 0)
                    + self.widening_amount
                )

    def start(self):
        if self.worker is not None and self.worker.is_alive():
            return

        self.stop_event.clear()
        self.worker = threading.Thread(
            target=self._run_periodically,
            daemon=True
        )
        self.worker.start()

    def _run_periodically(self):
        while not self.stop_event.wait(self.interval):
            self.run_sweep()

    def stop(self):
        self.stop_event.set()

        if self.worker is not None and self.worker.is_alive():
            self.worker.join()
