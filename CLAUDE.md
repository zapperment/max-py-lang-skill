# Max for Live Device Generator

This project uses [MaxPyLang](https://github.com/Barnard-PL-Labs/MaxPyLang) to programmatically create Max for Live devices and Max/MSP patches.

## Setup

- Python venv at `.venv/` with `maxpylang` installed from GitHub main branch
- Run scripts: `.venv/bin/python <script.py>`

## Key conventions

- Max for Live devices use `plugin~`/`plugout~` (not `adc~`/`dac~`)
- Always include `clip~ -1. 1.` before `plugout~` for safety
- Device types: `"audio_effect"`, `"midi_effect"`, `"instrument"`
