# Parts Chris hand-solders on the BMS and LED boards (DigiKey.ca, 24 Dec 2026)
For 1 BMS board (rev C1) and 1 LED board (rev C). Not in any cart yet: to be merged into main-battery's held DigiKey order (MB-28). Prices in CAD from DigiKey's API, before tax. Sources: `../bms/hw/fab/bms-loose.csv`, K1101 (DNP, `../bms/hw/fab-notes.md`), `../led/revc/fab/led-hand-fit.csv`.

| Where | Part | DigiKey no. | Qty | Each |
|---|---|---|---|---|
| BMS J202 | [Molex 0039300080](https://www.digikey.ca/en/products/detail/molex/0039300080/930323) | WM21354-ND | 1 | 2.18 |
| BMS J203, J206 | [Molex 0039300060](https://www.digikey.ca/en/products/detail/molex/0039300060/930322) | WM21353-ND | 2 | 2.17 |
| BMS J204, J207, J208 | [Molex 0039300020](https://www.digikey.ca/en/products/detail/molex/0039300020/930320) | WM21351-ND | 3 | 1.13 |
| BMS J205, LED J1 | [Molex 0039300040](https://www.digikey.ca/en/products/detail/molex/0039300040/930321) | WM21352-ND | 2 | 1.94 |
| BMS F201, F202 clips | [Keystone 3517](https://www.digikey.ca/en/products/detail/keystone-electronics/3517/316010) | 36-3517-ND | 4 | 0.55 |
| BMS F201 fuse, 5 A | [Schurter 0001.2511](https://www.digikey.ca/en/products/detail/schurter-inc/0001-2511/639705) | 486-1785-ND | 1 | 1.66 |
| BMS F202 fuse, 2 A | [Schurter 0001.2507](https://www.digikey.ca/en/products/detail/schurter-inc/0001-2507/639706) | 486-1768-ND | 1 | 1.57 |
| BMS Q1001, Q1002, Q1101, Q1102 | [Diodes DMN61D8L-7](https://www.digikey.ca/en/products/detail/diodes-incorporated/DMN61D8L-7/5189722) | DMN61D8L-7DICT-ND | 4 | 1.37 |
| BMS K1101 relay | [KEMET EE2-5TNUH-L](https://www.digikey.ca/en/products/detail/kemet/EE2-5TNUH-L/4291086) | 399-11020-1-ND | 1 | 4.73 |
| BMS R_BLEED | [Yageo RC2512FK-07100KL](https://www.digikey.ca/en/products/detail/yageo/RC2512FK-07100KL/5921798) | 13-RC2512FK-07100KLCT-ND | 1 | 0.59 |
| LED F1 fuse | [Bel 0680H5000-05](https://www.digikey.ca/en/products/detail/bel-fuse-inc/0680H5000-05/16983682) | 5923-0680H5000-05CT-ND | 1 | 1.23 |
| **Total** | | | **21** | **31.25** |

- ⚠️ **DMN61D8L-7 was nearly sold out on 24 Dec:** just enough for one board, no spare. Order it first. DMN61D8LQ-7 is the automotive version of the same part; the API gave no stock figure for it, and its datasheet isn't checked against ours.
- No spares are counted. PCBWay's parts list was searched for these part numbers and shows only R911 and J601 of the hand-check parts, so PCBWay doesn't supply them.
