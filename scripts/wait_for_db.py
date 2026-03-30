import os
import time
from urllib.parse import urlparse

import psycopg2


def main() -> None:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        # Nothing to wait for (e.g., sqlite)
        return

    parsed = urlparse(database_url)
    if parsed.scheme not in {"postgres", "postgresql"}:
        return

    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    user = parsed.username
    password = parsed.password
    dbname = (parsed.path or "/").lstrip("/")

    deadline = time.time() + 60
    last_error: Exception | None = None

    while time.time() < deadline:
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
            )
            conn.close()
            return
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(1)

    raise RuntimeError(f"Database not ready after 60s: {last_error}")


if __name__ == "__main__":
    main()
