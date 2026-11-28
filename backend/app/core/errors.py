class APIError(Exception):
    def __init__(self, status: int, code: str, message: str):
        self.status = status
        self.code = code
        self.message = message


def missing() -> APIError:
    return APIError(404, "NOT_FOUND", "The requested resource is unavailable.")


def conflict(message: str = "The resource changed; reload before retrying.") -> APIError:
    return APIError(409, "CONFLICT", message)
