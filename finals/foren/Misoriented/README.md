# Misoriented

## Author : 
`Zimrion`

---

During my student orientation, I was assigned to make a twibbon in a rush. Desperate to skip manual editing, I ran an untrusted tool that purged my only photo and left an encrypted file behind.

HELP me recover that sh#t photo!

---

## Files Provided

| File         | Description                                          | SHA256 Hash                                                        |
| :----------- | :--------------------------------------------------- | :----------------------------------------------------------------- |
| `chall.DMP`  | Memory process dump of the victim's active workspace | `9c65b12864b9f28a25bcdf3f31c4168091a09983c8ad1243659cf08f7481d3fc` |
| `me.png.enc` | Encrypted image artifact left by the rogue utility   | `nope`                                                             |

`https://drive.google.com/drive/folders/1ojTSHKVze-kRHRu0A17kh7bvGC_GLHVP?usp=sharing`

---

## Flag

`ITFest26{good!-#Thanks_for_being_my_hero}`

---

## Solve Path
`Extract UTF-16LE strings from DMP` > `Locate repository / Gist link from Notepad buffer` > `Inspect tool source logic / reverse single-byte XOR (0x5A or 90)` > `Decrypt me.png.enc` > `Inspect recovered PNG flag`
