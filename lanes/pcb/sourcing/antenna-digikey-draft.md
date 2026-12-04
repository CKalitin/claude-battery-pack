# External Wi-Fi antenna for the BMS ESP32-S3-WROOM-1U (draft DigiKey lines, 2026-12-04)
For the front-panel stop (option C + external antenna on a rear-plate bulkhead, main-battery). Prices DigiKey CA, CAD, qty 1, API 2026-12-04. Not ordered.

| Line | MPN | DigiKey PN | Stock | CAD | Note |
|---|---|---|---|---|---|
| Antenna | TE Linx ANT-2.4-LCW-RPS (2.4 GHz dipole, RP-SMA plug) | ANT-2.4-LCW-RPS-ND | 3,498 | 5.95 | screws onto the bulkhead jack |
| Pigtail, 300 mm | TE Linx CSI-RGFB-300-UFFR (U.FL to RP-SMA, 11.8") | CSI-RGFB-300-UFFR-ND | 187 | 9.56 | ⚠️ confirm 'FB' = bulkhead jack + panel cut-out on the Linx drawing |
| Pigtail, 250 mm | Cinch Johnson 415-0100-250 (U.FL to RP-SMA, 9.8") | J976-ND | 2,058 | 16.57 | ⚠️ confirm bulkhead jack + panel hole on the drawing |
| Alt 200 mm | TE Linx CSI-RGFE-200-UFFR (7.8") | CSI-RGFE-200-UFFR-ND | 512 | 11.49 | if the route is short |
- Pick one pigtail when main-battery gives the route length (U.FL on U501 to the bulkhead). U.FL is rated for ~30 mating cycles: plug once.
- RP-SMA (not SMA) to match the antenna's plug.
