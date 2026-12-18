import contextlib
import copy
import io
import json
import os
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
        self.assertEqual(
            prpleai.PROVIDERS,
            ("google", "groq", "openrouter", "claude", "openai", "cerebras", "nvidia", "github", "mistral"),
        )
        self.assertEqual(cfg["provider"], "google")
        self.assertNotIn("custom", cfg["models"])
        self.assertNotIn("custom", cfg["keys"])
        self.assertNotIn("custom_url", cfg)

    def test_existing_default_websearch_setting_is_migrated_to_enabled(self):
        cfg_file = mock.mock_open(read_data='{"websearch": false}')
        with mock.patch.object(prpleai, "migrate"), \
                mock.patch.object(prpleai, "CONFIG_PATH", "/tmp/legacy-prpleai-config.json"), \
                mock.patch("builtins.open", cfg_file):
            cfg = prpleai.load_config()
        self.assertTrue(cfg["websearch"])
        self.assertEqual(cfg["config_version"], 2)

    def test_old_default_rules_are_replaced_with_terminal_agent_rules(self):
        rules_file = mock.mock_open(read_data=prpleai.LEGACY_DEFAULT_INSTRUCTIONS)
        with mock.patch.object(prpleai, "INSTRUCTIONS_PATH", "/tmp/legacy-prpleai-instructions.txt"), \
                mock.patch("builtins.open", rules_file):
            self.assertEqual(prpleai.read_rules(), prpleai.DEFAULT_INSTRUCTIONS)

    def test_custom_rules_keep_terminal_defaults_and_save_token_guidance(self):
        rules_file = mock.mock_open(read_data="Prefer concise answers.")
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["savetoken"] = True
        with mock.patch.object(prpleai, "INSTRUCTIONS_PATH", "/tmp/custom-prpleai-instructions.txt"), \
                mock.patch("builtins.open", rules_file):
            instructions = prpleai.instructions(cfg)
        self.assertIn("search recent web sources first", instructions)
        self.assertIn("Additional user rules:\nPrefer concise answers.", instructions)
        self.assertIn("avoid duplicate searches or tool calls", instructions)

    def test_provider_selection_opens_key_management_after_setting_provider(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        seen = []
        with mock.patch.object(prpleai, "save_config"), \
                mock.patch.object(prpleai, "manage_keys",
                                  side_effect=lambda config, provider: seen.append((config["provider"], provider))):
            prpleai.command(cfg, "/provider", "groq", [], [])
        self.assertEqual(seen, [("groq", "groq")])

    def test_provider_environment_keys_use_vendor_api_key_names(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "claude-secret", "OPENAI_API_KEY": "openai-secret"}):
            self.assertEqual(prpleai.api_key(cfg, "claude"), "claude-secret")
            self.assertEqual(prpleai.api_key(cfg, "openai"), "openai-secret")

    def test_legacy_chatgpt_settings_are_migrated_to_openai(self):
        cfg_file = mock.mock_open(read_data=json.dumps({
            "provider": "chatgpt", "models": {"chatgpt": "gpt-4o"},
            "keys": {"chatgpt": ["legacy-key"]}, "active": {"chatgpt": 0},
        }))
        with mock.patch.object(prpleai, "migrate"), \
                mock.patch.object(prpleai, "CONFIG_PATH", "/tmp/legacy-chatgpt-config.json"), \
                mock.patch("builtins.open", cfg_file):
            cfg = prpleai.load_config()
        self.assertEqual(cfg["provider"], "openai")
        self.assertEqual(cfg["models"]["openai"], "gpt-4o")
        self.assertEqual(cfg["keys"]["openai"], ["legacy-key"])
        self.assertNotIn("chatgpt", cfg["keys"])

    def test_gpt_alias_selects_openai_and_continue_command_is_removed(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.object(prpleai, "save_config"), mock.patch.object(prpleai, "manage_keys"):
            prpleai.command(cfg, "/provider", "gpt", [], [])
        self.assertEqual(cfg["provider"], "openai")
        self.assertNotIn("/continue", prpleai.HELP)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            prpleai.command(cfg, "/continue", "with Google", [], [])
        self.assertIn("Unknown command", output.getvalue())

    def test_claude_stream_uses_anthropic_api_and_converts_tool_call(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["claude"] = ["claude-key"]
        history = [{"role": "user", "content": "Run a command", "images": []}]
        events = [
            {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
            {"type": "content_block_delta", "index": 0,
             "delta": {"type": "text_delta", "text": "Running."}},
            {"type": "content_block_start", "index": 1,
             "content_block": {"type": "tool_use", "id": "tool-1", "name": "run_shell", "input": {}}},
            {"type": "content_block_delta", "index": 1,
             "delta": {"type": "input_json_delta", "partial_json": '{"command":"pwd"}'}},
        ]
        emitted = []
        with mock.patch.object(prpleai, "stream_events", return_value=iter(events)) as stream:
            answer = prpleai.ask_model(cfg, "claude", history, emitted.append)
        args = stream.call_args.args
        self.assertEqual(args[0], "https://api.anthropic.com/v1/messages")
        self.assertEqual(args[1]["x-api-key"], "claude-key")
        self.assertEqual(args[1]["anthropic-version"], "2023-06-01")
        self.assertEqual(args[2]["messages"], [{"role": "user", "content": [{"type": "text", "text": "Run a command"}]}])
        self.assertEqual(answer["tool_calls"], [{"id": "tool-1", "name": "run_shell", "args": {"command": "pwd"}}])
        self.assertEqual(answer["content"], "Running.")
        self.assertEqual(emitted, ["Running."])

    def test_anthropic_history_converts_images_and_tool_results(self):
        history = [
            {"role": "user", "content": "Inspect this", "images": [["image/png", "abc"]]},
            {"role": "assistant", "content": "Checking.", "tool_calls": [
                {"id": "tool-1", "name": "run_shell", "args": {"command": "pwd"}}]},
            {"role": "tool", "tool_call_id": "tool-1", "name": "run_shell", "content": "/workspace"},
        ]
        messages = prpleai.to_anthropic(history)
        self.assertEqual(messages[0]["content"][0]["source"]["data"], "abc")
        self.assertEqual(messages[1]["content"][1]["type"], "tool_use")
        self.assertEqual(messages[2]["content"][0]["tool_use_id"], "tool-1")

    def test_openai_stream_uses_openai_api_and_emits_text(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["openai"] = ["openai-key"]
        events = [{"choices": [{"delta": {"content": "Hello"}}]}]
        emitted = []
        with mock.patch.object(prpleai, "stream_events", return_value=iter(events)) as stream:
            answer = prpleai.ask_model(cfg, "openai", [], emitted.append)
        self.assertEqual(stream.call_args.args[0], "https://api.openai.com/v1/chat/completions")
        self.assertEqual(stream.call_args.args[1]["Authorization"], "Bearer openai-key")
        self.assertEqual(answer["content"], "Hello")
        self.assertEqual(emitted, ["Hello"])

    def test_claude_and_openai_model_discovery_use_vendor_api_keys(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["claude"] = ["claude-key"]
        cfg["keys"]["openai"] = ["openai-key"]
        with mock.patch.object(prpleai, "request", side_effect=[
                {"data": [{"id": "claude-sonnet-4-5"}]},
                {"data": [{"id": "gpt-4.1-mini"}, {"id": "whisper-1"}]},
        ]) as request:
            self.assertEqual(prpleai.fetch_models(cfg, "claude"), ["claude-sonnet-4-5"])
            self.assertEqual(prpleai.fetch_models(cfg, "openai"), ["gpt-4.1-mini"])
        self.assertEqual(request.call_args_list[0].args[0], "https://api.anthropic.com/v1/models?limit=1000")
        self.assertEqual(request.call_args_list[0].args[1]["x-api-key"], "claude-key")
        self.assertEqual(request.call_args_list[1].args[1]["Authorization"], "Bearer openai-key")

    def test_new_provider_environment_keys(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        variables = {
            "CEREBRAS_API_KEY": "cerebras-key",
            "NVIDIA_API_KEY": "nvidia-key",
            "MISTRAL_API_KEY": "mistral-key",
        }
        with mock.patch.dict(os.environ, variables):
            self.assertEqual(prpleai.api_key(cfg, "cerebras"), "cerebras-key")
            self.assertEqual(prpleai.api_key(cfg, "nvidia"), "nvidia-key")
            self.assertEqual(prpleai.api_key(cfg, "mistral"), "mistral-key")

    def test_openai_compatible_providers_use_their_native_api_endpoints(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        expected = {
            "cerebras": "https://api.cerebras.ai/v1/chat/completions",
            "nvidia": "https://integrate.api.nvidia.com/v1/chat/completions",
            "mistral": "https://api.mistral.ai/v1/chat/completions",
        }
        for provider, endpoint in expected.items():
            with self.subTest(provider=provider):
                cfg["keys"][provider] = [f"{provider}-key"]
                events = [{"choices": [{"delta": {"content": "ready"}}]}]
                with mock.patch.object(prpleai, "stream_events", return_value=iter(events)) as stream:
                    answer = prpleai.ask_model(cfg, provider, [])
                self.assertEqual(stream.call_args.args[0], endpoint)
                self.assertEqual(stream.call_args.args[1]["Authorization"], f"Bearer {provider}-key")
                self.assertEqual(answer["content"], "ready")

    def test_new_provider_model_discovery_uses_provider_catalogs_and_auth(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        expected = {
            "cerebras": ("https://api.cerebras.ai/v1/models", {"data": [{"id": "llama-3.3-70b"}]}),
            "nvidia": ("https://integrate.api.nvidia.com/v1/models", {"data": [{"id": "meta/llama-3.3-70b-instruct"}]}),
            "mistral": ("https://api.mistral.ai/v1/models", {"data": [{"id": "mistral-small-latest"}]}),
        }
        for provider, (endpoint, response) in expected.items():
            with self.subTest(provider=provider):
                cfg["keys"][provider] = [f"{provider}-key"]
                with mock.patch.object(prpleai, "request", return_value=response) as request:
                    models = prpleai.fetch_models(cfg, provider)
                self.assertEqual(models, [response[0]["id"] if isinstance(response, list)
                                          else response["data"][0]["id"]])
                self.assertEqual(request.call_args.args[0], endpoint)
                self.assertEqual(request.call_args.args[1]["Authorization"], f"Bearer {provider}-key")

    def test_retired_github_models_fails_clearly_without_api_calls_or_key_prompt(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.object(prpleai, "request") as request, \
                mock.patch.object(prpleai, "stream_events") as stream:
            with self.assertRaises(prpleai.ApiError) as models_error:
                prpleai.fetch_models(cfg, "github")
            with self.assertRaises(prpleai.ApiError) as inference_error:
                prpleai.ask_model(cfg, "github", [])
        self.assertEqual(models_error.exception.code, 410)
        self.assertEqual(inference_error.exception.code, 410)
        self.assertIn("retired", str(inference_error.exception))
        request.assert_not_called()
        stream.assert_not_called()
        output = io.StringIO()
        with mock.patch.object(prpleai, "menu") as menu, contextlib.redirect_stdout(output):
            prpleai.manage_keys(cfg, "github")
        menu.assert_not_called()
        self.assertIn("retired", output.getvalue())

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

    def test_rate_limit_falls_back_to_another_configured_provider(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["google"] = ["google-key"]
        cfg["keys"]["openai"] = ["openai-key"]
        reply = {"role": "assistant", "content": "ready", "tool_calls": []}
        with mock.patch.object(prpleai, "ask_model",
                               side_effect=[prpleai.ApiError(429, "quota exceeded"), reply]) as ask, \
                mock.patch.object(prpleai, "say"), mock.patch.object(prpleai, "save_config"):
            result, provider = prpleai.ask_with_backup(cfg, "google", [], set(), set())
        self.assertEqual((result, provider), (reply, "openai"))
        self.assertEqual([call.args[1] for call in ask.call_args_list], ["google", "openai"])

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
        wait.assert_called_once()
        self.assertEqual(wait.call_args.args[:2], (cfg, 1))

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

    def test_service_unavailable_retries_at_most_three_times_and_reports_reason(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["google"] = ["test-key"]
        cfg["fallback"] = False
        output = io.StringIO()
        with mock.patch.object(prpleai, "ask_model", side_effect=prpleai.ApiError(503, "provider busy")) as ask, \
                mock.patch.object(prpleai, "wait_for_network") as wait, \
                mock.patch.object(prpleai.sys, "stdout", output), \
                mock.patch.object(prpleai, "say", side_effect=lambda config, role, text: print(text)):
            with self.assertRaises(prpleai.ApiError):
                prpleai.ask_with_backup(cfg, "google", [], set(), set())
        self.assertEqual(ask.call_count, 4)
        self.assertEqual(wait.call_count, 3)
        self.assertIn("HTTP 503: provider busy", output.getvalue())

    def test_retry_limit_is_shared_across_provider_fallbacks(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        cfg["keys"]["google"] = ["google-key"]
        cfg["keys"]["openai"] = ["openai-key"]
        with mock.patch.object(prpleai, "ask_model", side_effect=prpleai.ApiError(503, "busy")) as ask, \
                mock.patch.object(prpleai, "wait_for_network") as wait, \
                mock.patch.object(prpleai, "say"):
            with self.assertRaises(prpleai.ApiError):
                prpleai.ask_with_backup(cfg, "google", [], set(), set())
        self.assertEqual(ask.call_count, 5)
        self.assertEqual(wait.call_count, 3)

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
        wait.assert_called_once()
        self.assertEqual(wait.call_args.args[:2], (cfg, 1))

    def test_model_list_request_stops_after_three_retries_and_shows_error(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        output = io.StringIO()

        def unavailable(*args, **kwargs):
            raise prpleai.urllib.error.HTTPError(
                "https://example.com/models", 503, "busy", {}, io.BytesIO(b"model service busy"))

        with mock.patch.object(prpleai.urllib.request, "urlopen", side_effect=unavailable) as urlopen, \
                mock.patch.object(prpleai, "wait_for_network") as wait, \
                mock.patch.object(prpleai.sys, "stdout", output), \
                mock.patch.object(prpleai, "say", side_effect=lambda config, role, text: print(text)):
            with self.assertRaises(prpleai.ApiError):
                prpleai.request("https://example.com/models", {}, cfg=cfg)
        self.assertEqual(urlopen.call_count, 4)
        self.assertEqual(wait.call_count, 3)
        self.assertIn("HTTP 503: model service busy", wait.call_args.args[2])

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
        output = io.StringIO()
        with mock.patch.object(prpleai.shutil, "get_terminal_size", return_value=mock.Mock(columns=80)), \
                contextlib.redirect_stdout(output):
            prpleai.banner(cfg)
        self.assertIn("PRPLE AI", output.getvalue())
        self.assertIn("╭──────────────╮", output.getvalue())
        self.assertNotIn("▐", output.getvalue())
        self.assertNotIn("░", output.getvalue())

    def test_banner_never_animates_around_the_logo_in_a_terminal(self):
        class TtyOutput(io.StringIO):
            def isatty(self):
                return True

        cfg = copy.deepcopy(prpleai.DEFAULTS)
        output = TtyOutput()
        with mock.patch.object(prpleai.shutil, "get_terminal_size", return_value=mock.Mock(columns=80)), \
                mock.patch.object(prpleai.time, "sleep") as sleep, \
                contextlib.redirect_stdout(output):
            prpleai.banner(cfg)
        self.assertNotIn("✦", output.getvalue())
        sleep.assert_not_called()

    def test_save_token_mode_trims_request_context_without_changing_saved_history(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        history = []
        for i in range(5):
            history.extend([
                {"role": "user", "content": f"request {i}"},
                {"role": "tool", "content": "x" * 5000},
            ])
        cfg["savetoken"] = False
        self.assertIs(prpleai.history_for_request(cfg, history), history)
        cfg["savetoken"] = True
        compact = prpleai.history_for_request(cfg, history)
        self.assertEqual(len([m for m in compact if m["role"] == "user"]), 4)
        self.assertLess(len(compact[1]["content"]), 5000)
        self.assertEqual(len(history), 10)

    def test_save_token_command_toggles_and_persists_setting(self):
        cfg = copy.deepcopy(prpleai.DEFAULTS)
        with mock.patch.object(prpleai, "save_config") as save, contextlib.redirect_stdout(io.StringIO()):
            prpleai.command(cfg, "/savetoken", "on", [], [])
        self.assertTrue(cfg["savetoken"])
        save.assert_called_once_with(cfg)
        self.assertIn("/savetoken", prpleai.HELP)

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

    def test_session_updates_keep_one_complete_active_chat(self):
        with tempfile.TemporaryDirectory() as directory, \
                mock.patch.object(prpleai, "SESSION_DIR", directory), \
                mock.patch.object(prpleai, "ACTIVE_SESSION_ID", None):
            prpleai.save_session([{"role": "user", "content": "First message"}])
            session_id = prpleai.ACTIVE_SESSION_ID
            prpleai.save_session([
                {"role": "user", "content": "First message"},
                {"role": "assistant", "content": "Saved response"},
            ])
            sessions = prpleai.list_sessions()
            self.assertEqual([session["id"] for session in sessions], [session_id])
            self.assertEqual(prpleai.load_active_session()[-1]["content"], "Saved response")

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
