# Pediatric APP Academy

Hub for the Academy's simulators: https://kayleighatodd-88.github.io/pediatric-app-academy/

- `index.html`: the hub page. It is generated, so don't edit it by hand.
- `tools/landing.py`: generates the hub and every lab's `index.html` landing page. To add a new lab, add it to `LABS` there.
- `tools/reskin.py`: adds the Academy theme to each lab (colours, Instrument Sans, and the Academy name in each header linking back here). Safe to re-run.
- `brand/`: the open-A mark, in light and reversed versions.
- `brand/shots/`: screenshots of each lab, shown on the hub (`SHOTS` in `tools/landing.py`). Retake them when a lab's screens change.

Run both from this folder, pointing at the folder that holds the lab repos:

    python3 tools/reskin.py ..
    python3 tools/landing.py ..

Then rebuild the labs that have a build step (`cicu-waveform-lab/build.sh`, `cicu-tpn-lab/build.py`) and commit each repo.

- `labs/`: labs that live in this repo, each at `labs/<folder>/index.html`: Chest Tube Management Simulator, Microbiology and Antimicrobial Stewardship Lab, Immunology Lab, Chest Radiograph and Lines Lab (`imaging`), Cardiac Echo Imaging (`echo`), Pediatric Cardiac VA-ECMO (`va-ecmo`), Pediatric Radiology Review, Radiograph Studio (`radiograph-studio`) and Rounding Simulator. They share the original Academy look: Atkinson Hyperlegible Next, grey paper, the `paa-mast` masthead, gold-underlined mode tabs and the `paa-foot` footer. List them on the hub through `MORE` in `tools/landing.py`. Three are left off the hub: the Rounding Simulator (its AI coaching only works inside claude.ai), Radiograph Studio (a faculty authoring tool) and the Radiology Review (it is the faculty answer key for the imaging cases).
- `labs/imaging/` loads its films from folders beside the page (`Imaging Lab References/`, `pediatric-chd-cases/images/`) and from `labs/radiograph-studio/`, which still needs its `assets/` folder. A film that is missing shows "Film not added yet"; adding the file under its original name fixes it. Published films are from Pediatric Imaging, CC BY-NC-SA 4.0, credited beside each one.
