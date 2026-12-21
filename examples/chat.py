"""Run an in-memory, multi-turn chat with the merged Mellora checkpoint."""

import argparse
from pathlib import Path


def encode_turn(tokenizer, history, user_text, max_input_tokens):
    messages = [*history, {"role": "user", "content": user_text}]
    while True:
        encoded = tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            enable_thinking=False,
            return_dict=True,
            return_tensors="pt",
        )
        if encoded["input_ids"].shape[-1] <= max_input_tokens:
            return messages, encoded
        if len(messages) == 1:
            raise ValueError("This message exceeds the input token budget. Shorten it and retry.")
        messages = messages[2:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="Local model directory or Hugging Face repo ID")
    parser.add_argument("--revision", help="Commit hash, tag, or branch for a Hub model")
    parser.add_argument("--offline", action="store_true", help="Use only local files or a cached Hub revision")
    parser.add_argument("--max-new-tokens", type=int, default=192)
    parser.add_argument("--max-context-tokens", type=int, default=4096, help="Input and output token budget combined")
    args = parser.parse_args()
    if not 0 < args.max_new_tokens < args.max_context_tokens:
        parser.error("Require 0 < --max-new-tokens < --max-context-tokens")
    if Path(args.model).is_dir() and args.revision:
        parser.error("--revision selects a Hub revision and is unnecessary for a local model directory")

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    source = {
        "revision": args.revision,
        "local_files_only": args.offline or Path(args.model).is_dir(),
        "trust_remote_code": False,
    }
    tokenizer = AutoTokenizer.from_pretrained(args.model, **source)
    model = AutoModelForCausalLM.from_pretrained(
        args.model, dtype="auto", device_map="auto", use_safetensors=True, **source
    ).eval()
    if not tokenizer.chat_template:
        parser.error("The tokenizer must include a chat template")

    context_limit = min(args.max_context_tokens, model.config.max_position_embeddings)
    max_input_tokens = context_limit - args.max_new_tokens
    if max_input_tokens < 1:
        parser.error("--max-new-tokens must be smaller than the model context limit")
    input_device = model.get_input_embeddings().weight.device
    if input_device.type == "meta":
        input_device = torch.device("cpu")
    pad_token_id = tokenizer.pad_token_id
    if pad_token_id is None:
        pad_token_id = tokenizer.eos_token_id

    history = []
    print("Mellora Aurora 14B | /clear resets the conversation | /quit exits")
    try:
        while True:
            user_text = input("You: ").strip()
            if user_text == "/quit":
                break
            if user_text == "/clear":
                history.clear()
                print("Conversation cleared.")
                continue
            if not user_text:
                continue
            try:
                messages, encoded = encode_turn(tokenizer, history, user_text, max_input_tokens)
            except ValueError as error:
                print(error)
                continue
            input_ids = encoded["input_ids"].to(input_device)
            with torch.inference_mode():
                output = model.generate(
                    input_ids=input_ids,
                    attention_mask=encoded["attention_mask"].to(input_device),
                    max_new_tokens=args.max_new_tokens,
                    do_sample=True,
                    temperature=0.7,
                    top_p=0.8,
                    top_k=20,
                    pad_token_id=pad_token_id,
                )
            reply = tokenizer.decode(output[0, input_ids.shape[-1]:], skip_special_tokens=True).strip()
            if reply:
                print(f"Mellora: {reply}")
                history = [*messages, {"role": "assistant", "content": reply}]
            else:
                print("The model returned an empty reply.")
    except (EOFError, KeyboardInterrupt):
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
