# BSV1 print bridge / QR-P3 V3.0.0

Status: PARTIAL, DIGITAL ADAPTER ONLY, P3_LAYOUT_BLOCKED. No production issuance or live database change.

## Normative source
Reuse the QR-P3 contract and Python/JS codecs from PR #3, pinned commit `3aa9553d1da91107b0baf7abc09a6d8e97159dfc` (the requested `22249bcdcdc31b3c78af671738b401aa572cb67e` has the identical relevant blobs).
- r6/contracts/QR-P3.md: 8e147dba786da3fffbb17d52c344a57713de8580
- r6/contracts/qr-p3.json: 1bd051008c37a390763def3b87e00f803c9283ae
- r6/tools/p3.py: 31a3a5364a9aed1e9c2ac98e10f070001017f811
- r6/tools/p3_label.py: fb3b96c8b665bbd9506c6309fcf7d5ce7c6b5bc1
- r6/tools/sign_p3_snapshot.py: 01f6d6dbcbab991b61d1a2aa257ab816cd3cda66
- r6/tests/p3-golden.json: d788e285944a27f35d733a0b18ac2fc37010b407
- r6/web/p3.mjs: f2ae2b6c870c5f0fd4cf40db79e9c82022a6d69b

All r6 paths above are relative to research/workspace/CAAA/p35-ar-qr-p2/. No new wire version. Do not modify the frozen RTP-DICT V3.2.

## Bridge
Set PYTHONPATH to the pinned r6/tools directory; import bsv1_print_bridge.py from this directory. It consumes a trusted, already-persisted record and authorized mapping; it does not issue UUIDs, authenticate, allocate tenant/product IDs, write business records, control a printer or grant production use. The record adapter allows demo only. Overlay requires an approved pre-QR 400x320 1-bit master and a 164/205-dot square with 12-dot external clear margin. It never erases protected ink. A conflict raises P3_LAYOUT_BLOCKED; retain existing issuance/printing unchanged. Existing QR geometry was verified on 37 archived original bitmaps and 37 fresh renders of the verified local archive: all blocked. Refer to evidence/layout-and-wire.json for aggregate evidence; actual master images, product mapping and records remain private.

## Migration and ownership
The existing BSV1 archive uses 91/51 numeric tokens and early B: hex tokens, distinct from the BSV3 B1/T1 and B2/T2 formats. Preserve all original readers, printed records and UUIDs. Never assign ownership based on the scanning device. Only a verified historical issuance record with exact tenant, product, UUID and timestamps may create a compatibility alias; old records without a UUID need an explicitly approved migration, not invented IDs. Do not overwrite earlier labels or replace pending print jobs. Normal retry and reprint preserve the original artifact and identity. Reissue requires a new label UUID and old-label revocation in the authoritative transaction, not a relabeling by this module.

The product-map.contract.json defines permanent mapping governance, not the actual product dictionary. No real tenant ID or product ID is allocated here. Store authoritative mappings under the existing private catalog/production governance. Preserve original business ID, don't infer numeric IDs from names. DB constraints: tenant uint64 as NUMERIC(20,0) with range check; product uint32 as BIGINT with range check; unique tenant/product and tenant/original master identity; global UUID uniqueness; no retirement recycling. Apply only approved migration on a verified existing schema. Keep original records and original printing if rollback is required.

## Snapshot
Use the pinned r6 signer (its helper sign_snapshot.py is in r5/tools) after real authenticated row-level tenant/store filtering. Do not accept caller-selected scope as authority. P35.3A optional assets/fills and candidate batch records are not sufficient for the signer's required active record fields. Do not fabricate IDs or sign isolated records as production. Private keys, actual mappings, recipes and operations remain outside public GitHub. No offline use approval from QR alone; expiry, revocation, stale clock/cache and mismatches fail closed.

## Stop and verification
This is an additive candidate. Physical 4/5 dots, phone multi-read, real tenant allocation, authoritative issuance/snapshot integration, and independent approval are required before changing current print behavior. No physical tests performed. Preserve original deployment and all prior gates. Maintain the protocol via immutable version and blob references, append decisions and superseding records, and preserve a maintainer handoff. Permanent knowledge continuity: establish an organizational capability that does not depend on any particular person.
