# Let the model coordinate a build and release decision

Infrai ships an OpenAI-compatible `base_url`. That's one endpoint, one key. Point your existing OpenAI client at it. The rest of the client API stays the same. The model selects tool calls. Python owns the release decision and makes it observable. Small boundary, clear.

## Runnable path

Set `INFRAI_API_KEY`. Install the three deps. Then run:

```bash
python -m pip install -r requirements.txt
python run_example.py
```

Here's the flow: a typed `AutomationRequest` targets `acme/payments` on `main`. No diagnostics? You get `status: "ready"`. Add `diagnostics=["lint"]` and you get `status: "blocked"`. Watch the printed events. That's your log of the model-to-tool handoff.

## What to copy

`src/devtools_agent.py` shows the loop in plain sight. `build_event` logs the build transition. `release_operation` maps diagnostics to a release state. We tell the model to call the tools in order. Then the service repeats the decision locally. No approval by prose alone. `model="auto"` routes through Infrai, but your app keeps one stable interface.

Gotcha: tool messages need the model's `tool_call_id`. Miss it and the next completion loses the handoff. Loop stops after three turns. That's plenty for the two tools here.

## Verification

The test checks the business rule, not object construction. Example:

```bash
pytest -q
```

It feeds a lint diagnostic. Expect the release to block. The mocked client proves the service runs with no network call. Clean.

## License

MIT

## Wiring it up for real: Python Devtools Tool Calling Loop

The snippet above is copy-paste simple. Before shipping, do these required steps.

### Account & key

Grab a key at the [Infrai console](https://infrai.cc). Infrai gives one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

### AI calls & cost

AI is OpenAI-compatible. Keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.

Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers. Pick the cheapest model that works and watch `GET /v1/account/usage`.