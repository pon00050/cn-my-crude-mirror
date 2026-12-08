# China–Malaysia crude oil trade gap, 2019–2024: what each country's customs declared

In 2024 China declared importing **70.157 million tonnes** of crude oil from Malaysia. Malaysia declared exporting
**0.410 million tonnes** to China, and 9.491 million tonnes to the whole world. This repository shows the gap, the
checks that make it meaningful, and what it does not show.

**Site:** https://pon00050.github.io/cn-my-crude-mirror/

- **Findings in five lines:** the [home page](https://pon00050.github.io/cn-my-crude-mirror/).
- **Conditions, not accusations.** The records show a gap between two customs administrations' declarations, not
  where any oil came from.

## Check it

```
python3 code/verify_public.py --fetch
```

(`python` on Windows.) Python 3.8 or newer, standard library only, a few minutes. It downloads every UN Comtrade query and the JODI-Oil file listed in `data/` onto your own
computer (into `source_cache/`) and recomputes every headline number. Without `--fetch` it checks every file against
`SHA256SUMS.txt` and the arithmetic, offline. The source records are not redistributed here while permission to do
so is pending, and downloading them is governed by the UN Comtrade and JODI terms of use (links on the Data page).

## Related

- [kr-ir-condensate-closure](https://github.com/pon00050/kr-ir-condensate-closure): how much of South Korea's oil
  from Iran was condensate, rebuilt from Korean official data.

## This repository

| path | contents |
|---|---|
| `data/` | the data files (see `data/README.md`) |
| `code/verify_public.py` | the check script |
| `docs/` | the published site, generated and never edited by hand; `docs/SHA256SUMS.txt` fingerprints it |

## Contact and corrections

Open an issue in this repository. Corrections are listed on the site's Corrections page.

## License

Text and data compiled here: [CC BY 4.0](LICENSE). Code: [MIT](LICENSE-CODE). Third-party records remain under their
own terms (see the Sources page).

## Citation

See `CITATION.cff`.
