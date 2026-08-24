class DelegatedAuthRequiredError(Exception):
    """Raised when GRAPH_MODE=delegated but the request carried no (or an
    invalid) bearer token — the caller needs to sign in with Microsoft."""
