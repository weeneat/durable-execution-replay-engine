"""Socket integration tests. Run explicitly on a host with loopback access."""
from http.client import HTTPConnection
from http.server import HTTPServer
import threading
import unittest

from durable_agent import server, store
from tests import test_engine


class Network(unittest.TestCase):
    setUp = test_engine.Engine.setUp

    def request(self, path, body, handler=server.Handler):
        with HTTPServer(("127.0.0.1", 0), handler) as http:
            http.timeout = 3
            http.db = self.db
            client = HTTPConnection(*http.server_address, timeout=5)
            self.addCleanup(client.close)
            sender = threading.Thread(target=client.request, args=(
                "GET" if body is None else "POST", path, body, {"Content-Type": "application/json"}))
            sender.start()
            http.handle_request()
            sender.join(5)
            return client.getresponse()

    def test_post(self):
        store.start(self.db, "a", steps=3, approval=True)
        self.assertIn(b"ApprovalPaused", self.request("/resume", '{"run":"a"}').read())
        body = '{"run":"a","step":1}'
        self.assertIn(b"RunCompleted", self.request("/approve", body).read())
        self.assertEqual(self.request("/approve", body).status, 409)

    def test_provider(self):
        import json
        from durable_agent import runtime

        class Model(server.Handler):
            def do_POST(self):
                length = int(self.headers["Content-Length"])
                self.server.request_data = json.loads(self.rfile.read(length))
                message = {"content": json.dumps({"answer": "local"})}
                body = {"choices": [{"message": message}], "usage": {"total_tokens": 41}}
                self.reply(json.dumps(body), "application/json")

        with HTTPServer(("127.0.0.1", 0), Model) as http:
            http.timeout = 3
            endpoint = f"http://127.0.0.1:{http.server_port}/chat"
            store.start(self.db, "r", endpoint=endpoint, reserve=512, prompt="Hi", model="m")
            worker = threading.Thread(target=http.handle_request)
            worker.start()
            try:
                c = runtime.resume(self.db, "r")
            finally:
                worker.join(5)
            self.assertEqual(c.data, {"answer": "local"})
            self.assertEqual(c.tokens, 41)
            self.assertEqual(http.request_data["messages"][1]["content"], "Hi\n[]")
            self.assertTrue(0 < http.request_data["max_tokens"] < 512)

    def test_page(self):
        from durable_agent import runtime, branch
        store.start(self.db, "root", steps=2)
        runtime.resume(self.db, "root")
        branch.fork(self.db, "root", "child", 1, "<script>")
        runtime.resume(self.db, "child")
        page = self.request("/", None).read().decode()
        self.assertIn("Live usage · 10 tokens", page)
        self.assertIn("0 cached", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertIn("<rect", page)
        self.assertEqual(self.request("/missing", None).status, 404)

    def test_memory(self):
        from durable_agent.bench import memory
        result = memory(self.path.parent, 2)
        self.assertEqual(len(result["rss_kib"]), 3)
        self.assertGreater(result["peak_kib"], 0)
