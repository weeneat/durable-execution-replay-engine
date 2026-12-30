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
                "POST", path, body, {"Content-Type": "application/json"}))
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
