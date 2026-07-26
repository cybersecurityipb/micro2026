Challenge ini merupakan challenge Google Chrome 145.0.7632.75 - CSSFontFeatureValuesMap yang letak flagnya juga di server, berdasarkan referensi yang saya
ambil sebagai berikut:
https://www.exploit-db.com/exploits/52542

nah jadi pemain akan mengambil /api/session → ambil sid, seed, PoW challenge.
arbRead(target) → primitive arbitrary-read via rantai def_family → get_handle → undef_family → alloc_buf → read_index (UAF + type confusion).
Scan beacon 0x5EC5 di offset rendah (ketemu di offset 16).
Follow pointer beacon → canaryOff & secretOff, lalu secret = mem[secretOff] ^ mem[canaryOff].
VM transform → token = CTFVM.run(genProgram(seed), secret).
Solve PoW 20-bit (SHA256 leading-zero-bits) — di run ini ~12 detik karena nonce-nya kebetulan besar (4.6 juta); biasanya 1–3 detik.
/api/verify → flag.


Jadi flagnya:
"ITFEST26{f0nt_f34tur3_v4lu3s_us3_4ft3r_fr33_s1mul4t3d}"
