# LabClone

**LabClone is a modular platform for converting scientific hardware into executable digital twins for simulation, experiment configuration, and synthetic-data generation.**

The project began as a general hardware-ingestion workflow for scientific instruments and was adapted during the AI & ML in Microscopy Hackathon to demonstrate an end-to-end atomic force microscopy workflow.

## What problem does LabClone address?

Scientific instruments combine several kinds of information that are usually separated:

- CAD geometry describes what the hardware looks like.
- Mechanical relationships describe how components move.
- Instrument physics determines how measurements are produced.
- Experimental parameters determine how the instrument is operated.
- Scientific data must ultimately be interpreted and validated.

LabClone provides a common framework connecting these layers so that real instrument hardware can be transformed into a reusable digital representation.

## Current Demo

The current prototype demonstrates:

- Vendor STEP/CAD ingestion
- Geometry normalization and component manifests
- Mesh generation and coordinate transforms
- Candidate articulation inference using machine learning
- Human-reviewed mechanical interpretation
- MuJoCo-based instrument execution
- AFM experiment configuration
- AFM tip-sample interaction and feedback simulation
- Persisted synthetic measurement results
- Literature-constrained AFM surrogate datasets
- Interactive browser-based visualization
- Second-vendor CAD ingestion using a Thorlabs OCT scanner

### EDU-AFM

The primary demonstration uses an EDU-AFM assembly.

The imported system contains:

- 85 CAD occurrences
- an 88-body reviewed mechanical representation
- three virtual XYZ carriage abstractions
- three prismatic motion degrees of freedom
- SI-normalized geometry
- MuJoCo-compatible execution

The mechanical model and the AFM measurement model are intentionally separated. This allows the same physical instrument representation to support different scientific capabilities.

### AFM Scientific Capability

The AFM simulation includes:

- raster scanning
- configurable scan dimensions and resolution
- scan-speed control
- PID feedback
- first-order Z-scanner response
- quasi-static cantilever mechanics
- Hertzian tip-sample contact
- spatially varying sample height
- spatially varying elastic modulus

Generated outputs include:

- ground-truth topography
- simulated measured topography
- tracking error
- elastic modulus
- tip-sample force
- cantilever deflection
- feedback error
- scanner position

The present AFM model is intentionally simplified and should be interpreted as a scientific simulation prototype rather than a replacement for a commercial AFM simulator.

## Literature-Constrained Synthetic Data

LabClone also includes numerical AFM surrogate datasets based on quantitative constraints reported in published AFM studies.

The current demonstration includes examples derived from:

- PS-LDPE polymer blends
- methacrylate polymer thin films
- fibrillar collagen in human aorta
- endothelial-cell nanomechanics
- PDMS nanomechanical measurements

The surrogate arrays are numerical datasets rather than static figures. They can be loaded directly by the web application and visualized as topography and nanomechanical property maps.

The exact spatial arrangements are synthetic. Literature values are used as physical and morphological constraints rather than reproduced experimental measurements.

## Architecture

```text
Vendor CAD / STEP
        |
        v
CAD Ingestion
geometry, meshes, transforms, manifests
        |
        v
Mechanical Interpretation
ML predictions + human review
        |
        v
ScientificComponent
canonical instrument representation
        |
        v
MuJoCo Execution
hardware motion and kinematics
        |
        +----------------------+
        |                      |
        v                      v
AFM Scientific Model      Future Capabilities
contact + feedback        OCT, optical systems,
        |                 robotic labs, etc.
        v
Synthetic Measurements
        |
        v
FastAPI
        |
        v
Next.js / Three.js Interface
```

A central design principle is that **geometry, mechanical semantics, scientific physics, and user-interface logic remain separate layers**.

## Machine Learning

LabClone includes an articulation-inference prototype designed to identify candidate mechanical relationships between CAD components.

The current model predicts candidate joint relationships and joint classes from geometry-derived representations.

ML output is treated as **prediction evidence**, not mechanical ground truth. Human review remains part of the workflow before predicted relationships are incorporated into the canonical instrument model.

## Second-Instrument Demonstration

To test whether the CAD pipeline generalized beyond the EDU-AFM assembly, a Thorlabs OCTG9 scanner STEP model was also imported.

The OCT scanner demonstrated:

- ingestion of a second vendor
- handling of a non-assembly multi-solid STEP file
- normalization of 40 CAD solids
- mesh generation
- browser-based 3D visualization

OCT measurement physics are not implemented in the current prototype. The OCT example is a CAD-ingestion and visualization proof of concept.

## Repository Structure

```text
lab-clone/
├── src/labclone/
│   ├── cad/              # CAD ingestion and geometry processing
│   ├── core/             # Core scientific component schemas
│   ├── ml/               # Mechanical interpretation and ML contracts
│   ├── simulation/       # MuJoCo execution
│   ├── capabilities/
│   │   └── afm/          # AFM scientific capability
│   └── server/           # FastAPI integration
│
├── tests/                # Unit and integration tests
├── scripts/              # Demo and asset-generation utilities
├── web/                  # Next.js / Three.js application
└── workspace/            # Local generated instrument artifacts
```

## Python Environment

LabClone uses Python 3.11-3.13.

From the repository root:

```bash
python -m venv .venv
```

Activate the environment and install the development, simulation, and CAD dependencies:

```bash
python -m pip install -e ".[dev,sim,cad]"
```

Run the Python test suite:

```bash
python -m pytest
```

## Web Application

From the repository root:

```bash
cd web
npm install
npm run dev
```

For validation:

```bash
npm run lint
npm run build
```

## Current Limitations

The current hackathon prototype has several known limitations:

- AFM contact mechanics currently use a Hertzian repulsive-contact model.
- Adhesion is represented in sample metadata but is not yet included in the force law.
- Raster rows are simulated independently.
- Cantilever dynamics are quasi-static.
- Scanner dynamics use a simplified first-order model.
- Mechanical interpretation still requires human review.
- Vendor CAD import has been validated on a limited set of instruments.
- OCT scientific measurement physics have not yet been implemented.
- Literature-constrained surrogate datasets reproduce quantitative constraints, not experimental spatial arrangements.

## Future Work

Planned extensions include:

- richer AFM contact mechanics
- continuous bidirectional raster scanning
- more realistic scanner and cantilever dynamics
- direct integration of literature-constrained sample fields into AFM simulation
- broader CAD articulation inference
- automated collision simplification
- additional microscopy and spectroscopy capabilities
- OCT forward models
- robotic laboratory components
- validation against experimental instrument data

## Hackathon Prototype

LabClone was developed for the **AI & ML in Microscopy Hackathon, December 2026**.

The hackathon demonstration focuses on AFM because the project was adapted to an AFM challenge during the event. The underlying architecture remains instrument-independent and is intended to support multiple scientific hardware and measurement modalities.

## Author

**Tajah Trapier**  
North Carolina State University
