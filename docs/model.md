# 模型说明

[返回首页](../README.md) · [English](../README.en.md) · [评估记录](evaluation.md) · [部署指南](deployment.md)

Mellora Aurora 14B 是 Hug &amp; Sleep 在 Qwen3-14B 基座上进行的中文陪伴对话实验。目标场景涵盖日常闲聊、情绪表达和多轮交流。实验关注模型能否根据用户当下的意图和措辞变化调整回复。

## 架构与来源

| 项目 | 导出规格 |
| --- | --- |
| 标识 | `Mellora_Aurora_14b` |
| 基座 | `Qwen/Qwen3-14B`，稠密自回归语言模型 |
| 基座 revision | `40c069824f4251a91eefaf281ebe4c544efd3e18` |
| 适配器来源 | Profile-02，评估 Step 12 |
| LoRA 配置 | 标准 LoRA，秩 16，缩放参数 alpha 16 |
| 目标范围 | 40 层，每层 7 个投影，共 280 处 |
| 合并精度与保存格式 | FP32 累加，BF16 Safetensors |
| 参数量及张量数 | 14,768,307,200 个参数，443 个张量 |
| 净张量字节数 | 29,536,614,400 字节，约 29.54 GB（27.51 GiB） |

上游基座、派生权重与项目新增代码和文档均采用 Apache-2.0。派生版本由 Hug &amp; Sleep 维护，归属和具体修改见随附声明。[归属及修改声明](../NOTICE) · [Qwen3-14B 固定版本](https://huggingface.co/Qwen/Qwen3-14B/tree/40c069824f4251a91eefaf281ebe4c544efd3e18)

## 合并与文件结构

合并时将 LoRA 更新量按 `alpha / r` 缩放，在 FP32 精度下加到对应的基座权重，结果转换为 BF16 保存。推理直接载入完整权重。`model.safetensors.index.json` 将张量键映射到具体分片，下载和加载需要保留全部分片及其原始文件名。

- `config.json` 描述模型架构，`generation_config.json` 保存默认生成设置。
- `tokenizer.json`、`tokenizer_config.json`、`merges.txt` 和 `vocab.json` 提供分词与聊天模板。
- `merge_info.json` 记录基座和合并来源。`SHA256SUMS` 记录发布文件的逐文件 SHA-256 值。

## 运行方式与局限

本仓库的推理示例使用随模型提供的 Qwen3 聊天模板，将对话作为 `user` 与 `assistant` 消息传入，并在模板中关闭思考模式。旧聊天界面曾使用短聊提示、自动重试和应用层防重复处理。完整权重只有模型参数与随附配置，这些界面逻辑由应用实现。[Qwen3 非思考模式](https://huggingface.co/Qwen/Qwen3-14B#enable_thinkingfalse) · [Transformers 聊天模板](https://huggingface.co/docs/transformers/en/chat_templating)

模型可能重复口头禅，给出未经请求的建议，在多轮交流中失去原有语气，也可能在紧急情境中回应不足。关于历史候选和 BF16 合并版本的验收状态，见[评估记录](evaluation.md)。
