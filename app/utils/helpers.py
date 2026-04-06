import os


def ensure_directories(*paths):
    for path in paths:
        os.makedirs(path, exist_ok = True)


def save_text_transcript(file_path, text):
    with open(file_path, "w", encoding = "utf-8") as f:
        f.write(text)


def format_timestamp(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds - int(seconds)) * 1000)

    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"