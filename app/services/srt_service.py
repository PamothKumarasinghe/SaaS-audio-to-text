import os
from app.utils.helpers import format_timestamp

TRANSCRIPT_FOLDER = "transcripts"

def generate_srt(filename, segments):
    segments = list(segments)
    srt_filename = os.path.splitext(filename)[0] + ".srt"
    srt_path = os.path.join(TRANSCRIPT_FOLDER, srt_filename)

    with open(srt_path, "w", encoding = "utf-8") as f:
        for i, segment in enumerate(segments, 1):
            start = format_timestamp(segment.start)
            end = format_timestamp(segment.end)

            f.write(f"{i}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{segment.text.strip()}\n\n")

    return srt_path