# CITYFIT · One report over

**GovTech Match AI Hackathon 2026–2027** · RIL · Kaggle · IL LABS

Can a municipality take 201 reports into a free pilot that covers 200?

[Run the notebook](CITYFIT.ipynb) · [Writeup](WRITEUP.md) · [Design](DESIGN.md) · [한국어](DESIGN.ko.md) · [Competition](https://www.kaggle.com/competitions/gov-tech-match-ai-hackaton/overview)

## Try it on Kaggle

Import CITYFIT.ipynb in a private competition notebook, attach the official data and enable Internet. Use CPU, Run All, then edit the last cell's controls in a live session. Enter only public, non-personal requirements. If widgets are unavailable in a static viewer, open an editable copy and run it. The three static example outputs remain readable in a saved run.

1. Ask for photo reports of potholes via WhatsApp. Keep Argentina, a free trial and 200 reports. Expand Reports / pilot.
2. Change only 200 to 201. The extra report needs a separate route. No applicant is automatically selected.
3. Switch off policy permission. A smaller pilot cannot cure a legal hold.
4. Try an unrelated topic. For non-reporting projects set volume to 0 and uncheck WhatsApp. Ask in Spanish for strongest lexical coverage.

## Reproduce locally

Python 3.11. Save the original competition ZIP as ~/Downloads/gov-tech-match-ai-hackaton.zip under your own access rights. Set CITY to a writable cache directory outside the repository. Then run:

    python -m pip install -r requirements.txt
    python build.py
    python verify.py
    jupyter notebook CITYFIT.ipynb

The notebook embeds the engine and controls. After changing either source file, rebuild before upload. No API credentials or private IL LABS services are needed. Regression checks target the 352-record competition snapshot documented in the writeup. Review changed source claims before updating expectations.

Code under Apache-2.0. Writeup under CC BY 4.0. The RIL data, publisher text and model assets retain their own terms and are excluded from this repository. No endorsement or procurement decision is implied.
