# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/JS in `website/`, no framework, no build step; deployed to the author's VPS by `.github/workflows/deploy.yml` (`https://bpfk-kursova.occaecat.tech/`). Fonts self-hosted, no third-party CDNs.

## Users

- **Primary:** people arriving from Dmytrii Savin's portfolio (occaecat.tech, GitHub) and his college teachers / defence commission. They want to grasp in a minute what was studied and what was found, then dig into the corpus, the numbers or the PDF.
- **Secondary:** readers of the printed coursework who scan a QR code from its appendices; they land on a material page (`m/<code>/`) or the hub.

## Product Purpose

An archive of a finished college coursework in child psychology (Бердичівський педагогічний фаховий коледж, 2026, supervisor Павленко Б. О.): «Вплив контенту, створеного нейромережами, на психіку та світогляд дітей дошкільного віку». The site presents the question, the method, the 15-item corpus, the results and the recommendations, and keeps the full paper, the literature and the anonymised survey data downloadable. Success: a visitor leaves knowing the three findings and can open any material or the PDF in one click.

## Positioning

A real small empirical study, not an essay: a 15-item corpus (6 videos, 9 tales) mixing traditional, hybrid and AI-generated content, blind-rated by 144 adults (62 kindergarten educators, 82 parents), plus a codebook content analysis. Its signature finding: adults could not tell AI tales from Sukhomlynsky tales, and no educator recognised traditional animation as human-made.

## Operating Context

- The research is over (data collected March–April 2026). Surveys, blind-mode redirect pages, timers and the paper-questionnaire data-entry tool are retired and must not return.
- Material pages now disclose origin openly. URLs `m/<code>/` (grk, pkd, ssn, trk, tfi, prs, spb, dub, ksh, xhf, bbp, izh, lsk, snc, pst) are printed as QR codes in the paper and must keep working.
- Material numbering follows the final paper: V1–V3 traditional animation, V4 hybrid, V5–V6 AI video; T1–T3 Sukhomlynsky, T4–T6 AI minimal prompt, T7–T9 AI structured prompt.

## Capabilities and Constraints

- Ukrainian (default) and English, switched client-side.
- Videos are the YouTube originals the paper's QR codes point to (Додаток 2, с. 44), embedded click-to-play from youtube-nocookie.com: nothing loads from Google until the visitor presses play. The Google Drive copies stay linked as a fallback. The site hosts no video itself.
- No analytics, no cookies.

## Brand Commitments

- Author: Дмитрій Савін / Dmytrii Savin. The site should feel like one of his products: same aura as occaecat.tech (warm, calm, precise, lowercase-leaning, mono labels for data), but with its own theme.
- Facts and numbers come only from the paper (`website/files/coursework.pdf`).

## Evidence on Hand

- `website/files/coursework.pdf` (52 pages) and LaTeX sources in `coursework/`.
- Anonymised response CSVs (educators, parents), recovered from the old repo history (commit 75614c2 of the local clone).
- Full texts of the 9 tales; Drive links for the 6 videos; corpus screenshots in `coursework/TEX/resources/assets/`.
- Absent: the raw scan PDFs «Масив 1–4» (not found anywhere). Do not link them.

## Product Principles

1. Findings first: the numbers and the surprise lead, prose supports.
2. Honest archive: say it is finished, show limits of the study, invent nothing.
3. Every material reachable in one step, origin stated plainly.
4. Quiet craft over decoration; the child-media subject never turns into cartoon styling.

## Accessibility & Inclusion

Readable long-form Ukrainian text (Cyrillic support in every face), WCAG AA contrast in both themes, reduced-motion respected, works without JavaScript for reading.
