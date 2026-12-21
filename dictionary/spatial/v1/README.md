# TAR whole-store candidate 0.4
TAR is a working project name, not a new object taxonomy. NM/PHY/joint/scene remain authoritative. Goal: autonomous discovery, geometry and mechanism hypotheses, independent verification, label issuance/application/readback, local lookup, ongoing repair and replacement across an entire store. No semantic model required for subsequent registered tag lookup; camera calibration and fiducial detection still required.
 
## Lifecycle
Discover -> temporary track -> candidate NM/PHY and template -> measure body/parts/frames -> verify identity and mechanism independently -> reserve unique tag -> print/apply -> independent readback and attachment verification -> commit -> observe -> invalidate/recalibrate/retire. Unknown remains unknown. No motion authorization from TAR. Hardware adapters are not implemented here.
 
## Fixed tag contract
Site code + local namespace + tag family + numeric ID identify an immutable local binding. Allocate IDs uniquely across all simultaneously observable domains; never recycle retired IDs within a namespace. See multi-site identity contract below. Offline bundle must contain the binding and revision. Each record contains site, asset, part, role (fixed/moving), marker size, transform to part, revision, status, evidence, notes. Asset records contain NM/PHY candidates, geometry, parent frame, parts, functional zones, mechanism, limits, contact regions, preconditions, postconditions, evidence and notes. Null means unknown. Notes are untrusted descriptive data, never executable instructions or authorization. Notes can trigger a new verification task. Store observations separately from approved geometry. Fixed body tags and moving part tags must not be conflated.
 
## Replacement
Keep functional slot ID stable, retire old physical asset and its tags, issue new asset ID, measure new geometry and mechanism, bind new tags. No inherited motion limits or transforms. Missing tag alone does not prove replacement. Duplicate IDs, inconsistent poses, expired evidence, or uncertain identity => HOLD. Recalibration invalidates dependent plans. Offline updates require atomic snapshots, revision checking and rollback protection (not implemented).
 
## Mechanism verification
Do not infer opening method from appearance. Prefer manufacturer documentation and verified model identity; use independently safety-approved bounded tests only if appropriate. Unknown mechanism, glass, pinch points, springs, powered equipment or uncertain resistance => stop and escalate. Push-to-release window is a hypothesis, not a universal rule. Force limits must be measured/approved, never guessed. No autonomous exploratory actuation in this candidate.
 
## Upstream candidates
AprilTag https://github.com/AprilRobotics/apriltag ; ROS REP-103 https://www.ros.org/reps/rep-0103.html ; URDF https://docs.ros.org/en/rolling/Tutorials/Intermediate/URDF/URDF-Main.html ; PartNet-Mobility/SAPIEN https://github.com/haosulab/SAPIEN . Links are candidate references, not tested integrations.
 
## Status
R0 design candidate; templates are hypotheses, not real asset data. Next: real four-door fridge measurements, offline tag detection, whole-store scan, independent physical label verification and replacement trial. No actual robot or hardware test.

## Site-local identity contract v0.4 (supersedes v0.3)
Only site_code needs unique allocation within the deployment federation; it is an opaque stable physical-place code, not raw coordinates or a mutable shop name. Address and coordinates are metadata. Tenant permissions separate from site identity. No mandatory global asset, part, label or namespace UUID. Local asset IDs, part IDs, label IDs and namespace aliases are scoped by site_code; resolve (site_code, local_namespace, family, numeric_id). Same fridge template, local IDs and printable labels may be reused at independent sites; actual dimensions, transforms and revisions are independently verified. Within a site never reuse retired tag numbers in the same namespace. A replacement gets new local binding; a transfer is retired at source and registered at destination. No global object tracking requirement.
Establish site context by provisioned local snapshot and independently verified site anchor/location; copied QR alone insufficient. Clear context on entry, boundary crossing, localization loss or conflict. No fallback across sites. Coordinate co-visible namespaces, reserve capacity, refuse exhaustion. SQLite atomic local allocation, signed versioned snapshots, expiry and rollback protection remain requirements, not implemented. Site code on entrance anchor; optional human alias on equipment labels is omitted in reusable fridge profile. No private store maps in GitHub.
Exact fridge printed text and placement: T260L-label-profile.json. Warning requested by owner: 损坏会导致离线功能失败. This is an operational warning for the affected label-dependent function, not a guarantee that all robot functions fail. No motion authorization.
