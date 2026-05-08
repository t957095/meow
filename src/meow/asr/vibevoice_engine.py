"""VibeVoice-ASR engine adapter."""

import logging
import os
import tempfile
from typing import TYPE_CHECKING, Optional

import numpy as np
import soundfile as sf

from .base import BaseASREngine, TranscriptionResult

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


class VibeVoiceASREngine(BaseASREngine):
    """ASR engine using Microsoft's VibeVoice-ASR.

    .. note::
        This model is extremely large (~16 GB) and designed for batch
        transcription of long-form audio. CPU inference will be very slow
        and memory-intensive. It is kept as an experimental backend.
    """

    def __init__(
        self,
        model_path: str,
        device: str = "cpu",
        language_model: str = "Qwen/Qwen2.5-1.5B",
    ) -> None:
        self.model_path = model_path
        self.device = device
        self.language_model = language_model
        self._model: Optional[object] = None
        self._processor: Optional[object] = None

    @property
    def name(self) -> str:
        return "vibevoice_asr"

    def _load(self) -> None:
        if self._model is not None:
            return

        try:
            import torch
            from vibevoice.modular.modeling_vibevoice_asr import (
                VibeVoiceASRForConditionalGeneration,
            )
            from vibevoice.processor.vibevoice_asr_processor import (
                VibeVoiceASRProcessor,
            )
        except ImportError as exc:
            raise RuntimeError(
                "vibevoice not installed. Run: pip install -e /path/to/VibeVoice"
            ) from exc

        logger.info("Loading VibeVoice-ASR from %s", self.model_path)
        logger.warning(
            "VibeVoice-ASR is ~16 GB and CPU inference will be very slow"
        )

        self._processor = VibeVoiceASRProcessor.from_pretrained(
            self.model_path,
            language_model_pretrained_name=self.language_model,
        )

        # CPU-safe settings
        dtype = torch.float32
        attn = "sdpa"

        self._model = VibeVoiceASRForConditionalGeneration.from_pretrained(
            self.model_path,
            dtype=dtype,
            attn_implementation=attn,
            trust_remote_code=True,
            device_map=None,
        )
        self._model = self._model.to(self.device)
        self._model.eval()
        logger.info("VibeVoice-ASR loaded on %s", self.device)

    def is_available(self) -> bool:
        try:
            self._load()
            return True
        except Exception as exc:
            logger.error("VibeVoice-ASR not available: %s", exc)
            return False

    def transcribe(self, audio: np.ndarray) -> TranscriptionResult:
        """Transcribe audio using VibeVoice-ASR.

        Audio is expected at 16 kHz; it is resampled to 24 kHz internally.
        """
        import torch

        self._load()

        # Save to temp file so VibeVoice's ffmpeg loader can handle it
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            temp_path = f.name
        try:
            sf.write(temp_path, audio, 16000, subtype="PCM_16")

            inputs = self._processor(
                audio=[temp_path],
                sampling_rate=None,
                return_tensors="pt",
                padding=True,
                add_generation_prompt=True,
            )
            inputs = {
                k: v.to(self.device) if isinstance(v, torch.Tensor) else v
                for k, v in inputs.items()
            }

            with torch.no_grad():
                output_ids = self._model.generate(
                    **inputs,
                    max_new_tokens=512,
                    pad_token_id=self._processor.pad_id,
                    eos_token_id=self._processor.tokenizer.eos_token_id,
                    do_sample=False,
                )

            input_length = inputs["input_ids"].shape[1]
            generated_ids = output_ids[0, input_length:]
            eos_positions = (
                generated_ids == self._processor.tokenizer.eos_token_id
            ).nonzero(as_tuple=True)[0]
            if len(eos_positions) > 0:
                generated_ids = generated_ids[: eos_positions[0] + 1]

            text = self._processor.decode(
                generated_ids, skip_special_tokens=True
            )

            # Try structured parse; fall back to raw text
            try:
                segments = self._processor.post_process_transcription(text)
                if segments:
                    flat_text = " ".join(
                        seg.get("text", "") for seg in segments
                    )
                    if flat_text.strip():
                        text = flat_text
            except Exception:
                pass

            return TranscriptionResult(text=text.strip(), is_final=True)
        finally:
            try:
                os.remove(temp_path)
            except OSError:
                pass

    def unload(self) -> None:
        self._model = None
        self._processor = None
        import gc

        gc.collect()
