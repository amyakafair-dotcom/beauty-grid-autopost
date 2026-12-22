"""Self-check: python test_post.py (no network)."""
import post

post.USER, post.time.sleep = "u", lambda s: None
row = {"type": "IMAGE", "media_url": "x", "caption": "a\nb", "status": ""}
calls = []


def fake(container_status, live):
    def call(method, path, **kw):
        calls.append((method, path))
        if path == "u/media_publish":
            raise RuntimeError("Application request limit reached (4/2207051)")
        if path == "u/media":
            return {"id": "c1"} if method == "POST" else {"data": live}
        return {"status_code": container_status}
    calls.clear()
    post.call = call


# Error answer, but the post is live: success.
fake("PUBLISHED", [{"id": "m1", "caption": "a\nb"}])
assert post.publish_instagram(row) == "m1"
# Error answer and not live: still a failure.
fake("FINISHED", [])
try:
    post.publish_instagram(row)
    raise SystemExit("expected RuntimeError")
except RuntimeError:
    pass
# Retry of a row that is already live: nothing is posted.
fake("FINISHED", [{"id": "no-caption"}, {"id": "m1", "caption": "a\nb"}])
assert post.publish_instagram({**row, "status": "instagram:ERROR x"}) == "m1"
assert all(m == "GET" for m, _ in calls)
print("ok")
