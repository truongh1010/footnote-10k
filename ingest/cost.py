# USD per 1M tokens: (input, output)
PRICES_PER_MTOK = {
  "text-embedding-3-small": (0.02, 0.0),
  "gpt-6-luna": (0.10, 0.50),
}


def cost(model: str, input_tokens: int, output_tokens: int = 0) -> float:
  input_price, output_price = PRICES_PER_MTOK[model]
  return (input_tokens * input_price + output_tokens * output_price) / 1_000_000