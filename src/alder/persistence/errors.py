"""Persistence errors shared by all document clients."""


class DocumentClientError(Exception):
    """A document operation could not be completed."""


class DocumentNotFoundError(DocumentClientError):
    """The requested document does not exist."""

    def __init__(self, document_id: str) -> None:
        """Identify the missing document without including its contents."""
        self.document_id = document_id
        super().__init__(f"Document not found: {document_id}")


class DocumentConflictError(DocumentClientError):
    """A document write failed its revision precondition."""

    def __init__(self, document_id: str) -> None:
        """Identify the conflicting document."""
        self.document_id = document_id
        super().__init__(f"Document write conflict: {document_id}")


class DocumentTransportError(DocumentClientError):
    """The provider could not reliably complete an operation.

    A failed write may already have reached the provider.
    Check its outcome before attempting another write.
    """
