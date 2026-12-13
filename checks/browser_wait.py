"""Poll via DevTools evaluation rather than page-world eval (CSP stays enabled)."""
import time
from playwright.sync_api import Error

def wait_for(page,expression,arg=None,timeout=30000):
    deadline=time.monotonic()+timeout/1000
    last=None
    while time.monotonic()<deadline:
        try:
            if page.evaluate(expression,arg):return
        except Error as exc:last=str(exc)[:250]
        page.wait_for_timeout(80)
    raise TimeoutError(f'Browser condition not met: {expression}; last error: {last}')
