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
