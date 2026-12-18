"""Records every Jaya sentence in the Microsoft "Swara" voice (free Edge read-aloud voice).
Usage, for each language (en hi mr gu):
  node tools/jaya/clips.js js/voice.js clips hi > /tmp/hi.json && python3 tools/jaya/make_audio.py /tmp/hi.json hi
Only missing clips are recorded; clips no longer used are deleted."""
import asyncio, json, os, sys
import edge_tts
VOICES = {"en": "hi-IN-SwaraNeural", "hi": "hi-IN-SwaraNeural", "mr": "mr-IN-AarohiNeural", "gu": "gu-IN-DhwaniNeural"}
LANG = sys.argv[2] if len(sys.argv) > 2 else "en"
VOICE = VOICES[LANG]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "audio", "jaya", *([] if LANG == "en" else [LANG]))
PROXY = os.environ.get("HTTPS_PROXY")

async def one(sem, h, text):
    path = os.path.join(OUT, h + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    async with sem:
        for _ in range(4):
            try:
                await edge_tts.Communicate(text, VOICE, rate="+5%", proxy=PROXY).save(path + ".part")
                os.replace(path + ".part", path)
                return
            except Exception as e:
                err = e
                await asyncio.sleep(2)
        raise RuntimeError(f"{h} {text!r}: {err}")

async def main():
    clips = json.load(open(sys.argv[1]))
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".mp3") and f[:-4] not in clips:
            os.remove(os.path.join(OUT, f))
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*(one(sem, h, t) for h, t in clips.items()))
    print(len(clips), "clips ready")

asyncio.run(main())
