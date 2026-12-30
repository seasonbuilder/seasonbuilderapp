# coachaidge

## Coach Edge conversation persistence

`coach_edge_app.py` runs in stateless mode by default. Each API request uses the current question and coaching context, without a conversation ID or previous chat messages. Chat messages still display for the current Streamlit session. The app ignores any conversation ID in the launch URL, does not create OpenAI conversations, and does not update conversation IDs in Adalo. Responses are requested with `store=False`.

To restore the former behavior, set `COACH_EDGE_USE_CONVERSATION_ID=true` in the Coach Edge service environment and restart/redeploy it. Existing Adalo conversation IDs are left intact. Set it to `false` or remove it to disable persistence again. This applies to both managed and code prompt modes and does not change the Box Top creator.
