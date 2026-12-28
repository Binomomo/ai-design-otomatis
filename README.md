# AI Digital Product Studio

Only three focused product families are generated:
1. AI Short Video Studio — script, scene prompts, storyboard, captions and MP4 motion preview when FFmpeg is available.
2. AI Brand & Graphic Design Studio — AI prompts, brand board and editable logo concept SVG.
3. Social Media Design Template Pack — editable post, story and carousel-cover SVG templates.

## View results without a browser
Run:
python -m unittest discover -s tests -v
python -m factory.build

Open the generated dist folder in your file manager. Each product includes cover.svg, preview.svg, README.md, product-promo.md and final source files. SVG can be viewed in a local vector app such as Inkscape. No HTML catalog is generated and Chrome is not required.

## Video preview
Install FFmpeg before building to render dist/ai-video-studio/video-preview.mp4. GitHub Actions installs FFmpeg automatically. The MP4 is a motion-design sample, not AI-generated footage. Prompts are supplied for use with a separate AI video service; this repository does not call a paid AI model.

## GitHub Actions
A push to main runs tests, builds products and uploads the focused-ai-products artifact.

## Limitations
This repository creates local product files. It does not publish products to marketplaces, process PayPal payments or generate original AI footage through a hosted model. Review all files and commercial-use licenses before selling.
