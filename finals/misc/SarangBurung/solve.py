import zipfile
import os

current = "chall.zip"
count = 1

print("[+] mulai nih dan tunggu...")

while True:
  #ni biar ndak lek aja
    if count % 1000 == 0:
        print(f"[+] Extracting {current} ...")

    with zipfile.ZipFile(current, "r") as z:
        files = z.namelist()
        z.extractall()

    next_zip = None
    for f in files:
        if f.lower().endswith(".zip"):
            next_zip = f
            break
          
    if current != "flag1.zip":
        os.remove(current)

    if next_zip:
        current = next_zip
        count += 1
    else:
        print(f"\n[+] Ekstraksi selesai! Melewati {count} level.")
        print(f"[+] Final files: {files}")

        for f in files:
            try:
                with open(f, "r", encoding="utf-8") as fp:
                    print("\n=== ISI FLAG ===")
                    print(fp.read())
                    print("================")
            except Exception as e:
                print(f"Cannot read {f}: {e}")
        break
