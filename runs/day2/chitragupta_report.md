# Chitragupta's Ledger: Tenali Raman's Court

- **RAIL-01** (railway_announcements / en-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=2625.6 | STT roundtrip_ms=1712.3 | missing=`` | verdict=`PENDING_EAR_CHECK`
- **RAIL-02** (railway_announcements / hi-IN): `SUSPECT` | TTS total_generation_ms=3132.9 | STT roundtrip_ms=1776.9 | missing=`22` | verdict=`PENDING_EAR_CHECK`
- **BANK-01** (banking_alerts / en-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=2577.5 | STT roundtrip_ms=1705.3 | missing=`` | verdict=`PENDING_EAR_CHECK`
- **BANK-02** (banking_alerts / ta-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=2571.6 | STT roundtrip_ms=1752.1 | missing=`` | verdict=`PENDING_EAR_CHECK`
- **GEN-1-01** (railway_announcements / en-IN): `SUSPECT` | TTS total_generation_ms=2713.7 | STT roundtrip_ms=1733.4 | missing=`12651` | verdict=`CONFIRMED_BUG`
- **GEN-1-02** (banking_alerts / hi-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=2747.5 | STT roundtrip_ms=1995.5 | missing=`` | verdict=`PENDING_EAR_CHECK`
- **GEN-1-03** (railway_announcements / ta-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=3064.3 | STT roundtrip_ms=2063.3 | missing=`` | verdict=`PENDING_EAR_CHECK`
- **GEN-1-04** (banking_alerts / te-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=2927.5 | STT roundtrip_ms=2000.7 | missing=`` | verdict=`PENDING_EAR_CHECK`
- **GEN-1-05** (railway_announcements / kn-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=3186.4 | STT roundtrip_ms=1969.9 | missing=`` | verdict=`SOUNDED_RIGHT`
- **GEN-1-06** (banking_alerts / en-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=2768.1 | STT roundtrip_ms=1956.7 | missing=`` | verdict=`SOUNDED_RIGHT`

## Ear check notes

- **GEN-1-01**: Saaras error: text sent was '12651 to which'; Saaras wrote '126512 which', changing the train number. 'to' and 'two' sound the same by ear.
- **GEN-1-05**: Ear check passed.
- **GEN-1-06**: Ear check passed.
