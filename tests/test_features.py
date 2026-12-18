import contextlib
import copy
import io
import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

import prpleai


class FeatureTests(unittest.TestCase):
    def test_custom_provider_is_removed_and_legacy_settings_are_migrated(self):
        cfg_file = mock.mock_open(read_data=(
            '{"provider":"custom","custom_url":"http://localhost:11434/v1",'
            '"models":{"custom":"llama3.2"},"keys":{"custom":["local-key"]}}'
        ))
        with mock.patch.object(prpleai, "migrate"), \
                mock.patch.object(prpleai, "CONFIG_PATH", "/tmp/legacy-prpleai-config.json"), \
                mock.patch("builtins.open", cfg_file):
            cfg = prpleai.load_config()
        self.assertEqual(prpleai.PROVIDERS, ("google", "groq", "openrouter", "claude", "chatgpt"))
        self.assertEqual(cfg["provider"], "google")
        self.assertNotIn("custom", cfg["models"])
        self.assertNotIn("custom", cfg["keys"])
        self.assertNotIn("custom_url", cfg)

    def test_provider_selection_opens_key_management_after_setting_provider(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        seen = []
        with mock.patch.object(prpleai, "save_config"), \
                mock.patch.object(prpleai, "manage_keys",
                                  side_effect=lambda config, provider: seen.append((config["provider"], provider))):
            prpleai.command(cfg, "/provider", "groq", [], [])
        self.assertEqual(seen, [("groq", "groq")])

    def test_continue_with_google_opens_ai_studio_and_adds_a_gemini_key(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.object(prpleai, "save_config"), \
                mock.patch.object(prpleai.webbrowser, "open", return_value=True) as open_browser, \
                mock.patch.object(prpleai, "add_keys") as add_keys, \
                contextlib.redirect_stdout(io.StringIO()):
            prpleai.command(cfg, "/continue", "with Google", [], [])
        self.assertEqual(cfg["provider"], "google")
        open_browser.assert_called_once_with("https://aistudio.google.com/apikey", new=2)
        add_keys.assert_called_once_with(cfg, "google")

    def test_google_key_menu_offers_browser_sign_in(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.object(prpleai, "menu", side_effect=["Continue with Google", None]) as menu, \
                mock.patch.object(prpleai, "continue_with_google") as continue_google:
            prpleai.manage_keys(cfg, "google")
        self.assertIn("Continue with Google", menu.call_args_list[0].args[2])
        continue_google.assert_called_once_with(cfg)

    def test_account_providers_do_not_request_or_store_api_keys(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        for provider in ("claude", "chatgpt"):
            with self.subTest(provider=provider):
                self.assertEqual(prpleai.keys_for(cfg, provider), [])
                self.assertEqual(prpleai.api_key(cfg, provider), "")
                self.assertEqual(prpleai.fetch_models(cfg, provider), ["default"])

    def test_chatgpt_uses_codex_with_workspace_scoped_permissions(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        history = [{"role": "user", "content": "Update the README"}]
        completed = subprocess.CompletedProcess([], 0, "Updated the README.")
        with mock.patch.object(prpleai.shutil, "which", return_value="/usr/bin/codex"), \
                mock.patch.object(prpleai.subprocess, "run", return_value=completed) as run:
            answer = prpleai.ask_model(cfg, "chatgpt", history)
        self.assertEqual(answer["content"], "Updated the README.")
        args = run.call_args.args[0]
        self.assertEqual(args[:2], ["/usr/bin/codex", "exec"])
        self.assertIn("workspace-write", args)
        self.assertIn("on-request", args)

    def test_claude_uses_claude_code_default_permission_mode(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        history = [{"role": "user", "content": "Explain the project"}]
        completed = subprocess.CompletedProcess([], 0, "Project summary.")
        with mock.patch.object(prpleai.shutil, "which", return_value="/usr/bin/claude"), \
                mock.patch.object(prpleai.subprocess, "run", return_value=completed) as run:
            answer = prpleai.ask_model(cfg, "claude", history)
        self.assertEqual(answer["content"], "Project summary.")
        args = run.call_args.args[0]
        self.assertEqual(args[:4], ["/usr/bin/claude", "-p", "--permission-mode", "default"])

    def test_account_provider_auth_uses_the_official_cli(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        completed = subprocess.CompletedProcess([], 0)
        with mock.patch.object(prpleai.shutil, "which", return_value="/usr/bin/claude"), \
                mock.patch.object(prpleai.subprocess, "run", return_value=completed) as run, \
                mock.patch.object(prpleai, "menu", return_value="Sign in with Claude Code"):
            prpleai.manage_keys(cfg, "claude")
        run.assert_called_once_with(["/usr/bin/claude"], check=False)

    def test_account_cli_rejects_image_attachments_explicitly(self):
        with self.assertRaisesRegex(prpleai.ApiError, "Image attachments"):
            prpleai.account_prompt([{"role": "user", "content": "Describe this", "images": [["image/png", "abc"]]}])

    def test_account_provider_reports_missing_cli_without_prompting_for_a_key(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.object(prpleai.shutil, "which", return_value=None):
            with self.assertRaisesRegex(prpleai.ApiError, "claude CLI is not installed"):
                prpleai.ask_model(cfg, "claude", [{"role": "user", "content": "Hello"}])

    def test_fallback_prefers_capable_available_provider_model(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        models = ["gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash"]
        with mock.patch.object(prpleai, "fetch_models", return_value=models):
            self.assertEqual(
                prpleai.fallback_model(cfg, "google", "missing-model", set()),
                "gemini-2.5-flash",
            )

    def test_disabling_fallback_does_not_change_models(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["fallback"] = False
        cfg["keys"]["google"] = ["test-key"]
        with mock.patch.object(prpleai, "ask_model", side_effect=prpleai.ApiError(400, "bad model")), \
                mock.patch.object(prpleai, "fallback_model") as fallback, \
                mock.patch.object(prpleai, "say"):
            with self.assertRaises(prpleai.ApiError):
                prpleai.ask_with_backup(cfg, "google", [], set(), set())
        fallback.assert_not_called()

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

    def test_network_error_retries_same_model_step_after_waiting(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["google"] = ["test-key"]
        reply = {"role": "assistant", "content": "resumed", "tool_calls": []}
        history = [{"role": "user", "content": "continue this", "images": []}]
        tried, tried_models = set(), set()
        with mock.patch.object(prpleai, "ask_model", side_effect=[prpleai.ApiError(0, "offline"), reply]) as ask, \
                mock.patch.object(prpleai, "wait_for_network") as wait, \
                mock.patch.object(prpleai, "say"):
            result, provider = prpleai.ask_with_backup(cfg, "google", history, tried, tried_models)
        self.assertEqual((result, provider), (reply, "google"))
        self.assertEqual(ask.call_count, 2)
        self.assertEqual(ask.call_args_list[0].args[:3], ask.call_args_list[1].args[:3])
        wait.assert_called_once_with(cfg, 1)

    def test_service_unavailable_retries_with_increasing_delays(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["google"] = ["test-key"]
        reply = {"role": "assistant", "content": "ready", "tool_calls": []}
        with mock.patch.object(prpleai, "ask_model",
                               side_effect=[prpleai.ApiError(503, "busy"),
                                            prpleai.ApiError(503, "busy"), reply]), \
                mock.patch.object(prpleai, "wait_for_network") as wait, \
                mock.patch.object(prpleai, "say"):
            result, provider = prpleai.ask_with_backup(cfg, "google", [], set(), set())
        self.assertEqual((result, provider), (reply, "google"))
        self.assertEqual([call.args[1] for call in wait.call_args_list], [1, 2])

    def test_network_wait_displays_reconnection_message(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        output = io.StringIO()
        with mock.patch.object(prpleai.sys, "stdout", output), mock.patch.object(prpleai.time, "sleep"):
            prpleai.wait_for_network(cfg, 0)
        self.assertIn("Waiting for the network", output.getvalue())

    def test_model_list_request_retries_network_failure(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = b'{"ok":true}'
        with mock.patch.object(prpleai.urllib.request, "urlopen",
                               side_effect=[OSError("offline"), response]), \
                mock.patch.object(prpleai, "wait_for_network") as wait:
            self.assertEqual(prpleai.request("https://example.com/models", {}, cfg=cfg), {"ok": True})
        wait.assert_called_once_with(cfg, 1)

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

    def test_banner_renders_simple_logo(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["anim"] = False
        output = io.StringIO()
        with mock.patch.object(prpleai.shutil, "get_terminal_size", return_value=mock.Mock(columns=80)), \
                contextlib.redirect_stdout(output):
            prpleai.banner(cfg)
        self.assertIn("Prple AI", output.getvalue())
        self.assertNotIn("▐", output.getvalue())
        self.assertNotIn("░", output.getvalue())

    def test_banner_animates_a_sparkle_around_the_logo_in_a_terminal(self):
        class TtyOutput(io.StringIO):
            def isatty(self):
                return True

        cfg = copy.deepcopy(prpleai.DEFAULTS)
        output = TtyOutput()
        with mock.patch.object(prpleai.shutil, "get_terminal_size", return_value=mock.Mock(columns=80)), \
                mock.patch.object(prpleai.time, "sleep") as sleep, \
                contextlib.redirect_stdout(output):
            prpleai.banner(cfg)
        self.assertIn("✦", output.getvalue())
        self.assertGreater(sleep.call_count, 1)

    def test_chat_history_is_automatically_persisted_and_restored(self):
        with tempfile.TemporaryDirectory() as directory, \
                mock.patch.object(prpleai, "SESSION_DIR", directory), \
                mock.patch.object(prpleai, "ACTIVE_SESSION_ID", None):
            messages = [{"role": "user", "content": "Build a small tool"}]
            prpleai.save_session(messages)
            session_id = prpleai.ACTIVE_SESSION_ID
            self.assertEqual(prpleai.load_active_session(), messages)
            self.assertEqual(prpleai.list_sessions()[0]["id"], session_id)
            self.assertTrue(os.path.isfile(os.path.join(directory, ".active")))

    def test_chat_history_saves_a_concise_purpose_title(self):
        with tempfile.TemporaryDirectory() as directory, \
                mock.patch.object(prpleai, "SESSION_DIR", directory), \
                mock.patch.object(prpleai, "ACTIVE_SESSION_ID", None):
            messages = [{"role": "user", "content": "Fix the login flow. Also update the docs."}]
            prpleai.save_session(messages)
            self.assertEqual(prpleai.list_sessions()[0]["title"], "Fix the login flow.")

    def test_history_continues_legacy_saved_chats(self):
        with tempfile.TemporaryDirectory() as directory, \
                mock.patch.object(prpleai, "SESSION_DIR", directory), \
                mock.patch.object(prpleai, "ACTIVE_SESSION_ID", None):
            messages = [{"role": "user", "content": "Earlier request"}]
            with open(os.path.join(directory, "old-chat.json"), "w", encoding="utf-8") as f:
                json.dump(messages, f)
            choices = iter([None, "Continue"])

            def choose(cfg, title, options):
                choice = next(choices)
                return options[0] if choice is None else choice

            history, pending = [], ["attachment.txt"]
            with mock.patch.object(prpleai, "menu", side_effect=choose), contextlib.redirect_stdout(io.StringIO()):
                prpleai.command(copy.deepcopy(prpleai.DEFAULTS), "/history", "", history, pending)
            self.assertEqual(history, messages)
            self.assertEqual(pending, [])
            self.assertEqual(prpleai.ACTIVE_SESSION_ID, "old-chat")

    def test_history_can_delete_a_chat_and_removes_save_load_commands(self):
        with tempfile.TemporaryDirectory() as directory, \
                mock.patch.object(prpleai, "SESSION_DIR", directory), \
                mock.patch.object(prpleai, "ACTIVE_SESSION_ID", None):
            with open(os.path.join(directory, "old-chat.json"), "w", encoding="utf-8") as f:
                json.dump([{"role": "user", "content": "Earlier request"}], f)
            prpleai.set_active_session("old-chat")
            choices = iter([None, "Delete", "Delete"])

            def choose(cfg, title, options):
                choice = next(choices)
                return options[0] if choice is None else choice

            history, pending = [{"role": "user", "content": "Earlier request"}], ["attachment.txt"]
            with mock.patch.object(prpleai, "menu", side_effect=choose), contextlib.redirect_stdout(io.StringIO()):
                prpleai.command(copy.deepcopy(prpleai.DEFAULTS), "/history", "", history, pending)
            self.assertFalse(os.path.exists(os.path.join(directory, "old-chat.json")))
            self.assertEqual(history, [])
            self.assertEqual(pending, [])
            self.assertIsNone(prpleai.ACTIVE_SESSION_ID)
            self.assertIn("/history", prpleai.HELP)
            self.assertNotIn("/save", prpleai.HELP)
            self.assertNotIn("/load", prpleai.HELP)
            with contextlib.redirect_stdout(io.StringIO()) as output:
                prpleai.command(copy.deepcopy(prpleai.DEFAULTS), "/save", "unused", [], [])
            self.assertIn("Unknown command", output.getvalue())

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
