"""Bounded API GETs; explicit retry policy and finite pagination."""
import datetime
import email.utils
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = 'https://api.deadlock-api.com'


def retry_delay(header, attempt, now=None):
    if header:
        try:
            return max(0, int(header))
        except ValueError:
            try:
                when = email.utils.parsedate_to_datetime(header)
                now = now or datetime.datetime.now(datetime.timezone.utc)
                return max(0, (when - now).total_seconds())
            except (TypeError, ValueError, OverflowError):
                pass
    return min(2 ** attempt, 30)


class RetrievalError(Exception):
    pass


class Client:
    def __init__(self, cache=None, opener=urlopen, sleep=time.sleep, attempts=3, timeout=30, max_wait=60):
        if attempts < 1:
            raise ValueError('attempts must be positive')
        self.cache, self.opener, self.sleep = cache, opener, sleep
        self.attempts, self.timeout, self.max_wait = attempts, timeout, max_wait

    def get(self, path, params=None, max_age=3600):
        if not path.startswith('/v1/') or '?' in path or '#' in path or '..' in path:
            raise ValueError('Unsupported endpoint')
        params = dict(params or {})
        if any('key' in k.lower() or 'token' in k.lower() for k in params):
            raise ValueError('Credentials are not supported in query parameters')
        url = BASE + path + ('?' + urlencode(sorted(params.items())) if params else '')
        cached = self.cache.get(url, max_age) if self.cache else None
        if cached is not None:
            return cached
        req = Request(url, headers={'User-Agent': 'Deadlock-Codex-data-engine/0.1', 'Accept': 'application/json'})
        for attempt in range(self.attempts):
            try:
                with self.opener(req, timeout=self.timeout) as response:
                    payload = json.load(response)
                if self.cache:
                    self.cache.put(url, payload)
                return payload
            except HTTPError as exc:
                if exc.code not in (429, 500, 502, 503, 504) or attempt + 1 == self.attempts:
                    raise RetrievalError(f'HTTP {exc.code}') from exc
                delay = retry_delay(exc.headers.get('Retry-After'), attempt)
                if exc.code == 429:
                    delay = max(1, delay)
                if delay > self.max_wait:
                    raise RetrievalError('Retry-After exceeds maximum wait') from exc
                self.sleep(delay)
            except (URLError, TimeoutError, ConnectionError) as exc:
                if attempt + 1 == self.attempts:
                    raise RetrievalError('Network retry budget exhausted') from exc
                self.sleep(min(2 ** attempt, self.max_wait))
            except (ValueError, UnicodeDecodeError) as exc:
                raise RetrievalError('Invalid JSON response') from exc
        raise RetrievalError('Retry budget exhausted')

    def pages(self, path, params=None, page_size=100, max_pages=10):
        if page_size < 1 or max_pages < 1:
            raise ValueError('Pagination bounds must be positive')
        params = dict(params or {})
        for i in range(max_pages):
            page = self.get(path, dict(params, start=i * page_size, limit=page_size))
            if not isinstance(page, list) or len(page) > page_size:
                raise RetrievalError('Invalid page schema')
            yield page
            if len(page) < page_size:
                return
        raise RetrievalError('Pagination limit reached before exhaustion')
