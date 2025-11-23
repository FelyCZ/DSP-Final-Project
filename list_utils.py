def flatten(iterable):
    for x in iterable:
        if isinstance(x, (list, tuple)):
            yield from flatten(x)
        else:
            yield x

def flattened(iterable):
    return list(flatten(iterable))