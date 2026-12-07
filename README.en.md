<div align="center">

# Psychological safety and pedagogical suitability of AI-generated content for preschoolers

Coursework (BPEDK). An archive site: 15 traditional and AI-generated materials, blind-rated by 62 educators and 82 parents, with results and data.

[![Deploy](https://img.shields.io/github/actions/workflow/status/dmitthedazed/BPEDK_coursework/deploy.yml?style=flat-square&label=Deploy)](https://github.com/dmitthedazed/BPEDK_coursework/actions/workflows/deploy.yml)
![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-static-lightgrey?logo=github&style=flat-square)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)](LICENSE)

**[Open the site](https://bpfk-kursova.occaecat.tech/)**

<p align="center"><a href="README.md">Українська</a> · <b>English</b></p>

</div>

> [!NOTE]
> Archived. The course is over, so this repository is read-only and kept for reference.

## Contents

| Folder | Contents |
|---|---|
| [`website/`](website/README.en.md) | Archive site: results, the 15-item corpus, the paper, survey data, sources |
| [`coursework/`](coursework/README.en.md) | LaTeX sources of the coursework, questionnaires, Google Forms generator |
| [`scripts/`](scripts/README.en.md) | Site generator (`build_site.py`) and merging responses into CSV |

The site is generated: `python3 scripts/build_site.py` rewrites the HTML in `website/`.

## Material corpus

15 items, numbered as in the final paper (Appendix 2). The `m/<code>/` addresses are the same ones the questionnaire QR codes point to.

| Code | Page | Material | Origin |
|:-:|---|---|---|
| V1 | [`m/grk/`](website/m/grk/index.html) | The Gruffalo | traditional animation |
| V2 | [`m/pkd/`](website/m/pkd/index.html) | The Mole and the Panda | traditional animation |
| V3 | [`m/ssn/`](website/m/ssn/index.html) | Pip and Posy | traditional animation |
| V4 | [`m/trk/`](website/m/trk/index.html) | The Blue Tractor | hybrid |
| V5 | [`m/tfi/`](website/m/tfi/index.html) | Tofi and the Secret | AI |
| V6 | [`m/prs/`](website/m/prs/index.html) | The Piglet's Adventures | AI |
| T1 | [`m/spb/`](website/m/spb/index.html) | Why We Say "Thank You" | Sukhomlynsky |
| T2 | [`m/dub/`](website/m/dub/index.html) | The Oak Under the Window | Sukhomlynsky |
| T3 | [`m/ksh/`](website/m/ksh/index.html) | The Abandoned Kitten | Sukhomlynsky |
| T4 | [`m/lsk/`](website/m/lsk/index.html) | The Fox and the Magic Seed | GPT-5.4, minimal prompt |
| T5 | [`m/snc/`](website/m/snc/index.html) | The Sun and the Cloud | Claude Sonnet 4.6, minimal prompt |
| T6 | [`m/pst/`](website/m/pst/index.html) | Pstryk's Adventures | Gemini 3.1 Pro, minimal prompt |
| T7 | [`m/xhf/`](website/m/xhf/index.html) | Warm Bread for Friends | GPT-5.4, structured prompt |
| T8 | [`m/bbp/`](website/m/bbp/index.html) | Grandmother's Pie | Claude Sonnet 4.6, structured prompt |
| T9 | [`m/izh/`](website/m/izh/index.html) | Hedgehog's Apple Find | Gemini 3.1 Pro, structured prompt |

## Deployment

A push to `main` runs GitHub Actions ([`deploy.yml`](.github/workflows/deploy.yml)), which rsyncs the `website/` folder to the server (https://bpfk-kursova.occaecat.tech/) and leaves redirects to the new domain at the old GitHub Pages address.

## License

[MIT](LICENSE) © Dmytrii Savin

Videos in the corpus belong to their rights holders and are used for research only. The Allo typeface is under the SIL OFL (`website/fonts/allo-OFL.txt`).
