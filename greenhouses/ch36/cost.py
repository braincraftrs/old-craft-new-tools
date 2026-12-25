"""What does asking cost? Prices per million tokens, December 2026."""
from math import ceil

PRICES = {"claude-opus-5-6": (4.00, 20.00),
          "claude-sonnet-5-6": (2.00, 10.00),
          "claude-haiku-5-5": (0.10, 0.50)}

def picture_tokens(width, height):
    return ceil(width / 28) * ceil(height / 28)

def month(model, pictures, size=(1400, 1050), per_question=4,
          text_in=700, text_out=1500, batch=True):
    asks = pictures / per_question
    tokens_in = pictures * picture_tokens(*size) + asks * text_in
    tokens_out = asks * text_out          # includes the thinking
    price_in, price_out = PRICES[model]
    total = (tokens_in * price_in + tokens_out * price_out) / 1e6
    return total * (0.5 if batch else 1)

if __name__ == "__main__":
    print("one 1400 x 1050 picture:", picture_tokens(1400, 1050), "tokens")
    for model in PRICES:
        print(f"{model:<19} 12 pictures a day: "
              f"${month(model, 360):5.2f} a month")
