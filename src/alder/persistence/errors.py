"""Document client exceptions."""


class DocumentClientError(Exception):
    """Base exception for document client operations."""


class DocumentNotFoundError(DocumentClientError):
    """The requested document is absent.

    Attributes:
        document_id: The identifier of the missing document.

    """

    def __init__(self, document_id: str) -> None:
        """Initialise the exception.

        Args:
            document_id: The missing document identifier.

        """
        self.document_id = document_id
        super().__init__(f"Document not found: {document_id}")


class DocumentConflictError(DocumentClientError):
    """A write conflicts with the current document state.

    Attributes:
        document_id: The identifier of the conflicting document.

    """

    def __init__(self, document_id: str) -> None:
        """Initialise the exception.

        Args:
            document_id: The conflicting document identifier.

        """
        self.document_id = document_id
        super().__init__(f"Document write conflict: {document_id}")


class DocumentTransportError(DocumentClientError):
    """A failure communicating with the document provider.

    A transport failure during a write leaves its outcome uncertain.
    Check the current document before retrying.
    """
