"use strict";

// Oktagram remote harness.
// The Oktagram object itself is provided by the patched d8 binary.

(function main() {
  const nextLine = readline;

  // Remove d8 convenience helpers before participant code runs. The challenge
  // is intended to be solved through the Maglev memory-corruption bug.
  try { delete globalThis.read; } catch (e) {}
  try { delete globalThis.readbuffer; } catch (e) {}
  try { delete globalThis.load; } catch (e) {}
  try { delete globalThis.writeFile; } catch (e) {}
  try { delete globalThis.os; } catch (e) {}
  try { delete globalThis.Realm; } catch (e) {}
  try { delete globalThis.Worker; } catch (e) {}
  try { delete globalThis.testRunner; } catch (e) {}
  try { delete d8.file; } catch (e) {}

  globalThis.read = undefined;
  globalThis.readbuffer = undefined;
  globalThis.load = undefined;
  globalThis.writeFile = undefined;
  globalThis.os = undefined;
  globalThis.Realm = undefined;
  globalThis.Worker = undefined;
  globalThis.testRunner = undefined;
  d8.file = undefined;

  print("== Oktagram Ritual Chamber ==");
  print("Send JavaScript, then close stdin.");

  const source = [];
  while (true) {
    const line = nextLine();
    if (line === undefined) break;
    // Strip \r from TCP line endings
    source.push(line.replace(/\r$/, ""));
  }

  if (source.length === 0) {
    quit(0);
  }

  try {
    (0, eval)(source.join("\n"));
  } catch (e) {
    print("[!] " + (e.message || e));
    quit(1);
  }
})();
