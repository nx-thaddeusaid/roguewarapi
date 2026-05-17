"""Unit tests for RogueWarApi initialization — no network calls."""
import logging

from roguewarapi import RogueWarApi


class TestRogueWarApiInit:
    def test_default_url(self):
        api = RogueWarApi("test-app", "test-secret")
        assert api.BaseUri == "http://roguewar.org/api/"

    def test_custom_url(self):
        api = RogueWarApi("test-app", "test-secret", url="http://localhost:8080")
        assert api.BaseUri == "http://localhost:8080/api/"

    def test_credentials_stored(self):
        api = RogueWarApi("my-bot", "s3cr3t")
        assert api.appName == "my-bot"
        assert api.appSecret == "s3cr3t"

    def test_no_token_on_init(self):
        api = RogueWarApi("test-app", "test-secret")
        assert api.appToken == ""

    def test_logger_configured(self):
        api = RogueWarApi("test-app", "test-secret")
        assert api.Logger is not None
        assert api.Logger.name == "RogueWarApi"

    def test_custom_log_handler(self):
        handler = logging.StreamHandler()
        api = RogueWarApi("test-app", "test-secret", loggerhandler=handler)
        assert handler in api.Logger.handlers
