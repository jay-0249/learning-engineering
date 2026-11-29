# Lab 10 text (documented, not run): imported by build_lab.py
from labkit import B, lab, table


def lab10(expert, stuck):
    qlora = B('''from transformers import BitsAndBytesConfig, AutoModelForCausalLM
import torch
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-7B-Instruct", quantization_config=bnb,
                                             device_map="auto")
# then the SAME SFTTrainer call as scripts/train.py, with
#   SFTConfig(bf16=True, per_device_train_batch_size=4, gradient_accumulation_steps=4,
#             gradient_checkpointing=True, use_cpu=False, learning_rate=2e-4)
#   LoraConfig(r=16, lora_alpha=32, target_modules="all-linear")''', "QLoRA on one GPU (NOT run here: needs CUDA + bitsandbytes)")
    tbl = table(["Setting", "Our CPU run", "Same job on one 24 GB GPU", "7B model with QLoRA"],
                [["Precision", "fp32 weights", "bf16", "base in 4-bit NF4, adapters bf16"],
                 ["Memory for weights", "≈ 0.54 GB", "≈ 0.27 GB", "≈ 3.5–4 GB (0.5 byte/param) + activations"],
                 ["Batch / context", "8 × ≤384 tokens", "32–64 × 1–2K", "4 × 2K with gradient checkpointing"],
                 ["Training time", "tens of minutes (shared CPU)", "well under a minute (estimate)", "minutes to an hour for a few thousand examples"],
                 ["What changes in code", "—", "drop use_cpu, add bf16=True", "BitsAndBytesConfig + device_map; same trainer"]])
    return lab(
        "l10", "Lab 10", "What changes on a GPU, with QLoRA, or on a managed platform",
        "Goal: know exactly which lines change when you scale up, and when to stop hosting it yourself. Documented, not run: this machine has no GPU.",
        '<p><b>What and why.</b> A <b>GPU</b> runs the same matrix maths thousands of times more in parallel, so batch sizes, context lengths and model sizes all go up. '
        '<b>Quantisation</b> stores weights in fewer bits (4-bit instead of 16 or 32) to save memory; <b>QLoRA</b> keeps the frozen base model in 4-bit and trains ordinary LoRA adapters on top, which is how a 7–8B model fits a single consumer GPU. '
        'A <b>managed platform</b> runs the training job for you from an uploaded dataset.</p>'
        + tbl + qlora
        + '<p><b>Managed options (Nov 2026, check live):</b> AWS Bedrock (SFT, distillation, reinforcement fine-tuning), Google Vertex AI (Gemini and open-model SFT), Azure AI Foundry, Together and Fireworks (LoRA/full SFT on open models, roughly $0.3–0.5 per million training tokens for small models), Hugging Face AutoTrain, and Tinker (you write the loop, they run distributed LoRA). '
          'OpenAI is winding down self-serve fine-tuning (no new jobs from 15 Dec 2026), and there is no fine-tuning on the Claude API; our <i>Fine-tuning in practice</i> notes track the details.</p>'
        + stuck("QLoRA needs <code>bitsandbytes</code> with a CUDA (or recent ROCm/XPU) build; on CPU it falls back or fails. On Apple silicon use MLX-LM’s LoRA instead.")
        + expert("<b>Memory maths, per parameter:</b> full fine-tuning with Adam in mixed precision ≈ 16 bytes (weights, grads, fp32 master, two Adam moments); LoRA ≈ 2 bytes (bf16 frozen base) + tiny adapter state; QLoRA ≈ 0.5 bytes. So 8B: ~128 GB full, ~16 GB LoRA, ~5–6 GB QLoRA, plus activations, which grow with batch × context.",
                 "<b>Speed levers on GPU:</b> FlashAttention/SDPA, sequence packing, Liger or Unsloth fused kernels (fused cross-entropy avoids materialising huge logits), gradient checkpointing only when memory-bound. Our CPU lessons still hold: measure tokens/s before choosing batch size.",
                 "<b>QLoRA trade-off:</b> 4-bit quantisation adds small errors to the frozen weights; adapters partially compensate. Merging an adapter trained on a 4-bit base into a bf16 base is not exactly the model you evaluated: evaluate the artefact you will serve.",
                 "<b>Interview question:</b> “When would you use a managed fine-tuning API over TRL on your own GPU?” <i>When the base model is closed (only the vendor can tune it), when you lack MLOps capacity, or for one-off jobs; self-host when you need the weights, data control, custom losses, or many cheap iterations.</i>"),
        "<p><b>Not executed.</b> No GPU, CUDA or paid platform account was available. The code shows the documented PEFT/Transformers QLoRA configuration (<code>bnb_4bit_quant_type=\"nf4\"</code>, double quantisation, bf16 compute) read from the PEFT quantization guide on 25 Nov 2026. GPU timings in the table are labelled as estimates.</p>",
        "<p>The training loop is identical: SFTTrainer, LoraConfig, the same dataset and masking. Only the device, precision and memory tricks change. That is the point of learning on CPU first: every concept transfers, only the numbers move.</p>",
        "<p><b>Unsloth</b> (single-GPU speed and memory, notebooks for most open models), <b>Axolotl</b> and <b>LLaMA-Factory</b> (YAML-driven, multi-GPU), <b>torchtune</b> (no longer actively maintained), <b>MLX-LM</b> (Apple silicon), <b>DeepSpeed/FSDP</b> for sharding beyond one GPU.</p>",
        "<p>Out of memory on GPU: halve the micro-batch and double gradient accumulation; enable gradient checkpointing; check the logits size at long context.</p>",
        "<p>Rent a single GPU for an hour, run <code>scripts/train.py</code> with <code>use_cpu=False, bf16=True</code> on Qwen2.5-0.5B, and compare wall-clock and test F1 with our CPU run.</p>")
