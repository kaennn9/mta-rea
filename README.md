# MTA:SA 1.6 — Reverse Engineering Dossier

بحث كامل على عميل **Multi Theft Auto: San Andreas 1.6 (9.24159.0.000)** على ويندوز:
إيه اللي بيحصل من لحظة تشغيل `Multi Theft Auto.exe` لحد خروج `gta_sa.exe`، الـ modules اللي بتتحمل،
الـ registry، الـ files، الـ network، والـ binaries بعد التفكيك.

> Dossier for reverse-engineering the **MTA:SA 1.6** client: launch chain, module inventory,
> ETW trace, static graph, and Ghidra decompilation notes. Everything in this repo was produced
> from a local install of MTA:SA 1.6 on Windows Server 2022 (x86 game process on x64 OS).

---

## المحتويات

| المسار | إيه ده |
| --- | --- |
| `docs/REPORT.md` | التقرير الكامل: الـ launch chain، الـ 815 file، الـ 54 PE، الـ 67,586 function، كل حاجة بالتفصيل + أرقام |
| `docs/REPORT.json` | نفس التقرير machine-readable |
| `docs/WALKTHROUGH.md` | مسار التشغيل خطوة بخطوة (path-by-path) من ETW trace `launch01`: كل process، image load، file open، registry op |
| `docs/MODULES.md` / `MODULES.csv` | جدول الـ 54 module: base, size, exports, imports, strings |
| `psdk/` | تعريفات GTA:SA من الـ reverse engineering: `CPed`, `CVehicle`, `CAutomobile`, `CPhysical`, `CPlaceable`, `CPool`, `CWorld`, `CPlayerInfo` ... بالـ offsets بالظبط |
| `scripts/` | السكربتات اللي عملت الشغل كله: inventory، ETW reduce، static graph، decompile-all (Ghidra 12.2)، pathmap، report |
| `artifacts/` | الـ outputs: `inventory.json/.md`، `module_graph.json/.md`، `ghidra/<module>.json` + `summary.md` (exported symbols, signatures)، strings لكل DLL |
| `ghidra/netc/` | أمثلة decompiled من `netc.dll`: مختارات من الـ 16,324 function |
| `ghidra/core/` | `0x1013e8a0.c` — دالة الـ World-to-Screen في `core.dll` (بتقرأ matrix `0xB6FA2C`) |

---

## أهم النتائج

