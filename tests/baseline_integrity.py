"""Canonical text checkout hashing without relaxing binary parity."""

def canonical_runtime_bytes(name, content):
    # Text checkout conversion is permitted; lone CR and all other changes fail.
    if name in {'index.html', 'style.css', 'app.js'}:
        content = content.replace(b'\r\n', b'\n')
        if b'\r' in content:
            raise ValueError(f'{name}: lone CR')
    return content
