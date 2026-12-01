# Battery Lab — independent prototype

Original educational Python/browser software inspired by the measurement → parameter extraction → validation workflow in the supplied BatterieIngenieure poster. This is **not their MATLAB software**, is not affiliated with them, and includes no proprietary implementation, data, logo, or artwork. The poster does not establish their algorithms; these are independent design choices.

## Setup

Install Python 3.10+. From this folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Windows: use `py -m venv .venv`, then `.venv\Scripts\activate`. Open **http://127.0.0.1:8765**. Stop with Ctrl+C. Dependencies require an internet connection to install; the app then runs locally without external scripts or services. The server binds to loopback only. If the port is occupied, stop the previous server.

## Quick demonstration

1. Leave the EIS file empty, choose **2 RC branches**, keep L enabled, click **Generate / import & fit**.
2. Inspect Nyquist, Bode, residuals, and fitted parameters. Download the model JSON. The synthetic truth is R₀=0.015 Ω, L=2 µH, branches (R=0.012 Ω, τ=0.025 s) and (R=0.025 Ω, τ=2.5 s).
3. Click **Simulate & validate** with no profile file. This generates an independent pulse experiment with voltage noise. Inspect voltage, current, residuals, and validation metrics; export CSV.
4. Repeat with **1 RC branch** and compare systematic residuals and pulse error. Extra branches can overfit; good EIS fit alone does not establish generalization.
5. Import `examples/eis_2rc.csv` and `examples/pulse_validation.csv` to demonstrate file handling. Reload to clear file selections.

## File formats and units

Comma-delimited EIS CSV requires `frequency_hz,z_real_ohm,z_imag_ohm`. Provide at least eight finite rows and strictly positive frequency. Rows are sorted; duplicate frequencies are retained as replicates. Extra columns are ignored. Rename vendor columns and convert milliohms to ohms before import. Default imaginary values are signed Im(Z); check **CSV contains −Im(Z)** if the source stores the plotted negative imaginary component. Nyquist plots −Im(Z). Bode frequency is logarithmic, magnitude is linear in ohms, and phase is degrees.

Time CSV requires `time_s,current_a` and optionally `voltage_v`. Time must strictly increase. All values must be finite. Positive current means discharge. Without voltage measurements the app simulates without reporting validation metrics. Enter the correct constant OCV. Profiles assume initially relaxed RC states. Files stay on the local machine.

## Methods and practical limits

Circuit: series R₀ + n parallel RC branches + optional L, with n=0…4.

`Z(ω) = R₀ + jωL + Σ Rᵢ/(1 + jωτᵢ)`, where `τᵢ = RᵢCᵢ`.

The fitter uses SciPy bounded nonlinear least squares on positive log parameters, eight deterministic initial guesses, and stacked real/imaginary residuals. Relative weighting divides by measured |Z| with a small floor; absolute weighting uses ohms. Broad numerical log bounds (−28…20) prevent numerical extremes; they are not physical priors. Branches are ordered by τ. Optimizer success means termination, not uniqueness. Large Jacobian condition numbers suggest poor identifiability; this diagnostic is not an uncertainty estimate. There is no automated order selection.

Complex RMSE is sqrt(mean(|Zfit−Zmeas|²)); relative RMSE divides by measured modulus. Maximum error is the largest complex error modulus. These EIS errors are in-sample. Time metrics are RMSE, MAE, maximum absolute error, and signed bias in mV, plus R² (undefined for constant reference voltage).

Time dynamics: `dηᵢ/dt = (RᵢI−ηᵢ)/τᵢ`; `V = OCV−R₀I−Σηᵢ−L dI/dt`.

RC states use exact zero-order-hold updates: I[k] acts on [t[k],t[k+1]). Initial RC states are zero. Inductive voltage uses a backward finite difference with zero derivative at the first sample. Ideal current steps imply impulse-like inductive voltage; this sampled approximation depends on timestep. Use finite-rise measurements or omit L when appropriate.

OCV is constant. No SOC integration, OCV–SOC table, capacity, hysteresis, thermal model, ageing, diffusion, CPE, nonlinear electrochemistry, or Kramers–Kronig check is implemented. EIS is local to an operating point; transfer to large pulses or different SOC/temperature requires independent validation. The demo shares known 2RC truth across EIS and pulses with independent noise; real-data generalization remains unproven.

## Files and testing

`model.py` contains the reusable model/import/fitting/simulation functions; `server.py` serves the local API; `index.html` is the original UI with SVG charts. `make_examples.py` regenerates the supplied examples.

From this folder:

```sh
python -m unittest discover -s tests -v
```

Five tests cover noiseless parameter recovery, analytical RC step dynamics, CSV signs, resistor-only fitting, and metrics/time validation. Run `python smoke_check.py` for a socket-free API-handler check. See `docs/VALIDATION.md` for checks performed on the prepared release.

## Development milestone

Add reproducible parameter-stability checks when the frequency window changes or RC time constants overlap. Export the selected window and diagnostics with each fitted model. Validate the change against generated circuits with known parameters; do not equate optimizer success with identifiable parameters.

## Data, provenance and licenses

No external dataset is required or distributed. `model.py` generates the EIS demo, and `make_examples.py` generates both example CSVs from the same documented 2RC truth with independent noise. To regenerate files locally, run `python make_examples.py`. Generated CSVs are ignored by Git. These are simulations, not laboratory measurements or a CC0 third-party release.

The original software is MIT licensed by the author's decision. Python dependencies retain their own licenses; see [third-party notices](docs/THIRD_PARTY.md). No company software, poster image, research manuscript, or third-party dataset is bundled. See [provenance](docs/PROVENANCE.md).