### سلسلة التشغيل
- `Multi Theft Auto.exe` (x86، native C++ MSVC 14.44) → يحمل `MTA\loader.dll`, `MTA\netc.dll`, `MTA\core.dll` → يجهز `gta_sa.exe` المعدّل + `mtasa.dll` في `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\` → يشغّل `gta_sa.exe` → هو يشغّل `wow64_helper.exe` (x64) للمساعدة.
- الـ assets بتتقرأ من مسار GTA:SA المسجل في `HKLM\SOFTWARE\WOW6432Node\Multi Theft Auto: San Andreas All\Common` → `GTA:SA Path`.

### أهم الـ modules
| module | نوع | إيه اللي جواه |
| --- | --- | --- |
| `gta_sa.exe` | x86 | اللعبة الأساسية (v1.0 US)، الـ image base `0x400000` |
| `netc.dll` | x86 | وحدة الحماية anti-cheat (VMProtect-style: تكامل كود + anti-debug + tamper gate) |
| `core.dll` | x86 | الـ client logic: world, entities, net sync, rendering hook |
| `multiplayer_sa.dll` | x86 | ربط اللعبة بالـ multiplayer |
| `game_sa.dll` | x86 | تعديلات اللعبة |
| `libwow64.dll` | x64 | helper |
| `loader.dll` | x86 | يجهز الـ process |
| `cgui.dll` | x86 | واجهة اللعبة/القائمة |

### `netc.dll` — خريطة الحماية (build 7,804,360 bytes, base `0x10000000`)
| العنوان | الاسم / الدور |
| --- | --- |
| `0x1006F800` | `CChecker99::Pulse` — الفحص الدوري (تكامل + anti-debug + tamper) |
| `0x102FB8C0` | جوهر الـ gate (inline integrity checks) |
| `0x102FE630` | `MtaAcKillGate_IsTamperSignaled` (export) — بيتشيك على global `0x1064D398` |
| `0x102FE670` | `MtaAcKillGate_SignalTamper` (export) — بيكتب `0x1064D398 = 1` |
| `0x10029DF0` | `AddCheatComms` — يضيف غش للطابور |
| `0x10045E60` | `ProcessCheatComms` — يرسل البلاغات |
| `0x1002EA90` | `CNetDLL::DisconnectWithReason` — يطرد العميل |
| `0x1064D398` | tamper flag global |
| `.text` | فيه 278 موقع `int 0x29` (fastfail) — استجابة التلاعب المحتملة |

الـ sections: `.text` RVA `0x1000` size `0x404AAC`, `.rdata` `0x406000`, `.data` `0x610000`,
`.cpivg` `0x667000`, `.cpivt` `0x668000`, `.dnv94` `0x669000`, `.dnv95` `0x66A000`, `.dataro` `0x66B000`,
`.detourc` `0x66C000`, `.detourd` `0x66E000`, `.fptable` `0x66F000`.

### `core.dll` — rendering / world
- `0x1013E8A0` = World-to-Screen: بتقرأ `float[16]` من `0xB6FA2C` (view × projection).
- `0xB6FA2C` matrix، أبعاد الشاشة `float` عند `0xC17044` (w) و `0xC17048` (h).
- `0xC97C28` = `RwD3D9Device` (`IDirect3DDevice9*`).
- الـ entity pools: `CPool<CVehicle>` عند `0xB74494` و `CPool<CPed>` عند `0xB74490`؛
  `CPlayerInfo[2]` عند `0xB7CD98` (أول حقل `m_pPed`).
- stride: vehicle `0xA18`، ped `0x7C4`. الـ pool header: `+0 m_pObjects`, `+4 m_byteMap`, `+8 m_nSize`, `+0xC m_nFirstFree`
  (allocated = bit `0x80` في الـ byteMap).

### offsets أساسية من `psdk/`
| الكلاس | الحقل | offset |
| --- | --- | --- |
| `CEntity` | `m_nModelIndex` | `0x22` (uint16) |
| `CPlaceable` | `m_matrix` | `0x14` → pos at `+0x30`, right `+0x00`, forward `+0x10`, up `+0x20` |
| `CPhysical` | `m_vecMoveSpeed` | `0x44` |
| `CPhysical` | `m_vecTurnSpeed` | `0x50` |
| `CPhysical` | `m_vecForce` | `0x74` |
| `CPhysical` | `m_vecTorque` | `0x80` |
| `CPhysical` | `m_fMass` | `0x8C` |
| `CPhysical` | `m_pAttachedTo` | `0xFC` |
| `CVehicle` | `m_pDriver` | `0x460` |
| `CVehicle` | `m_fHealth` | `0x4C0` |
| `CPed` | `m_pPlayerData` | `0x480` |
| `CPed` | `m_fHealth` | `0x540` |
| `CPed` | `m_fArmour` | `0x548` |
| `CPed` | `m_pVehicle` | `0x58C` |
| `CPed` | `m_nPedType` | `0x598` |

---

## إزاي تبني نفس الشغل من الأول (أو تحدّثه على نسخة جديدة)

1. **inventory** — `python scripts\10-inventory.py` يطلع جدول الملفات والـ PE (exports/imports/sections).
2. **trace** — `scripts\20-trace.ps1` (يشغل WPR: kernel + loader + FileIO + Registry + Network + WMI snapshots) ثم `30-reduce.py` يفصل الـ CSVs.
3. **static graph** — `40-static-graph.py` يبني `module_graph.json` من imports/exports/strings.
4. **decompile** — `50-decompile-all.ps1` يشغّل Ghidra 12.2 عبر REA على كل module (67,586 function).
5. **pathmap / report** — `60-pathmap.py`، `70-summarize-ghidra.py`، `80-report.py`، `85-walkthrough.py`.

كل السكربتات PowerShell + Python 3 عادي، مفيش أي dependency غريبة. المسارات الافتراضية جوا السكربتات بتاعة
`C:\Users\Administrator\Desktop\855\mta-rea` — عدّلها لأي مسار عندك.

---

## English quick read

- **Launch chain:** `Multi Theft Auto.exe` → loads `MTA\loader.dll`, `MTA\netc.dll`, `MTA\core.dll` → stages patched
  `gta_sa.exe` + `mtasa.dll` under `%ProgramData%\MTA San Andreas All\1.6\GTA San Andreas\` → spawns `gta_sa.exe`
  → which spawns `wow64_helper.exe` (x64).
- **Inventory:** 815 files, 54 PE modules (52 x86, 2 x64), 282 image loads, 519 registry keys, 1374 distinct files.
- **Decompilation:** 13 modules fully decompiled with Ghidra 12.2 (67,586 functions); per-module summaries in
  `artifacts/ghidra/summary.md`.
- **netc.dll:** anti-cheat module with a periodic self-integrity/anti-debug checker (`CChecker99::Pulse` at
  `0x1006F800`), a tamper gate export pair (`0x102FE630` / `0x102FE670`) over flag `0x1064D398`, cheat-report
  queue functions (`AddCheatComms` `0x10029DF0`, `ProcessCheatComms` `0x10045E60`) and a kick path
  (`DisconnectWithReason` `0x1002EA90`). 278 `int 0x29` fastfail sites live in `.text`.
- **Game world:** pools at `0xB74494` (vehicles, stride `0xA18`) and `0xB74490` (peds, stride `0x7C4`),
  player `0xB7CD98`, view-projection matrix `0xB6FA2C`, D3D9 device `0xC97C28`, screen size `0xC17044/48`.

## Notes / limits
- الـ dossier ده اتعمل على Windows Server 2022 في VM؛ بعض الأجزاء (زي تشغيل D3D9 fullscreen والتسجيل في سيرفر)
  حصلت في بيئة الـ VM، والباقي على الجهاز الفعلي. التفاصيل في `docs/REPORT.md`.
- الـ screenshots والـ trace مش مرفوعين (حجمهم كبير)؛ السكربتات موجودة عشان تعيد توليدهم.
- المسارات في الكود بتشاور على `C:\Users\Administrator\Desktop\855\mta-rea` — عدّلها لو شغلت في مكان تاني.
