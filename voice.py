"""A transcribed voice note reaches the model as its words and a short mark.

Hermes transcribes a voice note before the turn, then adds a line with the audio file's path. Models
that cannot hear take it as work to do: they look for speech software, install it and transcribe the
note again, for minutes. This llm_request middleware puts "[Voice note]" in that line's place in the
outgoing request, for notes whose transcript came through; a note Hermes could not transcribe keeps
its own wording. The mark is how the assistant knows to answer aloud (SOUL.md). The saved conversation
is not touched. It can go when Hermes can leave the path out.
"""
import re

# transcript_note() in Hermes's gateway/run_inbound_transcription.py: "TRANSCRIPT"\n[User sent audio: PATH]
NOTE = re.compile(r'(?<=")\n\[User sent audio: [^\]\n]*\](?=\n|$)')
MARK = '\n[Voice note]'


def without_path(content):
    if isinstance(content, str):
        return NOTE.sub(MARK, content)
    if isinstance(content, list):
        return [{**part, 'text': NOTE.sub(MARK, part['text'])}
                if isinstance(part, dict) and isinstance(part.get('text'), str) else part for part in content]
    return content


def rewrite(**context):
    request = context.get('request')
    if not isinstance(request, dict):
        return None
    for key in ('messages', 'input'):
        messages = request.get(key)
        if not isinstance(messages, list):
            continue
        cleaned = [{**m, 'content': without_path(m.get('content'))}
                   if isinstance(m, dict) and m.get('role') == 'user' else m for m in messages]
        if cleaned != messages:
            return {'request': {**request, key: cleaned}, 'source': 'concierge-voice-notes',
                    'reason': 'left out the path of a transcribed voice note'}
    return None


def register(ctx):
    ctx.register_middleware('llm_request', rewrite)
