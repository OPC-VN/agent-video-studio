"""Align authored Vietnamese karaoke text to locally generated speech."""
import contextlib
import json
from pathlib import Path
import sys

import soundfile as sf
from video_studio.templates.news import news_video

def main():
    audio, rate = sf.read(sys.argv[1], dtype="float32")
    text = Path(sys.argv[2]).read_text(encoding="utf-8")
    with contextlib.redirect_stdout(sys.stderr):
        model_words = news_video._asr_words(audio, rate)
        if not model_words:
            raise RuntimeError("ASR returned no timestamps")
        news_video._asr_words = lambda *_args: model_words
        words = news_video._words_from_text(audio,rate,text)
    print(json.dumps(words, ensure_ascii=False))

if __name__=="__main__":
    main()
