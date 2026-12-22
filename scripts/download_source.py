from pathlib import Path
import urllib.request
import hashlib


def download_source(file_url: str, destination: Path) -> str:
    destination.parent.mkdir(parents=True, exist_ok=True)

    tmp_file = destination.with_suffix(destination.suffix + ".part")
    chunk_size = 1024 * 1024
    hash_sum = hashlib.sha256()

    try:
        with urllib.request.urlopen(file_url, timeout=60) as response:
            if response.status != 200:
                raise RuntimeError(
                        f"Unexpected HTTP status: {response.status}"
                    )
            expected_size = response.headers.get("Content-Length")
            downloaded_size = 0

            with tmp_file.open("wb") as file:
                while chunk := response.read(chunk_size):
                    file.write(chunk)
                    hash_sum.update(chunk)
                    downloaded_size += len(chunk)

            if expected_size is not None:
                if int(expected_size) != downloaded_size:
                    raise RuntimeError(
                            f"Incomplete download: expected {expected_size}, "
                            f"received {downloaded_size}"
                        )

        tmp_file.replace(destination)
        return hash_sum.hexdigest()
    except Exception:
        tmp_file.unlink(missing_ok=True)
        raise
