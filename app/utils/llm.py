import time
import structlog
from openai import OpenAI, APIError
from app.utils.config import settings

logger = structlog.get_logger()

class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.LITE_LLM_KEY,
            base_url=settings.LITE_LLM_BASE_URL
        )
        self.model = settings.LLM_MODEL
        self.max_retries = 5
        self.base_delay = 1

    def generate(self, messages: list[dict], temperature: float = 0.0) -> str:
        """
        Generate a response from the LLM with exponential backoff for 429 errors.
        """
        if not settings.LLM_ENABLED:
            logger.warning("LLM is disabled via config")
            return "LLM Disabled"

        for attempt in range(self.max_retries):
            try:
                start_time = time.time()
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature
                )
                duration = time.time() - start_time
                content = response.choices[0].message.content
                
                # Basic logging
                logger.info("llm_request_success", duration=duration, model=self.model)
                return content

            except APIError as e:
                if e.status_code == 429:
                    wait_time = self.base_delay * (2 ** attempt)
                    logger.warning("llm_rate_limit", wait_time=wait_time, attempt=attempt+1)
                    time.sleep(wait_time)
                else:
                    logger.error("llm_api_error", error=str(e))
                    raise e
            except Exception as e:
                logger.error("llm_unexpected_error", error=str(e))
                raise e
        
        raise Exception("Max retries exceeded for LLM call")

llm_client = LLMClient()
