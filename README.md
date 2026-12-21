# Pediatric APP Academy

Hub for the Academy's simulators: https://kayleighatodd-88.github.io/pediatric-app-academy/

- `index.html`: the hub page. It is generated, so don't edit it by hand.
- `tools/landing.py`: generates the hub and every lab's `index.html` landing page. To add a new lab, add it to `LABS` there.
- `tools/reskin.py`: adds the Academy theme to each lab (colours, Atkinson Hyperlegible Next, and a header lockup that links back here). Safe to re-run.
- `brand/`: the open-A mark, in light and reversed versions.
- `labs/`: single-page labs that live in this repo, each at `labs/<folder>/index.html` (Chest Tube Management Simulator, Microbiology and Antimicrobial Stewardship Lab, Immunology Lab, Rounding Simulator). They carry the warm Academy edition (Atkinson Hyperlegible Next body, Source Serif 4 titles, the masthead lockup and the standard `paa-foot` footer). List them on the hub through `MORE` in `tools/landing.py`. The Rounding Simulator's AI coaching, voices and saved history only work inside claude.ai, so it is kept here as source and left off the hub.

Run both from this folder, pointing at the folder that holds the lab repos:

    python3 tools/reskin.py ..
    python3 tools/landing.py ..

Then rebuild the labs that have a build step (`cicu-waveform-lab/build.sh`, `cicu-tpn-lab/build.py`) and commit each repo.
