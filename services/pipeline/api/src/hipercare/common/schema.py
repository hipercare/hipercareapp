"""Document shared infrastructure failures without duplicating domain DTOs."""


def infrastructure_responses(result, generator, request, public):
    for path in result["paths"].values():
        for method, operation in path.items():
            if method not in {"get", "post", "put", "patch", "delete", "head", "options"}:
                continue
            for code, description in {
                "401": "Service session expired or terminated",
                "413": "Request body exceeds the configured byte limit",
                "414": "Request target exceeds the configured byte limit",
                "429": "Request or pending-job capacity limit reached",
                "503": "Required request/session control unavailable",
            }.items():
                operation["responses"].setdefault(code, {"description": description})
    return result
