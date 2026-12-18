from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

MINUTE_WINDOW_SECONDS = 60
MINUTE_TOKEN_LIMIT = 5000


class TokenLimitExceededError(Exception):
    def __init__(self, message: str = "You've used up all your tokens for the minute."):
        self.message = message
        super().__init__(message)


# All usage statistics are stored in RAM
usage_data = defaultdict(
    lambda: {
        "total_requests": 0,
        "model_requests": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "predicted_steps": 0,
    }
)

# Sliding 60-second window of consumed tokens per API key: deque[(datetime, tokens)]
minute_token_events: dict[str, deque[tuple[datetime, int]]] = defaultdict(deque)


def _normalize_key(api_key: str | None) -> str | None:
    if not api_key:
        return None
    normalized = api_key.strip()
    return normalized if normalized else None


def _prune_old_events(key: str, now: datetime) -> deque[tuple[datetime, int]]:
    events = minute_token_events[key]
    cutoff = now - timedelta(seconds=MINUTE_WINDOW_SECONDS)
    while events and events[0][0] <= cutoff:
        events.popleft()
    return events


def get_minute_tokens_used(api_key: str | None) -> int:
    key = _normalize_key(api_key)
    if key is None:
        return 0
    now = datetime.now(timezone.utc)
    events = _prune_old_events(key, now)
    return sum(tokens for _, tokens in events)


def check_minute_token_limit(api_key: str | None, limit: int = MINUTE_TOKEN_LIMIT) -> None:
    key = _normalize_key(api_key)
    if key is None:
        return
    used = get_minute_tokens_used(key)
    if used >= limit:
        raise TokenLimitExceededError("You've used up all your tokens for the minute.")


def record_minute_tokens(api_key: str | None, tokens: int) -> None:
    key = _normalize_key(api_key)
    if key is None or tokens <= 0:
        return
    now = datetime.now(timezone.utc)
    events = _prune_old_events(key, now)
    events.append((now, int(tokens)))


def record_request(api_key: str):
    key = _normalize_key(api_key)
    if key is None:
        return
    usage_data[key]["total_requests"] += 1


def record_model_usage(
    api_key: str,
    input_tokens: int,
    output_tokens: int,
    prediction_length: int,
):
    key = _normalize_key(api_key)
    if key is None:
        return

    in_tok = int(input_tokens)
    out_tok = int(output_tokens)
    total_tok = in_tok + out_tok

    stats = usage_data[key]
    stats["model_requests"] += 1
    stats["input_tokens"] += in_tok
    stats["output_tokens"] += out_tok
    stats["total_tokens"] += total_tok
    stats["predicted_steps"] += int(prediction_length)

    record_minute_tokens(key, total_tok)


def get_usage(api_key: str):
    key = _normalize_key(api_key)
    stats = (
        usage_data[key]
        if key is not None
        else {
            "total_requests": 0,
            "model_requests": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "predicted_steps": 0,
        }
    )

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "minute_token_limit": MINUTE_TOKEN_LIMIT,
        "minute_tokens_used": get_minute_tokens_used(key),
        **stats,
    }


def count_chronos_tokens(
    pipeline,
    context,
    prediction_length: int,
    num_samples: int = 20,
    forecast=None,
):
    if context.ndim == 1:
        context = context.unsqueeze(0)

    _, attention_mask, _ = pipeline.tokenizer.context_input_transform(context)
    input_tokens = int(attention_mask.sum().item())

    batch_size = context.shape[0]
    if forecast is not None and forecast.ndim >= 3:
        actual_samples = int(forecast.shape[1])
        actual_steps = int(forecast.shape[2])
        output_tokens = batch_size * actual_samples * actual_steps
    else:
        output_tokens = int(batch_size * num_samples * prediction_length)

    return input_tokens, output_tokens