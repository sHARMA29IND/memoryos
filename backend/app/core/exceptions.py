class MemoryOSError(Exception):
    """Base exception."""


class NotFoundError(MemoryOSError):
    pass


class AuthenticationError(MemoryOSError):
    pass


class AuthorizationError(MemoryOSError):
    pass


class ValidationError(MemoryOSError):
    pass


class StorageError(MemoryOSError):
    pass


class RetrievalError(MemoryOSError):
    pass


class IngestionError(MemoryOSError):
    pass


class TenantIsolationError(MemoryOSError):
    pass


class LLMProviderError(MemoryOSError):
    pass
