# Offline instrument correction

The first invocation of `characterize.py` stopped in its first fictional case. The harness indexed captured `ai_runs` parameters by a mistaken numeric offset: slot 8 is confidence, while output is slot 7. `json.loads` therefore raised `TypeError: the JSON object must be str, bytes or bytearray, not float`. No characterization result was produced by that attempt. This was a probe defect, not a product failure.

The corrected harness derives the column-to-parameter mapping from the actual INSERT column list and requires equal lengths using strict zip. It reads `output`, `model_served`, `literal` and `payload` by name. The product code is unchanged; the later successful capture, if produced, is a new observation using the corrected instrument.

The first `prompt_generation.py` invocation also stopped before producing its result: its literal extractor handled `ast.Assign` but omitted the annotated `STEP_TURNS` assignment (`ast.AnnAssign`), causing `KeyError: 'STEP_TURNS'`. The extractor now handles both assignment forms and compares all ten extracted active blocks against the ratification record before computing candidate bytes. This was another instrument defect, with no product or prompt mutation.
