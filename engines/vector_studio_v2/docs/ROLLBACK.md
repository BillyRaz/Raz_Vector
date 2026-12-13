# Rollback & Recovery Procedures — RAZ Vector Studio

## 1. Zero-Risk Separation Principle
Stable V1 (`engines/vector_studio_v1`) is **never modified** during V2 development. Experimental V2 lives strictly in `engines/vector_studio_v2`.

## 2. Immediate Fallback to Stable V1
To use the stable production engine at any time:
```bash
cd engines/vector_studio_v1
python3 -m unittest discover -s tests -v
python3 raz_vector.py doctor
```

## 3. Restore Stable V1 Source from Independent Checkpoint
If any file in V1 is ever accidentally modified:
```bash
cd engines/vector_studio_v1
sha256sum -c CHECKSUMS.sha256
# Restore specific module (example):
cp -a core/style.py engines/vector_studio_v1/core/style.py
```

## 4. Remove Experimental V2 Completely (Clean Uninstall)
```bash
rm -rf engines/vector_studio_v2
```
Removing V2 has zero effect on Stable V1, Volume 01/02/03 outputs, customer ZIPs, or `RAZ_Publisher`.
