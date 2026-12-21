# 部署指南

[返回首页](../README.md) · [模型说明](model.md) · [评估记录](evaluation.md)

## 下载与离线准备

下载时固定本次验收的 Hugging Face 提交 `24da90bdb20c94f7056b613b8c2c3a3b23e1ab7e`。[Hugging Face 快照](https://huggingface.co/hangnnn/Mellora_Aurora_14b/tree/24da90bdb20c94f7056b613b8c2c3a3b23e1ab7e)保留索引列出的全部权重分片以及配置、分词器和 `SHA256SUMS`。建议将权重放在 Git 仓库之外，并在迁移到离线机器后再运行一次完整性校验。[Hugging Face 下载文档](https://huggingface.co/docs/huggingface_hub/en/guides/download)

在仓库根目录安装依赖并下载权重，逐文件校验后启动离线聊天。也可以将下载目录和脚本参数一起换成独立模型目录的绝对路径。

```bash
python -m pip install -r requirements.txt
hf download hangnnn/Mellora_Aurora_14b --revision 24da90bdb20c94f7056b613b8c2c3a3b23e1ab7e --local-dir ./Mellora_Aurora_14b --exclude .gitattributes
python scripts/verify.py ./Mellora_Aurora_14b --allow-hf-cache
python examples/chat.py ./Mellora_Aurora_14b --offline
```

校验脚本返回非零退出码时，应核对异常文件后再加载。使用 Hugging Face CLI 下载到本地目录，目录中可能额外带有 `.cache/huggingface` 元数据。可用 `--allow-hf-cache` 允许保留该下载缓存并校验发布文件。

离线聊天时输入 `/clear` 清空会话，输入 `/quit` 退出。示例将多轮历史传给随模型提供的聊天模板。[单轮 Python 示例](../README.md#快速开始) · [Transformers 聊天模板](https://huggingface.co/docs/transformers/en/chat_templating)

## 显存与内存

- BF16 净张量约 29.54 GB（27.51 GiB）。磁盘还需容纳模型配置、分词器、下载缓存和临时文件。
- GPU 和系统内存需要为模型之外的 CUDA 工作区、KV 缓存以及分片载入过程留余量。实际峰值随推理后端、上下文、生成长度和并发数变化。
- 单张 24 GB 显卡需使用跨设备放置。`device_map="auto"` 会优先分配加速设备，再利用 CPU 和可配置的磁盘卸载空间。CPU 卸载占用系统内存，速度取决于 CPU 性能和传输带宽。[Accelerate 大模型推理](https://huggingface.co/docs/accelerate/en/usage_guides/big_modeling)

## 处理重复与常见报错

| 现象 | 排查方式 |
| --- | --- |
| 缺少模型分片 | 核对索引与下载文件名，确认目录来自同一个固定 revision |
| `SHA256SUMS` 校验失败 | 重新获取失败文件并复核 SHA-256，再尝试加载模型 |
| CUDA 显存不足 | 降低单次生成和对话历史的 token 上限，检查设备放置、CPU 剩余内存和其他 GPU 进程 |
| 生成了历史内容或角色标记 | 确认使用发布包中的分词器和聊天模板，按输入 token 数切掉输出中的历史部分 |
| 回复循环或习惯用语过多 | 记录提示、采样配置和模型 revision。先用清空的上下文复测，限制本轮输出长度，再对比采样设置 |

评估模型原始表现时，应保存完整生成记录。若应用层增加自动重试、改写或防重复策略，应在报告中记录这些设置，并用关闭相关逻辑的运行核验原始结果。
