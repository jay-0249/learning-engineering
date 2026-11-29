"""GenAI attribute and metric names we emit, in one place.

Source of truth: github.com/open-telemetry/semantic-conventions-genai (v0.1.0 + main,
read 25 Nov 2026). Every gen_ai.* name below is status "Development" there, so it can
still change: keeping them in one module makes a rename a one-line fix.

Why not import them from opentelemetry-semantic-conventions? Its 0.66b2 release still
ships the pre-move names (GEN_AI_USAGE_CACHE_CREATION_INPUT_TOKENS, the
gen_ai.client.token.usage histogram) and has no gen_ai.retrieval.top_k at all.
"""

# --- shared ---
OPERATION = "gen_ai.operation.name"          # Required on every GenAI span
PROVIDER = "gen_ai.provider.name"            # Required on inference spans
CONVERSATION_ID = "gen_ai.conversation.id"
AGENT_NAME = "gen_ai.agent.name"
AGENT_DESCRIPTION = "gen_ai.agent.description"
ERROR_TYPE = "error.type"                    # stable (core semconv)

# --- inference (span "chat {model}", kind CLIENT) ---
REQUEST_MODEL = "gen_ai.request.model"
REQUEST_MAX_TOKENS = "gen_ai.request.max_tokens"
RESPONSE_MODEL = "gen_ai.response.model"
RESPONSE_ID = "gen_ai.response.id"
FINISH_REASONS = "gen_ai.response.finish_reasons"
OUTPUT_TYPE = "gen_ai.output.type"
PROMPT_NAME = "gen_ai.prompt.name"
PROMPT_VERSION = "gen_ai.prompt.version"
INPUT_TOKENS = "gen_ai.usage.input_tokens"
OUTPUT_TOKENS = "gen_ai.usage.output_tokens"
CACHE_READ_TOKENS = "gen_ai.usage.cache_read.input_tokens"
CACHE_WRITE_TOKENS = "gen_ai.usage.cache_write.input_tokens"   # was cache_creation
# opt-in content (gated by OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT)
INPUT_MESSAGES = "gen_ai.input.messages"
OUTPUT_MESSAGES = "gen_ai.output.messages"
SYSTEM_INSTRUCTIONS = "gen_ai.system_instructions"

# --- tools (span "execute_tool {name}", kind INTERNAL) ---
TOOL_NAME = "gen_ai.tool.name"
TOOL_TYPE = "gen_ai.tool.type"
TOOL_DESCRIPTION = "gen_ai.tool.description"
TOOL_CALL_ID = "gen_ai.tool.call.id"
TOOL_CALL_ARGUMENTS = "gen_ai.tool.call.arguments"   # opt-in content
TOOL_CALL_RESULT = "gen_ai.tool.call.result"         # opt-in content

# --- retrieval (span "retrieval", kind INTERNAL) ---
RETRIEVAL_TOP_K = "gen_ai.retrieval.top_k"
RETRIEVAL_DOCUMENTS = "gen_ai.retrieval.documents"   # opt-in content
RETRIEVAL_QUERY = "gen_ai.retrieval.query.text"      # opt-in content

# --- evaluation event ---
EVAL_EVENT = "gen_ai.evaluation.result"
EVAL_NAME = "gen_ai.evaluation.name"
EVAL_SCORE = "gen_ai.evaluation.score.value"
EVAL_LABEL = "gen_ai.evaluation.score.label"
EVAL_EXPLANATION = "gen_ai.evaluation.explanation"

TOKEN_MODALITY = "gen_ai.token.modality"

# --- operation names ---
OP_CHAT = "chat"
OP_INVOKE_AGENT = "invoke_agent"
OP_EXECUTE_TOOL = "execute_tool"
OP_RETRIEVAL = "retrieval"
INFERENCE_OPS = {"chat", "generate_content", "text_completion", "realtime_inference"}

# --- metrics (all Development) ---
M_INFERENCE_DURATION = "gen_ai.client.inference.duration"            # histogram, s
M_OP_INPUT_TOKENS = "gen_ai.client.inference.operation.input_tokens"  # histogram, {token}
M_OP_OUTPUT_TOKENS = "gen_ai.client.inference.operation.output_tokens"
M_USAGE_INPUT_TOKENS = "gen_ai.client.inference.usage.input_tokens"   # counter, {token}
M_USAGE_OUTPUT_TOKENS = "gen_ai.client.inference.usage.output_tokens"
M_TOOL_DURATION = "gen_ai.execute_tool.duration"
M_AGENT_DURATION = "gen_ai.invoke_agent.duration"
DURATION_BUCKETS = [0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10, 30, 60]
TOKEN_BUCKETS = [1, 4, 16, 64, 256, 1024, 4096, 16384, 65536, 262144, 1048576,
                 4194304, 16777216, 67108864]

# --- our own (no semconv exists for money) ---
COST_USD = "shipwatch.cost.usd"
CACHE_HIT = "shipwatch.llm_cache.hit"
