"""VibeVoice-Realtime-0.5B TTS engine."""

import glob
import logging
import os
from typing import Dict, Optional

import numpy as np
import torch

from .base import BaseTTSEngine, SynthesisResult

logger = logging.getLogger(__name__)


class VibeVoiceRealtimeEngine(BaseTTSEngine):
    """TTS engine using Microsoft VibeVoice-Realtime-0.5B.

    Requires:
        - vibevoice package installed
        - Local model weights at ``model_path``
        - Voice preset ``.pt`` files in ``voices_dir``
    """

    def __init__(
        self,
        model_path: str,
        voices_dir: Optional[str] = None,
        device: str = "cpu",
        voice_key: str = "en-Carter_man",
        inference_steps: int = 5,
    ) -> None:
        self.model_path = model_path
        self.voices_dir = voices_dir
        self.device = device
        self.voice_key = voice_key
        self.inference_steps = inference_steps

        self._model: Optional[object] = None
        self._processor: Optional[object] = None
        self._voice_presets: Dict[str, str] = {}
        self._default_voice_key: Optional[str] = None
        self._prefilled_outputs: Optional[object] = None

    @property
    def name(self) -> str:
        return "vibevoice_realtime"

    def _load(self) -> None:
        if self._model is not None:
            return

        try:
            from vibevoice.modular.modeling_vibevoice_streaming_inference import (
                VibeVoiceStreamingForConditionalGenerationInference,
            )
            from vibevoice.processor.vibevoice_streaming_processor import (
                VibeVoiceStreamingProcessor,
            )
        except ImportError as exc:
            raise RuntimeError(
                "vibevoice not installed. Run: pip install -e /path/to/VibeVoice"
            ) from exc

        logger.info("Loading VibeVoice-Realtime TTS from %s", self.model_path)

        self._processor = VibeVoiceStreamingProcessor.from_pretrained(
            self.model_path
        )

        # CPU-safe settings
        load_dtype = torch.float32
        attn_impl = "sdpa"

        self._model = (
            VibeVoiceStreamingForConditionalGenerationInference.from_pretrained(
                self.model_path,
                torch_dtype=load_dtype,
                device_map=self.device,
                attn_implementation=attn_impl,
            )
        )
        self._model.eval()
        self._model.set_ddpm_inference_steps(num_steps=self.inference_steps)

        # Load voice presets
        self._load_voice_presets()
        self._ensure_voice_cached(self.voice_key)
        logger.info("VibeVoice-Realtime TTS ready")

    def _load_voice_presets(self) -> None:
        if self.voices_dir and os.path.isdir(self.voices_dir):
            voices_dir = self.voices_dir
        else:
            # Try to find voices relative to model path or in Downloads
            candidates = [
                os.path.join(self.model_path, "voices", "streaming_model"),
                os.path.join(
                    os.path.expanduser("~"),
                    "Downloads",
                    "VibeVoice-main",
                    "VibeVoice-main",
                    "demo",
                    "voices",
                    "streaming_model",
                ),
            ]
            voices_dir = None
            for c in candidates:
                if os.path.isdir(c):
                    voices_dir = c
                    break

        if not voices_dir:
            logger.warning("No voices directory found; TTS will not work")
            return

        presets: Dict[str, str] = {}
        for pt_path in glob.glob(os.path.join(voices_dir, "*.pt")):
            key = os.path.splitext(os.path.basename(pt_path))[0]
            presets[key] = pt_path

        self._voice_presets = dict(sorted(presets.items()))
        if not self._voice_presets:
            logger.warning("No voice presets found in %s", voices_dir)
            return

        self._default_voice_key = "en-Carter_man"
        if self._default_voice_key not in self._voice_presets:
            self._default_voice_key = next(iter(self._voice_presets))
        logger.info(
            "Loaded %d voice presets from %s", len(presets), voices_dir
        )

    def _ensure_voice_cached(self, key: str) -> None:
        if not self._voice_presets:
            return
        if key not in self._voice_presets:
            key = self._default_voice_key or next(iter(self._voice_presets))

        if self._prefilled_outputs is None:
            preset_path = self._voice_presets[key]
            logger.info("Loading voice preset %s", key)
            self._prefilled_outputs = torch.load(
                preset_path,
                map_location=self.device,
                weights_only=False,
            )
            self.voice_key = key

    def is_available(self) -> bool:
        try:
            self._load()
            return bool(self._voice_presets)
        except Exception as exc:
            logger.error("VibeVoiceRealtime TTS not available: %s", exc)
            return False

    def synthesize(self, text: str) -> SynthesisResult:
        """Synthesize text to speech."""
        import copy

        self._load()
        if not self._prefilled_outputs:
            logger.warning("No voice preset loaded")
            return SynthesisResult(text=text)

        text = text.replace("’", "'").replace("“", '"').replace("”", '"')

        inputs = self._processor.process_input_with_cached_prompt(
            text=text.strip(),
            cached_prompt=self._prefilled_outputs,
            padding=True,
            return_tensors="pt",
            return_attention_mask=True,
        )
        for k, v in inputs.items():
            if torch.is_tensor(v):
                inputs[k] = v.to(self.device)

        with torch.no_grad():
            outputs = self._model.generate(
                **inputs,
                max_new_tokens=None,
                cfg_scale=1.5,
                tokenizer=self._processor.tokenizer,
                generation_config={"do_sample": False},
                verbose=False,
                all_prefilled_outputs=copy.deepcopy(self._prefilled_outputs),
            )

        if outputs.speech_outputs and outputs.speech_outputs[0] is not None:
            audio = (
                outputs.speech_outputs[0]
                .detach()
                .cpu()
                .to(torch.float32)
                .numpy()
            )
            if audio.ndim > 1:
                audio = audio.reshape(-1)
            # Normalize if needed
            peak = np.max(np.abs(audio))
            if peak > 1.0:
                audio = audio / peak
            return SynthesisResult(
                audio=audio, sample_rate=24000, text=text
            )

        return SynthesisResult(text=text)

    def unload(self) -> None:
        self._model = None
        self._processor = None
        self._prefilled_outputs = None
        import gc

        gc.collect()
