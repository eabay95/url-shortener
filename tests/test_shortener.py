import unittest
import string
from unittest.mock import patch

from shortener import (
    validate_url,
    generate_short_code,
    generate_unique_code,
    shorten_url
)


class TestURLValidation(unittest.TestCase):

    def test_valid_https(self):
        self.assertTrue(validate_url("https://example.com"))

    def test_valid_http(self):
        self.assertTrue(validate_url("http://example.com"))

    def test_valid_path(self):
        self.assertTrue(
            validate_url("https://example.com/articles/python")
        )

    def test_valid_query_parameters(self):
        self.assertTrue(
            validate_url("https://example.com?q=python")
        )

    def test_empty_url(self):
        self.assertFalse(validate_url(""))

    def test_invalid_url(self):
        self.assertFalse(validate_url("not-a-url"))

    def test_missing_scheme(self):
        self.assertFalse(validate_url("example.com"))

    def test_missing_hostname(self):
        self.assertFalse(validate_url("https://"))

    def test_unsupported_scheme(self):
        self.assertFalse(validate_url("ftp://example.com"))

    def test_none_value(self):
        self.assertFalse(validate_url(None))

    def test_non_string_value(self):
        self.assertFalse(validate_url(123))

    def test_whitespace(self):
        self.assertFalse(validate_url("https://example.com/a b"))

    def test_credentials(self):
        self.assertFalse(
            validate_url("https://user:password@example.com")
        )

    def test_malformed_url(self):
        self.assertFalse(validate_url("https://[invalid"))


class TestShortCodeGeneration(unittest.TestCase):

    def test_default_length(self):
        self.assertEqual(len(generate_short_code()), 6)

    def test_custom_length(self):
        self.assertEqual(len(generate_short_code(12)), 12)

    def test_valid_characters(self):
        alphabet = string.ascii_letters + string.digits

        self.assertTrue(
            all(char in alphabet for char in generate_short_code())
        )

    def test_invalid_length(self):
        with self.assertRaises(ValueError):
            generate_short_code(0)

    def test_negative_length(self):
        with self.assertRaises(ValueError):
            generate_short_code(-1)

    @patch("shortener.get_url", return_value=None)
    def test_unique_code(self, mock_get_url):
        code = generate_unique_code()

        self.assertEqual(len(code), 6)
        mock_get_url.assert_called_once_with(code)

    @patch("shortener.generate_short_code")
    @patch("shortener.get_url")
    def test_collision_retry(self, mock_get_url, mock_generate):
        mock_generate.side_effect = ["abc123", "xyz789"]
        mock_get_url.side_effect = [{"id": 1}, None]

        self.assertEqual(generate_unique_code(), "xyz789")
        self.assertEqual(mock_generate.call_count, 2)


class TestShortenURL(unittest.TestCase):

    @patch("shortener.create_url")
    @patch("shortener.generate_unique_code", return_value="abc123")
    def test_shorten_valid_url(self, mock_generate, mock_create):
        mock_create.return_value = {
            "original_url": "https://example.com",
            "short_code": "abc123"
        }

        result = shorten_url("https://example.com")

        self.assertEqual(result["short_code"], "abc123")

        mock_create.assert_called_once_with(
            "https://example.com", "abc123"
        )

    def test_shorten_invalid_url(self):
        with self.assertRaises(ValueError):
            shorten_url("invalid-url")


if __name__ == "__main__":
    unittest.main()