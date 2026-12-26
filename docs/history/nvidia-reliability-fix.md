# NVIDIA reliability correction

The initial final evaluation used the NVIDIA model's implicit thinking configuration. It stopped on case s2 with a model-output validation error, and one explicitly authorized retry timed out. The public deployment returned HTTP 503 after a separate inference request. The previous checkpoint remains an incomplete run, with two successful slots and two failed attempts, and contains no aggregate accuracy.

A bounded diagnostic using the same model, prompts, temperature, top-p and output cap, with NVIDIA's documented enable_thinking=false request option, returned valid taxonomy and baseline outputs for s2 in 2.28 and 1.03 seconds respectively. The shared profile now locks this option for both app and evaluation. The public API distinguishes provider timeouts using a recoverable 504 response. The shipping model is unchanged; inference behavior has changed, so the original checkpoint cannot be combined with the new evaluation.

References: https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b and https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-5-lightning-30b-a3b-infer.

Start a fresh checkpoint for the explicit direct-response configuration; the 42-case authored dataset and both evaluation systems are unchanged. All prior unsuccessful attempts remain recorded. A reviewer has committed to return independent labels by December 24, as reported by the user. The independent labeling set remains pending.
