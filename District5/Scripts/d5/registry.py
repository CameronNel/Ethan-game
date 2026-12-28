"""Asset registry: every entry becomes one .blend and one .fbx."""
ASSETS = {}


def asset(cat, name=None, **meta):
    def f(fn):
        ASSETS[name or fn.__name__] = dict(cat=cat, fn=fn, **meta); return fn
    return f


def variants(cat, names, **meta):
    """One function, several assets: fn(b, i)."""
    def f(fn):
        for i, n in enumerate(names):
            ASSETS[n] = dict(cat=cat, fn=(lambda b, i=i: fn(b, i)), **meta)
        return fn
    return f
