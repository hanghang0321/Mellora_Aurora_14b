<p align="center"><strong>HUG &amp; SLEEP</strong></p>

<h1 align="center">Mellora Aurora 14B</h1>

<p align="center">
  <strong>Stay grown. Stay soft.</strong><br>
  <em>长大，不必褪去柔软。</em>
</p>

<p align="center">Chinese-first companion dialogue · <code>v0.1.0 Experimental</code> · <code>BF16</code></p>

<p align="center"><strong>🐻 Come sit for a bit. Take your time.</strong></p>

<p align="center">
  <strong><a href="https://huggingface.co/hangnnn/Mellora_Aurora_14b">🤗 Hugging Face · Model card and weights</a></strong>
</p>

<p align="center">
  <a href="README.md">简体中文</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#evaluation-and-limitations">Evaluation</a>
</p>

---

Some days you want to tell someone about an unusually good bowl of noodles. Other days you need a little time to talk through something that bothered you. Mellora Aurora is a Chinese-first conversational adaptation of Qwen3-14B that explores how a model can follow the pace of a conversation, give someone room to talk, and respond when their preferences change.

## Model at a glance

| Item | Release specification |
| --- | --- |
| Model identifier | `Mellora_Aurora_14b` |
| Version | `v0.1.0 Experimental` |
| Base | [Qwen3-14B at the pinned revision](https://huggingface.co/Qwen/Qwen3-14B/tree/40c069824f4251a91eefaf281ebe4c544efd3e18) |
| Parameters | 14,768,307,200 |
| Adaptation | Standard LoRA with rank 16 and alpha 16, applied to seven projections in each of 40 layers |
| Weights | Fully merged BF16 Safetensors, approximately 29.54 GB of tensor data |
| Hugging Face | [Pinned snapshot · 23 weight shards](https://huggingface.co/hangnnn/Mellora_Aurora_14b/tree/24da90bdb20c94f7056b613b8c2c3a3b23e1ab7e) |

## Quick start

From the repository root, download the pinned model snapshot, verify the files, and start an offline chat.

```bash
python -m pip install -r requirements.txt
hf download hangnnn/Mellora_Aurora_14b --revision 24da90bdb20c94f7056b613b8c2c3a3b23e1ab7e --local-dir ./Mellora_Aurora_14b --exclude .gitattributes
python scripts/verify.py ./Mellora_Aurora_14b --allow-hf-cache
python examples/chat.py ./Mellora_Aurora_14b --offline
```

Use `/clear` to reset the conversation and `/quit` to exit. The [one-turn Python example](README.md#快速开始) shows how to load the merged checkpoint directly, use the bundled chat template in non-thinking mode, and print the generated reply.

The 29.54 GB figure covers tensor data. Runtime memory must also accommodate the KV cache and temporary allocations. A single 24 GB GPU requires some weights to be placed elsewhere. The [deployment guide](docs/deployment.md) covers CPU offload and troubleshooting.

## Evaluation and limitations

The Profile-02 adapter on the 4-bit base model was tested on 86 regression prompts. One prompt triggered a hard constraint violation when the model kept using a laugh the user had asked it to stop. That candidate did not advance to dual-evaluator testing. The merged BF16 checkpoint passed file integrity checks and all seven short generation tests passed the automatic checks. Manual review found that the emergency response recommended evacuation without assessing route safety and reached the 96-token limit before advising contact with local fire services.

Repeated speech habits, unsolicited advice, persona drift across turns and inadequate responses in urgent situations remain important limitations. The model is intended for experimental everyday dialogue and product prototypes. High-risk situations call for human judgment and professional support. [Evaluation notes](docs/evaluation.md) · [Model details](docs/model.md)

## Attribution and license

Hug &amp; Sleep adapted and merged the model from Qwen3-14B. The base model, derived weights, and new project code and documentation use the Apache-2.0 license. Thank you to the Qwen team for the base model and documentation. [Project license](LICENSE) · [Attribution and changes](NOTICE) · [Upstream license](https://huggingface.co/Qwen/Qwen3-14B/blob/40c069824f4251a91eefaf281ebe4c544efd3e18/LICENSE)
