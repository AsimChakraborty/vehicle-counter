"""In-memory, thread-safe job and live-frame registry.

This is the only place that owns job state. Callers get copies / snapshots so
they never mutate internal dictionaries across threads.
"""

from __future__ import annotations

import threading
import uuid


class JobRegistry:
    def __init__(self) -> None:
        self._jobs: dict[str, dict] = {}
        self._live: dict[str, dict] = {}
        self._jobs_lock = threading.Lock()
        self._live_lock = threading.Lock()

    # ---- creation / mutation -------------------------------------------------
    def create(self, filename: str, source: str) -> str:
        job_id = uuid.uuid4().hex
        with self._jobs_lock:
            self._jobs[job_id] = {
                "id": job_id,
                "filename": filename,
                "source": source,
                "status": "queued",
                "progress": 0.0,
                "frames_processed": 0,
                "frames_total": 0,
                "result": None,
                "output_path": None,
                "error": None,
            }
        with self._live_lock:
            self._live[job_id] = {"jpeg": None, "seq": 0, "stats": None}
        return job_id

    def update(self, job_id: str, **fields) -> None:
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is not None:
                job.update(fields)

    def set_live_frame(self, job_id: str, jpeg: bytes, stats: dict) -> None:
        with self._live_lock:
            live = self._live.get(job_id)
            if live is not None:
                live["jpeg"] = jpeg
                live["seq"] += 1
                live["stats"] = stats

    # ---- reads ---------------------------------------------------------------
    def exists(self, job_id: str) -> bool:
        with self._jobs_lock:
            return job_id in self._jobs

    def public_status(self, job_id: str) -> dict | None:
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            payload = {
                "id": job["id"],
                "status": job["status"],
                "progress": job["progress"],
                "frames_processed": job["frames_processed"],
                "frames_total": job["frames_total"],
                "error": job["error"],
            }
        with self._live_lock:
            live = self._live.get(job_id)
            payload["live"] = live["stats"] if live else None
        return payload

    def get_result(self, job_id: str) -> tuple[str | None, object]:
        """Return (status, result); status is None when the job is unknown."""

        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None, None
            return job["status"], job["result"]

    def get_output_path(self, job_id: str) -> str | None:
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            return job.get("output_path") if job else None

    def live_snapshot(self, job_id: str) -> tuple[bytes | None, int, str | None]:
        """Return (latest jpeg, sequence number, job status) for streaming."""

        with self._live_lock:
            live = self._live.get(job_id)
            jpeg = live["jpeg"] if live else None
            seq = live["seq"] if live else -1
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            status = job["status"] if job else None
        return jpeg, seq, status


# Process-wide singleton shared by the API and the runner.
registry = JobRegistry()
