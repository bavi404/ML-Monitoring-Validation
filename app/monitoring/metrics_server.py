from __future__ import annotations

import os
from prometheus_client import start_http_server
from app.utils.logging import get_logger


logger = get_logger(__name__)


def main() -> None:
    port_str = os.getenv("METRICS_PORT", "9000")
    port = int(port_str)
    logger.info("Starting Prometheus metrics server on port %s", port)
    start_http_server(port)
    # block forever
    import time

    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()


