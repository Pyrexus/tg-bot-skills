# AI provider integration

The Python starter currently has a locally tested Ollama streaming mode. Do not claim hosted providers are included in that starter until the specific integration is implemented and tested in the generated project.

## Provider choices

| Provider | Credential | Primary documentation | Status in this repository |
|---|---|---|---|
| Ollama, local | None for a private local service | [Ollama API docs](https://docs.ollama.com/api) | Python template tested with mocked streaming and cancellation |
| Gemini API | Provider-issued API key | [Google Gemini API docs](https://ai.google.dev/gemini-api/docs) | Experimental until a generated integration is tested |
| xAI API, including Grok models | Provider-issued API key | [xAI API docs](https://docs.x.ai/docs) | Experimental until a generated integration is tested |

Do not hardcode model names or endpoint details from this guide. Open the provider's current official docs to choose a model, endpoint, authentication method, SDK, and applicable data/cost rules for the actual build. Pin any chosen SDK version and check its release history. Raw HTTP is a reasonable option when it avoids an unnecessary dependency and is covered by tests.

## Reusable adapter boundary

Normalize providers behind a small interface that accepts bounded input and returns text or text deltas plus a finish/error state. Keep provider-specific request construction and response parsing inside each adapter. The bot handler should own Telegram routing, user authorization, cancellation, and final delivery. Apply a timeout, output/token ceiling, rate and cost limit, and safe error message to every provider. Do not log prompts, keys, raw authorization headers, or provider URLs containing secrets.

For streaming, propagate Telegram Stop and `stopped_message_generation` cancellation to the provider request. Bound update frequency and output length, and send a final normal Telegram message so completed content persists. Treat provider failure, empty output, malformed events, and cancellation as separate outcomes. Keep conversation history off by default. If the product needs history, scope it to the right user/chat, persist it intentionally, and document retention and deletion.

## Environment variables

Generate only the chosen provider's variables and document each one in the project README.

| Variable | Required when | Source |
|---|---|---|
| `AI_PROVIDER` | AI mode is enabled | Project configuration, for example `ollama`, `gemini`, or `xai` |
| `AI_MODEL` | Hosted provider is selected | Current model catalog in the provider's official docs |
| `GEMINI_API_KEY` | Gemini is selected | Google AI Studio or the current official provider console |
| `XAI_API_KEY` | xAI is selected | xAI developer console |
| `OLLAMA_URL` | Ollama is selected and not at its local default | The user's private Ollama service endpoint |
| `OLLAMA_MODEL` | Ollama is selected | A model installed in the user's Ollama service |

Put secret values in ignored `.env` for local runs or in the hosting provider's secret store. Never print a key in an error or ask the user to send it in chat. Keep hosted-provider support experimental until the complete path has tests with mocked HTTP responses and any needed credentialed smoke test is clearly separated.
