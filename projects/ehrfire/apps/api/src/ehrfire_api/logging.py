"""Never put request URLs, bodies or exception contents into routine HTTP logs."""

import logging


class SafeHTTPFilter(logging.Filter):
    def filter(self, record):
        status = getattr(record, "status_code", None)
        record.msg = "EHRFire HTTP response (%s)"
        record.args = (status if type(status) is int else "unknown",)
        record.request = None
        record.exc_info = None
        record.exc_text = None
        record.stack_info = None
        return True
