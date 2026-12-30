# coachaidge

## Coach Edge conversation modes

`coach_edge_app.py` defaults to **session-only** conversation continuity. The first question in a new Streamlit session creates a new OpenAI conversation. Subsequent turns in that same session reuse its ID from Streamlit session state. The app ignores conversation IDs in Adalo launch URLs and never updates conversation IDs in Adalo in this mode. An actual new Streamlit session starts a new conversation. The old OpenAI conversations are not deleted by this change.

Optional server-side setting (restart/redeploy after changing it):

| `COACH_EDGE_CONVERSATION_MODE` | Behavior |
| --- | --- |
| `session` (default) | Use a conversation ID only within the current session. |
| `stateless` | Each question is independent; do not create or pass conversation IDs; request `store=False`. |
| `persistent` | Restore the original launch-ID and Adalo-sync logic for non-athletes, opt-in only. |

The previous `COACH_EDGE_USE_CONVERSATION_ID` environment setting is superseded by this mode setting and is no longer read. Existing Adalo conversation ID values remain unchanged. Both prompt modes use this configuration; the Box Top creator is unaffected.
