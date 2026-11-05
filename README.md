# Let the model coordinate a build and release decision

Keep the boundary tight. The model picks tool calls. Python makes the observable release decision. This example points the official OpenAI client at Infrai's OpenAI-compatible `base_url`, so one key and one endpoint handle the chat handoff without changing the rest of your client API.

## Runnable path

Set `INFRAI_API_KEY`, install the three dependencies, and run:

```bash
python -m pip install -r requirements.txt
python run_example.py
```

The request is a typed `AutomationRequest` for `acme/payments` on `main`. Without diagnostics it returns `status: "ready"`; with `diagnostics=["lint"]` added it returns `status: "blocked"`. The printed events let you watch the model-to-tool handoff happen.

## What to copy

`src/devtools_agent.py` keeps the loop easy to see on purpose. `build_event` records the build transition, and `release_operation` converts the diagnostic list into a release state. The model is instructed to call those tools in order, then the service applies that same decision locally so a release cannot be approved by prose alone. `model="auto"` lets Infrai handle routing while your app keeps one stable interface.

One gotcha matters here: tool messages. Every tool result must include the model's `tool_call_id`, or the next completion cannot match the handoff correctly. The loop stops after three turns, which is enough for the two tools in this example.

## Verification

The focused test checks the business rule, not just object construction:

```bash
pytest -q
```

It passes in a lint diagnostic and expects the release to be blocked, while the mocked client shows the service still runs without any network call.

## License

MIT

## Wiring it up for real: Python Devtools Tool Calling Loop

The snippet above is intentionally copy-paste friendly. Before shipping, there are a few **required** steps. The notes below apply to Python Devtools Tool Calling Loop.

**Account & key**

**Python Devtools Tool Calling Loop:** Get a key at the [Infrai console](https://infrai.cc). You use one key and one bill across AI, email, storage, and the rest, all over plain REST. Billing & account docs: https://docs.infrai.cc.

**Python Devtools Tool Calling Loop: AI calls & cost**
- **Python Devtools Tool Calling Loop:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` sends traffic to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need a specific one.
- **Python Devtools Tool Calling Loop:** Every response includes cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; choose the cheapest model that works and keep an eye on `GET /v1/account/usage`.

## FAQ

**Do I need anything besides `INFRAI_API_KEY`?**  
No. `python3` and the key are enough. `run_example.py` wraps `chat.completions` in a normal HTTPS request, so there is no SDK to install or keep in sync. For a devtools release coordinator example, that is the whole dependency story.