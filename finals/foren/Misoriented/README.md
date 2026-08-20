# Misoriented

## Author : 
`Zimrion`

---

During my student orientation, I was assigned to make a twibbon in a rush. Desperate to skip manual editing, I ran an untrusted tool that purged my only photo and left an encrypted file behind.

HELP me recover that sh#t photo!

---


## Files Provided

| File | Description | SHA256 Hash |
| :--- | :--- | :--- |
| [`chall.rar`](./chall.rar) | Password-protected challenge archive | `7b77bf7a07ae54873d3569cc45403d42fd5dfea9975b259bbc513ad79bdb4194` |

---

## Archive Password

`misorientedbutnottoroot`

---

## Hint 

**Hint 1:** Check multi-byte text encoding.

**Hint 2:** Try filtering Linus' famous side-project.

**Hint 3:** Spot the deceptive math decoy.

**Hint 4:** Reversible single-byte bitwise operation.

---

## Flag

`ITFest26{good!-#Thanks_for_being_my_hero}`

---


## Solve Path

`Extract UTF-16LE strings from DMP` > `Locate repository / Gist link from Notepad buffer` > `Inspect tool source logic / reverse single-byte XOR (0x5A or 90)` > `Decrypt me.png.enc` > `Inspect recovered PNG flag`
