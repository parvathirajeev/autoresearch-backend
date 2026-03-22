import os, time, json, logging
import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
MODEL = "claude-opus-4-6"

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(anthropic.RateLimitError),
)
def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
    start = time.perf_counter()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        temperature=temperature,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    ms = round((time.perf_counter() - start) * 1000, 2)
    logger.info(f"LLM call | latency={ms}ms | tokens={response.usage.output_tokens}")
    return response.content[0].text

def parse_json(text: str, fallback: dict = None) -> dict:
    cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("JSON parse failed, using fallback")
        return fallback or {}
