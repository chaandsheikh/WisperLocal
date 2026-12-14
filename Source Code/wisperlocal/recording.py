"""Offline transcript export. Never send imported text to the clipboard or dictation history."""
from PySide6.QtCore import QSaveFile, QIODevice
from .formatting import correct
from .transcriber import english_only


def timestamp(seconds):
    hours, ms = divmod(max(0, round(seconds * 1000)), 3600000)
    minutes, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{sec:02},{ms:03}"


def export_recording(engine, source, target, language=None, rules=""):
    import av
    with av.open(source) as container:
        if not container.streams.audio:
            raise ValueError("This file has no audio track.")
        if container.duration and container.duration > 3600 * av.time_base:
            raise ValueError("Split recordings longer than one hour before importing.")
    with engine._lock:
        engine.load()
        model = engine._model
        if english_only(engine.model_name):
            language = "en"
    segments, _ = model.transcribe(source, language=language, vad_filter=True, condition_on_previous_text=False)
    output = QSaveFile(target)
    count = 0
    if not output.open(QIODevice.WriteOnly):
        raise OSError(output.errorString())
    try:
        for segment in segments:
            text = correct(segment.text.strip(), rules)
            if not text:
                continue
            count += 1
            if target.lower().endswith(".srt"):
                text = f"{count}\n{timestamp(segment.start)} --> {timestamp(segment.end)}\n{text}\n"
            data = (text + "\n").encode("utf-8")
            if output.write(data) != len(data):
                raise OSError(output.errorString())
        if count and not output.commit():
            raise OSError(output.errorString())
        return count
    finally:
        if output.isOpen():
            output.cancelWriting()
