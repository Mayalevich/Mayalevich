<h1 align="center">Shunyu Yu</h1>
<h3 align="center">Electrical Engineering @ University of Waterloo · ML systems & LLM inference</h3>

<p align="center">
  <a href="mailto:s362yu@uwaterloo.ca"><img src="https://img.shields.io/badge/Email-s362yu%40uwaterloo.ca-critical?style=flat-square"></a>
  <a href="https://www.linkedin.com/in/shunyu-yu-231729320/"><img src="https://img.shields.io/badge/LinkedIn-Connect-blue?style=flat-square&logo=linkedin"></a>
  <a href="https://yushunyu.com"><img src="https://img.shields.io/badge/Website-yushunyu.com-black?style=flat-square"></a>
</p>

### About

- 🔬 **AI/ML Research Intern @ National Research Council Canada.** I build an offline speech-to-command system for NRC–DRDC human–swarm teaming: Whisper ASR, a LoRA-fine-tuned 4B LLM served on vLLM, and a deterministic validator that asks the operator to confirm instead of running a wrong command.
- ⚙️ I like the systems side of ML: inference serving, GPU memory, and making training and decoding reproducible.
- 🛠️ I contribute fixes upstream to **vLLM** and **CTranslate2** when I hit bugs in real work.

### Open-source contributions

| Project | PR | Status | What it does |
| --- | --- | --- | --- |
| vLLM | [#71201](https://github.com/vllm-project/vllm/pull/71201) | ✅ merged | Make LoRA adapter pinning atomic so a failed GPU pin no longer leaks a CPU-cache pin and blocks eviction |
| vLLM | [#72321](https://github.com/vllm-project/vllm/pull/72321) | 🔄 in review | Fall back to the CUDA driver API when NVML fails (containers, WSL2, driver/library mismatch) |
| CTranslate2 | [#2193](https://github.com/OpenNMT/CTranslate2/pull/2193) | ✅ merged | Make `set_random_seed` reseed thread-local RNGs on CPU, CUDA and Apple MPS for reproducible sampling |
| CTranslate2 | [#2199](https://github.com/OpenNMT/CTranslate2/pull/2199) | ✅ merged | Validate `Whisper.align` frame counts to prevent an out-of-bounds crash |

### Tech

**ML & LLM:** PyTorch · Transformers · PEFT/LoRA · vLLM · faster-whisper / CTranslate2 · CUDA

**Backend & tools:** Python · C++ · FastAPI · PostgreSQL · Docker · Linux · GitHub Actions
