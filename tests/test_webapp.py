import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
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
                page = response.read()
                self.assertIn(b"KCSkill", page)
                self.assertIn(b"Ctrl + Enter", page)
                self.assertIn(b"localStorage", page)
                self.assertIn(b"start.bat", page)
                self.assertIn(b"file:", page)
            body = json.dumps({"query": "ArkUI layout", "online": False}).encode()
            request = Request(base + "/api/search", data=body,
                              headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(request) as response:
                result = json.loads(response.read())
                self.assertEqual(result["query"], "ArkUI layout")
                self.assertIsInstance(result["local_count"], int)
                self.assertFalse(result["online_searched"])
            invalid = Request(base + "/api/search", data=b"[]",
                              headers={"Content-Type": "application/json"}, method="POST")
            try:
                urlopen(invalid)
            except HTTPError as error:
                self.assertEqual(error.code, 400)
                error.close()
            else:
                self.fail("invalid JSON root should return HTTP 400")
            with tempfile.TemporaryDirectory() as temp:
                skill = Path(temp) / ".agents" / "skills" / "project-only" / "SKILL.md"
                skill.parent.mkdir(parents=True)
                skill.write_text("---\nname: Project Only\ndescription: qzxyuniqueterm\n---\n", encoding="utf-8")
                data = json.dumps({"query": "qzxyuniqueterm", "project_root": temp}).encode()
                request = Request(base + "/api/search", data=data,
                                  headers={"Content-Type": "application/json"}, method="POST")
                with urlopen(request) as response:
                    result = json.loads(response.read())
                self.assertEqual(result["local_matches"][0]["skill"]["name"], "Project Only")
                custom = Path(temp) / "other-agent" / "skills" / "custom-only" / "SKILL.md"
                custom.parent.mkdir(parents=True)
                custom.write_text("---\nname: Custom Only\ndescription: webcustommarker\n---\n", encoding="utf-8")
                data = json.dumps({"query": "webcustommarker", "project_root": temp,
                                   "skills_dirs": [str(custom.parents[1])]}).encode()
                request = Request(base + "/api/search", data=data,
                                  headers={"Content-Type": "application/json"}, method="POST")
                with urlopen(request) as response:
                    result = json.loads(response.read())
                self.assertEqual(result["local_matches"][0]["skill"]["name"], "Custom Only")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
