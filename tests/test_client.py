import traceback
import unittest
from unittest import mock

import requests

import pipfeed_client
from pipfeed_client import PipFeedError, extract


def reply(status, body):
    response = mock.Mock(status_code=status)
    if isinstance(body, Exception):
        response.json.side_effect = body
    else:
        response.json.return_value = body
    return response


class ExtractTest(unittest.TestCase):
    def call(self, status, body):
        with mock.patch.object(pipfeed_client.requests, "post", return_value=reply(status, body)) as post:
            result = extract("https://example.com/a", "key")
        self.assertEqual(post.call_args.kwargs["headers"], {"x-api-market-key": "key"})
        self.assertFalse(post.call_args.kwargs["allow_redirects"])
        return result

    def message(self, status, body):
        with self.assertRaises(PipFeedError) as caught:
            self.call(status, body)
        return str(caught.exception)

    def test_returns_article(self):
        self.assertEqual(self.call(200, {"text": "body"}), {"text": "body"})

    def test_bad_key(self):
        for status, body in ((400, {"message": "Invalid x-api-market-key"}), (401, {}), (403, {}), (429, {})):
            self.assertEqual(self.message(status, body), pipfeed_client.KEY_REJECTED)

    def test_publisher_refusal(self):
        self.assertIn("paywall", self.message(403, {"error": {"code": "paywall", "msg": "x"}}))

    def test_empty_success(self):
        self.assertIn("no article text", self.message(200, {"title": "t"}))

    def test_gateway_timeout_with_html_page(self):
        self.assertIn("too long", self.message(504, ValueError()))

    def test_network_failure(self):
        with mock.patch.object(pipfeed_client.requests, "post", side_effect=requests.ConnectionError()):
            with self.assertRaisesRegex(PipFeedError, "Could not reach"):
                extract("https://example.com/a", "key")

    def test_rejects_non_web_address_without_calling(self):
        with mock.patch.object(pipfeed_client.requests, "post") as post:
            for url in ("", "example.com/a", "file:///etc/passwd"):
                with self.assertRaises(PipFeedError):
                    extract(url, "key")
        post.assert_not_called()

    def test_malformed_key_is_not_sent_or_echoed(self):
        with mock.patch.object(pipfeed_client.requests, "post") as post:
            for key in ("FAKEKEY123\nFAKEKEY456", "FAKEKEY123 FAKEKEY456", "FAKEKEY123\u00e9"):
                try:
                    extract("https://example.com/a", key)
                except PipFeedError as error:
                    trace = "".join(traceback.format_exception(error))
                else:
                    self.fail("malformed key accepted")
                self.assertNotIn("FAKEKEY", trace)
        post.assert_not_called()

    def test_surrounding_whitespace_is_stripped(self):
        with mock.patch.object(pipfeed_client.requests, "post", return_value=reply(200, {"text": "body"})) as post:
            extract("https://example.com/a", " key\n")
        self.assertEqual(post.call_args.kwargs["headers"], {"x-api-market-key": "key"})

    def test_request_error_is_not_chained(self):
        key = "FAKE" + "KEY123"
        failure = requests.exceptions.InvalidHeader(key)
        with mock.patch.object(pipfeed_client.requests, "post", side_effect=failure):
            try:
                extract("https://example.com/a", key)
            except PipFeedError as error:
                trace = "".join(traceback.format_exception(error))
            else:
                self.fail("request error swallowed")
        self.assertNotIn(key, trace)


if __name__ == "__main__":
    unittest.main()
