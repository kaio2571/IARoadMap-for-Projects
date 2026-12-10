from __future__ import annotations

import io
import json
import os
import unittest
from unittest.mock import patch

import ollama_embedding_adapter as adapter


class OllamaEmbeddingAdapterTests(unittest.TestCase):
    def setUp(self):
        adapter._embed_cached.cache_clear()

    def tearDown(self):
        adapter._embed_cached.cache_clear()

    @patch.dict(os.environ, {
        "OLLAMA_EMBED_MODEL": "embedding-test",
        "OLLAMA_HOST": "http://127.0.0.1:11434",
    })
    @patch("ollama_embedding_adapter.urlopen")
    def test_posts_to_local_embed_endpoint_and_caches_result(self, mocked_urlopen):
        payload = json.dumps({"embeddings": [[0.1, 0.2, 0.3]]}).encode()
        mocked_urlopen.return_value = io.BytesIO(payload)
        first = adapter.embed("browser adapter")
        second = adapter.embed("browser adapter")
        self.assertEqual(first, (0.1, 0.2, 0.3))
        self.assertEqual(second, first)
        self.assertEqual(mocked_urlopen.call_count, 1)
        request = mocked_urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/embed")
        body = json.loads(request.data.decode())
        self.assertEqual(body["model"], "embedding-test")
        self.assertEqual(body["input"], "browser adapter")
        self.assertFalse(body["truncate"])

    @patch.dict(os.environ, {
        "OLLAMA_EMBED_MODEL": "embedding-test",
        "OLLAMA_HOST": "https://localhost:11434",
    })
    @patch("ollama_embedding_adapter.urlopen")
    def test_accepts_localhost_name(self, mocked_urlopen):
        mocked_urlopen.return_value = io.BytesIO(
            json.dumps({"embeddings": [[1.0]]}).encode()
        )
        self.assertEqual(adapter.embed("query"), (1.0,))
        self.assertEqual(
            mocked_urlopen.call_args.args[0].full_url,
            "https://localhost:11434/api/embed",
        )

    @patch.dict(os.environ, {
        "OLLAMA_EMBED_MODEL": "embedding-test",
        "OLLAMA_HOST": "http://embedding.example.com:11434",
    })
    def test_rejects_non_loopback_host_before_network_call(self):
        with self.assertRaisesRegex(ValueError, "only permits loopback"):
            adapter.embed("private project context")

    @patch.dict(os.environ, {}, clear=True)
    def test_requires_explicit_embedding_model(self):
        with self.assertRaisesRegex(RuntimeError, "OLLAMA_EMBED_MODEL"):
            adapter.embed("query")

    @patch.dict(os.environ, {
        "OLLAMA_EMBED_MODEL": "embedding-test",
        "OLLAMA_HOST": "http://127.0.0.1:11434",
    })
    @patch("ollama_embedding_adapter.urlopen")
    def test_rejects_invalid_or_non_finite_vectors(self, mocked_urlopen):
        for vector in ([], [float("nan")], ["not-a-number"]):
            mocked_urlopen.return_value = io.BytesIO(
                json.dumps({"embeddings": [vector]}).encode()
            )
            with self.assertRaises(RuntimeError):
                adapter.embed(f"query-{vector}")
        self.assertEqual(mocked_urlopen.call_count, 3)


if __name__ == "__main__":
    unittest.main()
