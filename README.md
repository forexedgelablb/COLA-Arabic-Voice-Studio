# COLA Arabic Voice Studio

A free-first Lebanese Arabic voice commentary studio with three official character presets:

- **COLA**
- **BOU LE2CHE**
- **MR. FEHMEIN**

## Android workflow

Open the included `COLAB_ANDROID_RUNNER.ipynb` in Google Colab, upload the project ZIP, and run the notebook cells in order. It installs requirements, runs tests, renders the pilot, and packages the output.

## Speech backend and voice accuracy

The default Edge TTS backend uses `ar-LB-RamiNeural`. The three characters currently have differentiated rate/pitch presets, not separately cloned actors. Internet access is required; service availability and terms may change.

Optional local voice cloning is not preconfigured and must only use recordings with the speaker's permission.

## Project rules

- Keep exactly the three approved characters unless the owner explicitly requests a cast change.
- Do not introduce ABU FADI or other unapproved characters.
- Keep the project standalone; do not merge it into ZEEMARK, Agency, or Creative Lab.
- Keep the default workflow free-first and do not require paid API keys.

See [AGENT_TASK.md](AGENT_TASK.md) for the coding-agent work brief.
