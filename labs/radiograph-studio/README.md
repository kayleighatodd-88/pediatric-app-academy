# Radiograph Studio

Radiograph Studio is a separate local authoring tool for synthetic pediatric radiographs. It exports a teaching PNG and a plain-text answer key for use in PowerPoint or Imaging Lab.

## Open and try it

Open `index.html` in a desktop browser. The synthetic AP newborn and lateral base films load from `assets/` (`neonatal-ap-demo.png`, `newborn-lateral-refined.png`). Those files are not in this repository yet, so the example buttons stay hidden until they are added. Local image import, device editing, and export work without an account or server.

1. Enter the diagnosis, age, projection, and field of view. Use **Visible findings** to specify what learners should see, such as mild bilateral pulmonary vascular prominence in a fictional PDA case.
2. Use **Copy image prompt** to use the case with an image generator of your choice, then use **Import synthetic base**. Import a device-free synthetic PNG, JPEG, or WebP. Imported files stay in the browser. The preview label and exported notes reflect the case fields when the base was loaded.
3. Choose an ETT, UVC, UAC, NG, or NJ. For a new frontal film, use **Mark landmarks**, select each required landmark, and click its location on the film. The device panel lists missing marks. Add the device, then choose a course preset. Moving a landmark updates its dependent paths while preserving individual path adjustments. Use **Adjust path** to fine-tune the course and tip, and enter the resulting tip position in the case note. Umbilical and NJ presets require a field that includes the abdomen and pelvis. Lateral device presets are available on the built-in schematic.
4. Review the image and use **Export PNG** or **Export case notes**. The image includes the educational watermark and excludes editing handles. The notes record the intended finding and simulated device positions as an answer key.

The included AP example was generated from a prompt for a synthetic grayscale term newborn AP supine film covering the chest, abdomen, and pelvis, with normal anatomy and no devices or identifying marks. Its rib contours and abdominal gas pattern need review before use as examples of neonatal anatomy. All preset device paths are editable drawing approximations. Their use does not verify the position of a tube in any patient.

**Load four-device test** opens the annotated AP supine newborn example with the UVC aimed at the projected IVC–right atrial junction, the UAC following a pelvic turn to the descending thoracic aorta, the ETT above the projected carina, and the NG tip in the gastric body. The ETT has two edges with unequal opacity and a visible lumen. Some landmarks, including the carina and vascular targets, are approximate on the synthetic base. [Test PNG](ap-supine-newborn-four-device-test.png) · [Neonatal device reference](https://radiologyassistant.nl/pediatrics/abdominal-masses/lines-and-tubes-in-neonates)

The umbilical overlays use lower contrast than the enteric tube. The UVC bows gently toward the projected hepatic course, while the UAC makes a compact iliac turn and bends slightly as it ascends along the spine. [Pediatric Imaging AP and lateral comparison](https://pediatricimaging.org/diseases/umbilical-arterial-catheter-malfunction/)

**Load lateral schematic** opens the refined cross-table rendering with anterior on image left and sternal ossification centers visible. The cardiac shadow sits anteriorly against the diaphragm, with aerated lung behind it. The lateral spine has a gentler curve, more varied vertebral contours, and overlapping posterior ribs. The two views use the same intended tip landmarks. Both NG paths use a continuous curve through the gastroesophageal junction into the stomach. [Refined teaching pair](newborn-four-device-teaching-pair-refined.png) · [AP](ap-supine-newborn-four-device-smooth-ng.png) · [Refined lateral](newborn-lateral-four-device-refined.png) · [Cross-table reference](https://radiologyassistant.nl/pediatrics/abdominal-masses/lines-and-tubes-in-neonates)

The [Chest Radiograph and Lines Lab](../imaging/index.html#paired-films) displays the AP and refined lateral exports side by side. Select a device to highlight its course and tip in both views. The external umbilical tubing continues to the left edge in both projections. If an export's device paths or image dimensions change, update the matching coordinates in the lab's `NEWBORN_PAIR` data.

## Cardiac silhouette teaching reference

- **Match the size assessment to age and projection.** The cardiothoracic ratio is the maximal transverse cardiac width divided by the maximal internal thoracic width. About 0.50 is the conventional adult screening threshold on an adequately inspired upright PA film. A normal neonatal silhouette can be relatively wider, and the thymus contributes to its contour. Account for AP magnification, rotation, and low lung volume before judging the newborn comparison. [European Society of Radiology](https://www.myesr.org/app/uploads/2025/05/ESR_Modern_eBook_13.pdf#page=20) · [Pediatric radiology reference](https://clinicalpub.com/fundamentals-of-pediatric-radiology/) · [Neonatal cardiothymic silhouette](https://jksronline.org/DOIx.php?id=10.3348%2Fjksr.2016.74.5.279)
- **Describe the contour and the associated findings.** On frontal views, assess both cardiac borders and the main pulmonary artery segment. On lateral views, assess lower sternal contact, the posterior cardiac contour, and the retrocardiac lung space. Use pulmonary vascular or congestion findings when the case calls for them. A prominent pulmonary artery segment and a widened carinal angle are separate, nonspecific clues. A 70° carinal angle is unsuitable as a standalone cutoff for cardiomegaly. [Pediatric cardiac contours](https://thoracickey.com/4-chest-x-ray/) · [Carinal angle study](https://pubmed.ncbi.nlm.nih.gov/7717208/) · [Pulmonary congestion patterns](https://radiologyassistant.nl/chest/chest-x-ray/heart-failure)
- **Use “enlarged cardiac silhouette” for the visible finding.** A broad silhouette alone cannot establish chamber enlargement or distinguish it from pericardial effusion. In a synthetic case, add contour changes or secondary findings only when they support the specified teaching objective. [European Society of Radiology](https://www.myesr.org/app/uploads/2025/05/ESR_Modern_eBook_13.pdf#page=20)

## Generate inside the studio

From the `labs` folder, start the local server with Python 3. No Python packages are required.

```sh
python3 radiograph-studio/server.py
```

Open [Radiograph Studio on localhost](http://127.0.0.1:8765/). To enable **Generate base film**, make an OpenAI API key available as `OPENAI_API_KEY` in the server process environment and restart the server. The default is `gpt-image-2.6-flare`. An optional `RADIOGRAPH_IMAGE_MODEL` environment variable changes the model for accounts with access to another compatible image model.

Generation sends the case text to the [OpenAI Image API](https://developers.openai.com/api/reference/resources/images/methods/generate) when the button is pressed. Enter fictional or de-identified case descriptions. The service returns a device-free base film and the browser renders the devices independently. API usage is billed by the provider.

## Improvements worth prioritizing

1. **Projection and anatomy checks.** Curate a small set of educator-reviewed exercises for AP newborn, infant frontal, and true lateral views. Score each generated film for coverage, rib continuity, age-appropriate heart and thymus contours, and sternum visibility on lateral films. Save the failure examples too.
2. **Review the landmark presets.** Compare the routes against educator-reviewed frontal films and add lateral layouts after reviewing the lateral base anatomy.
3. **Reusable cases.** Save the case brief, base film, paths, and answer key together so the author can revise them. Add a reviewed starter bank with normal controls, PDA and VSD cases, and common device position exercises.
