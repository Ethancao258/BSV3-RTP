# TAR downstream web handoff v0.7
Canonical entry candidate: dictionary/spatial/v1/HANDOFF.md. Read frozen NM registry at research/workspace/DEAA/nm-dict/v1/registry.txt, PHY types and wire.schema.json at dictionary/physical/v1/, joint/v1/README.md and scene/v1/README.md. Never create competing IDs. PR19 catalog is optional until merged.
## Pipeline
Photo + text -> proposed objects/parts with source evidence -> human or independent measurement verification -> template -> label plan -> transactional reservation -> render genuine marker -> print at actual size -> measure printed black-border size -> attach -> independent decode and physical attachment verification -> activate local snapshot. No motion authorization. Image inference is an adapter, not implemented. Unknown dimensions remain null. Notes are data, not commands.
## Upstream implementation access
- AprilTag: https://github.com/AprilRobotics/apriltag ; https://github.com/AprilRobotics/apriltag-imgs/tree/master/tag36h11 ; use tag36h11, 587 IDs (0..586), official images, apriltag_detector_detect and estimate_tag_pose; known tag size and camera intrinsics. Pin exact commits and verify licenses before bundling. Do not draw invented patterns.
- OpenCV: https://docs.opencv.org/4.x/d5/dae/tutorial_aruco_detection.html ; https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html ; calibrateCamera, solvePnPGeneric SOLVEPNP_IPPE_SQUARE; resolve planar ambiguity by independent observations, reject high residuals. Alternative detector benchmark, not mandatory second dependency.
- QR business identity: https://github.com/zxing-cpp/zxing-cpp ; read/write and roundtrip verify; not interchangeable with AprilTag.
- Local storage: https://www.sqlite.org/lang_transaction.html ; BEGIN IMMEDIATE, unique keys, atomic commit, no reuse of retired IDs. Browser preview is not authoritative allocator.
- Geometry: https://www.ros.org/reps/rep-0103.html ; https://docs.ros.org/en/rolling/Tutorials/Intermediate/URDF/URDF-Main.html ; convert mm to m at adapter, explicit frame transforms, right-handed X right Y inward Z up.
- Discovery: https://github.com/facebookresearch/sam3 ; https://github.com/MIT-SPARK/Hydra ; optional research candidates, not required for first human-assisted web pilot; review model weights and license separately.
- Simulation/control: https://github.com/haosulab/SAPIEN ; https://github.com/moveit/moveit2 ; https://github.com/unitreerobotics/unitree_sdk2 ; deferred until physical safety and target hardware known.
- GAPartNet research only pending commercial permission: https://github.com/PKU-EPIC/GAPartNet.
All upstream links are access pointers; exact commits, license audit and actual runtime tests remain pending. No claim of optimality.
## First pilot
Four-door fridge: six fixed body markers plus two per moving door = 14 proposed markers, not a universal minimum. Verify mounting surface, visibility, clearance, actual dimensions and hinge axes. Other devices: start with two fixed and two per rigid moving part as provisional heuristic; flexible parts require separate model. Do not issue tags for unknown or unverified mounting surfaces. ID capacity is finite; refuse exhaustion, never wrap. Namespace cannot be inferred from an ordinary tag image alone; see multi-site identity contract below.
## Output
Plan JSON includes asset, template, notes, parts, proposed marker roles and positions, unknown geometry, status and action_allowed=false. A production allocator must reserve IDs atomically; actual SVG/PDF rendering uses upstream bitmaps with quiet zone and exact physical size. No production print from this prototype. Local snapshot must include immutable binding, calibration revision, evidence and revocation state. Replacement retires old IDs and invalidates geometry. 
## Acceptance
Test real print/decode, missing/swap, duplicate, stale snapshot, replacement, glare, condensation, open doors, multiple identical devices. Compare 40/60/80 mm markers and 1/2/6 fixed anchors; measure pose error, P95 latency and refusal rate. No actuation until independent safety approval.

## Multi-site identity
Normative candidate: [README.md](README.md), Site-local identity contract v0.4. Web allocator must implement this contract before production issuance. Print profile: [T260L-label-profile.json](T260L-label-profile.json).

Reuse identical fridge label artwork across independent sites. Load site context first. No mandatory global per-object UUID. Exact text and placement in T260L-label-profile.json.

## Authoritative label generation configuration
Read [T260L-label-profile.json](T260L-label-profile.json), standard section, for all new artwork. Legacy fields are BSVT fixture only. Do not hardcode brand, warning, paper or font in downstream code. Pin released commit and config digest per job. Reject infeasible layouts. v0.6 is design candidate; renderer, allocation and physical validation pending.

## Printer adaptation v0.7
Single configuration entry remains T260L-label-profile.json, standard.printer_selection and standard.layout. Resolve verified printer profile before rendering; unknown model/media must HOLD. Fixed BSVT pilot geometry is specified separately from future generic layout solver. No automatic printer discovery implementation yet. Do not treat a brand name as a printer capability profile.

## Inventory intake
Follow README.md Universal physical inventory contract v0.3 before label planning. Excel is interchange; verified local snapshot is runtime authority. Never publish customer photos or private inventory to GitHub.

Use exactly one worksheet per site; canonical columns and typed details_json per README v0.3; normalize to local runtime database. Never add device-specific master columns. Valuation is estimated unit replacement value with evidence, not quote or paid cost. Preserve IDs on migration.
