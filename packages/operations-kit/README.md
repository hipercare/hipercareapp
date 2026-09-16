# HiPerCare operations kit

Independent, private, stdlib-only offline tools. No Django/chart/model imports,
network, credentials, deployment, migration, backup, restore or deletion. No
package publication or open-source license decision is implied.

`python -m operations_kit readiness --root REPOSITORY` inventories exact source
metadata hashes, missing/unverified locks and Docker base-image digest pins.
It is **not** a resolved SBOM, vulnerability/license scan, signature verification
or newest-version review. All release controls remain unverified; exit **2** is
expected. A file or hash cannot mint a reviewer approval or bypass this gate.

`python -m operations_kit compare-recovery --before BEFORE.json --after AFTER.json
--artifacts DIRECTORY` validates complete five-component synthetic inventories,
shared barrier ID, counts/logical hashes and actual bounded artifact file hashes.
It rejects incomplete sets, drift, duplicate/extra JSON fields, malformed numbers,
path traversal, symlinks and hash corruption. It never restores/changes data.
Matching reports explicitly say encryption, database restore, actual quiescence,
RPO/RTO and release approval are **unverified**. Hash comparison cannot prove that
a collector was honest, a file is encrypted, or two running databases were frozen.
Trusted offline artifact directories must not be modified during verification.

These contracts are engineering preparation, not operational acceptance. Use
synthetic artifacts only; no PHI, secret/credential files, real backups or patient
identifiers in source, CI artifacts or these demonstration reports.
