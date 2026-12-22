# netc.dll — anti-cheat map

Installed MTA:SA 1.6 build: `netc.dll`, 7,804,360 bytes, image base `0x10000000`.
Older reference build: 7,796,616 bytes. RVAs below are for the 7,804,360-byte build.

## Sections

| section | RVA | notes |
| --- | --- | --- |
| `.text` | `0x1000` (size `0x404AAC`) | 278 `int 0x29` fastfail sites |
| `.rdata` | `0x406000` | strings |
| `.data` | `0x610000` | globals |
| `.cpivg` | `0x667000` | |
| `.cpivt` | `0x668000` | |
| `.dnv94` | `0x669000` | |
| `.dnv95` | `0x66A000` | |
| `.dataro` | `0x66B000` | |
| `.detourc` | `0x66C000` | |
| `.detourd` | `0x66E000` | |
| `.fptable` | `0x66F000` | |

## Key addresses

| VA | RVA | symbol / role | prologue / signature |
| --- | --- | --- | --- |
| `0x1006F800` | `0x6F800` | `CChecker99::Pulse` — periodic self-integrity + anti-debug + tamper pass; 8 callers ignore return value | `55 8B EC 6A FF` |
| `0x102FB8C0` | `0x2FB8C0` | gate core, inline integrity checks | |
| `0x102FE630` | `0x2FE630` | `MtaAcKillGate_IsTamperSignaled` (export) — reads dword `0x1064D398` | `E8` (call into gate) |
| `0x102FE670` | `0x2FE670` | `MtaAcKillGate_SignalTamper` (export) — sets `0x1064D398 = 1` | `B8 01 00 00 00` |
| `0x10029DF0` | `0x29DF0` | `AddCheatComms` — queues cheat report (28 callers) | `55 8B EC 6A FF` |
| `0x10045E60` | `0x45E60` | `ProcessCheatComms` — flushes reports | `55 8B EC 6A FF` |
| `0x1002EA90` | `0x2EA90` | `CNetDLL::DisconnectWithReason` — kick path | `55 8B EC 6A FF` |
| `0x1064D398` | `0x64D398` | tamper flag global (atomic cmpxchg in `IsTamperSignaled`) | |
| `0x102F9EA0` | `0x2F9EA0` | helper called from `Pulse` at `0x1006FD8C` (376 callers total) | `55 8B EC` |

## Strings

| string | VA |
| --- | --- |
| `CChecker99::Pulse` | `0x104A1AF4` |
| `CChecker99::Pulse-BASE` | `0x104A1B20` |
| `CChecker99::Pulse-COW` | `0x104A1B08` |
| `CChecker99::Pulse-QFAIL` | `0x104A1B38` |
| `94-GATE pulse-verify` | `0x1058290D` |
| `CChecker94 kick %s @local:%s` | `0x10582624` |
| `CChecker94 kick %s @%s` | `0x10582644` |

## Notes

- `Pulse` callers (8): `0x10066D2E`, `0x10067146`, `0x100683B6`, `0x1006BB0A`, `0x1006DFDF`,
  `0x1006E485`, `0x1006E855`, `0x1006F4E6`. Call sites do `test al, al; je` — the return is a boolean
  but not treated as fatal by the caller itself.
- `IsTamperSignaled` callers (2): `0x1003E71F`, `0x101214E4`. `SignalTamper` caller (1): `0x10315B0A`.
- The `CChecker94` kick strings have no direct xrefs into `.text` beyond CRT false positives in the
  installed build (they do resolve in the older 7,796,616-byte build).
- Older build reference decompilations: `0x102f9e00.c`, `0x102fcb70.c`, `0x1002e950.c` (this folder).
- `.text` integrity checking remains the open question: patching code in `.text` may be detected by a
  path other than `Pulse`; the 278 `int 0x29` sites are the fastfail surface.
