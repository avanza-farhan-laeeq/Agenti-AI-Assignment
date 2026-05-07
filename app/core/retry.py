import time


def retry_with_backoff(
    fn,
    retries=3,
    base_delay=2,
):

    last_exception = None

    for attempt in range(retries):

        try:
            return fn()

        except Exception as e:

            last_exception = e

            delay = base_delay * (2 ** attempt)

            time.sleep(delay)

    raise last_exception