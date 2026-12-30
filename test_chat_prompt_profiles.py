import unittest

from chat_prompt_profiles import (
    build_code_response_kwargs,
    build_managed_response_kwargs,
    get_box_top_profile,
    get_coach_edge_profile,
)


class ChatPromptProfileTests(unittest.TestCase):
    def test_coach_edge_routes_all_four_app_and_program_combinations(self):
        self.assertEqual(
            get_coach_edge_profile(spiritual=False, program="SB").key,
            "season_builder_values",
        )
        self.assertEqual(
            get_coach_edge_profile(spiritual=False, program="CB").key,
            "culture_builder_values",
        )
        self.assertEqual(
            get_coach_edge_profile(spiritual=True, program="SB").key,
            "season_builder_spiritual",
        )
        self.assertEqual(
            get_coach_edge_profile(spiritual=True, program="CB").key,
            "culture_builder_spiritual",
        )

    def test_unknown_program_defaults_to_season_builder(self):
        profile = get_coach_edge_profile(spiritual=False, program="unexpected")
        self.assertEqual(profile.key, "season_builder_values")

    def test_code_request_has_no_managed_prompt_reference(self):
        profile = get_coach_edge_profile(spiritual=False, program="SB")
        request = build_code_response_kwargs(
            profile=profile,
            input_items=[
                {"role": "system", "content": "User name: Taylor."},
                {"role": "user", "content": "Help me grow."},
            ],
            conversation_id="conv_test",
        )
        self.assertNotIn("prompt", request)
        self.assertEqual(request["model"], "gpt-6-luna")
        self.assertEqual(request["conversation"], "conv_test")
        self.assertTrue(request["store"])
        self.assertEqual(
            request["input"],
            [{"role": "user", "content": "Help me grow."}],
        )
        self.assertTrue(request["instructions"].startswith(profile.instructions))
        self.assertIn("User name: Taylor.", request["instructions"])
        self.assertEqual(
            request["tools"][0]["vector_store_ids"],
            ["vs_pSlnhqILn7dfy3rHgTo6fAiB"],
        )

    def test_stateless_code_requests_for_all_coach_edge_profiles(self):
        for spiritual in (False, True):
            for program in ("SB", "CB"):
                with self.subTest(spiritual=spiritual, program=program):
                    request = build_code_response_kwargs(
                        profile=get_coach_edge_profile(spiritual=spiritual, program=program),
                        input_items=[
                            {"role": "system", "content": "User name: Taylor."},
                            {"role": "user", "content": "Latest question."},
                        ],
                    )
                    self.assertNotIn("conversation", request)
                    self.assertFalse(request["store"])
                    self.assertTrue(request["stream"])
                    self.assertEqual(request["input"], [{"role": "user", "content": "Latest question."}])
                    self.assertIn("User name: Taylor.", request["instructions"])
                    self.assertEqual("tools" in request, program == "SB")

    def test_managed_prompt_supports_stateless_and_legacy_requests(self):
        input_items = [
            {"role": "system", "content": "User name: Taylor."},
            {"role": "user", "content": "Latest question."},
        ]
        for conversation_id in (None, "conv_test"):
            with self.subTest(conversation_id=conversation_id):
                request = build_managed_response_kwargs(
                    prompt_id="pmpt_test", input_items=input_items,
                    conversation_id=conversation_id,
                )
                self.assertEqual(request["prompt"], {"id": "pmpt_test"})
                self.assertEqual(request["input"], input_items)
                self.assertEqual(request["store"], bool(conversation_id))
                self.assertTrue(request["stream"])
                if conversation_id:
                    self.assertEqual(request["conversation"], conversation_id)
                else:
                    self.assertNotIn("conversation", request)

    def test_system_and_developer_messages_are_not_stored_as_conversation_input(self):
        request = build_code_response_kwargs(
            profile=get_box_top_profile(),
            input_items=[
                {"role": "system", "content": "Native language: Spanish."},
                {"role": "developer", "content": "Use the athlete's name."},
                {"role": "user", "content": "Begin."},
            ],
            conversation_id="conv_test",
        )

        self.assertEqual(
            request["input"],
            [{"role": "user", "content": "Begin."}],
        )
        self.assertIn("Native language: Spanish.", request["instructions"])
        self.assertIn("Use the athlete's name.", request["instructions"])

    def test_culture_builder_does_not_enable_file_search(self):
        request = build_code_response_kwargs(
            profile=get_coach_edge_profile(spiritual=True, program="CB"),
            input_items=[{"role": "user", "content": "Help our team."}],
            conversation_id="conv_test",
        )
        self.assertNotIn("tools", request)

    def test_box_top_preserves_low_reasoning_and_file_search(self):
        profile = get_box_top_profile()
        request = build_code_response_kwargs(
            profile=profile,
            input_items=[{"role": "user", "content": "Begin."}],
            conversation_id="conv_test",
        )
        self.assertEqual(profile.reasoning_effort, "low")
        self.assertEqual(
            request["tools"][0]["vector_store_ids"],
            ["vs_68dc1568f9f48191a1d2eb2aa6c469de"],
        )


if __name__ == "__main__":
    unittest.main()
