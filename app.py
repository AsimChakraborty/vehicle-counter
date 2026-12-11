"""ASGI compatibility shim.

Keeps `uvicorn app:app` working while the real application lives in the
`vehicle_counter` package.
"""

from vehicle_counter.main import app

__all__ = ["app"]
