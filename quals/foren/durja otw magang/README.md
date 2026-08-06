# durja otw magang

## Author
asburg

## Categories
Forensic

## Description
bang dur otw magang tapi laptopnya kena hack, gimana nyak?

## Attachment
chall.7z
https://www.dropbox.com/scl/fi/u0tydlxba9w5w1af51csc/chall.7z?rlkey=wup6iingn6arraxopxhapllad&st=lnif37mt&dl=0
password: 53599bce04a968bd

## Flag
```
ITFest2026{sec_eng_bravo_4th_place_lmitd_top_1_region_cbc_rev_role_olivia_big_congratulations_top_solver}
```
## Proof of Concept
1. analisis disk image lalu akan ketemu luks
2. cari dump yang merekam prosesnya malware
3. ambil binary malware dari dumpnya
4. cari 2 array yang akan membentuk key
5. keynya dipakai untuk membuka luks dan mendapat flag

