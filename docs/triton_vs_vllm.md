# Triton vs vLLM

| Dimension | vLLM | Triton |
|-----------|------|--------|
| Primary use | Pure LLM throughput | Multi-backend, ensembles |
| Batching | PagedAttention, continuous | Dynamic batching per model |
| Setup | Python-first, FastAPI | config.pbtxt + Docker |
| Foundry default | **Primary (runs)** | Coded, documented |

Use vLLM for adapter-serving and Colab demos. Use Triton when mixing TensorRT-LLM, vision, and classical models in one server.
