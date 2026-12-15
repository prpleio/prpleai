import contextlib
import copy
import io
import unittest
from unittest import mock

import prpleai


class FeatureTests(unittest.TestCase):
    def test_custom_endpoint_normalizes_and_rejects_embedded_credentials(self):
        cfg = {"custom_url": "http://localhost:11434"}
        self.assertEqual(prpleai.custom_endpoint(cfg), "http://localhost:11434/v1")
        cfg["custom_url"] = "https://user:secret@example.com/v1"
        with self.assertRaises(ValueError):
            prpleai.custom_endpoint(cfg)

    def test_custom_openai_stream_collects_text_and_tool_calls(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg.update(provider="custom", custom_url="http://localhost:11434/v1", websearch=False)
        cfg["models"]["custom"] = "test-model"
        events = [
            {"choices": [{"delta": {"content": "Hello "}}]},
            {"choices": [{"delta": {"content": "world", "tool_calls": [
                {"index": 0, "id": "call_1", "function": {"name": "run_shell", "arguments": "{\"command\":"}}
            ]}}]},
            {"choices": [{"delta": {"tool_calls": [
                {"index": 0, "function": {"arguments": "\"echo hi\"}"}}
            ]}}]},
        ]
        emitted = []
        with mock.patch.object(prpleai, "stream_events", return_value=iter(events)) as stream:
            answer = prpleai.ask_model(cfg, "custom", [], emitted.append)
        self.assertEqual(answer["content"], "Hello world")
        self.assertEqual(answer["tool_calls"], [
            {"id": "call_1", "name": "run_shell", "args": {"command": "echo hi"}}
        ])
        self.assertEqual("".join(emitted), "Hello world")
        self.assertTrue(stream.call_args.args[0].endswith("/chat/completions"))
        self.assertNotIn("Authorization", stream.call_args.args[1])

    def test_google_stream_emits_text_as_chunks_arrive(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["google"] = ["test-key"]
        events = [
            {"candidates": [{"content": {"parts": [{"text": "first"}]}}]},
            {"candidates": [{"content": {"parts": [{"text": " second"}]}}]},
        ]
        emitted = []
        with mock.patch.object(prpleai, "stream_events", return_value=iter(events)):
            answer = prpleai.ask_model(cfg, "google", [], emitted.append)
        self.assertEqual(answer["content"], "first second")
        self.assertEqual(emitted, ["first", " second"])

    def test_web_access_needs_enablement_but_skips_approval_when_enabled(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["websearch"] = False
        self.assertIn("off", prpleai.web_search(cfg, {"query": "example"}))
        cfg["websearch"] = True
        with mock.patch("builtins.input", side_effect=AssertionError("web search must not prompt")), \
                mock.patch.object(prpleai, "fetch_web", return_value=(
                    '<a class="result__a" href="/result">A result</a>')) as fetch:
            result = prpleai.web_search(cfg, {"query": "example"})
        self.assertIn("A result", result)
        fetch.assert_called_once()

    def test_webpage_read_skips_approval_when_enabled(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["websearch"] = True
        with mock.patch("builtins.input", side_effect=AssertionError("web read must not prompt")), \
                mock.patch.object(prpleai, "fetch_web", return_value="<p>Page text</p>"):
            self.assertEqual(prpleai.read_webpage(cfg, {"url": "https://example.com"}), "Page text")

    def test_web_reader_rejects_non_public_urls(self):
        self.assertFalse(prpleai.public_web_url("http://127.0.0.1/admin"))
        self.assertFalse(prpleai.public_web_url("file:///etc/passwd"))
        self.assertTrue(prpleai.public_web_url("https://example.com/page"))

    def test_web_input_is_masked_with_stars(self):
        class FakeInput:
            def isatty(self):
                return True

            def fileno(self):
                return 0

        output = io.StringIO()
        with mock.patch.object(prpleai.sys, "stdin", FakeInput()), \
                mock.patch.object(prpleai.termios, "tcgetattr", return_value=[]), \
                mock.patch.object(prpleai.termios, "tcsetattr"), \
                mock.patch.object(prpleai.tty, "setcbreak"), \
                mock.patch.object(prpleai.os, "read", side_effect=[b"s", b"e", b"c", b"r", b"e", b"t", b"\n"]), \
                contextlib.redirect_stdout(output):
            self.assertEqual(prpleai.masked_input("API key: "), "secret")
        self.assertIn("******", output.getvalue())
        self.assertNotIn("secret", output.getvalue())

    def test_web_page_parser_omits_script_content(self):
        parser = prpleai.PageText()
        parser.feed("<h1>Title</h1><script>secret()</script><p>Visible text</p>")
        self.assertEqual(parser.text(), "Title\n\nVisible text")

    def test_search_result_parser_captures_title_and_snippet(self):
        parser = prpleai.SearchResults()
        parser.feed('<a class="result__a" href="/result">A result</a>'
                    '<div class="result__snippet">Useful summary</div>')
        self.assertEqual(parser.items, [["/result", "A result", "Useful summary"]])

    def test_streamed_reply_uses_selected_theme(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["theme"] = "emerald"
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            live = prpleai.LiveReply(cfg, "model")
            live.write("Live")
            live.finish()
        self.assertIn(prpleai.THEMES["emerald"]["agent"], output.getvalue())
        self.assertIn("Live", output.getvalue())

    def test_banner_renders_logo_with_depth(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["anim"] = False
        output = io.StringIO()
        with mock.patch.object(prpleai.shutil, "get_terminal_size", return_value=mock.Mock(columns=80)), \
                contextlib.redirect_stdout(output):
            prpleai.banner(cfg)
        self.assertIn("▐", output.getvalue())
        self.assertIn("▔", output.getvalue())

    def test_additional_themes_are_available(self):
        self.assertTrue({"synthwave", "neon", "arctic"}.issubset(prpleai.THEMES))

    def test_powershell_command_quotes_embedded_apostrophes(self):
        script = prpleai.powershell_script("Write-Output 'it''s ready'", "C:\\Users\\O'Brien\\cwd")
        self.assertIn("Invoke-Expression 'Write-Output ''it''''s ready'''", script)
        self.assertIn("[IO.File]::WriteAllText('C:\\Users\\O''Brien\\cwd'", script)

    def test_notifications_can_be_disabled(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        output = io.StringIO()
        with mock.patch.object(prpleai, "save_config") as save, contextlib.redirect_stdout(output):
            prpleai.command(cfg, "/notify", "off", [], [])
        self.assertFalse(cfg["notifications"])
        save.assert_called_once_with(cfg)

    def test_notifications_use_linux_desktop_service(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.object(prpleai.os, "name", "posix"), \
                mock.patch.object(prpleai.shutil, "which", side_effect=lambda name: "/usr/bin/notify-send"
                                  if name == "notify-send" else None), \
                mock.patch.object(prpleai.subprocess, "run", return_value=mock.Mock(returncode=0)) as run:
            prpleai.notify(cfg, "Done", "Task complete")
        self.assertEqual(run.call_args.args[0], ["/usr/bin/notify-send", "Done", "Task complete"])


if __name__ == "__main__":
    unittest.main()
