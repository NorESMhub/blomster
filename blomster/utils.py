def get_nested_dict(mapping, *keys):
    """Follow a chain of keys, returning None as soon as one is missing."""
    for key in keys:
        if not hasattr(mapping, "get"):
           #print(f"Warning: the input 'diagnostic' dictionary does not have key: {key}")
            return None
        mapping = mapping.get(key)
    return mapping
