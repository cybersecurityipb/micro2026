# Traitor
---

Sensitive internal company data has been leaked. Investigators suspect an
employee is behind it. Our IT team has taken a forensic image of the
suspect's personal work device, believed to have been used to send the
data somewhere holding a large amount of information.

Can you uncover the trail of evidence and reconstruct what happened?

---

## Files Provided

| File        | Description                                 |
| ----------- | ------------------------------------------- |
| `chall.ad1` | Forensic disk image of the suspect's device |

`https://drive.google.com/drive/folders/1aQKV81Ut88XWaP2SC7xhQmYrJ9u4-QyC?usp=sharing`

---

## Flag

`ITFest26{6a669d1d-7e5c-83ec-8334-1e95e2328909}`

## File Password

`6a698600-a5dc-83ec-9ab3-0ea9d1c1f24a`

## Solve Path

`find URL` > `export browser artifacts` > `decrypt DPAPI masterkey` > `decrypt Login Data blob` > `login to second web` > `find document password` > `recover deleted PDF` > `flag`

**Relevant artifacts:** `History`, `Login Data`, `Local State`, `SAM`, `SYSTEM`, `Microsoft\Protect\*.`, `$Recycle.Bin\SID\pdf`
