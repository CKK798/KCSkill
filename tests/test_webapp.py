import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

from kcsskill.webapp import Handler


class WebTests(unittest.TestCase):
    def test_local_page_and_search_endpoint(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            with urlopen(base + "/") as response:
                self.assertEqual(response.status, 200)
                self.assertIn(b"KCSkill", response.read())
            body = json.dumps({"query": "ArkUI layout", "online": False}).encode()
            request = Request(base + "/api/search", data=body,
                              headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(request) as response:
                result = json.loads(response.read())
                self.assertGreater(result["local_count"], 0)
                self.assertFalse(result["online_searched"])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
