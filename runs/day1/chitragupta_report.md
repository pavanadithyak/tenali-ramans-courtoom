# Chitragupta's Ledger: Tenali Raman's Court

- **RAIL-01** (railway_announcements / en-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=3013.3 | STT roundtrip_ms=1835.0 | missing=`` | verdict=`PENDING_EAR_CHECK`
- **RAIL-02** (railway_announcements / hi-IN): `SUSPECT` | TTS total_generation_ms=2952.6 | STT roundtrip_ms=1739.1 | missing=`b4;22` | verdict=`CONFIRMED_BUG`
- **BANK-01** (banking_alerts / en-IN): `SUSPECT` | TTS total_generation_ms=2206.0 | STT roundtrip_ms=1709.6 | missing=`105000;12;01` | verdict=`CONFIRMED_BUG`
- **BANK-02** (banking_alerts / ta-IN): `MATCH_CANDIDATE` | TTS total_generation_ms=2272.9 | STT roundtrip_ms=1718.7 | missing=`` | verdict=`PENDING_EAR_CHECK`

## Ear check notes

- **RAIL-02**: Ear check: audio says B4 and 'das bajkar pandrah minute' for 22:15, with no day/night marker. A listener could take it as 10:15 AM. Bulbul reading issue.
- **BANK-01**: Ear check: audio says 'Alert', Saaras wrote 'Allowed' (Saaras error). Amount and date spoken as 'one lakh five thousand' and 'twelve by zero one'; the missing tokens are a checker false alarm.
