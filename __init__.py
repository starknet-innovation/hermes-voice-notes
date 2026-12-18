"""hermes-voice-notes: a transcribed voice note reaches the model as its words and a short mark, without the audio file's path.

Its one module registers what it needs through Hermes's documented hooks and middleware. Nothing here changes Hermes's code.
"""
import importlib

MODULES = ('voice',)


def register(ctx):
    for name in MODULES:
        importlib.import_module(f'.{name}', __name__).register(ctx)
