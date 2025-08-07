
def truncate(s: str, length=10, suffix="..."):
    """Returns the truncated version of s based on length provided."""
    return f"{s[:length]}{suffix}"