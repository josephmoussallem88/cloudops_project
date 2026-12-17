def get_text(label, name, fixture):
    if fixture:
        text = (fixture / name).read_text(encoding='utf-8')
    else:
        url = BASE + name

        print(f"DEBUG: Requesting {label}: {url}")

        req = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0',
                'Accept': 'text/markdown, text/plain, */*'
            }
        )

        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read(700_001)

            print(f"DEBUG: HTTP status = {resp.status}")
            print(f"DEBUG: Final URL = {resp.geturl()}")
            print(f"DEBUG: Content-Type = {resp.headers.get('Content-Type')}")
            print(f"DEBUG: Downloaded bytes = {len(raw)}")

            if len(raw) > 700_000:
                raise RuntimeError(
                    f"{label}: source exceeds size limit"
                )

            text = raw.decode('utf-8')

    print(f"DEBUG: Source = {label}")
    print(f"DEBUG: Text length = {len(text)}")
    print(f"DEBUG: First characters = {text[:120]!r}")

    if len(text) < 150:
        raise RuntimeError(
            f"{label}: downloaded only {len(text)} characters"
        )

    if label == 'overview' and 'CloudOps' not in text:
        raise RuntimeError(
            f"{label}: unexpected document content"
        )

    return text
