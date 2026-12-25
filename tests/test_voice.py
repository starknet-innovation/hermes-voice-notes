"""The rule offline. Invented paths and names only; no Hermes, no VM and no model. Hermes's two modules
the rule may import are stood in for here."""
import importlib.util
import os
from pathlib import Path
import sys
import types
import unittest
from unittest import mock

# Importing the plugin files must not leave __pycache__ beside them.
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(f'plugin_{name}', ROOT / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Rule(unittest.TestCase):
    ROOT_HOME = '/home/agent/.hermes'

    def setUp(self):
        self.home = f'{self.ROOT_HOME}/profiles/ana'
        self.cron = ''
        constants = types.ModuleType('hermes_constants')
        constants.get_hermes_home = lambda: Path(self.home)
        constants.get_default_hermes_root = lambda: Path(self.ROOT_HOME)
        context = types.ModuleType('gateway.session_context')
        context.get_session_env = lambda name, default='': self.cron
        patch = mock.patch.dict(sys.modules, {'hermes_constants': constants, 'gateway': types.ModuleType('gateway'), 'gateway.session_context': context})
        patch.start()
        self.addCleanup(patch.stop)
        self.voice = load('voice')

    def test_a_transcribed_note_is_marked_and_its_path_left_out(self):
        note = '"What day is it?"\n[User sent audio: /home/agent/.hermes/profiles/ana/cache/audio/a.ogg]'
        request = {'messages': [{'role': 'user', 'content': note}, {'role': 'assistant', 'content': note}]}
        out = self.voice.rewrite(request=request)['request']['messages']
        self.assertEqual((out[0]['content'], out[1]['content']), ('"What day is it?"\n[Voice note]', note))
        self.assertIsNone(self.voice.rewrite(request={'messages': [{'role': 'user', 'content': '[User sent audio: /a.ogg]'}]}))

    def test_a_note_whose_file_the_sandbox_cannot_reach_is_marked_too(self):
        # Hermes's wording for a transcribed note when the assistant's sandbox does not hold the audio file.
        note = '"What day is it?"\n[User sent audio: unavailable in this sandbox]'
        out = self.voice.rewrite(request={'messages': [{'role': 'user', 'content': note}]})['request']['messages']
        self.assertEqual(out[0]['content'], '"What day is it?"\n[Voice note]')


if __name__ == '__main__':
    unittest.main()
