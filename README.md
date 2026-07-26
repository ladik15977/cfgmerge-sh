# cfgmerge-sh

Layered JSON config merger. `bin/cfgmerge` reads JSON files left to right and hands the deep merge to `lib/merge_json.py`. Objects merge recursively, arrays replace, and `null` removes a key.

```sh
bin/cfgmerge configs/base.json configs/overlay.json configs/local.json
```

Defaults to those three files when run with no arguments.

Run the shell checks with:

```sh
bash tests/test_merge.sh
```
