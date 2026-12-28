AI Digital Product Studio
=========================

This repository builds only three product families: AI video, AI design, and editable design templates. It calls real external generation APIs when configured and saves their outputs in dist/.

## Connect real AI providers

Add these repository Actions secrets (never commit API keys):

- OPENAI_API_KEY — OpenAI API key for generated design artwork.
- RUNWAYML_API_SECRET — Runway Dev API key for actual text-to-video generation.

Optional repository Actions variables:

- OPENAI_IMAGE_MODEL — defaults to gpt-image-2.5-sunburst.
- RUNWAY_VIDEO_MODEL — defaults to seedance2_5.

GitHub: repository → Settings → Secrets and variables → Actions → New repository secret / New repository variable.

Create an OpenAI API key at https://platform.openai.com/api-keys and a Runway Dev API key at https://dev.runway.com/. API usage may incur charges; set provider billing limits before running.

## Run and view files

After adding keys, open Actions → Build focused AI products → Run workflow (or push a change to main). Download the focused-ai-products artifact from the completed run and extract it. Open PNG images in Photos/Preview and MP4 videos in your normal video player. SVG files are editable originals. No Chrome or HTML catalog is required.

Real provider outputs are named ai-generated-*.png and ai-generated-video.mp4. AI-GENERATION-STATUS.md states which providers actually ran. If a key is missing, that provider is skipped explicitly; the build never labels mock output as AI output.

## Local development

Install cairosvg, then run python -m unittest discover -s tests -v and python -m factory.build. Export OPENAI_API_KEY and/or RUNWAYML_API_SECRET in your local environment to enable generation.
