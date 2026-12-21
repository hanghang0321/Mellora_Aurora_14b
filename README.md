<p align="center"><strong>HUG &amp; SLEEP</strong></p>

<h1 align="center">Mellora Aurora 14B</h1>

<p align="center">
  <em>Stay grown. Stay soft.</em><br>
  <strong>长大，不必褪去柔软。</strong>
</p>

<p align="center">
  面向中文日常陪伴的对话模型<br>
  <code>v0.1.0 Experimental</code> · <code>Qwen3-14B</code> · <code>BF16</code>
</p>

<p align="center"><strong>🐻 来坐一会儿。想说的事，可以慢慢讲。</strong></p>

<p align="center">
  <strong><a href="https://huggingface.co/hangnnn/Mellora_Aurora_14b">🤗 Hugging Face · 模型卡与权重</a></strong>
</p>

<p align="center">
  <a href="#设计理念">设计理念</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#评估与局限">评估与局限</a> ·
  <a href="README.en.md">English</a>
</p>

---

## 设计理念

有时想聊聊今天那碗好吃的面，有时只想把一件委屈的事慢慢讲完。Mellora Aurora 想给这些不同的时刻都留个位置。这是一个面向中文闲聊、情绪表达和多轮交流的陪伴实验，希望对话自然、平等，也有分寸。

- **先把故事听完。** 用户想聊一聊时，先回应眼前具体的感受。用户主动询问时，再一起想个可行的办法。
- **让语气跟着上下文走。** 日常可以轻松，认真时也能聊得直接。玩笑、分歧和安静的时刻都有位置。
- **尊重对话中的变化。** 用户改了称呼、收起玩笑，或要求停用一句口头禅，后续回复应及时调整。

## 模型概览

| 项目 | 规格 |
| --- | --- |
| 模型标识 | `Mellora_Aurora_14b` |
| 版本 | `v0.1.0 Experimental` |
| 基座 | [Qwen3-14B 固定版本](https://huggingface.co/Qwen/Qwen3-14B/tree/40c069824f4251a91eefaf281ebe4c544efd3e18) |
| 参数量 | 14,768,307,200 |
| 合并方式 | 标准 LoRA，`r=16`，`alpha=16`，覆盖 40 层的 7 个投影模块。以 FP32 计算合并，保存为 BF16 |
| 权重 | 完整合并的 Safetensors，张量约 29.54 GB |
| Hugging Face 权重 | [固定提交 · 23 个权重分片](https://huggingface.co/hangnnn/Mellora_Aurora_14b/tree/24da90bdb20c94f7056b613b8c2c3a3b23e1ab7e) |

## 快速开始

在仓库根目录执行下面的命令，从固定提交下载合并权重、校验文件并开始离线聊天。

```bash
python -m pip install -r requirements.txt
hf download hangnnn/Mellora_Aurora_14b --revision 24da90bdb20c94f7056b613b8c2c3a3b23e1ab7e --local-dir ./Mellora_Aurora_14b --exclude .gitattributes
python scripts/verify.py ./Mellora_Aurora_14b --allow-hf-cache
python examples/chat.py ./Mellora_Aurora_14b --offline
```

在多轮聊天里输入 `/clear` 清空历史，输入 `/quit` 结束会话。也可以复制下面的独立示例，直接用 Transformers 运行一轮对话。

```bash
python -m pip install torch "transformers==4.57.6" accelerate safetensors
```

下面是一条可以自行替换的试聊输入。脚本关闭思考模式，并打印模型实际生成的新内容。

```python
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_dir = Path("Mellora_Aurora_14b").resolve()
tokenizer = AutoTokenizer.from_pretrained(
    model_dir, local_files_only=True, trust_remote_code=False
)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    dtype="auto",
    device_map="auto",
    use_safetensors=True,
    local_files_only=True,
    trust_remote_code=False,
).eval()

messages = [{"role": "user", "content": "今天有点累，想说会儿话。先听我讲讲，好吗？"}]
inputs = tokenizer.apply_chat_template(
    messages,
    add_generation_prompt=True,
    enable_thinking=False,
    tokenize=True,
    return_dict=True,
    return_tensors="pt",
).to(model.device)

with torch.inference_mode():
    output_ids = model.generate(
        input_ids=inputs["input_ids"],
        attention_mask=inputs["attention_mask"],
        max_new_tokens=192, do_sample=True,
        temperature=0.7, top_p=0.8, top_k=20,
        pad_token_id=tokenizer.eos_token_id,
    )

reply_ids = output_ids[0, inputs["input_ids"].shape[-1]:]
print(tokenizer.decode(reply_ids, skip_special_tokens=True).strip())
```

BF16 权重自身约占 29.54 GB，还需为 KV 缓存和计算预留空间。单张 24 GB 显卡无法完整容纳全部 BF16 权重，`device_map="auto"` 可根据可用资源通过 CPU 卸载部分权重。

下载、校验、离线运行与常见报错见[部署指南](docs/deployment.md)。合并细节见[模型说明](docs/model.md)。

## 评估与局限

**历史候选。** 在 4-bit 基座上挂载 Profile-02 的版本跑过 86 道回归题。1 道题触发硬约束，模型在用户要求停止使用特定笑声之后仍继续使用。该候选未晋级，尚未经双专家验证。

**本次合并版。** 23 个权重分片通过完整性校验，7 组短生成通过自动检查。人工复核发现，紧急情境的回复在判断撤离路线是否安全之前就建议撤离，并在 96 token 上限处截断，未引导用户联系当地消防救援。互动中仍可能出现语气词重复、过早给建议和角色语气偏移。模型面向低风险的日常实验和产品原型，高风险场景需要人工处理和专业支持。

完整的评估范围与验收状态见[评估记录](docs/evaluation.md)。

## 来源与许可

Mellora Aurora 由 Hug &amp; Sleep 在 Qwen3-14B 上进行适配与合并。基座、派生权重与本项目新增代码和文档均采用 Apache-2.0。感谢 Qwen 团队提供基座模型与技术文档。[项目许可证](LICENSE) · [归属及修改声明](NOTICE) · [上游许可证](https://huggingface.co/Qwen/Qwen3-14B/blob/40c069824f4251a91eefaf281ebe4c544efd3e18/LICENSE)

---

## English

**Mellora Aurora 14B** is a Chinese-first companion dialogue model by **Hug & Sleep**. It explores how a conversation can make room for someone to talk, shift into practical advice when asked, and respect preferences that change across turns.

The first experimental release merges a rank-16 LoRA into Qwen3-14B and saves the full checkpoint in BF16 Safetensors. The tensors occupy approximately 29.54 GB. The local example above loads the merged checkpoint directly.

In an earlier run of 86 regression prompts, the Profile-02 adapter on the 4-bit base model violated a hard constraint by repeating a laugh the user had asked it to stop. That candidate was held back. The merged BF16 checkpoint passed file integrity checks and all seven short generation tests passed the automatic checks. Manual review found that the emergency response recommended evacuation without assessing route safety and reached the 96-token limit before advising contact with local fire services.

*Stay grown. Stay soft.*
