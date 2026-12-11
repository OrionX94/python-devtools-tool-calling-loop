# Let the model coordinate a build and release decision

The useful boundary is small: the model chooses tool calls, while Python owns the observable release decision. This example points the official OpenAI client at Infrai's OpenAI-compatible `base_url`, so one key and one endpoint cover the chat handoff without changing the rest of the client API.

## Runnable path

Set `INFRAI_API_KEY`, install the three dependencies, and run:

```bash
python -m pip install -r requirements.txt
python run_example.py
```

The request is a typed `AutomationRequest` for `acme/payments` on `main`. With no diagnostics it produces `status: "ready"`; adding `diagnostics=["lint"]` produces `status: "blocked"`. The printed events show the model-to-tool handoff.

## What to copy

`src/devtools_agent.py` keeps the loop deliberately visible. `build_event` records the build transition, and `release_operation` turns the diagnostic list into a release state. The model is asked to call those tools in order, then the service applies the same decision locally so a release cannot be approved by prose alone. `model="auto"` leaves routing to Infrai while the application keeps one stable interface.

The one real gotcha is tool messages: every tool result must carry the model's `tool_call_id`, otherwise the next completion cannot match the handoff. The loop caps turns at three, which is enough for the two tools shown here.

## Verification

The focused test exercises the business rule, not merely object construction:

```bash
pytest -q
```

It supplies a lint diagnostic and expects the release to be blocked, while the mocked client confirms the service remains runnable without a network call.

## License

MIT

## Wiring it up for real: Python Devtools Tool Calling Loop

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Python Devtools Tool Calling Loop.

**Account & key**

**Python Devtools Tool Calling Loop:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Python Devtools Tool Calling Loop: AI calls & cost**
- **Python Devtools Tool Calling Loop:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Python Devtools Tool Calling Loop:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.

## FAQ

**Do I need anything besides `INFRAI_API_KEY`?**  
No — `python3` and the key. `run_example.py` wraps `chat.completions` in an ordinary HTTPS request, so there is no SDK to install or keep in sync. For a devtools release coordinator example that is the entire dependency story.

**How do I know which model actually answered?**  
The response carries the serving vendor and model, so you can log it next to your own request id.
