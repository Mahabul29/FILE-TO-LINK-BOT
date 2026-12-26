def is_browser(request):
    """Return True when the request comes from a normal web browser."""
    accept = request.headers.get("Accept", "")
    user_agent = request.headers.get("User-Agent", "")
    return (
        "text/html" in accept
        and "Mozilla" in user_agent
        and "ExoPlayer" not in user_agent
        and "VLC" not in user_agent
    )


def guess_video_type(name, upstream_type):
    """Choose a useful video/audio MIME type for media proxy responses."""
    content_type = (upstream_type or "").lower()
    if content_type.startswith(("video/", "audio/")) or "mpegurl" in content_type:
        return upstream_type

    filename = (name or "").lower()
    known_types = (
        (".mkv", "video/x-matroska"),
        (".webm", "video/webm"),
        (".avi", "video/x-msvideo"),
        (".mov", "video/quicktime"),
        (".mp3", "audio/mpeg"),
        (".m4a", "audio/mp4"),
    )
    for extension, mime_type in known_types:
        if filename.endswith(extension):
            return mime_type
    return "video/mp4"
