# Hermes voice notes

One plugin for [Hermes Agent](https://github.com/NousResearch/hermes-agent), `hermes-voice-notes`: a transcribed voice note reaches the model as its words and a short mark. Hermes's code is untouched: the plugin uses its documented plugin interfaces. It does one thing; our other plugins are separate repositories, so an agent takes only the ones it needs.

## What it does

Hermes transcribes a voice note, then adds a line with the audio file's path. Some models take that line as work to do and transcribe the note again. An `llm_request` middleware puts `[Voice note]` in that line's place in the outgoing request. The saved conversation is not touched. It can go when Hermes can leave the path out. An agent's instructions can use the mark to answer a spoken message aloud.

## Install

The repository is the plugin, so Hermes installs it from the repository itself:

```sh
hermes plugins install starknet-innovation/hermes-voice-notes --enable
```

Remove it with `hermes plugins remove hermes-voice-notes`. On a Hermes with several profiles, each profile lists the plugin in its own `plugins.enabled`.

The plugin carries a self check that needs no network and no model. Run it on the interpreter Hermes runs on, after installing:

```sh
python ~/.hermes/plugins/hermes-voice-notes/check.py --source /path/to/hermes-agent
```

It exits 0 when this Hermes knows everything the plugin asks for. `--source` is only needed when Hermes's modules are not already importable.

## Update

```sh
hermes plugins update --yes
```

That pulls the tip of `main`, which is always the version to run. Keep the plugin at the root of its repository: `hermes plugins update --yes` skips a plugin that was installed from a folder of a repository. Hermes loads plugins when its process starts: a gateway that is already running needs a restart to pick up a plugin that was installed or changed.

## Tests

The tests need nothing beyond Python 3:

```sh
python3 -B -m unittest discover -s tests
```

## License

[MIT](LICENSE)
