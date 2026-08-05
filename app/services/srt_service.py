from app.utils.helpers import format_timestamp

def generate_srt_text(segments):
    segments = list(segments)
    lines = []

    for i, segment in enumerate(segments, 1):
        start = format_timestamp(segment.start)
        end = format_timestamp(segment.end)

        lines.append(f"{i}")
        lines.append(f"{start} --> {end}")
        lines.append(f"{segment.text.strip()}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"