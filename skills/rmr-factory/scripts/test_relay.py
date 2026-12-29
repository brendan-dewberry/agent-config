import http.client
import io
import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import relay


ROOT_ID = "00000000-0000-4000-8000-000000000001"
MEMBER_ID = "00000000-0000-4000-8000-000000000002"
ROOT = {"id": ROOT_ID, "agentId": relay.factory.FACTORY_AGENT_ID, "title": "Factory run"}
MEMBER = {"id": MEMBER_ID, "agentId": "member", "parentWorkId": ROOT_ID}


class FactoryRunLookupTest(unittest.TestCase):
    def setUp(self):
        key = patch.object(relay.factory, "read_key", return_value="fixture-key")
        key.start()
        self.addCleanup(key.stop)

    def test_member_resolves_when_full_work_reads_are_truncated(self):
        summaries = {ROOT_ID: ROOT, MEMBER_ID: MEMBER}
        looked_up = []

        def open_response(request, *, timeout):
            url = urlsplit(request.full_url)
            if url.path.startswith("/v2/works/"):
                raise http.client.IncompleteRead(b"truncated Work response")
            self.assertEqual(url.path, "/v2/works")
            params = parse_qs(url.query)
            work_id, = params["q"]
            self.assertEqual(params["limit"], ["1"])
            self.assertEqual(params["archived"], ["include"])
            looked_up.append(work_id)
            return io.BytesIO(json.dumps({"items": [summaries[work_id]]}).encode())

        with patch("urllib.request.urlopen", side_effect=open_response):
            self.assertEqual(relay.factory_run_for(MEMBER_ID), ROOT)
        self.assertEqual(looked_up, [MEMBER_ID, ROOT_ID])

    def test_rejects_search_result_for_a_different_work(self):
        with patch.object(relay.factory, "request", return_value={"items": [ROOT]}):
            with self.assertRaisesRegex(SystemExit, "missing or inaccessible"):
                relay.factory_run_for(MEMBER_ID)


if __name__ == "__main__":
    unittest.main()
