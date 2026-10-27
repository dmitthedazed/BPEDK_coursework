<div align="center">

# Psychological safety and pedagogical suitability of AI-generated content for preschoolers

Coursework (BPEDK). A website with surveys for educators and parents and a corpus of 15 materials for blind evaluation.

[![Deploy](https://img.shields.io/github/actions/workflow/status/dmitthedazed/BPEDK_coursework/deploy-pages.yml?style=flat-square&label=Deploy)](https://github.com/dmitthedazed/BPEDK_coursework/actions/workflows/deploy-pages.yml)
![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-static-lightgrey?logo=github&style=flat-square)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)](LICENSE)

**[Open the site](https://dmitthedazed.github.io/BPEDK_coursework/)**

<p align="center"><a href="README.md">Українська</a> · <b>English</b></p>

</div>

> [!NOTE]
> Archived. The course is over, so this repository is read-only and kept for reference.

## Contents

| Folder | Contents |
|---|---|
| [`website/`](website/README.en.md) | Static site: home page, surveys, material pages, QR codes |
| [`coursework/`](coursework/README.en.md) | LaTeX sources of the coursework, questionnaires, Google Forms generator, methodological documents |
| [`scripts/`](scripts/README.en.md) | Merging online responses and paper questionnaires into CSV |

The site and the coursework are developed as separate projects.

## Material corpus

15 items of two types. The codes are used for blind evaluation.

### Video clips V1 – V6

A page with a timer that redirects to Google Drive automatically.

| Code | Page | Material |
|:-:|---|---|
| V1 | [`m/grk/`](website/m/grk/index.html) | The Gruffalo |
| V2 | [`m/pkd/`](website/m/pkd/index.html) | Mole and Panda |
| V3 | [`m/ssn/`](website/m/ssn/index.html) | Shust and Shunya |
| V4 | [`m/trk/`](website/m/trk/index.html) | Three Adventures of the Blue Tractor |
| V5 | [`m/tfi/`](website/m/tfi/index.html) | Toffee and the Mystery |
| V6 | [`m/prs/`](website/m/prs/index.html) | Adventures of the Piglet |

### Text materials T1 – T9

Static story pages, each with its own colour theme.

| Code | Page | Material |
|:-:|---|---|
| T1 | [`m/spb/`](website/m/spb/index.html) | Why we say "Thank you" |
| T2 | [`m/dub/`](website/m/dub/index.html) | The oak under the window |
| T3 | [`m/ksh/`](website/m/ksh/index.html) | The abandoned kitten |
| T4 | [`m/xhf/`](website/m/xhf/index.html) | Warm bread for friends |
| T5 | [`m/bbp/`](website/m/bbp/index.html) | Grandma's pie |
| T6 | [`m/izh/`](website/m/izh/index.html) | The hedgehog's apple find |
| T7 | [`m/lsk/`](website/m/lsk/index.html) | The little fox and the magic seed |
| T8 | [`m/snc/`](website/m/snc/index.html) | The little sun and the cloud |
| T9 | [`m/pst/`](website/m/pst/index.html) | Pstryk's adventures |

## Deployment

A push to `main` runs GitHub Actions ([`deploy-pages.yml`](.github/workflows/deploy-pages.yml)), which publishes the `website/` folder to GitHub Pages. Enable `Settings → Pages → Source: GitHub Actions` once.

## License

[MIT](LICENSE) © Dmytrii Savin

Cartoon and video screenshots in the material corpus belong to their copyright holders and are used for research only.
