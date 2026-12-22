# MTA:SA 1.6 (9.24159.0.000) — reverse engineering dossier

Host: Windows Server 2022 build 20348, elevated Administrator, interactive session 2 (RDP).  
GTA:SA v1.0 US extracted to `target\GTA_SA\` (junction). MTA 1.6.0 installed at `C:\Program Files (x86)\MTA San Andreas 1.6`, copy at `target\MTA` (815 files, 354.3 MB).  
Trace tag: `launch01` — WPR kernel/loader/FileIO/Registry/Network capture + 250 ms WMI snapshots.

## 0. TL;DR

- **Launcher is native C++ (MSVC 14.44), not .NET.** `Multi Theft Auto.exe` loads `MTA\loader.dll`, `MTA\netc.dll`, `MTA\core.dll` and stages a patched `gta_sa.exe` + `mtasa.dll` into `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\`.
- **Runtime chain observed:** `Multi Theft Auto.exe` (pid 5232) -> `gta_sa.exe` (pid 8484, launched from ProgramData, reads assets from the registered GTA path) -> `wow64_helper.exe` (pid 13240, 64-bit helper spawned by the 32-bit game).
- **Dynamic capture:** 6 process events, 282 image loads, 1374 distinct file paths (5894 opens), 519 distinct registry keys (36847 registry ops), 8060 kernel network rows (all other PIDs; none from the MTA tree), 0 named handles.
- **Static inventory:** 815 files, 54 PE modules (52 x86, 2 x64).
- **Decompilation (Ghidra 12.2 via REA):** 13 modules digested, 67,586 functions decompiled to C.
- **Exit behaviour in this VM:** D3D9 falls back to WARP (`d3d10warp.dll`), first two fullscreen device attempts return `0x8876086c` (D3DERR_INVALIDCALL), 4th pass succeeds windowed; after the splash/GUI init `gta_sa.exe` exits with code 0 (~6 s). No crash dump written.

---

## 1. Targets & artifacts

| item | value |
| --- | --- |
| MTA installer | `MTA San Andreas 1.6.exe` (NSIS, silent `/S`), install dir `C:\Program Files (x86)\MTA San Andreas 1.6` |
| MTA version | `1.6.0-9.24159.0.000` (registry `mta-version-ext`) |
| GTA:SA | v1.0 US, `gta_sa.exe` 14,383,616 bytes, SHA-256 recorded in inventory |
| Registry (GTA path) | `HKLM\SOFTWARE\WOW6432Node\Multi Theft Auto: San Andreas All\Common` -> `GTA:SA Path` = `...\target\GTA_SA\` |
| Registry (MTA settings) | `HKLM\SOFTWARE\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\{general,diagnostics,watchdog,nvhacks}` |
| ProgramData | `C:\ProgramData\MTA San Andreas All\1.6\{GTA San Andreas,report.log,temp}`, `...\Common\data\cache` |
| Logs | `MTA\logs\logfile.txt` (8,558 B), `CEGUI.log` (15,812 B), `console.log` (0 B), `ProgramData\...\report.log` (5,268 B) |

Working tree (all under `C:\Users\Administrator\Desktop\855\mta-rea`):

```
scripts\       01-dismiss, 10-inventory, 20-trace, 25-window-watch, 30-reduce,
               40-static-graph, 50-decompile-all, 60-pathmap, 70-summarize-ghidra, 80-report
artifacts\     inventory.json/.md, module_graph.json/.md, ghidra\<module>.json + summary.md
ghidra\        <module>\functions\0xADDR.c + decompile-index.json + decompile-journal.jsonl
trace\launch01\ etw.etl, reduced\*.csv, analysis\{pathmap.md,pathmap.json,timeline.csv,files_by_proc.md}, snapshots\
logs\          reduce-launch01.log, decompile.log, decompile-<module>.json
REPORT.md      this file
REPORT.json    machine-readable digest
```

## 2. Static picture

### 2.1 File census (`target\MTA`)

| kind | files |
| --- | ---: |
| binary | 453 |
| ZIP | 203 |
| text | 76 |
| PE | 54 |
| XML/HTML | 29 |

Total 815 files, 354,344,451 bytes.

### 2.2 Machine code

PE files: 54 (i386=52, x64=2). x64: `MTA/libwow64.dll`, `MTA/wow64_helper.exe`.
All other PE are i386 (WOW64). Linkers seen: 14.44 x29, 10.0 x14, 14.0 x6, 9.0 x2, 14.38 x2, 6.0 x1.

### 2.3 Module dependency graph (static, in-tree edges)

| module | size | machine | imports (in-tree) | imported by | exports |
| --- | ---: | --- | --- | --- | ---: |
| `MTA/libcef.dll` | 214,575,472 | i386 | chrome_elf.dll | CEFLauncher_DLL.dll, cefweb.dll | 245 |
| `MTA/netc.dll` | 7,796,616 | i386 | pthread.dll, pthread.dll | - | 21 |
| `server/mods/deathmatch/libmysql.dll` | 7,504,248 | i386 | libcrypto-3.dll, libssl-3.dll | dbconmy.dll | 137 |
| `MTA/libGLESv2.dll` | 7,127,408 | i386 | - | - | 1924 |
| `mods/deathmatch/client.dll` | 5,194,608 | i386 | bass.dll, bass_fx.dll, bassmix.dll, tags.dll, pcre3.dll, pcre3.dll | - | 326 |
| `server/mods/deathmatch/deathmatch.dll` | 5,081,968 | i386 | pthread.dll, pcre3.dll, lua5.1.dll, pcre3.dll, pthread.dll | - | 3 |
| `MTA/vk_swiftshader.dll` | 4,874,608 | i386 | - | - | 239 |
| `server/mods/deathmatch/libcrypto-3.dll` | 4,771,704 | i386 | - | libmysql.dll, libssl-3.dll | 5682 |
| `MTA/d3dcompiler_47.dll` | 4,109,368 | i386 | - | - | 29 |
| `MTA/core.dll` | 2,996,592 | i386 | D3DX9_42.dll, pthread.dll, xinput1_3.dll, pthread.dll | - | 23 |
| `MTA/loader.dll` | 2,932,080 | i386 | - | - | 2 |
| `MTA/cgui.dll` | 2,280,816 | i386 | D3DX9_42.dll | - | 2 |
| `MTA/d3dcompiler_43.dll` | 2,109,336 | i386 | - | - | 17 |
| `server/net.dll` | 2,106,736 | i386 | pthread.dll, pthread.dll | - | 5 |
| `MTA/D3DCompiler_42.dll` | 1,974,616 | i386 | - | - | 13 |
| `MTA/D3DX9_42.dll` | 1,892,184 | i386 | - | cgui.dll, core.dll | 329 |
| `server/mods/deathmatch/libssl-3.dll` | 1,528,696 | i386 | libcrypto-3.dll | libmysql.dll | 584 |
| `MTA/chrome_elf.dll` | 1,250,672 | i386 | - | libcef.dll | 29 |
| `MTA/game_sa.dll` | 1,107,824 | i386 | - | - | 2 |
| `MTA/cefweb.dll` | 1,078,640 | i386 | libcef.dll | - | 2 |
| `MTA/CEF/CEFLauncher_DLL.dll` | 858,992 | i386 | libcef.dll | CEFLauncher.exe | 2 |
| `MTA/vulkan-1.dll` | 844,656 | i386 | - | - | 265 |
| `Multi Theft Auto.exe` | 685,936 | i386 | - | - | 1 |
| `server/mods/deathmatch/lua5.1.dll` | 443,248 | i386 | - | deathmatch.dll | 135 |
| `MTA/multiplayer_sa.dll` | 439,664 | i386 | - | - | 2 |
| `MTA/libEGL.dll` | 423,280 | i386 | - | - | 115 |
| `MTA/libwow64.dll` | 419,696 | x64 | - | - | 2 |
| `server/MTA Server.exe` | 344,432 | i386 | - | - | 1 |
| `MTA/xmll.dll` | 341,872 | i386 | - | - | 3 |
| `server/xmll.dll` | 341,872 | i386 | - | - | 3 |
| `mods/deathmatch/pcre3.dll` | 336,752 | i386 | - | client.dll, deathmatch.dll | 214 |
| `server/mods/deathmatch/pcre3.dll` | 336,752 | i386 | - | client.dll, deathmatch.dll | 214 |
| `server/core.dll` | 319,344 | i386 | - | - | 3 |
| `MTA/mtasa.dll` | 287,600 | i386 | - | - | 5 |
| `MTA/wow64_helper.exe` | 285,552 | x64 | - | - | 1 |
| `MTA/bass_aac.dll` | 266,104 | i386 | bass.dll | - | 6 |
| `server/mods/deathmatch/dbconmy.dll` | 211,312 | i386 | libmysql.dll | - | 2 |
| `MTA/bass.dll` | 143,648 | i386 | - | bass_aac.dll, bass_ac3.dll, bass_fx.dll, bassflac.dll, bassmidi.dll, bassmix.dll, bassopus.dll, basswebm.dll, basswma.dll, client.dll, tags.dll | 110 |
| `MTA/pthread.dll` | 135,024 | i386 | - | core.dll, deathmatch.dll, net.dll, netc.dll | 120 |
| `server/pthread.dll` | 135,024 | i386 | - | core.dll, deathmatch.dll, net.dll, netc.dll | 120 |
| `MTA/CEF/CEFLauncher.exe` | 102,768 | i386 | CEFLauncher_DLL.dll | - | 0 |
| `MTA/bass_fx.dll` | 79,736 | i386 | bass.dll | client.dll | 17 |
| `MTA/bassopus.dll` | 79,296 | i386 | bass.dll | - | 6 |
| `MTA/bassmidi.dll` | 73,600 | i386 | bass.dll | - | 41 |
| `MTA/xinput1_3.dll` | 46,512 | i386 | - | core.dll | 12 |
| `MTA/xinput1_3_mta.dll` | 46,512 | i386 | - | - | 12 |
| `MTA/tags.dll` | 41,336 | i386 | bass.dll | client.dll | 5 |
| `MTA/bassflac.dll` | 39,296 | i386 | bass.dll | - | 4 |
| `MTA/bass_ac3.dll` | 39,288 | i386 | bass.dll | - | 4 |
| `MTA/bassmix.dll` | 33,440 | i386 | bass.dll | client.dll | 30 |
| `MTA/basswebm.dll` | 33,424 | i386 | bass.dll | - | 4 |
| `MTA/basswma.dll` | 26,016 | i386 | bass.dll | - | 19 |
| `MTA/XInput9_1_0_mta.dll` | 19,832 | i386 | - | - | 5 |

Only in-tree edges are shown; system DLLs (kernel32, user32, ws2_32, ...) are listed per module in `artifacts/module_graph.md`.

### 2.4 Key modules — detailed PE facts

#### `Multi Theft Auto.exe`

- size 685,936 B, sha256 `00ef7b570bfd28cfcae7d1d3d2df7b515db29b7c28c18bb75d8fcf926f891358`
- machine i386, dll=False, subsystem gui, link 14.44, image base 0x400000, EP RVA 0x21c0c, TLS callbacks 0, compile 2026-08-20T11:24:29+00:00
- sections: `.text` 268,900B/ent 6.602, `.rdata` 200,264B/ent 6.47, `.data` 13,852B/ent 4.404, `.fptable` 128B/ent 0.0, `.rsrc` 187,904B/ent 6.539, `.reloc` 10,588B/ent 6.571
- imports (6 DLLs): `KERNEL32.dll`(111), `USER32.dll`(5), `ADVAPI32.dll`(6), `SHELL32.dll`(4), `ole32.dll`(2), `WINMM.dll`(1)
- exports (1): `GetLibMtaVersion`
- version: {"FileVersion": "1.24139.0.0", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/loader.dll`

- size 2,932,080 B, sha256 `1a49c9086a8f092e311c5d40e367ec2e378ed552cee23c911ca3b3c2956e469d`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0xd85f7, TLS callbacks 0, compile 2026-11-06T22:23:43+00:00
- sections: `.text` 1,135,276B/ent 6.534, `.rdata` 204,970B/ent 5.778, `.data` 59,456B/ent 5.039, `.detourc` 4,496B/ent 4.044, `.detourd` 12B/ent 0.066, `.fptable` 128B/ent 0.0, `.rsrc` 1,517,168B/ent 6.383, `.reloc` 44,016B/ent 6.644
- imports (14 DLLs): `d3d9.dll`(1), `dbghelp.dll`(2), `KERNEL32.dll`(218), `USER32.dll`(54), `GDI32.dll`(14), `ADVAPI32.dll`(18), `SHELL32.dll`(13), `ole32.dll`(4), `OLEAUT32.dll`(6), `SHLWAPI.dll`(3), `WINMM.dll`(1), `VERSION.dll`(4), `WINTRUST.dll`(1), `CRYPT32.dll`(8)
- exports (2): `DoWinMain`, `GetLibMtaVersion`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/core.dll`

- size 2,996,592 B, sha256 `2add172644858f294ad23e8c05ebb8b9e6125ed4bea427d9052298380bc66c13`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x1ef162, TLS callbacks 1, compile 2026-11-06T22:26:03+00:00
- sections: `.text` 2,345,278B/ent 6.535, `.rdata` 416,104B/ent 5.688, `.data` 402,668B/ent 3.815, `.detourc` 4,496B/ent 4.004, `.detourd` 12B/ent 0.066, `.fptable` 128B/ent 0.0, `.rsrc` 89,572B/ent 6.563, `.reloc` 97,272B/ent 6.689
- imports (20 DLLs): `WS2_32.dll`(11), `d3dx9_42.dll`(29), `dbghelp.dll`(12), `XINPUT1_3.dll`(2), `SHLWAPI.dll`(2), `WINMM.dll`(1), `GDI32.dll`(9), `IMM32.dll`(4), `dwmapi.dll`(1), `WINTRUST.dll`(1), `CRYPT32.dll`(7), `bcrypt.dll`(2), `KERNEL32.dll`(202), `USER32.dll`(93), `ADVAPI32.dll`(6), `SHELL32.dll`(7), `ole32.dll`(4), `OLEAUT32.dll`(6) ...
- exports (23): `GetLibMtaVersion`, `InitializeCore`, `L10n_CreateLocalization`, `MtaAcKillGate_GetSelfSecImageViewBase`, `NcGetNetcSecImageViewBase`, `SetGTADirectory`, `SetMTADirectory`, `_CaptureCurrentException@0`, `_CaptureUnifiedStackTrace@12`, `_ConfigureWerForFailFast@0`, `_EnableAllHandlersAfterInitialization@0`, `_EnableSehExceptionHandler@0`, `_EnableStackCookieFailureCapture@4`, `_GetCrashHandlerConfiguration@4`, `_GetEnhancedExceptionInfo@4`, `_GetInitializationPhase@0`, `_IsFatalException@4`, `_LogExceptionDetails@4`, `_SetCrashHandlerFilter@4`, `_SetInitializationPhase@4`, `_StartWatchdogThread@8`, `_StopWatchdogThread@0`, `_UpdateWatchdogHeartbeat@0`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/netc.dll`

- size 7,796,616 B, sha256 `25582f4a4b8df20da2e11e76755512d46399e29552b733d47303f31b487a190e`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x3a3765, TLS callbacks 3, compile 2026-11-06T22:25:44+00:00
- sections: `.text` 4,206,476B/ent 6.623, `.rdata` 2,135,448B/ent 7.27, `.data` 355,412B/ent 4.414, `.cpivg` 624B/ent 1.427, `.cpivt` 40B/ent 0.0, `.dnv94` 288B/ent 0.0, `.dnv95` 16B/ent 0.0, `.dataro` 168B/ent 0.0, `.detourc` 4,496B/ent 4.207, `.detourd` 12B/ent 0.066, `.fptable` 128B/ent 0.0, `.rsrc` 1,149,808B/ent 7.914, `.reloc` 196,996B/ent 6.601
- imports (15 DLLs): `WS2_32.dll`(37), `WININET.dll`(2), `KERNEL32.dll`(183), `USER32.dll`(27), `ADVAPI32.dll`(22), `SHELL32.dll`(3), `ole32.dll`(4), `OLEAUT32.dll`(6), `CRYPT32.dll`(17), `Normaliz.dll`(2), `pthread.dll`(13), `WINMM.dll`(1), `bcrypt.dll`(11), `WINTRUST.dll`(4), `IPHLPAPI.DLL`(3)
- exports (21): `C94_SealSelfMacWitnessed`, `CheckCompatibility`, `CheckService`, `GetLibMtaVersion`, `GetNetRel`, `GetNetRev`, `InitNetInterface`, `InitNetRev`, `MtaAcKillGate_IsTamperSignaled`, `MtaAcKillGate_SignalTamper`, `NtTerminateProcess`, `ReleaseNetInterface`, `SetGTADirectory`, `SetMTADirectory`, `WaitForObject`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/mtasa.dll`

- size 287,600 B, sha256 `7be0470846d1b3bd39af126d5fe87595f99fbf6d26d2eefdf2c026c06629a422`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x154eb, TLS callbacks 1, compile 2026-11-06T22:21:59+00:00
- sections: `.text` 200,498B/ent 6.606, `.rdata` 58,920B/ent 5.368, `.data` 78,852B/ent 4.208, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.665, `.reloc` 8,688B/ent 6.606
- imports (5 DLLs): `KERNEL32.dll`(113), `USER32.dll`(2), `ADVAPI32.dll`(3), `SHELL32.dll`(1), `WINMM.dll`(1)
- exports (5): `GetLibMtaVersion`, `timeBeginPeriod`, `timeEndPeriod`, `timeGetDevCaps`, `timeGetTime`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/game_sa.dll`

- size 1,107,824 B, sha256 `38f0ab3fe4266a3f3d65f3742ef90ebf8383d91af36a9d2b695797a187ae2cee`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x90e86, TLS callbacks 0, compile 2026-11-06T22:23:37+00:00
- sections: `.text` 784,154B/ent 6.576, `.rdata` 214,462B/ent 5.623, `.data` 103,088B/ent 5.016, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.667, `.reloc` 78,156B/ent 6.596
- imports (5 DLLs): `KERNEL32.dll`(118), `USER32.dll`(5), `ADVAPI32.dll`(6), `SHELL32.dll`(3), `WINMM.dll`(1)
- exports (2): `GetGameInterface`, `GetLibMtaVersion`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/multiplayer_sa.dll`

- size 439,664 B, sha256 `92d32447bbc7c43e7e0027d34bc4c021f0e25aa0830412483004174fd549428d`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x33102, TLS callbacks 0, compile 2026-11-06T22:22:20+00:00
- sections: `.text` 328,699B/ent 6.62, `.rdata` 72,888B/ent 5.474, `.data` 19,560B/ent 4.878, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.664, `.reloc` 16,784B/ent 6.723
- imports (7 DLLs): `KERNEL32.dll`(111), `USER32.dll`(13), `ADVAPI32.dll`(6), `SHELL32.dll`(3), `ole32.dll`(4), `OLEAUT32.dll`(6), `WINMM.dll`(1)
- exports (2): `GetLibMtaVersion`, `InitMultiplayerInterface`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/cgui.dll`

- size 2,280,816 B, sha256 `122f1186f32ab08393eeab1df70a7b97f80c11b72663e77602c0b5447107699a`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0xf1f52, TLS callbacks 0, compile 2026-11-06T22:23:27+00:00
- sections: `.text` 1,668,392B/ent 6.487, `.rdata` 400,258B/ent 5.846, `.data` 221,512B/ent 2.864, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.663, `.reloc` 109,116B/ent 6.611
- imports (6 DLLs): `KERNEL32.dll`(120), `USER32.dll`(8), `ADVAPI32.dll`(6), `SHELL32.dll`(3), `WINMM.dll`(1), `d3dx9_42.dll`(2)
- exports (2): `GetLibMtaVersion`, `InitGUIInterface`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/cefweb.dll`

- size 1,078,640 B, sha256 `40d23fb978b9bbf2c4f71681902e7a93c0e39370cf17d0d6e82c6e90737ee27f`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x9ab12, TLS callbacks 0, compile 2026-11-06T22:22:59+00:00
- sections: `.text` 813,848B/ent 6.407, `.rdata` 163,234B/ent 5.289, `.data` 48,256B/ent 5.143, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.667, `.reloc` 53,412B/ent 6.61
- imports (7 DLLs): `libcef.dll`(39), `PSAPI.DLL`(2), `WINMM.dll`(1), `KERNEL32.dll`(122), `USER32.dll`(5), `ADVAPI32.dll`(5), `SHELL32.dll`(1)
- exports (2): `GetLibMtaVersion`, `InitWebCoreInterface`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/xmll.dll`

- size 341,872 B, sha256 `5a0c251c5f9155e901a98b1d6e0406d98aba82e632b41f55c95f227475a95bbd`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x1622d, TLS callbacks 0, compile 2026-11-06T22:22:56+00:00
- sections: `.text` 244,467B/ent 6.618, `.rdata` 66,700B/ent 5.247, `.data` 19,480B/ent 4.695, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.665, `.reloc` 10,672B/ent 6.596
- imports (2 DLLs): `KERNEL32.dll`(97), `WINMM.dll`(1)
- exports (3): `GetLibMtaVersion`, `InitXMLInterface`, `ReleaseXMLInterface`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/libwow64.dll`

- size 419,696 B, sha256 `8a797147c321feffc3238f7860c882289fa41fb55fec592edfc70f19aff856bf`
- machine x64, dll=True, subsystem gui, link 14.44, image base 0x180000000, EP RVA 0x29fa8, TLS callbacks 0, compile 2026-11-06T22:22:39+00:00
- sections: `.text` 295,908B/ent 6.48, `.rdata` 86,914B/ent 5.46, `.data` 17,076B/ent 3.982, `.pdata` 14,412B/ent 5.543, `.fptable` 256B/ent 0.0, `.rsrc` 1,204B/ent 4.664, `.reloc` 2,052B/ent 4.876
- imports (8 DLLs): `KERNEL32.dll`(114), `USER32.dll`(1), `ADVAPI32.dll`(3), `SHELL32.dll`(1), `ole32.dll`(4), `OLEAUT32.dll`(6), `WINMM.dll`(1), `USERENV.dll`(1)
- exports (2): `DoWinMain`, `GetLibMtaVersion`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/wow64_helper.exe`

- size 285,552 B, sha256 `d90e9d846a898259fb942691b5dcf5b7164c45b100ccff26ef2d35cd39fc2bda`
- machine x64, dll=False, subsystem gui, link 14.44, image base 0x140000000, EP RVA 0x107a0, TLS callbacks 0, compile 2026-08-20T11:25:50+00:00
- sections: `.text` 182,678B/ent 6.456, `.rdata` 72,684B/ent 5.319, `.data` 15,832B/ent 3.957, `.pdata` 9,132B/ent 5.465, `.fptable` 256B/ent 0.0, `.rsrc` 1,216B/ent 4.644, `.reloc` 2,012B/ent 5.411
- imports (4 DLLs): `KERNEL32.dll`(102), `ADVAPI32.dll`(3), `SHELL32.dll`(1), `WINMM.dll`(1)
- exports (1): `GetLibMtaVersion`
- version: {"FileVersion": "1.24139.0.0", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/CEF/CEFLauncher.exe`

- size 102,768 B, sha256 `2fcff4394009b513414b772a5a4feec1b6291746fb3705b035ee1b7876854fc3`
- machine i386, dll=False, subsystem gui, link 14.44, image base 0x400000, EP RVA 0x1580, TLS callbacks 0, compile 2026-08-20T11:26:07+00:00
- sections: `.text` 54,517B/ent 6.555, `.rdata` 25,824B/ent 4.76, `.data` 4,912B/ent 2.411, `.fptable` 128B/ent 0.0, `.rsrc` 3,064B/ent 5.302, `.reloc` 4,068B/ent 6.508
- imports (2 DLLs): `CEFLauncher_DLL.dll`(1), `KERNEL32.dll`(70)
- exports: none
- version: {"FileVersion": "1.24139.0.0", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `MTA/CEF/CEFLauncher_DLL.dll`

- size 858,992 B, sha256 `3238a3d6c3ff22a95aa03e018656b020b3bc788a09ecff76325ba22f20cab404`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x761bd, TLS callbacks 0, compile 2026-11-06T22:22:51+00:00
- sections: `.text` 638,194B/ent 6.421, `.rdata` 134,664B/ent 5.312, `.data` 34,864B/ent 5.089, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.666, `.reloc` 45,260B/ent 6.611
- imports (3 DLLs): `WINMM.dll`(1), `KERNEL32.dll`(105), `ADVAPI32.dll`(3)
- exports (2): `GetLibMtaVersion`, `InitCEF`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `mods/deathmatch/client.dll`

- size 5,194,608 B, sha256 `9e96e83450c57a9fca3ec974993e3931c4f1e1086a2d4450d39ad345ed66534a`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x350210, TLS callbacks 2, compile 2026-11-06T22:24:39+00:00
- sections: `.text` 3,900,739B/ent 6.526, `.rdata` 928,104B/ent 5.886, `.data` 1,462,292B/ent 5.758, `_RDATA` 45,832B/ent 7.227, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.655, `.reloc` 196,432B/ent 6.564
- imports (12 DLLs): `bass.dll`(36), `BASS_FX.dll`(8), `bassmix.dll`(2), `tags.dll`(1), `KERNEL32.dll`(179), `USER32.dll`(13), `ADVAPI32.dll`(9), `SHELL32.dll`(2), `ole32.dll`(6), `OLEAUT32.dll`(6), `pcre3.dll`(8), `WINMM.dll`(3)
- exports (326): `??0Bitmap@lunasvg@@QAE@$$QAV01@@Z`, `??0Bitmap@lunasvg@@QAE@ABV01@@Z`, `??0Bitmap@lunasvg@@QAE@HH@Z`, `??0Bitmap@lunasvg@@QAE@PAEHHH@Z`, `??0Bitmap@lunasvg@@QAE@PAUplutovg_surface@@@Z`, `??0Bitmap@lunasvg@@QAE@XZ`, `??0Box@lunasvg@@QAE@ABVRect@1@@Z`, `??0Box@lunasvg@@QAE@MMMM@Z`, `??0Box@lunasvg@@QAE@XZ`, `??0Document@lunasvg@@AAE@XZ`, `??0Document@lunasvg@@QAE@$$QAV01@@Z`, `??0Element@lunasvg@@AAE@PAVSVGElement@1@@Z`, `??0Element@lunasvg@@QAE@XZ`, `??0Matrix@lunasvg@@QAE@ABUplutovg_matrix@@@Z`, `??0Matrix@lunasvg@@QAE@ABVTransform@1@@Z`, `??0Matrix@lunasvg@@QAE@MMMMMM@Z`, `??0Matrix@lunasvg@@QAE@XZ`, `??0Node@lunasvg@@IAE@PAVSVGNode@1@@Z`, `??0Node@lunasvg@@QAE@XZ`, `??0TextNode@lunasvg@@AAE@PAVSVGTextNode@1@@Z`, `??0TextNode@lunasvg@@QAE@XZ`, `??1Bitmap@lunasvg@@QAE@XZ`, `??1Document@lunasvg@@QAE@XZ`, `??4Bitmap@lunasvg@@QAEAAV01@$$QAV01@@Z` ... (+302)
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `server/MTA Server.exe`

- size 344,432 B, sha256 `5580e95dba325a2a64d61b00e85dc5fa7435f101ea96193322576ae4b4dab60f`
- machine i386, dll=False, subsystem cui, link 14.44, image base 0x400000, EP RVA 0x58bd, TLS callbacks 0, compile 2026-08-20T11:25:58+00:00
- sections: `.text` 169,457B/ent 6.634, `.rdata` 56,500B/ent 5.35, `.data` 14,092B/ent 4.506, `.fptable` 128B/ent 0.0, `.rsrc` 92,176B/ent 6.648, `.reloc` 7,936B/ent 6.526
- imports (3 DLLs): `KERNEL32.dll`(91), `SHLWAPI.dll`(1), `WINMM.dll`(1)
- exports (1): `GetLibMtaVersion`
- version: {"FileVersion": "1.24139.0.0", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `server/core.dll`

- size 319,344 B, sha256 `8de5e768704f469c62d8612b8ddf9d5d8f3ee504c520b4ee3548749b62615b86`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x12838, TLS callbacks 0, compile 2026-11-06T22:22:45+00:00
- sections: `.text` 221,665B/ent 6.617, `.rdata` 62,434B/ent 5.406, `.data` 13,340B/ent 4.241, `.detourc` 4,496B/ent 4.038, `.detourd` 12B/ent 0.066, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.661, `.reloc` 11,040B/ent 6.589
- imports (4 DLLs): `KERNEL32.dll`(143), `GDI32.dll`(2), `SHELL32.dll`(1), `WINMM.dll`(3)
- exports (3): `GetLibMtaVersion`, `Run`, `SendServerCommand`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `server/net.dll`

- size 2,106,736 B, sha256 `f29b7fdf47af1db13bb4e220bcc1afb4325a5ca09c3890a3e3e2eaba8481bc39`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0xc3d30, TLS callbacks 0, compile 2026-11-06T22:24:04+00:00
- sections: `.text` 1,028,780B/ent 6.623, `.rdata` 972,360B/ent 6.616, `.data` 135,584B/ent 4.847, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.66, `.reloc` 77,968B/ent 6.32
- imports (8 DLLs): `WS2_32.dll`(37), `KERNEL32.dll`(131), `CRYPT32.dll`(16), `Normaliz.dll`(2), `pthread.dll`(11), `WINMM.dll`(1), `bcrypt.dll`(1), `ADVAPI32.dll`(6)
- exports (5): `CheckCompatibility`, `GetLibMtaVersion`, `InitNetServerInterface`, `NetServer_NotifyHqReachable`, `ReleaseNetServerInterface`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

#### `server/mods/deathmatch/deathmatch.dll`

- size 5,081,968 B, sha256 `5cac23517df79d9d46db3a62f855ad652338e2707263d5e549932d267b875de1`
- machine i386, dll=True, subsystem gui, link 14.44, image base 0x10000000, EP RVA 0x3653be, TLS callbacks 2, compile 2026-11-06T22:25:35+00:00
- sections: `.text` 3,979,518B/ent 6.589, `.rdata` 639,980B/ent 5.733, `.data` 1,147,112B/ent 2.864, `.fptable` 128B/ent 0.0, `.rsrc` 1,204B/ent 4.657, `.reloc` 186,384B/ent 6.67
- imports (8 DLLs): `WS2_32.dll`(20), `KERNEL32.dll`(177), `USER32.dll`(1), `lua5.1.dll`(64), `pcre3.dll`(13), `pthread.dll`(17), `WINMM.dll`(1), `ADVAPI32.dll`(3)
- exports (3): `GetLibMtaVersion`, `InitServer`, `ReleaseServer`
- version: {"FileVersion": "1.6.0.24159", "ProductName": "MTA San Andreas", "OriginalFilename": "", "CompanyName": "Multi Theft Auto"}

## 3. Dynamic picture — trace `launch01`

Capture: `wpr -start mta-trace.wprp!MTA-Full -filemode` (ProcessThread, Loader, FileIO, FileIOInit, Registry, NetworkTrace, Handle) for 100 s, tracerpt XML 8.9 GB streamed in one pass, then XML dropped (`etw.etl` kept, 650 MB). Live-tree snapshots: CIM process list + module list every 250 ms, TCP table.

### 3.1 Process tree

| ts | event | pid | ppid | image | cmdline | exit |
| --- | --- | ---: | ---: | --- | --- | ---: |
| 08:43:21.003 | Start | 5232 | 11276 | Multi Theft Auto.exe | `"C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe"` |  |
| 08:43:30.695 | Start | 8484 | 5232 | gta_sa.exe | `"C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe"` |  |
| 08:43:34.015 | Start | 13240 | 8484 | wow64_helper.exe | `"mta\wow64_helper.exe" BF=2276&BM=2272&CR=2268&SR=2264` |  |
| 08:43:37.106 | End | 8484 | -1 | gta_sa.exe | `"C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe"` | 0 |
| 08:43:37.167 | End | 5232 | -1 | Multi Theft Auto.exe | `"C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe"` | 0 |
| 08:43:37.309 | End | 13240 | -1 | wow64_helper.exe | `"mta\wow64_helper.exe" BF=2276&BM=2272&CR=2268&SR=2264` | 0 |

`wow64_helper.exe` command line encodes four 32-bit addresses (`BF=2276&BM=2272&CR=2268&SR=2264` — hex without 0x); it is the x64 side paired with `libwow64.dll` in the 32-bit game process. Launcher pid 5232 and helper both exit at 08:43:37; `gta_sa.exe` exits first at 08:43:37.106 (exit 0).

### 3.2 Modules loaded per process (in load order, distinct)

**pid 5232 — Multi Theft Auto.exe** (100 distinct):

```
Multi Theft Auto.exe, ntdll.dll, ntdll.dll, wow64.dll, wow64base.dll, wow64win.dll, wow64con.dll, wow64cpu.dll, kernel32.dll, KernelBase.dll, user32.dll, win32u.dll, gdi32.dll, gdi32full.dll, msvcp_win.dll, ucrtbase.dll, advapi32.dll, msvcrt.dll, sechost.dll, rpcrt4.dll, shell32.dll, ole32.dll, combase.dll, winmm.dll, imm32.dll, cryptbase.dll, bcryptprimitives.dll, kernel.appcore.dll, uxtheme.dll, SHCore.dll, windows.storage.dll, shlwapi.dll, profapi.dll, loader.dll, oleaut32.dll, wintrust.dll, crypt32.dll, d3d9.dll, version.dll, dbghelp.dll, dwmapi.dll, dbgcore.dll, msasn1.dll, netc.dll, ws2_32.dll, normaliz.dll, bcrypt.dll, pthread.dll, IPHLPAPI.DLL, wininet.dll, iertutil.dll, clbcatq.dll, wbemprox.dll, wbemcomn.dll, wbemsvc.dll, fastprox.dll, amsi.dll, userenv.dll, MpOAV.dll, wer.dll, XInput9_1_0.dll, xinput1_3.dll, setupapi.dll, core.dll, D3DX9_42.dll, msctf.dll, TextInputFramework.dll, CoreMessaging.dll, ntmarta.dll, TextShaping.dll, comctl32.dll, CoreUIComponents.dll, cryptsp.dll, rsaenh.dll, imagehlp.dll, gpapi.dll, cryptnet.dll, d3d10warp.dll, directxdatabasehelper.dll, wldp.dll, drvstore.dll, devobj.dll, cfgmgr32.dll, propsys.dll, edputil.dll, Windows.StateRepositoryPS.dll, urlmon.dll, srvcli.dll, netutils.dll, sspicli.dll, WinTypes.dll, AppResolver.dll, BCP47Langs.dll, OneCoreUAPCommonProxyStub.dll, apphelp.dll, pcacli.dll, mpr.dll, sfc_os.dll, ServicingCommon.dll, DXCore.dll
```

**pid 8484 — gta_sa.exe** (119 distinct):

```
gta_sa.exe, ntdll.dll, ntdll.dll, wow64.dll, wow64base.dll, wow64win.dll, wow64con.dll, wow64cpu.dll, kernel32.dll, KernelBase.dll, apphelp.dll, ws2_32.dll, rpcrt4.dll, user32.dll, win32u.dll, gdi32.dll, gdi32full.dll, msvcp_win.dll, ucrtbase.dll, advapi32.dll, msvcrt.dll, sechost.dll, ole32.dll, combase.dll, mtasa.dll, shell32.dll, vorbisFile.dll, eax.dll, winmm.dll, ogg.dll, vorbis.dll, imm32.dll, cryptbase.dll, bcryptprimitives.dll, netc.dll, oleaut32.dll, crypt32.dll, normaliz.dll, wintrust.dll, wininet.dll, pthread.dll, bcrypt.dll, IPHLPAPI.DLL, msasn1.dll, version.dll, ntmarta.dll, windows.storage.dll, SHCore.dll, shlwapi.dll, profapi.dll, core.dll, D3DX9_42.dll, dbghelp.dll, xinput1_3.dll, setupapi.dll, dwmapi.dll, xmll.dll, wer.dll, kernel.appcore.dll, dinput8.dll, uxtheme.dll, InputHost.dll, CoreMessaging.dll, ddraw.dll, dxgi.dll, dciman32.dll, d3d10warp.dll, DXCore.dll, d3d8.dll, d3d8thk.dll, d3d9.dll, dsound.dll, RESAMPLEDMO.DLL, powrprof.dll, winmmbase.dll, msdmo.dll, umpdc.dll, clbcatq.dll, MMDevAPI.dll, devobj.dll, cfgmgr32.dll, winsta.dll, rdpendp.dll, propsys.dll, AudioSes.dll, ResourcePolicyClient.dll, msctf.dll, hid.dll, cryptsp.dll, rsaenh.dll, imagehlp.dll, gpapi.dll, secur32.dll, sspicli.dll, NapiNSP.dll, mswsock.dll, dnsapi.dll, nsi.dll, winrnr.dll, nlansp_c.dll, wshbth.dll, FWPUCLNT.DLL, rasadhlp.dll, dhcpcsvc.dll, wbemprox.dll, wbemcomn.dll, wbemsvc.dll, fastprox.dll, amsi.dll, userenv.dll, MpOAV.dll, dpapi.dll, dhcpcsvc6.dll, game_sa.dll, multiplayer_sa.dll, cgui.dll, directxdatabasehelper.dll, usp10.dll, TextShaping.dll
```

**pid 13240 — wow64_helper.exe** (38 distinct):

```
wow64_helper.exe, ntdll.dll, kernel32.dll, KernelBase.dll, apphelp.dll, advapi32.dll, msvcrt.dll, sechost.dll, rpcrt4.dll, shell32.dll, msvcp_win.dll, ucrtbase.dll, user32.dll, win32u.dll, gdi32.dll, gdi32full.dll, winmm.dll, imm32.dll, cryptbase.dll, bcryptprimitives.dll, libwow64.dll, ole32.dll, combase.dll, oleaut32.dll, userenv.dll, windows.storage.dll, SHCore.dll, shlwapi.dll, profapi.dll, kernel.appcore.dll, clbcatq.dll, wbemprox.dll, wbemcomn.dll, wbemsvc.dll, fastprox.dll, amsi.dll, MpOAV.dll, version.dll
```

Total Load events: 282; distinct images across all processes: 180. Process-specific in-tree modules (full path):

- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DX9_42.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\game_sa.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libwow64.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\loader.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\multiplayer_sa.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wow64_helper.exe`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xmll.dll`
- `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe`
- `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\eax.dll`
- `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe`
- `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll`
- `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll`
- `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll`
- `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisFile.dll`

### 3.3 Files opened

1374 distinct paths, 5894 FileIo Create events (PID-filtered to the target tree).

| area | distinct paths |
| --- | ---: |
| MTA install | 423 |
| Windows | 377 |
| GTA:SA install | 317 |
| User AppData | 77 |
| other | 76 |
| MTA ProgramData | 69 |
| Program Files | 29 |
| GTA user files | 5 |
| Device | 1 |

Notable groups (first open time, pid):

**Launcher -> own tree / loaders**

| first seen | opens | path |
| --- | ---: | --- |
| 08:43:21.020 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\loader.dll` |
| 08:43:21.023 | 22 | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe` |
| 08:43:21.029 | 10 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\netc.dll` |
| 08:43:21.047 | 18 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` |
| 08:43:21.166 | 9 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\core.dll` |
| 08:43:21.859 | 18 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll` |
| 08:43:22.109 | 1 | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe.Local\` |
| 08:43:29.940 | 9 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\loader.dll` |
| 08:43:29.989 | 13 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xmll.dll` |
| 08:43:30.805 | 6 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\xmll.dll` |

**Launcher registry / data / cache in ProgramData**

| first seen | opens | path |
| --- | ---: | --- |
| 08:43:21.019 | 46 | `C:\ProgramData\MTA San Andreas All\1.6` |
| 08:43:21.019 | 80 | `C:\ProgramData\MTA San Andreas All\1.6\report.log` |
| 08:43:21.065 | 8 | `C:\ProgramData\MTA San Andreas All\Common\data\cache` |
| 08:43:21.066 | 25 | `C:\ProgramData\MTA San Andreas All\Common\data\cache\35DCA62E` |
| 08:43:21.182 | 2 | `C:\ProgramData\MTA San Andreas All\Common` |
| 08:43:21.185 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\news` |
| 08:43:21.185 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\temp` |
| 08:43:21.185 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\upcache` |
| 08:43:21.209 | 36 | `C:\ProgramData\MTA San Andreas All` |
| 08:43:21.209 | 14 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas` |
| 08:43:21.209 | 5 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\eax.dll` |
| 08:43:21.212 | 7 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll` |
| 08:43:21.213 | 7 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll` |
| 08:43:21.217 | 12 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisFile.dll` |
| 08:43:21.219 | 7 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll` |
| 08:43:21.382 | 3 | `C:\ProgramData\MTA San Andreas All\` |
| 08:43:21.382 | 4 | `C:\ProgramData\MTA San Andreas All\1.6\` |
| 08:43:21.382 | 4 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\` |

**Game-side modules staged in ProgramData\...\GTA San Andreas**

| first seen | opens | path |
| --- | ---: | --- |
| 08:43:21.209 | 5 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\eax.dll` |
| 08:43:21.212 | 7 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll` |
| 08:43:21.213 | 7 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll` |
| 08:43:21.217 | 12 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisFile.dll` |
| 08:43:21.219 | 7 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll` |
| 08:43:21.391 | 57 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe` |
| 08:43:22.070 | 3 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d9.dll` |
| 08:43:30.721 | 3 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\EAX.DLL` |
| 08:43:30.721 | 3 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisfile.dll` |
| 08:43:30.722 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\WINMM.dll` |
| 08:43:30.730 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\CRYPTBASE.DLL` |
| 08:43:30.738 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\WININET.dll` |
| 08:43:30.738 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\bcrypt.dll` |
| 08:43:30.738 | 1 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\pthread.dll` |

**GTA:SA assets actually read (models/data/audio)**

| first seen | opens | path |
| --- | ---: | --- |
| 08:43:21.177 | 2 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\models\gta3.img` |
| 08:43:21.187 | 6 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\american.gxt` |
| 08:43:21.187 | 3 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\french.gxt` |
| 08:43:21.189 | 3 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\german.gxt` |
| 08:43:21.190 | 3 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\italian.gxt` |
| 08:43:21.191 | 3 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\spanish.gxt` |
| 08:43:21.221 | 3 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\audio\CONFIG\PakFiles.dat` |
| 08:43:30.911 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\TEXT\` |
| 08:43:34.425 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\ANIMGRP.DAT` |
| 08:43:34.426 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\AR_STATS.DAT` |
| 08:43:34.426 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\CARMODS.DAT` |
| 08:43:34.427 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\CLOTHES.DAT` |
| 08:43:34.427 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\DEFAULT.DAT` |
| 08:43:34.428 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\DEFAULT.IDE` |
| 08:43:34.428 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\GTA.DAT` |
| 08:43:34.431 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe.IDE` |
| 08:43:34.436 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe.IPL` |
| 08:43:34.439 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe2.IDE` |
| 08:43:34.442 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe2.IPL` |
| 08:43:34.447 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAhills.IDE` |
| 08:43:34.450 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAhills.IPL` |
| 08:43:34.453 | 1 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn.IDE` |

**MTA cgui fonts + skins + locale**

| first seen | opens | path |
| --- | ---: | --- |
| 08:43:21.171 | 6 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.po` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.po` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.po` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.po` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.po` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.po` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.po` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.po` |
| 08:43:21.171 | 7 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.pot` |
| 08:43:21.171 | 5 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.po` |

**Logs / report**

| first seen | opens | path |
| --- | ---: | --- |
| 08:43:21.019 | 80 | `C:\ProgramData\MTA San Andreas All\1.6\report.log` |
| 08:43:21.166 | 272 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\logfile.txt` |
| 08:43:21.185 | 1 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEGUI.log` |
| 08:43:21.185 | 1 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logfile.txt` |
| 08:43:29.865 | 2 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\CEGUI.log` |
| 08:43:29.865 | 2 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\logfile.txt` |
| 08:43:29.865 | 2 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\CEGUI.log` |
| 08:43:29.866 | 2 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\logfile.txt` |

**User files**

| first seen | opens | path |
| --- | ---: | --- |
| 08:43:21.185 | 1 | `C:\Users\Administrator\AppData\Local\MTA San Andreas 1.6\news` |
| 08:43:21.185 | 1 | `C:\Users\Administrator\AppData\Local\MTA San Andreas 1.6\upcache` |
| 08:43:21.187 | 2 | `C:\Users\Administrator\Documents\GTA San Andreas User Files\gta_sa.set` |
| 08:43:30.910 | 18 | `C:\Users\Administrator\Documents\GTA San Andreas User Files` |
| 08:43:30.910 | 3 | `C:\Users\Administrator\Documents\GTA San Andreas User Files\Gallery` |
| 08:43:30.910 | 3 | `C:\Users\Administrator\Documents\GTA San Andreas User Files\User Tracks` |
| 08:43:33.649 | 10 | `C:\Users\Administrator\Documents\GTA San Andreas User Files:674b7bce` |

Order of large phases from the timeline:

- `08:43:21.003` launcher starts, loads 113 modules (95 distinct), reads `report.log`, `mta\locale\*`, probes GTA path (junction) and `models\gta3.img`, tests write access (`testdir\testfile.txt` in `1.6` and `Common`, `mta\writetest.txt`), creates `news`, `upcache`, `temp` dirs.
- `08:43:21.18` checks/copies game exe and injectable modules into `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas`.
- `08:43:21.9` checks services (`CheckService`), AV via WMI, ASI files in GTA dir (`CLEO.asi`, `GTASA.WidescreenFix.asi`, `sadisplayresolutions.asi`, `sa_widescreenfix_lite.asi`, `SilentPatchSA.asi`).
- `08:43:30.695` spawns `gta_sa.exe` from ProgramData. Game loads `mtasa.dll`, `eax.dll`, `ogg.dll`, `vorbis.dll`, `vorbisFile.dll` from its own dir, then MTA's `netc.dll`, `core.dll`, `D3DX9_42.dll`, `xinput1_3.dll`, `xmll.dll` from `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\`.
- `08:43:30.7-34.0` GTA reads `target\GTA_SA\models\gta3.img`, `models\coll\weapons.col`, `MODELS\GTA3.IMG` via junction; builds DirectInput8 proxy and Direct3D9 hook.
- `08:43:34.0` spawns `wow64_helper.exe`; helper opens its own copy of `mta\models\gta3.img` (?) and exits 08:43:37.
- `08:43:34-36` D3D9 tries fullscreen, fails `0x8876086c` twice, succeeds on 4th pass windowed with `d3d10warp.dll` (Microsoft Basic Render Driver, `\\.\DISPLAY1233`, 1366x768).
- `08:43:36.7-37.1` CEGUI init (version 0.4.1, DirectX81Renderer, TinyXML), fonts (`unifont`, tahoma, verdana, saheader, sagothic, sans, pricedown, sabankgothic), imagesets from `skins\Default 2023\CGUI.*`; GTA reads `models\coll\peds.col`; `gta_sa.exe` exits (code 0) at 37.106, launcher logs `Loader - Finishing` and exits at 37.167, helper exits at 37.309.

### 3.4 Registry

519 distinct keys / 36847 value-level ops: Query x16657, QueryValue x11940, SetInformation x2280, QuerySecurity x2037, Create x1413, EnumerateValueKey x990, EnumerateKey x887, KCBCreate x466, SetValue x163, DeleteValue x12, Delete x1, KCBDelete x1.

MTA / GTA specific keys seen in the trace (launcher + game):

| key | ops |
| --- | ---: |
| `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` | 674 |
| `Software\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | 527 |
| `Software\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | 180 |
| `AppID\gta_sa.exe` | 171 |
| `AppID\Multi Theft Auto.exe` | 157 |
| `Software\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` | 85 |
| `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | 55 |
| `Software\Multi Theft Auto: San Andreas All\1.6` | 44 |
| `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\gta_sa.exe` | 25 |
| `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\general` | 20 |
| `Software\Multi Theft Auto: San Andreas All\Common` | 17 |
| `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto.exe` | 15 |
| `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto_d.exe` | 15 |
| `Software\Multi Theft Auto: San Andreas All\Common\diagnostics` | 14 |
| `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | 13 |
| `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` | 11 |
| `Software\Multi Theft Auto: San Andreas All\1.6\testkeypath` | 9 |
| `Applications\gta_sa.exe` | 8 |
| `gta_sa.exe` | 8 |
| `Software\Multi Theft Auto: San Andreas All\1.5` | 7 |
| `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6` | 6 |
| `System\CurrentControlSet\Control\MediaResources\DirectSound\Application Compatibility\GTA_SA.EXE437101CA00DB7A00\` | 5 |
| `GTA_SA.EXE437101CA00DB7A00` | 5 |
| `Multi Theft Auto.exe` | 4 |
| `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\gta_sa.exe` | 4 |
| `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\Multi Theft Auto.exe` | 3 |
| `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\Common` | 1 |
| `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\testkeypath` | 1 |

### 3.5 Named handles and network

- Named kernel objects (`Object CreateHandle` with non-empty `ObjectName`): 0.
- Network rows: 8060 total (kernel `TcpIp`/`UdpIp` events decoded from payload; 0 rows owned by target PIDs ['13240', '5232', '8484']).
- No `TcpIp`/`UdpIp` event payload decoded to a target PID during the window. The kernel network provider is live in the capture (DNS/UDP :53 and loopback TCP rows from other PIDs), but no socket row belongs to the MTA tree: launcher/game/helper stayed offline in the 100 s window (no server join, no CEF browser surface, no update fetch observed).

### 3.5b Modal dialogs / windows (second launch, `scripts/25-window-watch.ps1`)

A foreground launch at 09:07 produced one Win32 dialog on `Multi Theft Auto.exe`:

```
pid 13280  #32770  title 'MTA: San Andreas'  rect 438,196 - 928,532
  [1]    Button  OK
  [1022] Button  Help
  [1026] Static  Warning: Could not detect anti-virus product
  [1027] Static  MTA could not detect an anti-virus on your PC. ...
  [1034] Static  I will not install an anti-virus. I want my PC to lag and be part of a botnet.
  [1035] Static  I have already installed an anti-virus
```

The dialog is the WMI `AntiVirusProduct` fallback; after auto-clicking OK the launcher proceeded and `gta_sa.exe` ran the same 6-second windowed WARP init then exited (log `Loader - Finishing`).

### 3.5c Runtime logs captured on disk

**`mta\logs\logfile.txt` (launcher, tail)** — 136 lines

```
09:08:35 - [DEBUG]     DriverVersion:0x000a0000 0x4f7c0001
09:08:35 - [DEBUG]     VendorId:0x00001414  DeviceId:0x0000008c  SubSysId:0x00000000  Revision:0x00000000  WHQLLevel:0x00000000
09:08:35 - [DEBUG]     DeviceIdentifier:d7b71af4-43cc-11cf-b163-7c6fafc2c735
09:08:35 - [DEBUG] CreateDevice success
09:08:35 - [DEBUG]     Adapter:0  DeviceType:1  BehaviorFlags:0x40
09:08:35 - [DEBUG]     BackBufferWidth:1366  Height:768  Format:21  Count:1
09:08:35 - [DEBUG]     MultiSampleType:0  Quality:0
09:08:35 - [DEBUG]     SwapEffect:2  Windowed:1  EnableAutoDepthStencil:1  AutoDepthStencilFormat:75  Flags:0x0
09:08:35 - [DEBUG]     FullScreen_RefreshRateInHz:0  PresentationInterval:0x80000000
09:08:35 - [DEBUG] ModuleFileName - C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe 
09:08:35 - [DEBUG] CapsReport GTACaps9 -  VSVer:0xfffe0300 PSVer:0xffff0300 DeclTypes:0x3ff VerProcCaps:0x17b MaxLights:0x8 MaxClips:0x8 TexOpCaps:0x03ffffff S30MaxSlots:32768/32768 TexMaxSize:16384/16384/16384 
09:08:35 - [DEBUG] IDirect3D9 CapsReport Caps9 -  VSVer:0xfffe0300 PSVer:0xffff0300 DeclTypes:0x3ff VerProcCaps:0x17b MaxLights:0x8 MaxClips:0x8 TexOpCaps:0x03ffffff S30MaxSlots:32768/32768 TexMaxSize:16384/16384/16384 
09:08:35 - [DEBUG] IDirect3DDevice9 CapsReport Caps9 -  VSVer:0xfffe0300 PSVer:0xffff0300 DeclTypes:0x3ff VerProcCaps:0x17b MaxLights:0xa MaxClips:0x8 TexOpCaps:0x03ffffff S30MaxSlots:32768/32768 TexMaxSize:16384/16384/1
09:08:35 - [DEBUG] CapsReport - CreateVertexDeclarations MatchesCaps:10/10
09:08:35 - [DEBUG] DeviceCaps==GTACaps:1  DeviceCaps==D3DCaps9:1
09:08:35 - [DEBUG] Cleared sRGB color correction for windowed/borderless mode
09:08:35 - [DEBUG] CDirect3DEvents9::OnInvalidate
09:08:35 - [DEBUG] Cleared sRGB color correction for windowed/borderless mode
09:08:35 - [DEBUG] CDirect3DEvents9::OnRestore
09:08:35 - [DEBUG] InitDirectInput - No Joystick found
09:08:35 - [DEBUG] CDirect3DEvents9::OnInvalidate
09:08:35 - [DEBUG] Cleared sRGB color correction for windowed/borderless mode
09:08:35 - [DEBUG] CDirect3DEvents9::OnRestore
09:08:36 - [DEBUG] Loader - L3 closed
09:08:36 - [DEBUG] Loader - Wait for game to exit
09:08:36 - [DEBUG] Direct3D9 hook suspended.
09:08:36 - [DEBUG] Direct3D9 hook resumed.
09:08:39 - [DEBUG] Loader - Finishing
```

**`mta\logs\CEGUI.log` (head)** — 195 lines

```
22/12/2026 09:08:34 (InfL1)	+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
22/12/2026 09:08:34 (InfL1)	+                     Crazy Eddie's GUI System - Event log                    +
22/12/2026 09:08:34 (InfL1)	+                          (http://www.cegui.org.uk/)                         +
22/12/2026 09:08:34 (InfL1)	+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+

22/12/2026 09:08:34 (InfL1)	CEGUI::Logger singleton created.
22/12/2026 09:08:34 (InfL1)	---- Begining CEGUI System initialisation ----
22/12/2026 09:08:34 (InfL1)	CEGUI::ImagesetManager singleton created
22/12/2026 09:08:34 (InfL1)	CEGUI::FontManager singleton created.
22/12/2026 09:08:34 (InfL1)	CEGUI::WindowFactoryManager singleton created
22/12/2026 09:08:34 (InfL1)	CEGUI::WindowManager singleton created
22/12/2026 09:08:34 (InfL1)	CEGUI::SchemeManager singleton created.
22/12/2026 09:08:34 (InfL1)	CEGUI::MouseCursor singleton created.
22/12/2026 09:08:34 (InfL1)	CEGUI::GlobalEventSet singleton created.
```

**`ProgramData\...\1.6\report.log` (crash reporter, tail)** — 121 lines

```
1060: 2026-12-22 06:07:42 [9.24159.0.000 10.0 a] [07500] - CInstallManager::Continue - return  
9135: 2026-12-22 06:07:42 [9.24159.0.000 10.0 a] [07500] - QueryWMI - Could not connect. Error code = 8004100e (AntiVirusProduct)
9135: 2026-12-22 06:07:52 [9.24159.0.000 10.0 a] [07500] - QueryWMI - Could not connect. Error code = 8004100e (AntiVirusProduct)
3200: 2026-12-22 06:07:52 [9.24159.0.000 10.0 a] [07500] - Trouble asi-files
8070: 2026-12-22 06:08:31 [9.24159.0.000 10.0 a] [07500] - CheckService 6 result: 1
8902: 2026-12-22 06:08:31 [9.24159.0.000 10.0 a] [07500-09580] - UpdateSvcDacl: Service DACL updated successfully
1042: 2026-12-22 06:08:31 [9.24159.0.000 10.0 a] [07500-09580] - GetMTASABaseDir: resolved 'C:\Program Files (x86)\MTA San Andreas 1.6' via parent process
1042: 2026-12-22 06:08:34 [9.24159.0.000 10.0 a] [07500-09580] - GetMTASABaseDir: resolved 'C:\Program Files (x86)\MTA San Andreas 1.6' via parent process
9100: 2026-12-22 06:08:35 [9.24159.0.000 10.0 a] [07500-09580] - QuestionBox::Show [CONSENT TO ALLOW DATA SHARING] It seems that you have the Rich Presence connection option enabled.|Do you want to allow servers to share
3200: 2026-12-22 06:08:39 [9.24159.0.000 10.0 a] [07500-09580] - Trouble serial-validation
7101: 2026-12-22 06:08:39 [9.24159.0.000 10.0 a] [07500-09580] - Core - Quit
7104: 2026-12-22 06:08:39 [9.24159.0.000 10.0 a] [07500] - Loader - Finishing
8070: 2026-12-22 06:08:39 [9.24159.0.000 10.0 a] [07500] - CheckService 5 result: 1
1044: 2026-12-22 06:08:44 [9.24159.0.000 10.0 a] [07500] - * End (0x00000000)* pid:7500
```

### 3.6 Findings that matter for modding / RE

- **Staging model.** MTA never runs `gta_sa.exe` from the user's GTA dir. Launcher resolves the GTA path from `HKLM\...\Multi Theft Auto: San Andreas All\Common\GTA:SA Path`, validates `models\gta3.img`, then creates/copies **`gta_sa.exe`, `mtasa.dll`, `eax.dll`, `ogg.dll`, `vorbis.dll`, `vorbisFile.dll`** into `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\` and starts that copy. The game still resolves its assets (`models\gta3.img`, `models\coll\weapons.col`, `MODELS\GTA3.IMG`, `models\coll\peds.col`) through the registered `GTA_SA` path.
- **Injection chain.** `mtasa.dll` (287,600 B) sits next to the staged `gta_sa.exe` and is load #1 in `gta_sa.exe`; the process then pulls `MTA\netc.dll` -> `MTA\pthread.dll` -> `MTA\core.dll` -> `MTA\D3DX9_42.dll` -> `MTA\xinput1_3.dll` -> `MTA\xmll.dll` (30.737-30.805), and at 34.90 the game loads `MTA\game_sa.dll`, `MTA\multiplayer_sa.dll`, `MTA\cgui.dll` (CEGUI native UI). `cefweb.dll` and `mods\deathmatch\client.dll` were **not** loaded in this run (no server join / browser surface).
- **WOW64 bridge.** `wow64_helper.exe` is x64 and launched by the 32-bit `gta_sa.exe` with 4 pointer arguments (`BF/BM/CR/SR`); `libwow64.dll` (x64) is its pair. `MTA\CEF\CEFLauncher.exe` + `CEFLauncher_DLL.dll` + `libcef.dll` + `chrome_elf.dll` are the embedded-browser stack; the CEF child tree was **not** spawned in this short run (CEGUI native UI initialised instead).
- **Driver fallback.** In this headless VM Direct3D9 WARP is used; `CreateDevice` returns `0x8876086C` on fullscreen passes #0 and #2 then succeeds on the 4th windowed pass. MTA logs and continues. The hook is `MTA\D3DX9_42.dll` + Direct3D9 hook applied in `gta_sa.exe` (`CDirect3DHook9`, `Direct3D9 hook applied 6fad06c0`).
- **ASI mods in GTA dir** are detected and logged: `CLEO.asi`, `GTASA.WidescreenFix.asi`, `sadisplayresolutions.asi`, `sa_widescreenfix_lite.asi`, `SilentPatchSA.asi` (five warnings at launcher start). AV check uses WMI `AntiVirusProduct` (fails `0x8004100e` here -> notice dialog `MTA: San Andreas`, radio choice, OK).
- **Watchdog settings** read at launch: `L0: SECTION_NOT_CLEAN_GTA_EXIT`, `L1: SECTION_NOT_STARTED_ONLINE_GAME`, `L5: SECTION_POST_INSTALL` under `...\1.6\Settings\watchdog`.
- **Game exit in this environment** is clean (code 0) ~6 s after start, right after the first `OnDirect3DDeviceCreate` + CEGUI imageset build; no exception, no WER report. Use a real GPU session or inject a wait/breakpoint after `CDirect3DEvents9::OnDirect3DDeviceCreate` to go deeper.

## 4. Decompilation (Ghidra 12.2 via REA)

Per module: `node scripts/rea.mjs decompile-all <file> --provider ghidra --output ghidra\<name> --format json`. Each output dir holds `decompile-index.json` (function list, addresses, ranges) and `functions\0xADDR.c` (decompiled C, one file per function). Digest below is produced by `scripts/70-summarize-ghidra.py`.

| module | functions in index | written | code bytes (span sum) | C text bytes |
| --- | ---: | ---: | ---: | ---: |
| client | 20,113 | 19,843 | 3,627,314 | 78,530,444 |
| core | 12,600 | 12,189 | 2,160,974 | 48,228,413 |
| cgui | 9,882 | 9,746 | 1,525,557 | 35,780,644 |
| cefweb | 5,646 | 5,477 | 757,420 | 20,239,218 |
| game_sa | 7,263 | 7,134 | 717,728 | 24,755,765 |
| ceflauncher_dll | 4,270 | 4,135 | 596,700 | 15,246,651 |
| multiplayer_sa | 2,315 | 2,176 | 287,608 | 8,020,109 |
| libwow64 | 1,247 | 1,121 | 283,343 | 5,820,126 |
| launcher | 1,670 | 1,544 | 250,072 | 6,150,856 |
| xmll | 1,639 | 1,546 | 228,746 | 5,978,994 |
| mtasa | 1,461 | 1,343 | 186,642 | 5,133,249 |
| wow64_helper | 927 | 826 | 174,515 | 4,048,133 |
| ceflauncher | 570 | 506 | 50,024 | 1,731,528 |

Modules not yet in the digest when this report was generated are still being decompiled by `scripts\50-decompile-all.ps1` (see `logs\decompile.log`; re-run `70-summarize-ghidra.py` + `80-report.py` to refresh).

### 4.client — `client`

- functions: 20113 in index, 19843 C files, 3,627,314 bytes of address span, 78,530,444 bytes of C text
- size histogram (address span): 0-64:11387, 64-256:4290, 256-1024:3632, 1024-4096:493, 4096-16384:40, 16384-inf:1

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x100d7cc0` | 17,457 | 90,584 | `ghidra\client\functions/0x100d7cc0.c` |
| `0x10005660` | 14,616 | 41,343 | `ghidra\client\functions/0x10005660.c` |
| `0x1004a480` | 11,733 | 50,082 | `ghidra\client\functions/0x1004a480.c` |
| `0x102d5b90` | 9,688 | 44,176 | `ghidra\client\functions/0x102d5b90.c` |
| `0x102f56f0` | 8,995 | 51,758 | `ghidra\client\functions/0x102f56f0.c` |
| `0x100525c0` | 8,344 | 36,589 | `ghidra\client\functions/0x100525c0.c` |
| `0x102e8980` | 7,990 | 44,691 | `ghidra\client\functions/0x102e8980.c` |
| `0x10302210` | 7,945 | 39,195 | `ghidra\client\functions/0x10302210.c` |
| `0x10369c34` | 7,564 | 43,019 | `ghidra\client\functions/0x10369c34.c` |
| `0x100aa570` | 7,338 | 41,279 | `ghidra\client\functions/0x100aa570.c` |
| `0x10088320` | 7,294 | 48,535 | `ghidra\client\functions/0x10088320.c` |
| `0x103418d0` | 7,221 | 55,598 | `ghidra\client\functions/0x103418d0.c` |
| `0x10085c80` | 6,874 | 44,577 | `ghidra\client\functions/0x10085c80.c` |
| `0x100d3440` | 6,330 | 57,690 | `ghidra\client\functions/0x100d3440.c` |

Most-called symbols in decompiled C: `FUN_1034eaf3` x6994, `FUN_10026d30` x6722, `__invoke_watson` x3584, `thunk_FUN_10026d30` x3423, `CONCAT31` x2956, `FUN_10283db0` x1399, `CONCAT44` x1328, `operator_new` x1212, `FUN_102a12d0` x1180, `FUN_102a2120` x1153, `FUN_1000b8b0` x1122, `FUN_10124d00` x982, `FUN_10123f50` x966, `FUN_10283ff0` x907, `block` x856, `FUN_10284bf0` x839, `FUN_10353300` x807, `FUN_10141710` x785, `FUN_1000a470` x752, `_memset` x710, `LOCK` x693, `UNLOCK` x693, `FID_conflict___assert` x599, `FUN_1000b800` x533, `FUN_10090970` x507, `CARRY4` x502, `SUB161` x500, `SUB321` x496

Notable string literals found in decompiled functions:

- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Shared\\sdk\\SharedUtil.Misc.h`
- `uiIndex < SIZE`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `Bad argument`
- `number`
- `Bad usage`
- `list too long`
- `Expected number, got non-convertible string`
- `Expected number, got NaN`
- `create`
- `settings.use_deleted() \|\| num_deleted == 0`
- `%s: %s in precompiled chunk`
- `table`
- `Element`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\lunasvg\\plutovg\\source\\plutovg-stb-truetype.h`
- `settings.use_empty()`
- `\'%s\' expected`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\portaudio\\pa_process.c`
- `Expected positive value, got negative`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\lunasvg\\plutovg\\source\\plutovg-stb-image.h`
- `ios_base::badbit set`
- `false`
- `tshirt`
- `ios_base::failbit set`
- `ios_base::eofbit set`
- `sound/player`
- `GuiElement`
- `unexpected end`

### 4.core — `core`

- functions: 12600 in index, 12189 C files, 2,160,974 bytes of address span, 48,228,413 bytes of C text
- size histogram (address span): 0-64:8443, 64-256:1865, 256-1024:1409, 1024-4096:420, 4096-16384:52, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x10014110` | 15,933 | 66,066 | `ghidra\core\functions/0x10014110.c` |
| `0x100d6020` | 15,744 | 76,922 | `ghidra\core\functions/0x100d6020.c` |
| `0x100bdc00` | 15,702 | 94,163 | `ghidra\core\functions/0x100bdc00.c` |
| `0x1016e780` | 11,827 | 51,820 | `ghidra\core\functions/0x1016e780.c` |
| `0x10066da0` | 10,494 | 44,159 | `ghidra\core\functions/0x10066da0.c` |
| `0x10099ba0` | 10,086 | 46,163 | `ghidra\core\functions/0x10099ba0.c` |
| `0x100e7470` | 10,006 | 46,248 | `ghidra\core\functions/0x100e7470.c` |
| `0x10069720` | 9,924 | 57,928 | `ghidra\core\functions/0x10069720.c` |
| `0x100c34b0` | 9,703 | 47,445 | `ghidra\core\functions/0x100c34b0.c` |
| `0x10169bb0` | 9,193 | 37,391 | `ghidra\core\functions/0x10169bb0.c` |
| `0x10071580` | 7,812 | 54,924 | `ghidra\core\functions/0x10071580.c` |
| `0x101f8d57` | 7,564 | 43,013 | `ghidra\core\functions/0x101f8d57.c` |
| `0x100dda90` | 6,819 | 45,567 | `ghidra\core\functions/0x100dda90.c` |
| `0x1017da50` | 6,663 | 27,477 | `ghidra\core\functions/0x1017da50.c` |

Most-called symbols in decompiled C: `thunk_FUN_1000d610` x5212, `FUN_101edb6b` x4749, `__invoke_watson` x2399, `FUN_10006340` x1673, `FUN_1000d610` x1626, `CONCAT31` x1287, `FID_conflict___assert` x1186, `CONCAT44` x845, `block` x596, `FUN_101f0250` x591, `SUB321` x589, `FUN_10006bf0` x577, `FUN_10007370` x574, `operator_new` x516, `FUN_1000d580` x461, `_memset` x433, `SUB161` x408, `FUN_10006b40` x373, `FUN_10006260` x338, `LOCK` x314, `UNLOCK` x314, `FUN_1000d800` x311, `CONCAT11` x294, `builtin_strncpy` x286, `FUN_100074a0` x274, `FUN_101fcd59` x268, `FUN_100073e0` x239, `FUN_10211a30` x227

Notable string literals found in decompiled functions:

- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\sdk\\CSingleton.h`
- `m_pSingleton`
- `diagnostics`
- `CrashHandler: `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\discord-rpc\\discord\\thirdparty\\rapidjson\\include\\rapidjson\\document.h`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\core\\Graphics\\CRenderItem.EffectParameters.cpp`
- `IsObject()`
- `ios_base::badbit set`
- `ios_base::failbit set`
- `ios_base::eofbit set`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `mouse1`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\discord-rpc\\discord\\thirdparty\\rapidjson\\include\\rapidjson\\reader.h`
- `last-dump-extra`
- `list too long`
- `[DEBUG]`
- `last-dump-save`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Shared\\sdk\\SharedUtil.Win32Utf8FileHooks.hpp`
- `Kernel32.dll`
- `!HasParseError()`
- `default-bold-small`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\discord-rpc\\discord\\thirdparty\\rapidjson\\include\\rapidjson\\internal\\stack.h`
- `!m_pSingleton`
- `locale`
- ` [%s]`
- `default-normal`
- `out of memory`
- `ProcessResponse`

### 4.cgui — `cgui`

- functions: 9882 in index, 9746 C files, 1,525,557 bytes of address span, 35,780,644 bytes of C text
- size histogram (address span): 0-64:5963, 64-256:2199, 256-1024:1412, 1024-4096:158, 4096-16384:12, 16384-inf:2

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x1015b130` | 18,247 | 107,213 | `ghidra\cgui\functions/0x1015b130.c` |
| `0x100b3e00` | 16,908 | 114,811 | `ghidra\cgui\functions/0x100b3e00.c` |
| `0x100b0e20` | 8,764 | 71,442 | `ghidra\cgui\functions/0x100b0e20.c` |
| `0x101344a0` | 8,459 | 53,530 | `ghidra\cgui\functions/0x101344a0.c` |
| `0x10103c3e` | 7,564 | 43,005 | `ghidra\cgui\functions/0x10103c3e.c` |
| `0x100d63c0` | 7,494 | 35,909 | `ghidra\cgui\functions/0x100d63c0.c` |
| `0x100d1df0` | 6,330 | 57,676 | `ghidra\cgui\functions/0x100d1df0.c` |
| `0x101786d0` | 6,230 | 52,529 | `ghidra\cgui\functions/0x101786d0.c` |
| `0x100b8490` | 5,574 | 31,447 | `ghidra\cgui\functions/0x100b8490.c` |
| `0x101175fa` | 5,458 | 38,231 | `ghidra\cgui\functions/0x101175fa.c` |
| `0x1009e0a0` | 4,997 | 21,855 | `ghidra\cgui\functions/0x1009e0a0.c` |
| `0x100e0680` | 4,962 | 23,195 | `ghidra\cgui\functions/0x100e0680.c` |
| `0x100f3ad1` | 4,928 | 60,132 | `ghidra\cgui\functions/0x100f3ad1.c` |
| `0x100ba570` | 4,745 | 24,750 | `ghidra\cgui\functions/0x100ba570.c` |

Most-called symbols in decompiled C: `FUN_10064fe0` x3642, `FUN_100f0f30` x1098, `FUN_10037830` x1066, `CONCAT31` x1052, `FUN_100f2a70` x888, `CONCAT11` x555, `FUN_10066c70` x546, `CONCAT44` x451, `operator_new` x444, `SUB321` x434, `FUN_10122e80` x404, `__invoke_watson` x378, `block` x354, `SUB161` x314, `FUN_1003c8a0` x311, `FUN_10036c20` x301, `thunk_FUN_1003a080` x299, `FUN_100f1325` x281, `FUN_10080870` x261, `FUN_100f263b` x240, `FUN_1010c620` x220, `FUN_100fcf89` x214, `FID_conflict___assert` x213, `FUN_1009f850` x210, `__allmul` x204, `CONCAT21` x201, `FUN_10065150` x195, `FUN_10097b00` x184

Notable string literals found in decompiled functions:

- `False`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cegui-0.4.0-custom\\include\\CEGUISingleton.h`
- `Window`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `ms_Singleton`
- `ios_base::badbit set`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cegui-0.4.0-custom\\src\\falagard\\CEGUIFalagard_xmlHandler.cpp`
- `ios_base::failbit set`
- `ios_base::eofbit set`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cegui-0.4.0-custom\\src\\elements\\CEGUIScrollablePane.cpp`
- `Disabled`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cegui-0.4.0-custom\\src\\tinyxml\\tinyxmlparser.cpp`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cegui-0.4.0-custom\\src\\falagard\\CEGUIFalDimensions.cpp`
- `pshinter`
- `(channel) >= 0 && (channel) < INPUT_CHANNEL_COUNT`
- `Normal`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\gui\\CGUI_Impl.h`
- `l:0.000000 t:0.000000 r:0.000000 b:0.000000`
- `d_value`
- `.notdef`
- `d_container != 0`
- `w:0.000000 h:0.000000`
- `1.000000`
- `FFFFFFFF`
- `tl:FFFFFFFF tr:FFFFFFFF bl:FFFFFFFF br:FFFFFFFF`
- `LeftAligned`
- `CGUI/Editbox`
- `Index is out of range for CEGUI::String`

### 4.cefweb — `cefweb`

- functions: 5646 in index, 5477 C files, 757,420 bytes of address span, 20,239,218 bytes of C text
- size histogram (address span): 0-64:2776, 64-256:1856, 256-1024:799, 1024-4096:42, 4096-16384:4, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x10004ab0` | 10,111 | 54,814 | `ghidra\cefweb\functions/0x10004ab0.c` |
| `0x1000cd00` | 5,776 | 37,172 | `ghidra\cefweb\functions/0x1000cd00.c` |
| `0x100b9413` | 5,458 | 44,406 | `ghidra\cefweb\functions/0x100b9413.c` |
| `0x1009c5ae` | 4,928 | 60,154 | `ghidra\cefweb\functions/0x1009c5ae.c` |
| `0x10019730` | 3,952 | 27,584 | `ghidra\cefweb\functions/0x10019730.c` |
| `0x100295f0` | 3,463 | 18,559 | `ghidra\cefweb\functions/0x100295f0.c` |
| `0x100225f0` | 3,421 | 24,536 | `ghidra\cefweb\functions/0x100225f0.c` |
| `0x10003e50` | 3,153 | 17,870 | `ghidra\cefweb\functions/0x10003e50.c` |
| `0x10025740` | 2,979 | 22,731 | `ghidra\cefweb\functions/0x10025740.c` |
| `0x10017a40` | 2,951 | 21,199 | `ghidra\cefweb\functions/0x10017a40.c` |
| `0x1006e5e0` | 2,615 | 19,427 | `ghidra\cefweb\functions/0x1006e5e0.c` |
| `0x10020200` | 2,219 | 15,296 | `ghidra\cefweb\functions/0x10020200.c` |
| `0x10026b80` | 2,190 | 16,847 | `ghidra\cefweb\functions/0x10026b80.c` |
| `0x100282b0` | 2,183 | 14,847 | `ghidra\cefweb\functions/0x100282b0.c` |

Most-called symbols in decompiled C: `FUN_10031380` x2429, `FUN_10001400` x1324, `FUN_10031000` x1062, `FUN_10099a65` x1019, `FUN_10031100` x979, `FUN_10033a90` x963, `FUN_1003cf80` x787, `CONCAT31` x775, `cef_string_utf16_clear` x522, `operator_new` x468, `thunk_FUN_10002ff0` x386, `FUN_10002250` x335, `SUB321` x310, `__invoke_watson` x294, `FUN_100023a0` x285, `LOCK` x279, `UNLOCK` x279, `SUB161` x236, `FUN_100aeca0` x186, `FUN_1009b630` x163, `CONCAT44` x153, `FUN_100a6c30` x147, `FUN_10002ff0` x145, `FUN_10001770` x141, `FUN_10002210` x138, `FUN_10031580` x126, `FUN_1003c4c0` x124, `FUN_10033b80` x121

Notable string literals found in decompiled functions:

- `kWrapperType == wrapperStruct->type_`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\ctocpp_ref_counted.h`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\cpptoc_ref_counted.h`
- `Check failed: base. `
- `Check failed: self. `
- `Check failed: browser. `
- `Cannot wrap struct with invalid base.size value (got `
- `, expected `
- `) at API version `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\render_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\include\\base\\cef_scoped_refptr.h`
- `Check failed: ptr_. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\request_handler_cpptoc.cc`
- `Check failed: false. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\display_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\context_menu_handler_cpptoc.cc`
- `Check failed: s. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\dictionary_value_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\life_span_handler_cpptoc.cc`
- `Check failed: frame. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\render_process_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\client_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\resource_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\resource_request_handler_cpptoc.cc`
- `Check failed: callback. `
- `Check failed: request. `
- `Check failed: !key.empty(). `

### 4.game_sa — `game_sa`

- functions: 7263 in index, 7134 C files, 717,728 bytes of address span, 24,755,765 bytes of C text
- size histogram (address span): 0-64:5216, 64-256:1307, 256-1024:546, 1024-4096:57, 4096-16384:7, 16384-inf:1

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x100362b0` | 66,552 | 224,514 | `ghidra\game_sa\functions/0x100362b0.c` |
| `0x10083200` | 10,671 | 34,818 | `ghidra\game_sa\functions/0x10083200.c` |
| `0x10099482` | 7,564 | 43,076 | `ghidra\game_sa\functions/0x10099482.c` |
| `0x1001fa10` | 7,137 | 42,716 | `ghidra\game_sa\functions/0x1001fa10.c` |
| `0x100b3faf` | 5,458 | 44,396 | `ghidra\game_sa\functions/0x100b3faf.c` |
| `0x10074d80` | 5,338 | 38,027 | `ghidra\game_sa\functions/0x10074d80.c` |
| `0x10092944` | 4,928 | 60,144 | `ghidra\game_sa\functions/0x10092944.c` |
| `0x100341b0` | 4,198 | 25,945 | `ghidra\game_sa\functions/0x100341b0.c` |
| `0x1002b910` | 3,518 | 23,080 | `ghidra\game_sa\functions/0x1002b910.c` |
| `0x100813e0` | 3,129 | 18,848 | `ghidra\game_sa\functions/0x100813e0.c` |
| `0x1004d4b0` | 2,763 | 32,876 | `ghidra\game_sa\functions/0x1004d4b0.c` |
| `0x10028bb0` | 2,183 | 14,908 | `ghidra\game_sa\functions/0x10028bb0.c` |
| `0x10027160` | 2,164 | 16,757 | `ghidra\game_sa\functions/0x10027160.c` |
| `0x100876d0` | 2,010 | 9,205 | `ghidra\game_sa\functions/0x100876d0.c` |

Most-called symbols in decompiled C: `FUN_1008fc9e` x1014, `CONCAT31` x550, `operator_new` x415, `__invoke_watson` x333, `FUN_1008e180` x315, `FID_conflict___assert` x248, `FUN_10091310` x220, `thunk_FUN_10003930` x214, `FUN_10003930` x192, `SUB161` x192, `CONCAT44` x187, `SUB321` x186, `FUN_100a9bf0` x171, `FUN_100a1d00` x168, `_memset` x102, `FUN_10005960` x94, `FUN_10090020` x94, `LOCK` x93, `UNLOCK` x93, `FUN_10095496` x89, `FUN_1008d6e0` x86, `FUN_10006e10` x79, `guard_check_icall` x74, `CONCAT22` x69, `FUN_10006d20` x69, `use_deleted` x69, `thunk_FUN_100a9bf0` x66, `FUN_10064bb0` x60

Notable string literals found in decompiled functions:

- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `settings.use_deleted() \|\| num_deleted == 0`
- `pos != end`
- `settings.use_empty()`
- `ios_base::failbit set`
- `ios_base::eofbit set`
- `ios_base::badbit set`
- `settings.use_deleted()`
- `table`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Shared\\sdk\\SharedUtil.Misc.h`
- `(!settings.use_empty() \|\| !equals(get_key(obj), get_key(val_info.emptyval))) && \"Inserting the empty key\"`
- `(!settings.use_deleted() \|\| !equals(get_key(obj), key_info.delkey)) && \"Inserting the deleted key\"`
- `(bucket_count() & (bucket_count()-1)) == 0`
- `num_probes < bucket_count() && \"Hashtable is full: an error in key_equal<> or hash<>\"`
- `unordered_map/set too long`
- `ht.empty()`
- `list too long`
- `uiIndex < SIZE`
- `(!settings.use_deleted() \|\| !equals(get_key(val), key_info.delkey)) && \"Setting the empty key the same as the deleted key\"`
- `!table`
- `(!settings.use_empty() \|\| !equals(key, get_key(val_info.emptyval))) && \"Passed the empty-key to set_deleted_key\"`
- `num_deleted == 0`
- `resize overflow`
- `(!settings.use_empty() \|\| !equals(key, get_key(val_info.emptyval))) && \"Inserting the empty key\"`
- `(!settings.use_deleted() \|\| !equals(key, key_info.delkey)) && \"Inserting the deleted key\"`
- `sparsehash: FATAL ERROR: failed to reallocate %lu elements for ptr %p`
- `insert overflow`
- `num_deleted > 0`

### 4.ceflauncher_dll — `ceflauncher_dll`

- functions: 4270 in index, 4135 C files, 596,700 bytes of address span, 15,246,651 bytes of C text
- size histogram (address span): 0-64:1814, 64-256:1621, 256-1024:679, 1024-4096:19, 4096-16384:2, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x10091819` | 5,458 | 44,404 | `ghidra\ceflauncher_dll\functions/0x10091819.c` |
| `0x10077b24` | 4,928 | 60,152 | `ghidra\ceflauncher_dll\functions/0x10077b24.c` |
| `0x1000ab60` | 3,491 | 24,448 | `ghidra\ceflauncher_dll\functions/0x1000ab60.c` |
| `0x10052c40` | 2,615 | 19,425 | `ghidra\ceflauncher_dll\functions/0x10052c40.c` |
| `0x100525a0` | 1,680 | 14,880 | `ghidra\ceflauncher_dll\functions/0x100525a0.c` |
| `0x100097c0` | 1,656 | 14,548 | `ghidra\ceflauncher_dll\functions/0x100097c0.c` |
| `0x10017a50` | 1,433 | 14,093 | `ghidra\ceflauncher_dll\functions/0x10017a50.c` |
| `0x100814ef` | 1,370 | 12,474 | `ghidra\ceflauncher_dll\functions/0x100814ef.c` |
| `0x1007b800` | 1,355 | 11,440 | `ghidra\ceflauncher_dll\functions/0x1007b800.c` |
| `0x10049a00` | 1,325 | 10,450 | `ghidra\ceflauncher_dll\functions/0x10049a00.c` |
| `0x100771f0` | 1,318 | 21,535 | `ghidra\ceflauncher_dll\functions/0x100771f0.c` |
| `0x1007eb3a` | 1,301 | 13,244 | `ghidra\ceflauncher_dll\functions/0x1007eb3a.c` |
| `0x10081f5e` | 1,262 | 10,303 | `ghidra\ceflauncher_dll\functions/0x10081f5e.c` |
| `0x10083d60` | 1,234 | 12,262 | `ghidra\ceflauncher_dll\functions/0x10083d60.c` |

Most-called symbols in decompiled C: `FUN_1000f000` x2466, `FUN_10001ff0` x1346, `FUN_1000ee40` x1089, `FUN_1000ef40` x983, `FUN_1000f240` x967, `FUN_10015db0` x779, `CONCAT31` x554, `FUN_10075827` x545, `operator_new` x353, `SUB321` x310, `FUN_10003c70` x265, `LOCK` x239, `UNLOCK` x239, `cef_string_utf16_clear` x233, `SUB161` x213, `FUN_100045a0` x208, `FUN_10088220` x168, `FUN_100771f0` x124, `FUN_10003ed0` x124, `FUN_10019da0` x124, `FUN_10004080` x120, `__invoke_watson` x118, `FUN_1008101d` x107, `CONCAT44` x103, `cef_string_utf16_set` x99, `block` x83, `FUN_10003a90` x82, `empty` x82

Notable string literals found in decompiled functions:

- `kWrapperType == wrapperStruct->type_`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\ctocpp_ref_counted.h`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\cpptoc_ref_counted.h`
- `Check failed: base. `
- `Check failed: self. `
- `Check failed: browser. `
- `Cannot wrap struct with invalid base.size value (got `
- `, expected `
- `) at API version `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\render_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\request_handler_cpptoc.cc`
- `Check failed: false. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\include\\base\\cef_scoped_refptr.h`
- `Check failed: ptr_. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\display_handler_cpptoc.cc`
- `Check failed: s. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\context_menu_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\dictionary_value_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\life_span_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\render_process_handler_cpptoc.cc`
- `Check failed: frame. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\resource_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\client_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\resource_request_handler_cpptoc.cc`
- `Check failed: callback. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\v8_interceptor_cpptoc.cc`
- `Check failed: request. `
- `Check failed: !key.empty(). `

### 4.multiplayer_sa — `multiplayer_sa`

- functions: 2315 in index, 2176 C files, 287,608 bytes of address span, 8,020,109 bytes of C text
- size histogram (address span): 0-64:1285, 64-256:601, 256-1024:253, 1024-4096:35, 4096-16384:2, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x100063f0` | 7,428 | 25,846 | `ghidra\multiplayer_sa\functions/0x100063f0.c` |
| `0x1004b263` | 5,458 | 44,403 | `ghidra\multiplayer_sa\functions/0x1004b263.c` |
| `0x100274f0` | 3,636 | 28,479 | `ghidra\multiplayer_sa\functions/0x100274f0.c` |
| `0x10026730` | 3,518 | 23,080 | `ghidra\multiplayer_sa\functions/0x10026730.c` |
| `0x10010170` | 2,573 | 17,494 | `ghidra\multiplayer_sa\functions/0x10010170.c` |
| `0x10023a00` | 2,183 | 14,908 | `ghidra\multiplayer_sa\functions/0x10023a00.c` |
| `0x10022320` | 2,164 | 16,757 | `ghidra\multiplayer_sa\functions/0x10022320.c` |
| `0x10011230` | 1,887 | 15,914 | `ghidra\multiplayer_sa\functions/0x10011230.c` |
| `0x1002a380` | 1,799 | 11,807 | `ghidra\multiplayer_sa\functions/0x1002a380.c` |
| `0x1001edc0` | 1,791 | 13,318 | `ghidra\multiplayer_sa\functions/0x1001edc0.c` |
| `0x1002ad00` | 1,786 | 15,891 | `ghidra\multiplayer_sa\functions/0x1002ad00.c` |
| `0x10029710` | 1,773 | 16,076 | `ghidra\multiplayer_sa\functions/0x10029710.c` |
| `0x10025420` | 1,564 | 12,885 | `ghidra\multiplayer_sa\functions/0x10025420.c` |
| `0x1001e3a0` | 1,448 | 12,129 | `ghidra\multiplayer_sa\functions/0x1001e3a0.c` |

Most-called symbols in decompiled C: `FUN_10032310` x474, `FUN_1002e800` x350, `thunk_FUN_100020b0` x287, `FUN_10001430` x285, `CONCAT31` x266, `__invoke_watson` x236, `SUB161` x192, `SUB321` x186, `FUN_10031130` x153, `FUN_10037b39` x151, `CONCAT44` x145, `FUN_100020b0` x117, `FUN_10041a90` x117, `FUN_100344b0` x113, `FUN_1001c340` x92, `FUN_100019a0` x88, `FUN_10031060` x86, `LOCK` x75, `UNLOCK` x75, `guard_check_icall` x61, `FUN_1000e190` x58, `FUN_10036816` x57, `FUN_10001950` x55, `_memset` x55, `operator_new` x53, `FUN_10036797` x49, `FID_conflict___assert` x48, `FUN_1002cdc0` x47

Notable string literals found in decompiled functions:

- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `diagnostics`
- `(null)`
- `settings.use_deleted() \|\| num_deleted == 0`
- `reason`
- `gta-model-fail`
- `list too long`
- `settings.use_empty()`
- `log10`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\multiplayer_sa\\CMultiplayerSA.cpp`
- `CopyAnimation`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\multiplayer_sa\\CMultiplayerSA_LicensePlate.cpp`
- `pending-browse-to-solution`
- `cRoomId >= 0 && cRoomId <= 4`
- `models`
- `Model info missing`
- `CWorld__FindObjectsKindaCollidingSectorList`
- `No RwObject for model:%d`
- `Model not loaded`
- `GetFrameFromId - %s`
- `GetFrameFromId`
- `CEntity_GetBoundRect`
- `gta-upgrade-fail`
- `img-file-corrupt`
- `gta3.img`
- `gta-fopen-last`
- `GroupID = %d \| AnimID = %d`
- `table`

### 4.libwow64 — `libwow64`

- functions: 1247 in index, 1121 C files, 283,343 bytes of address span, 5,820,126 bytes of C text
- size histogram (address span): 0-64:380, 64-256:425, 256-1024:272, 1024-4096:41, 4096-16384:3, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x180042fb0` | 4,757 | 35,820 | `ghidra\libwow64\functions/0x180042fb0.c` |
| `0x180017e70` | 4,371 | 31,572 | `ghidra\libwow64\functions/0x180017e70.c` |
| `0x1800246e0` | 4,217 | 24,229 | `ghidra\libwow64\functions/0x1800246e0.c` |
| `0x180006ac0` | 3,489 | 26,434 | `ghidra\libwow64\functions/0x180006ac0.c` |
| `0x180022820` | 3,087 | 22,092 | `ghidra\libwow64\functions/0x180022820.c` |
| `0x18000e490` | 3,000 | 20,522 | `ghidra\libwow64\functions/0x18000e490.c` |
| `0x180015240` | 2,808 | 18,386 | `ghidra\libwow64\functions/0x180015240.c` |
| `0x180013bb0` | 2,803 | 19,616 | `ghidra\libwow64\functions/0x180013bb0.c` |
| `0x180005bb0` | 2,317 | 16,470 | `ghidra\libwow64\functions/0x180005bb0.c` |
| `0x180031534` | 2,098 | 15,129 | `ghidra\libwow64\functions/0x180031534.c` |
| `0x180004470` | 2,092 | 17,974 | `ghidra\libwow64\functions/0x180004470.c` |
| `0x18001a310` | 2,080 | 18,514 | `ghidra\libwow64\functions/0x18001a310.c` |
| `0x180025a10` | 1,914 | 19,320 | `ghidra\libwow64\functions/0x180025a10.c` |
| `0x180026d00` | 1,913 | 16,156 | `ghidra\libwow64\functions/0x180026d00.c` |

Most-called symbols in decompiled C: `thunk_FUN_18003a230` x543, `SUB321` x465, `_invoke_watson` x386, `SUB161` x312, `FUN_180046ab0` x195, `CONCAT71` x169, `FUN_18003a230` x155, `FUN_180030048` x131, `FUN_18002baf4` x108, `LOCK` x86, `UNLOCK` x86, `FUN_180047150` x85, `CONCAT44` x82, `FUN_180002760` x80, `FUN_18002f6d4` x68, `FUN_18000bb90` x67, `strlen` x65, `FUN_1800027d0` x65, `GetLastError` x59, `block` x58, `FUN_180003530` x51, `operator` x50, `FUN_180002c70` x45, `FUN_180001a10` x44, `FUN_180030ba8` x43, `FUN_18002f620` x42, `FUN_180029138` x41, `FUN_180001590` x39

Notable string literals found in decompiled functions:

- `(null)`
- `general`
- `SeSecurityPrivilege`
- `MessageBoxW`
- `list too long`
- `{0CCE922B-69AE-11D9-BED3-505054503030}`
- `{0CCE9248-69AE-11D9-BED3-505054503030}`
- `kernel32.dll`
- `0123456789ABCDEF`
- `api-ms-`
- `FlsAlloc`
- `FlsFree`
- `FlsGetValue`
- `FlsSetValue`
- `InitializeCriticalSectionEx`
- `AppPolicyGetProcessTerminationMethod`
- `AppPolicyGetWindowingModel`
- `LCMapStringEx`
- `LocaleNameToLCID`
- `SystemFunction036`
- `SetThreadStackGuarantee`
- `MessageBoxA`
- `GetActiveWindow`
- `GetLastActivePopup`
- `GetProcessWindowStation`
- `GetUserObjectInformationW`
- `FlsGetValue2`
- `ja-JP`

### 4.launcher — `launcher`

- functions: 1670 in index, 1544 C files, 250,072 bytes of address span, 6,150,856 bytes of C text
- size histogram (address span): 0-64:848, 64-256:438, 256-1024:217, 1024-4096:38, 4096-16384:3, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x43cb95` | 5,458 | 44,394 | `ghidra\launcher\functions/0x43cb95.c` |
| `0x423e55` | 4,928 | 60,146 | `ghidra\launcher\functions/0x423e55.c` |
| `0x40d470` | 4,341 | 26,535 | `ghidra\launcher\functions/0x40d470.c` |
| `0x419c80` | 3,450 | 22,342 | `ghidra\launcher\functions/0x419c80.c` |
| `0x402ed0` | 2,628 | 16,737 | `ghidra\launcher\functions/0x402ed0.c` |
| `0x415aa0` | 2,190 | 16,841 | `ghidra\launcher\functions/0x415aa0.c` |
| `0x417200` | 2,183 | 14,842 | `ghidra\launcher\functions/0x417200.c` |
| `0x403ac0` | 2,143 | 14,509 | `ghidra\launcher\functions/0x403ac0.c` |
| `0x41bb60` | 1,789 | 16,516 | `ghidra\launcher\functions/0x41bb60.c` |
| `0x41cab0` | 1,786 | 15,870 | `ghidra\launcher\functions/0x41cab0.c` |
| `0x413450` | 1,775 | 13,226 | `ghidra\launcher\functions/0x413450.c` |
| `0x409810` | 1,730 | 12,417 | `ghidra\launcher\functions/0x409810.c` |
| `0x40e570` | 1,607 | 11,025 | `ghidra\launcher\functions/0x40e570.c` |
| `0x40bed0` | 1,566 | 13,730 | `ghidra\launcher\functions/0x40bed0.c` |

Most-called symbols in decompiled C: `FUN_00421c46` x321, `thunk_FUN_0040d320` x212, `CONCAT44` x196, `SUB161` x192, `__invoke_watson` x188, `SUB321` x186, `CONCAT31` x180, `FUN_004330c0` x167, `FUN_00423410` x150, `FUN_00426d77` x115, `FUN_00410680` x87, `FUN_0040af90` x83, `LOCK` x83, `UNLOCK` x83, `CARRY4` x81, `FUN_0040d320` x76, `guard_check_icall` x68, `FUN_00426906` x56, `_memset` x51, `FUN_0040a8d0` x49, `FUN_0040d300` x48, `FUN_00438038` x47, `FUN_00426887` x46, `___vcrt_getptd` x44, `block` x43, `GetLastError` x43, `FUN_00432ed8` x41, `thunk_FUN_004330c0` x31

Notable string literals found in decompiled functions:

- `0123456789abcdefghijklmnopqrstuvwxyzinf`
- `(null)`
- `nan(ind)`
- `nan(snan)`
- `integral cannot be stored in char`
- `Can not switch from manual to automatic indexing`
- `Invalid format string.`
- `log10`
- `false`
- `Can not switch from automatic to manual indexing`
- `pending-browse-to-solution`
- `InitializeCriticalSectionEx`
- `Negative precision.`
- `Negative width.`
- `Number is too big.`
- `Format specifier requires numeric argument.`
- `loader.dll`
- `list too long`
- `0123456789ABCDEF`
- `flags`
- `message`
- `ecode`
- `Settings`
- `general`
- `mta-version-ext`
- `https://`
- `api-ms-`
- `FlsAlloc`

### 4.xmll — `xmll`

- functions: 1639 in index, 1546 C files, 228,746 bytes of address span, 5,978,994 bytes of C text
- size histogram (address span): 0-64:830, 64-256:477, 256-1024:216, 1024-4096:20, 4096-16384:3, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x100246df` | 7,564 | 43,072 | `ghidra\xmll\functions/0x100246df.c` |
| `0x10035a29` | 5,458 | 44,392 | `ghidra\xmll\functions/0x10035a29.c` |
| `0x100181b7` | 4,928 | 60,140 | `ghidra\xmll\functions/0x100181b7.c` |
| `0x1000d0a0` | 2,014 | 15,357 | `ghidra\xmll\functions/0x1000d0a0.c` |
| `0x1000aeb0` | 1,838 | 14,156 | `ghidra\xmll\functions/0x1000aeb0.c` |
| `0x1000db30` | 1,765 | 16,567 | `ghidra\xmll\functions/0x1000db30.c` |
| `0x100123f0` | 1,760 | 16,830 | `ghidra\xmll\functions/0x100123f0.c` |
| `0x10022a6d` | 1,370 | 12,462 | `ghidra\xmll\functions/0x10022a6d.c` |
| `0x1001bff8` | 1,355 | 11,428 | `ghidra\xmll\functions/0x1001bff8.c` |
| `0x10017050` | 1,318 | 21,523 | `ghidra\xmll\functions/0x10017050.c` |
| `0x1000f9e0` | 1,305 | 12,857 | `ghidra\xmll\functions/0x1000f9e0.c` |
| `0x1001f926` | 1,301 | 13,232 | `ghidra\xmll\functions/0x1001f926.c` |
| `0x1001ade4` | 1,262 | 10,291 | `ghidra\xmll\functions/0x1001ade4.c` |
| `0x10026540` | 1,234 | 12,250 | `ghidra\xmll\functions/0x10026540.c` |

Most-called symbols in decompiled C: `FUN_10015875` x244, `CONCAT31` x187, `SUB161` x177, `FUN_1002c530` x171, `__invoke_watson` x140, `FUN_10017050` x138, `SUB321` x124, `FUN_1002226d` x119, `CONCAT44` x92, `FUN_10001f90` x90, `LOCK` x90, `UNLOCK` x90, `FUN_100045a0` x83, `operator_new` x71, `FUN_10004430` x70, `FUN_1001ac87` x64, `FUN_1001ad06` x63, `FID_conflict___assert` x61, `guard_check_icall` x61, `_memcpy_s` x56, `GetLastError` x47, `FUN_1003161e` x47, `thunk_FUN_10001f90` x46, `_memset` x43, `___vcrt_getptd` x42, `FUN_10029dcf` x39, `CARRY4` x36, `FUN_10002610` x32

Notable string literals found in decompiled functions:

- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\tinyxml\\tinyxmlparser.cpp`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\tinyxml\\tinyxml.cpp`
- `ios_base::failbit set`
- `ios_base::eofbit set`
- `ios_base::badbit set`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Shared\\XML\\CXMLArray.cpp`
- `cfile`
- `(null)`
- `log10`
- `list too long`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\tinyxml\\tinyxml.h`
- `sentinel.next == &sentinel`
- `sentinel.prev == &sentinel`
- `_new_`
- `_old_`
- `##BLANK-LINE##`
- `*length >= 0 && *length < 5`
- `<?xml`
- `UTF-8`
- `p <= (buf+length)`
- `<?xml `
- `api-ms-`
- `FlsAlloc`
- `FlsFree`
- `FlsGetValue`
- `FlsSetValue`
- `InitializeCriticalSectionEx`
- `minkernel\\crts\\ucrt\\inc\\corecrt_internal_strtox.h`

### 4.mtasa — `mtasa`

- functions: 1461 in index, 1343 C files, 186,642 bytes of address span, 5,133,249 bytes of C text
- size histogram (address span): 0-64:756, 64-256:390, 256-1024:178, 1024-4096:17, 4096-16384:2, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x1000ab60` | 7,426 | 49,126 | `ghidra\mtasa\functions/0x1000ab60.c` |
| `0x1002bcb3` | 5,458 | 44,401 | `ghidra\mtasa\functions/0x1002bcb3.c` |
| `0x100080d0` | 2,190 | 16,847 | `ghidra\mtasa\functions/0x100080d0.c` |
| `0x100093f0` | 2,183 | 14,863 | `ghidra\mtasa\functions/0x100093f0.c` |
| `0x1000e0a0` | 1,789 | 16,094 | `ghidra\mtasa\functions/0x1000e0a0.c` |
| `0x1000f020` | 1,786 | 15,889 | `ghidra\mtasa\functions/0x1000f020.c` |
| `0x10004ec0` | 1,454 | 12,119 | `ghidra\mtasa\functions/0x10004ec0.c` |
| `0x1000d490` | 1,362 | 11,092 | `ghidra\mtasa\functions/0x1000d490.c` |
| `0x10018caa` | 1,355 | 11,437 | `ghidra\mtasa\functions/0x10018caa.c` |
| `0x100165f0` | 1,318 | 21,532 | `ghidra\mtasa\functions/0x100165f0.c` |
| `0x1001b9ef` | 1,301 | 13,241 | `ghidra\mtasa\functions/0x1001b9ef.c` |
| `0x1001e64e` | 1,262 | 10,300 | `ghidra\mtasa\functions/0x1001e64e.c` |
| `0x1002b7e0` | 1,234 | 12,259 | `ghidra\mtasa\functions/0x1002b7e0.c` |
| `0x10005470` | 1,164 | 10,925 | `ghidra\mtasa\functions/0x10005470.c` |

Most-called symbols in decompiled C: `SUB321` x310, `SUB161` x280, `FUN_1001db36` x201, `FUN_100146a1` x200, `CONCAT31` x160, `thunk_FUN_10010b80` x139, `thunk_FUN_10010b20` x131, `FUN_10023150` x119, `FUN_100165f0` x116, `CONCAT44` x112, `__invoke_watson` x106, `FUN_10018416` x85, `LOCK` x75, `UNLOCK` x75, `FUN_10010b80` x73, `_memset` x55, `FUN_10001a50` x51, `GetLastError` x51, `guard_check_icall` x50, `___vcrt_getptd` x42, `FUN_10018397` x38, `FUN_10002d00` x37, `block` x34, `FUN_10010b20` x31, `FUN_10002e90` x29, `FUN_1001e410` x29, `thunk_FUN_10023150` x28, `FUN_10010bf0` x27

Notable string literals found in decompiled functions:

- `(null)`
- `gta_sa.exe`
- `log10`
- `models`
- `kernel32.dll`
- `UTF-16LEUNICODE`
- `Unknown exception`
- `list too long`
- `0123456789ABCDEF`
- `Multi Theft Auto.exe`
- `gta3.img`
- `GetVersionExA`
- `GTA:SA directory not found (%d): %s`
- `explorer.exe`
- `%d.%d.%d-%d.%05d`
- `Network library not found (%d): %s`
- `Core library not found (%d): %s`
- `Loading network library has failed (%d): %s`
- `Core library failed to initialize (code: `
- `api-ms-`
- `FlsAlloc`
- `FlsFree`
- `FlsGetValue`
- `FlsSetValue`
- `InitializeCriticalSectionEx`
- `UTF-8`
- `AreFileApisANSI`
- `LCMapStringEx`

### 4.wow64_helper — `wow64_helper`

- functions: 927 in index, 826 C files, 174,515 bytes of address span, 4,048,133 bytes of C text
- size histogram (address span): 0-64:318, 64-256:314, 256-1024:170, 1024-4096:23, 4096-16384:1, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x140027cb0` | 4,757 | 35,820 | `ghidra\wow64_helper\functions/0x140027cb0.c` |
| `0x1400026c0` | 2,872 | 20,062 | `ghidra\wow64_helper\functions/0x1400026c0.c` |
| `0x140008120` | 2,808 | 18,387 | `ghidra\wow64_helper\functions/0x140008120.c` |
| `0x140006680` | 2,803 | 19,616 | `ghidra\wow64_helper\functions/0x140006680.c` |
| `0x14001788c` | 2,098 | 15,129 | `ghidra\wow64_helper\functions/0x14001788c.c` |
| `0x14000b4c0` | 2,080 | 18,514 | `ghidra\wow64_helper\functions/0x14000b4c0.c` |
| `0x14000c3c0` | 1,665 | 13,133 | `ghidra\wow64_helper\functions/0x14000c3c0.c` |
| `0x140003f40` | 1,661 | 14,760 | `ghidra\wow64_helper\functions/0x140003f40.c` |
| `0x14001a860` | 1,508 | 12,767 | `ghidra\wow64_helper\functions/0x14001a860.c` |
| `0x14000a8c0` | 1,476 | 12,516 | `ghidra\wow64_helper\functions/0x14000a8c0.c` |
| `0x14001ae48` | 1,391 | 13,184 | `ghidra\wow64_helper\functions/0x14001ae48.c` |
| `0x140029fb0` | 1,375 | 10,003 | `ghidra\wow64_helper\functions/0x140029fb0.c` |
| `0x14002b900` | 1,344 | 24,619 | `ghidra\wow64_helper\functions/0x14002b900.c` |
| `0x1400014b0` | 1,331 | 11,819 | `ghidra\wow64_helper\functions/0x1400014b0.c` |

Most-called symbols in decompiled C: `SUB161` x253, `thunk_FUN_140021420` x237, `SUB321` x217, `_invoke_watson` x191, `FUN_140021420` x150, `CONCAT71` x135, `FUN_14002b900` x117, `FUN_1400167bc` x110, `FUN_1400128cc` x110, `LOCK` x70, `UNLOCK` x70, `FUN_1400164b4` x57, `block` x51, `operator` x50, `FUN_14002c090` x49, `FUN_140001a60` x48, `CONCAT44` x47, `FUN_1400019f0` x43, `FUN_140017338` x43, `GetLastError` x41, `strlen` x39, `FUN_140012228` x36, `FUN_140016400` x36, `FUN_140002400` x34, `__acrt_unlock` x34, `vmovntdq_avx` x30, `FUN_14000da00` x28, `FUN_14001223c` x25

Notable string literals found in decompiled functions:

- `(null)`
- `general`
- `MessageBoxW`
- `list too long`
- `0123456789ABCDEF`
- `api-ms-`
- `FlsAlloc`
- `FlsFree`
- `FlsGetValue`
- `FlsSetValue`
- `InitializeCriticalSectionEx`
- `AppPolicyGetProcessTerminationMethod`
- `AppPolicyGetWindowingModel`
- `LCMapStringEx`
- `LocaleNameToLCID`
- `SystemFunction036`
- `MessageBoxA`
- `GetActiveWindow`
- `GetLastActivePopup`
- `GetProcessWindowStation`
- `GetUserObjectInformationW`
- `FlsGetValue2`
- `ja-JP`
- `zh-CN`
- `ko-KR`
- `zh-TW`
- `CONOUT$`
- `bad array new length`

### 4.ceflauncher — `ceflauncher`

- functions: 570 in index, 506 C files, 50,024 bytes of address span, 1,731,528 bytes of C text
- size histogram (address span): 0-64:297, 64-256:164, 256-1024:43, 1024-4096:2, 4096-16384:0, 16384-inf:0

Largest functions:

| address | span | C bytes | source |
| --- | ---: | ---: | --- |
| `0x403d10` | 1,318 | 21,481 | `ghidra\ceflauncher\functions/0x403d10.c` |
| `0x409f80` | 1,052 | 9,103 | `ghidra\ceflauncher\functions/0x409f80.c` |
| `0x40aaf8` | 1,014 | 9,994 | `ghidra\ceflauncher\functions/0x40aaf8.c` |
| `0x402d48` | 929 | 11,114 | `ghidra\ceflauncher\functions/0x402d48.c` |
| `0x409590` | 905 | 7,059 | `ghidra\ceflauncher\functions/0x409590.c` |
| `0x40d3f0` | 808 | 7,892 | `ghidra\ceflauncher\functions/0x40d3f0.c` |
| `0x401cc5` | 793 | 5,792 | `ghidra\ceflauncher\functions/0x401cc5.c` |
| `0x40d750` | 784 | 6,524 | `ghidra\ceflauncher\functions/0x40d750.c` |
| `0x40bbb0` | 674 | 4,660 | `ghidra\ceflauncher\functions/0x40bbb0.c` |
| `0x406648` | 651 | 6,662 | `ghidra\ceflauncher\functions/0x406648.c` |
| `0x40c9be` | 613 | 5,456 | `ghidra\ceflauncher\functions/0x40c9be.c` |
| `0x40c4e0` | 538 | 5,403 | `ghidra\ceflauncher\functions/0x40c4e0.c` |
| `0x40b3e3` | 536 | 5,558 | `ghidra\ceflauncher\functions/0x40b3e3.c` |
| `0x4072db` | 519 | 6,410 | `ghidra\ceflauncher\functions/0x4072db.c` |

Most-called symbols in decompiled C: `FUN_00406220` x114, `FUN_004061a9` x56, `guard_check_icall` x47, `CONCAT31` x47, `___vcrt_getptd` x44, `LOCK` x41, `UNLOCK` x41, `CONCAT44` x39, `SUB321` x31, `GetLastError` x26, `FUN_004045f3` x24, `___acrt_unlock` x22, `___acrt_lock` x21, `block` x18, `FUN_0040586b` x18, `SUB161` x15, `_memset` x12, `FUN_00405ed1` x12, `FUN_004061c0` x11, `FUN_00407f96` x11, `swi` x10, `FUN_004080a0` x9, `FUN_00407681` x9, `FUN_0040773b` x9, `IsProcessorFeaturePresent` x8, `FUN_00403d10` x8, `CONCAT11` x8, `FUN_0040b850` x8

Notable string literals found in decompiled functions:

- `log10`
- `api-ms-`
- `FlsAlloc`
- `FlsFree`
- `FlsGetValue`
- `FlsSetValue`
- `InitializeCriticalSectionEx`
- `AreFileApisANSI`
- `LCMapStringEx`
- `LocaleNameToLCID`
- `AppPolicyGetProcessTerminationMethod`
- `FlsGetValue2`
- `bad function call`
- `Unknown exception`
- `bad exception`
- `mscoree.dll`
- `CorExitProcess`
- `en-US`
- `ja-JP`
- `zh-CN`
- `ko-KR`
- `zh-TW`
- `ext-ms-`
- `CONOUT$`

### 4.4b String -> function xrefs

`scripts/72-string-xrefs.py` maps landmark strings (log lines, error text, URLs) to the decompiled functions that reference them: `artifacts/xrefs/xrefs.md` + `xrefs.json`.

## mtasa
- `GTA:SA directory not found` -> `0x1000ab60`
- `GTA:SA executable not found` -> `0x1000ab60`
- `gta3.img not found` -> `0x1000ab60`
- `MTA root directory is empty` -> `0x1000ab60`
- `MTA subdirectory not found` -> `0x1000ab60`
- `Network library not found` -> `0x1000ab60`
- `Core library not found` -> `0x1000ab60`
- `Loading network library has failed` -> `0x1000ab60`
- `Network procedure` -> `0x1000ab60`
- `Loading core library has failed` -> `0x1000ab60`
- `Core procedure` -> `0x1000ab60`
- `Core initialization failed` -> `0x1000ab60`
- `Unable to determine MTA base path` -> `0x100046a0`
- `Unable to determine launcher executable` -> `0x1000ab60`
- `Detected CEF subprocess mode` -> `0x1000ab60`
- `Using MTA base path from CEF` -> `0x100046a0`
## launcher
- `Launcher Main` -> `0x40bc90`, `0x40bdc6`, `0x40bed0`, `0x40fe90`
- `loader_d.dll` -> `0x40fe90`
- `DoWinMain` -> `0x40bc90`, `0x40bdc6`
- `Invalid launch path` -> `0x40bed0`
- `MTA directory not found` -> `0x40bed0`
- `COM initialization failed` -> `0x40fe90`
- `Failed to load` -> `0x40fe90`
- `loader`: decompile not finished / no index yet
## core
- `Network is not ready` -> `0x1001d590`, `0x1001e790`
- `connect: Connecting to` -> `0x1001d590`
- `connect: could not connect` -> `0x1001d590`, `0x1001e790`
- `mta_client_firewall_probe` -> `0x10026090`
- `Direct3D9 hook applied` -> `0x10123090`
- `Crash averted stats` -> `0x1001f3c0`
- `client.dll` -> `0x1009fd90`, `0x100df690`, `0x100dfdc0`
## game_sa
- `Failed initialization game_sa` -> `0x10021530`, `0x100215b7`
- `Memory allocations failed` -> `0x10021530`
- `Blocking load fail` -> `0x1004c770`
- `MTA: San Andreas` -> `0x1002b910`, `0x10071140`
- `CTRL+C to copy` -> `0x1002b910`
- `url.dll` -> `0x1002a5c0`
- `Model no anim` -> `0x1004c770`
## multiplayer_sa
- `GTA:SA Path` -> `0x1000db60`
- `No frame for vehicle` -> `0x1000fe30`
- `Model info missing` -> `0x1000f1c0`, `0x10010170`
- `Corrupt model` -> `0x1000f1c0`, `0x10013d50`
- `No RwObject for model` -> `0x1000f320`, `0x1000f940`
- `Model not loaded` -> `0x1000f320`, `0x1000f940`
## xmll
- `Could not save temporary file` -> `0x10004140`
## cgui
- `Error loading fonts` -> `0x10048cc9`, `0x10048eea`
- `Error loading font` -> `0x10048cc9`, `0x10048eea`, `0x10049fe0`
- `CEGUI Exception` -> `0x1004decc`
- `CGUI_Impl::Cleanup` -> `0x10049a7c`, `0x10049abe`
## cefweb
- `CEF initialization skipped` -> `0x1000cd00`
- `IFEO redirect detected` -> `0x1000cd00`
- `CefInitialize failed` -> `0x1000e390`
- `Blocked page` -> `0x1000c560`
## client
- `transmits voice` -> `0x10010480`
- `shows the chatbox` -> `0x10010480`
- `player-map` -> `0x10010480`

### 4.5 String surface (`scripts/75-extract-strings.py` -> `artifacts/strings/`)

| module | size | machine | ASCII strings | UTF-16LE strings | notable |
| --- | ---: | --- | ---: | ---: | ---: |
| `MTA/libcef.dll` | 214,575,472 | i386 | 756,554 | 6,232 | 2,500 |
| `MTA/libGLESv2.dll` | 7,127,408 | i386 | 32,748 | 716 | 2,500 |
| `MTA/netc.dll` | 7,796,616 | i386 | 38,631 | 3,668 | 2,500 |
| `server/mods/deathmatch/deathmatch.dll` | 5,081,968 | i386 | 20,091 | 4,070 | 2,500 |
| `mods/deathmatch/client.dll` | 5,194,608 | i386 | 31,427 | 4,203 | 2,288 |
| `MTA/d3dcompiler_47.dll` | 4,109,368 | i386 | 13,904 | 664 | 2,017 |
| `server/mods/deathmatch/libcrypto-3.dll` | 4,771,704 | i386 | 28,116 | 590 | 1,915 |
| `MTA/core.dll` | 2,996,592 | i386 | 12,162 | 3,109 | 1,745 |
| `MTA/vulkan-1.dll` | 844,656 | i386 | 5,260 | 519 | 1,326 |
| `MTA/vk_swiftshader.dll` | 4,874,608 | i386 | 17,072 | 522 | 1,258 |
| `server/net.dll` | 2,106,736 | i386 | 25,566 | 772 | 1,242 |
| `MTA/d3dcompiler_43.dll` | 2,109,336 | i386 | 8,679 | 255 | 1,094 |
| `MTA/D3DCompiler_42.dll` | 1,974,616 | i386 | 9,137 | 228 | 1,044 |
| `MTA/cgui.dll` | 2,280,816 | i386 | 7,658 | 926 | 923 |
| `MTA/cefweb.dll` | 1,078,640 | i386 | 3,738 | 798 | 823 |
| `MTA/loader.dll` | 2,932,080 | i386 | 4,867 | 1,766 | 730 |
| `MTA/CEF/CEFLauncher_DLL.dll` | 858,992 | i386 | 3,232 | 596 | 672 |
| `MTA/D3DX9_42.dll` | 1,892,184 | i386 | 4,747 | 69 | 607 |
| `server/mods/deathmatch/libssl-3.dll` | 1,528,696 | i386 | 7,353 | 507 | 531 |
| `server/mods/deathmatch/libmysql.dll` | 7,504,248 | i386 | 12,326 | 1,484 | 506 |
| `MTA/chrome_elf.dll` | 1,250,672 | i386 | 4,002 | 682 | 297 |
| `MTA/game_sa.dll` | 1,107,824 | i386 | 5,201 | 857 | 239 |
| `mods/deathmatch/pcre3.dll` | 336,752 | i386 | 1,627 | 441 | 167 |
| `server/mods/deathmatch/pcre3.dll` | 336,752 | i386 | 1,627 | 441 | 167 |
| `MTA/multiplayer_sa.dll` | 439,664 | i386 | 1,638 | 672 | 163 |
| `server/mods/deathmatch/lua5.1.dll` | 443,248 | i386 | 1,807 | 413 | 131 |
| `server/core.dll` | 319,344 | i386 | 1,331 | 634 | 129 |
| `Multi Theft Auto.exe` | 685,936 | i386 | 2,185 | 738 | 122 |
| `MTA/mtasa.dll` | 287,600 | i386 | 1,095 | 542 | 105 |
| `MTA/libEGL.dll` | 423,280 | i386 | 1,678 | 516 | 100 |
| `MTA/xmll.dll` | 341,872 | i386 | 1,274 | 636 | 96 |
| `server/xmll.dll` | 341,872 | i386 | 1,274 | 636 | 96 |
| `MTA/libwow64.dll` | 419,696 | x64 | 2,044 | 413 | 93 |
| `server/MTA Server.exe` | 344,432 | i386 | 1,352 | 521 | 83 |
| `MTA/wow64_helper.exe` | 285,552 | x64 | 1,438 | 405 | 81 |
| `server/mods/deathmatch/dbconmy.dll` | 211,312 | i386 | 882 | 462 | 66 |
| `MTA/pthread.dll` | 135,024 | i386 | 744 | 391 | 49 |
| `server/pthread.dll` | 135,024 | i386 | 744 | 391 | 49 |
| `MTA/tags.dll` | 41,336 | i386 | 466 | 8 | 36 |
| `MTA/bass.dll` | 143,648 | i386 | 934 | 16 | 33 |
| `MTA/bass_aac.dll` | 266,104 | i386 | 1,238 | 39 | 30 |
| `MTA/bassmidi.dll` | 73,600 | i386 | 525 | 15 | 30 |
| `MTA/CEF/CEFLauncher.exe` | 102,768 | i386 | 550 | 388 | 30 |
| `MTA/bass_fx.dll` | 79,736 | i386 | 444 | 13 | 29 |
| `MTA/basswma.dll` | 26,016 | i386 | 219 | 14 | 28 |
| `MTA/bass_ac3.dll` | 39,288 | i386 | 209 | 13 | 27 |
| `MTA/bassflac.dll` | 39,296 | i386 | 309 | 14 | 25 |
| `MTA/bassmix.dll` | 33,440 | i386 | 263 | 14 | 25 |
| `MTA/bassopus.dll` | 79,296 | i386 | 558 | 14 | 25 |
| `Uninstall.exe` | 476,993 | i386 | 2,062 | 51 | 25 |
| `MTA/xinput1_3.dll` | 46,512 | i386 | 262 | 27 | 23 |
| `MTA/xinput1_3_mta.dll` | 46,512 | i386 | 262 | 27 | 23 |
| `MTA/basswebm.dll` | 33,424 | i386 | 228 | 13 | 22 |
| `MTA/XInput9_1_0_mta.dll` | 19,832 | i386 | 196 | 25 | 21 |

Landmark strings per module (filtered to messages/paths/URLs):

**`Multi Theft Auto.exe`**

- `loader.dll`
- `Launcher Main: DoWinMain function not found`
- `Launcher Main: Invalid launch path: '{}'`
- `Launcher Main: MTA directory not found from: '{}'`
- `Launcher Main: COM initialization failed (hr=0x{:08X})`
- `Launcher Main: Launch: '%s', MTA: '%s'`
- `Launcher Main: Failed to load: '{}'`
- `Launcher Main: Build the 'Loader' project to create loader_d.dll`
- `loader-dll-missing`
- `loader-dll-not-loadable`
- `gta_sa.exe`
- `MTA San Andreas All`
- `MTA: San Andreas %s   (CTRL+C to copy)`
- `MTA: San Andreas`
- `mta-version-ext`
- `GetLibMtaVersion`

**`MTA/loader.dll`**

- `WER Crash Info (Fail-Fast Exception)`
- `_CheckForWerCrash: Starting WER crash detection`
- `_CheckForWerCrash: Already handled a WER crash this session, skipping`
- `_CheckForWerCrash: No recent WER crash found (neither ReportArchive nor direct dump)`
- `WER crash dump queued for upload: %s`
- `Loader - Failed to resolve EnableAllHandlersAfterInitialization export`
- `D3DStuff - Direct3DCreate9 failed`
- `D3DStuff -------------------------`
- `D3DStuff - Direct3DCreate9: 0x%08x`
- `D3DStuff - %d Adapters`
- `D3DStuff %d Failed GetAdapterIdentifier(%x) GetAdapterDisplayMode(%x) GetDeviceCaps(%x) `
- `D3DStuff %d - Detected Optimus Combo`
- `D3DStuff %d - Detected nvd3d9wrap`
- `D3DStuff %d Identifier - %s`
- `D3DStuff %d DisplayMode - %s`
- `D3DStuff %d  hMonitor:0x%08x  ModeCount:%d`
- `D3DStuff %d Caps9 - %s `
- `[7207] Loader - About to call LaunchGameSafely, cmdLine='%s'`
- `Loader - HandleNotUsedMainMenu`
- `Loader - HandleNotUsedMainMenu - Already Borderless window`
- `Loader - HandleNotUsedMainMenu - User change to Borderless window`
- `Loader - HandleNotUsedMainMenu - User said no`
- `Loader - HandleNotUsedMainMenu - Mode not fullscreen standard`
- `Loader - HandleNotUsedMainMenu - Set Borderless window`
- `[7206] Loader - LaunchGame entry, cmdLine='%s'`
- `[7200] Loader - Debugger flag check: value='%s' useDebugger=%d`

**`MTA/mtasa.dll`**

- `Using MTA base path from CEF command-line switch: %S`
- `ERROR: Unable to determine MTA base path`
- `GTA:SA directory not found (%d): %s`
- `GTA:SA executable not found (%d): %s`
- `Detected CEF subprocess mode - skipping process name validation`
- `Network library not found (%d): %s`
- `Core library not found (%d): %s`
- `Loading network library has failed (%d): %s`
- `Network procedure 'CheckService' not found`
- `Loading core library has failed (%d): %s`
- `Core procedure 'InitializeCore' not found`
- `Core initialization failed (%d)`

**`MTA/core.dll`**

- `single_download`
- `update_build_type`
- `ask_before_disconnect`
- `connect: Network is not ready, please wait a moment`
- `connect: Syntax is 'connect <host> [<port> <nick> <pass>]'`
- `connect: Bad port number`
- `connect: Connecting to %s:%u...`
- `connect: could not connect to %s:%u!`
- `connect: Failed to unload current mod`
- `reloadnews: can't do this whilst connected to server`
- `reconnect: Network is not ready, please wait a moment`
- `reconnect: Bad port number`
- `reconnect: Reconnecting to %s:%u...`
- `reconnect: could not connect to %s:%u!`
- `reconnect: Failed to unload current mod`
- `Connecting failed. Invalid nick provided!`
- `Connecting failed. Invalid host provided!`
- `Connecting to %s at port %u failed!`
- `Connecting to %s:%u ...`
- `Reconnecting to %s:%u ...`
- `CONNECTING`
- `connect-timed-out`
- `Connection timed out`
- `Disconnected: unknown protocol error`
- `Disconnected: disconnected remotely`
- `Disconnected: connection lost remotely`

**`MTA/game_sa.dll`**

- `iostream stream error`
- `sparsehash: FATAL ERROR: failed to reallocate %lu elements for ptr %p`
- `gta_sa.exe`
- `MTA: San Andreas %s   (CTRL+C to copy)`
- `MTA: San Andreas`
- `Failed initialization game_sa`
- `Memory allocations failed`
- `pD3DRaster->texture->LockRect failed`
- `ResizeTextureData failed`
- `RwStreamOpen failed`
- `rwD3D9NativeTextureRead failed`
- `executable format error`
- `protocol error`
- `unknown error`
- `GetLastError`
- `SetLastError`
- `.?AVruntime_error@std@@`
- `.?AVsystem_error@std@@`
- `.?AV_System_error@std@@`
- `.?AVlogic_error@std@@`
- `.?AVlength_error@std@@`
- `.?AVerror_category@std@@`
- `.?AV_Iostream_error_category2@std@@`
- `.?AV_Generic_error_category@std@@`

**`MTA/cefweb.dll`**

- `C:\BuildAgent\work\efe6bcffc811af33\vendor\cef3\cef\include\base\cef_scoped_refptr.h`
- `allow-browser-signin`
- `browser_enable_gpu`
- `CEF initialization skipped - Unable to determine MTA base directory`
- `CEFLauncher.exe`
- `WARNING: Running as Administrator - browser features may be limited`
- `CEF initialization skipped - CEFLauncher not found: %s`
- `CEF initialization skipped - locales directory not found: %s`
- `cefdebug.txt`
- `CEF init refused: IFEO redirect detected on CEFLauncher.exe (status=%d view=%ls value=%ls)`
- `CefInitialize threw exception - CEF features will be disabled`
- `CefInitialize failed - CEF features will be disabled`
- `WARNING: Browser event queue size limit reached (%d), dropping oldest events`
- `C:\BuildAgent\work\efe6bcffc811af33\Client\cefweb\CWebCore.cpp`
- `[BROWSER] Blocked page: %s`
- `browser_remote_websites`
- `browser_remote_javascript`
- `https://cef.multitheftauto.com/get.php`
- `mta/cef/browserdata.xml`
- `browserdata`
- `CEF Dev Tools (MTA:SA)`
- `OnResourceBlocked`
- `[BROWSER] Console: %s (%s)`
- `C:\BuildAgent\work\efe6bcffc811af33\vendor\cef3\cef\libcef_dll\ctocpp\stream_reader_ctocpp.cc`
- `C:\BuildAgent\work\efe6bcffc811af33\vendor\cef3\cef\libcef_dll\ctocpp\ctocpp_ref_counted.h`
- `API hashes for libcef and libcef_dll_wrapper do not match.`

**`MTA/netc.dll`**

- `url.dll,FileProtocolHandler `
- `DL SendPacketHook`
- `CNetDLL::SendPacket`
- `CNetDLL::DisconnectWithReason`
- `CNetDLL::UpdateDisconnectWithReason`
- `netc!SendPacket`
- `netc!DisconnectWithReason`
- `netc!UpdateDisconnectWithReason`
- `closesocket`
- `Error downloading requested files.`
- `%s Failed to add download to the multi handle.`
- `%s Failed to initialize download.`
- `[HTTPDownload] %s Invalid file descriptors. [cfds:%d]`
- `[HTTPDownload] %s Invalid maximum file descriptors. [mfd:%d]`
- `%s Socket error.`
- `ERROR_INVALID_WINDOW_HANDLE`
- `ERROR_INVALID_MENU_HANDLE`
- `ERROR_INVALID_CURSOR_HANDLE`
- `ERROR_INVALID_ACCEL_HANDLE`
- `ERROR_INVALID_HOOK_HANDLE`
- `ERROR_INVALID_DWP_HANDLE`
- `ERROR_INVALID_ICON_HANDLE`
- `ERROR_INVALID_KEYBOARD_HANDLE`
- `ERROR_INVALID_MONITOR_HANDLE`
- `ERROR_INVALID_HANDLE_STATE`
- `RPC_X_SS_CANNOT_GET_CALL_HANDLE`

**`MTA/cgui.dll`**

- `Index was out of range for CEGUI::String object`
- `cgui\images\info.png`
- `cgui\images\question.png`
- `cgui\images\warning.png`
- `cgui\images\error.png`
- `Index is out of range for CEGUI::String`
- `Index is out of range for this CEGUI::String`
- `cgui/unifont.ttf`
- `Error loading fonts!`
- `cgui/saheader.ttf`
- `cgui/sagothic.ttf`
- `cgui/sans.ttf`
- `CEGUI Exception`
- `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts`
- `Error loading font!`
- `CGUI_Impl::Cleanup() failed with unknown exception`
- `Resulting CEGUI::String would be too big`
- `Property to get/set the font for the Window.  Value is the name of the font to use (must be loaded already).`
- `Property to get/set the mouse cursor image for the Window.  Value should be "set:<imageset name> image:<image name>".`
- `CEGUI::WindowManager singleton created`
- `CEGUI::WindowManager singleton destroyed`
- `Font::createFontGlyphSet - Failed to load glyph for codepoint: `
- `Font::drawGlyphToBuffer - The glyph could not be drawn because the bitmap dimensions are unsupported.`
- `Font::drawGlyphToBuffer - The glyph could not be drawn because the pixel mode is unsupported.`
- `Font::constructor_impl - An error occurred while trying to create a FreeType face from source font '`
- `Font::load - Filename supplied for Font loading must be valid`

**`mods/deathmatch/client.dll`**

- `/resources/`
- `/resource-cache/unzipped/`
- `disconnect from the game`
- `disconnect`
- `outputs info about the current server`
- `Server Voice Chat Quality [%i];  Sample Rate: [%iHz]; Bitrate [%ibps]`
- `Game - COMMAND_Disconnect`
- `voiceptt: This server does not have voice enabled`
- `CClientCamera`
- `onClientElementColShapeHit`
- `onClientElementColShapeLeave`
- `sparsehash: FATAL ERROR: failed to reallocate %lu elements for ptr %p`
- `onClientElementDataChange`
- `onClientElementDimensionChange`
- `onClientElementInteriorChange`
- `CClientGUIElement`
- `Not connected; please use Quick Connect or the 'connect' command to connect to a server.`
- `Could not start the local server. See console for details.`
- `Starting local server ...`
- `Local Server`
- `Connecting to local server...`
- `Error connecting to server.`
- `Connecting to local server timed out. See console for details.`
- `Connection with the server was lost`
- `Disconnected: unknown protocol error`
- `Disconnected: disconnected remotely`


## 5. Appendices

### A. Every PE file in `target\MTA` (54)

| path | size | machine | dll | EP RVA | image base | link | imports | exports |
| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: |
| `mods/deathmatch/client.dll` | 5,194,608 | i386 | True | 0x350210 | 0x10000000 | 14.44 | 12 | 326 |
| `mods/deathmatch/pcre3.dll` | 336,752 | i386 | True | 0x227c3 | 0x10000000 | 14.44 | 1 | 214 |
| `MTA/bass.dll` | 143,648 | i386 | True | 0x4d004 | 0x10000000 | 10.0 | 7 | 110 |
| `MTA/bass_aac.dll` | 266,104 | i386 | True | 0x21fa5 | 0x10000000 | 10.0 | 4 | 6 |
| `MTA/bass_ac3.dll` | 39,288 | i386 | True | 0x5508 | 0x10000000 | 10.0 | 4 | 4 |
| `MTA/bass_fx.dll` | 79,736 | i386 | True | 0xe2d8 | 0x10000000 | 10.0 | 4 | 17 |
| `MTA/bassflac.dll` | 39,296 | i386 | True | 0x10004 | 0x10000000 | 10.0 | 4 | 4 |
| `MTA/bassmidi.dll` | 73,600 | i386 | True | 0x83004 | 0x10000000 | 10.0 | 5 | 41 |
| `MTA/bassmix.dll` | 33,440 | i386 | True | 0xd004 | 0x10000000 | 10.0 | 5 | 30 |
| `MTA/bassopus.dll` | 79,296 | i386 | True | 0x1e004 | 0x10000000 | 10.0 | 4 | 6 |
| `MTA/basswebm.dll` | 33,424 | i386 | True | 0xc004 | 0x10000000 | 10.0 | 4 | 4 |
| `MTA/basswma.dll` | 26,016 | i386 | True | 0xa004 | 0x10000000 | 10.0 | 5 | 19 |
| `MTA/CEF/CEFLauncher.exe` | 102,768 | i386 | False | 0x1580 | 0x400000 | 14.44 | 2 | 0 |
| `MTA/CEF/CEFLauncher_DLL.dll` | 858,992 | i386 | True | 0x761bd | 0x10000000 | 14.44 | 3 | 2 |
| `MTA/cefweb.dll` | 1,078,640 | i386 | True | 0x9ab12 | 0x10000000 | 14.44 | 7 | 2 |
| `MTA/cgui.dll` | 2,280,816 | i386 | True | 0xf1f52 | 0x10000000 | 14.44 | 6 | 2 |
| `MTA/chrome_elf.dll` | 1,250,672 | i386 | True | 0x86870 | 0x1c20000 | 14.0 | 2 | 29 |
| `MTA/core.dll` | 2,996,592 | i386 | True | 0x1ef162 | 0x10000000 | 14.44 | 20 | 23 |
| `MTA/D3DCompiler_42.dll` | 1,974,616 | i386 | True | 0x1cd0fb | 0x10000000 | 9.0 | 3 | 13 |
| `MTA/d3dcompiler_43.dll` | 2,109,336 | i386 | True | 0x1ec09b | 0x10000000 | 10.0 | 3 | 17 |
| `MTA/d3dcompiler_47.dll` | 4,109,368 | i386 | True | 0x2bade0 | 0x10000000 | 14.38 | 32 | 29 |
| `MTA/D3DX9_42.dll` | 1,892,184 | i386 | True | 0x1a5e96 | 0x10000000 | 9.0 | 4 | 329 |
| `MTA/game_sa.dll` | 1,107,824 | i386 | True | 0x90e86 | 0x10000000 | 14.44 | 5 | 2 |
| `MTA/libcef.dll` | 214,575,472 | i386 | True | 0x3845430 | 0x10000000 | 14.0 | 13 | 245 |
| `MTA/libEGL.dll` | 423,280 | i386 | True | 0xf630 | 0x10000000 | 14.0 | 1 | 115 |
| `MTA/libGLESv2.dll` | 7,127,408 | i386 | True | 0x3fb470 | 0x10000000 | 14.0 | 4 | 1924 |
| `MTA/libwow64.dll` | 419,696 | x64 | True | 0x29fa8 | 0x180000000 | 14.44 | 8 | 2 |
| `MTA/loader.dll` | 2,932,080 | i386 | True | 0xd85f7 | 0x10000000 | 14.44 | 14 | 2 |
| `MTA/mtasa.dll` | 287,600 | i386 | True | 0x154eb | 0x10000000 | 14.44 | 5 | 5 |
| `MTA/multiplayer_sa.dll` | 439,664 | i386 | True | 0x33102 | 0x10000000 | 14.44 | 7 | 2 |
| `MTA/netc.dll` | 7,796,616 | i386 | True | 0x3a3765 | 0x10000000 | 14.44 | 15 | 21 |
| `MTA/pthread.dll` | 135,024 | i386 | True | 0x6491 | 0x10000000 | 14.44 | 1 | 120 |
| `MTA/tags.dll` | 41,336 | i386 | True | 0x4357 | 0x10000000 | 10.0 | 4 | 5 |
| `MTA/vk_swiftshader.dll` | 4,874,608 | i386 | True | 0x341590 | 0x10000000 | 14.0 | 3 | 239 |
| `MTA/vulkan-1.dll` | 844,656 | i386 | True | 0x49c90 | 0x10000000 | 14.0 | 3 | 265 |
| `MTA/wow64_helper.exe` | 285,552 | x64 | False | 0x107a0 | 0x140000000 | 14.44 | 4 | 1 |
| `MTA/xinput1_3.dll` | 46,512 | i386 | True | 0x78a7 | 0x10000000 | 10.0 | 4 | 12 |
| `MTA/xinput1_3_mta.dll` | 46,512 | i386 | True | 0x78a7 | 0x10000000 | 10.0 | 4 | 12 |
| `MTA/XInput9_1_0_mta.dll` | 19,832 | i386 | True | 0x18e0 | 0x10000000 | 14.38 | 2 | 5 |
| `MTA/xmll.dll` | 341,872 | i386 | True | 0x1622d | 0x10000000 | 14.44 | 2 | 3 |
| `Multi Theft Auto.exe` | 685,936 | i386 | False | 0x21c0c | 0x400000 | 14.44 | 6 | 1 |
| `server/core.dll` | 319,344 | i386 | True | 0x12838 | 0x10000000 | 14.44 | 4 | 3 |
| `server/mods/deathmatch/dbconmy.dll` | 211,312 | i386 | True | 0x879d | 0x10000000 | 14.44 | 3 | 2 |
| `server/mods/deathmatch/deathmatch.dll` | 5,081,968 | i386 | True | 0x3653be | 0x10000000 | 14.44 | 8 | 3 |
| `server/mods/deathmatch/libcrypto-3.dll` | 4,771,704 | i386 | True | 0xc86f | 0x10000000 | 14.44 | 5 | 5682 |
| `server/mods/deathmatch/libmysql.dll` | 7,504,248 | i386 | True | 0x1416 | 0x10000000 | 14.44 | 7 | 137 |
| `server/mods/deathmatch/libssl-3.dll` | 1,528,696 | i386 | True | 0x5da3 | 0x10000000 | 14.44 | 3 | 584 |
| `server/mods/deathmatch/lua5.1.dll` | 443,248 | i386 | True | 0x1de1f | 0x10000000 | 14.44 | 1 | 135 |
| `server/mods/deathmatch/pcre3.dll` | 336,752 | i386 | True | 0x227c3 | 0x10000000 | 14.44 | 1 | 214 |
| `server/MTA Server.exe` | 344,432 | i386 | False | 0x58bd | 0x400000 | 14.44 | 3 | 1 |
| `server/net.dll` | 2,106,736 | i386 | True | 0xc3d30 | 0x10000000 | 14.44 | 8 | 5 |
| `server/pthread.dll` | 135,024 | i386 | True | 0x6491 | 0x10000000 | 14.44 | 1 | 120 |
| `server/xmll.dll` | 341,872 | i386 | True | 0x1622d | 0x10000000 | 14.44 | 2 | 3 |
| `Uninstall.exe` | 476,993 | i386 | False | 0x369f | 0x400000 | 6.0 | 7 | 0 |

### B. Every distinct file opened in trace `launch01` (1374)

| first seen | opens | area | process(es) | path |
| --- | ---: | --- | --- | --- |
| 08:43:21.933 | 408 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\svchost.exe` |
| 08:43:21.166 | 272 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\logfile.txt` |
| 08:43:21.186 | 220 | other | Multi Theft Auto.exe, gta_sa.exe | `C:\` |
| 08:43:21.933 | 160 | Windows | Multi Theft Auto.exe | `C:\Windows\` |
| 08:43:21.933 | 148 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\` |
| 08:43:21.995 | 136 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\svchost.exe.mui` |
| 08:43:21.947 | 120 | Program Files | Multi Theft Auto.exe | `C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe` |
| 08:43:21.947 | 108 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\conhost.exe` |
| 08:43:21.019 | 80 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\ProgramData\MTA San Andreas All\1.6\report.log` |
| 08:43:21.391 | 57 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe` |
| 08:43:21.944 | 48 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\RuntimeBroker.exe` |
| 08:43:21.949 | 48 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.local\nodejs\node.exe` |
| 08:43:21.019 | 46 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\ProgramData\MTA San Andreas All\1.6` |
| 08:43:21.947 | 40 | Program Files | Multi Theft Auto.exe | `C:\Program Files\BraveSoftware\Brave-Browser\Application\` |
| 08:43:21.209 | 36 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All` |
| 08:43:21.950 | 36 | Program Files | Multi Theft Auto.exe | `C:\Program Files (x86)\Microsoft\EdgeWebView\Application\159.0.4402.78\msedgewebview2.exe` |
| 08:43:22.048 | 36 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\conhost.exe` |
| 08:43:30.525 | 28 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\d3d10warp.dll` |
| 08:43:21.066 | 25 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\Common\data\cache\35DCA62E` |
| 08:43:21.932 | 24 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\winlogon.exe` |
| 08:43:21.933 | 24 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\dwm.exe` |
| 08:43:21.943 | 24 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\taskhostw.exe` |
| 08:43:21.950 | 24 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Downloads\openhop.exe` |
| 08:43:21.019 | 22 | other | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\ProgramData` |
| 08:43:21.023 | 22 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe` |
| 08:43:33.649 | 20 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All:674b7bce` |
| 08:43:21.047 | 18 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` |
| 08:43:21.859 | 18 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll` |
| 08:43:21.932 | 18 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\csrss.exe` |
| 08:43:21.933 | 18 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\fontdrvhost.exe` |
| 08:43:21.940 | 18 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wbem\WmiPrvSE.exe` |
| 08:43:22.048 | 18 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\conhost.exe.DLL` |
| 08:43:22.048 | 18 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\conhost.exe.mui` |
| 08:43:22.049 | 18 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\conhost.exe.mui` |
| 08:43:22.098 | 18 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\` |
| 08:43:29.924 | 18 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\game_sa.dll` |
| 08:43:30.910 | 18 | GTA user files | gta_sa.exe | `C:\Users\Administrator\Documents\GTA San Andreas User Files` |
| 08:43:31.141 | 18 | Device | gta_sa.exe, wow64_helper.exe | `\Device\Harddisk0\DR0` |
| 08:43:21.219 | 16 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\mtasa.dll` |
| 08:43:21.949 | 16 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.local\` |
| 08:43:21.949 | 16 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.local\nodejs\` |
| 08:43:21.953 | 16 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe` |
| 08:43:22.039 | 16 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\RuntimeBroker.exe` |
| 08:43:22.098 | 16 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas` |
| 08:43:31.250 | 16 | other | gta_sa.exe | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All` |
| 08:43:31.250 | 16 | other | gta_sa.exe | `C:\Users\All Users\Application Data\MTA San Andreas All` |
| 08:43:31.250 | 16 | other | gta_sa.exe | `C:\ProgramData\Application Data\MTA San Andreas All` |
| 08:43:21.209 | 14 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas` |
| 08:43:21.097 | 13 | other | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\X86\MpOav.dll` |
| 08:43:29.905 | 13 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui.dll` |
| 08:43:29.958 | 13 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\multiplayer_sa.dll` |
| 08:43:29.989 | 13 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xmll.dll` |
| 08:43:30.497 | 13 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\client.dll` |
| 08:43:30.511 | 13 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\pcre3.dll` |
| 08:43:30.696 | 13 | Windows | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\Windows\AppPatch\sysmain.sdb` |
| 08:43:21.217 | 12 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisFile.dll` |
| 08:43:21.932 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\lsass.exe` |
| 08:43:21.933 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\LogonUI.exe` |
| 08:43:21.937 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\spoolsv.exe` |
| 08:43:21.939 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wlms\wlms.exe` |
| 08:43:21.940 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\dllhost.exe` |
| 08:43:21.941 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\msdtc.exe` |
| 08:43:21.942 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\rdpclip.exe` |
| 08:43:21.943 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sihost.exe` |
| 08:43:21.946 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ApplicationFrameHost.exe` |
| 08:43:21.949 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\WUDFHost.exe` |
| 08:43:21.990 | 12 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\csrss.exe` |
| 08:43:21.014 | 11 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\kernel.appcore.dll` |
| 08:43:22.071 | 11 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\XInput9_1_0_mta.dll` |
| 08:43:21.029 | 10 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\netc.dll` |
| 08:43:21.063 | 10 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\ntdll.dll` |
| 08:43:21.945 | 10 | other | Multi Theft Auto.exe | `C:\Users\Administrator\` |
| 08:43:29.979 | 10 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll` |
| 08:43:33.649 | 10 | GTA user files | gta_sa.exe | `C:\Users\Administrator\Documents\GTA San Andreas User Files:674b7bce` |
| 08:43:33.649 | 10 | other | gta_sa.exe | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:33.649 | 10 | other | gta_sa.exe | `C:\Users\All Users\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:33.649 | 10 | other | gta_sa.exe | `C:\ProgramData\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:21.014 | 9 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\uxtheme.dll` |
| 08:43:21.031 | 9 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\WININET.dll` |
| 08:43:21.031 | 9 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\IPHLPAPI.DLL` |
| 08:43:21.087 | 9 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\wbem\wbemprox.dll` |
| 08:43:21.092 | 9 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\wbem\wbemsvc.dll` |
| 08:43:21.094 | 9 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\wbem\fastprox.dll` |
| 08:43:21.166 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\core.dll` |
| 08:43:22.070 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DCompiler_42.dll` |
| 08:43:22.070 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3dcompiler_43.dll` |
| 08:43:22.070 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3dcompiler_47.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassflac.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassmix.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\basswebm.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassmidi.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassopus.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\basswma.dll` |
| 08:43:22.071 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3_mta.dll` |
| 08:43:29.940 | 9 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\loader.dll` |
| 08:43:29.997 | 9 | MTA install | Multi Theft Auto.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wow64_helper.exe` |
| 08:43:31.135 | 9 | User AppData | gta_sa.exe | `C:\Users\Administrator\AppData\Roaming` |
| 08:43:21.031 | 8 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\pthread.dll` |
| 08:43:21.065 | 8 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\Common\data\cache` |
| 08:43:21.939 | 8 | other | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows Defender\` |
| 08:43:21.950 | 8 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Downloads\` |
| 08:43:21.992 | 8 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\winlogon.exe` |
| 08:43:21.998 | 8 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\dwm.exe` |
| 08:43:22.036 | 8 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\taskhostw.exe` |
| 08:43:22.039 | 8 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\RuntimeBroker.exe.DLL` |
| 08:43:29.896 | 8 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cefweb.dll` |
| 08:43:29.933 | 8 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libwow64.dll` |
| 08:43:30.482 | 8 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\CEFLauncher.exe` |
| 08:43:30.489 | 8 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\CEFLauncher_DLL.dll` |
| 08:43:30.559 | 8 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\cfgmgr32.dll` |
| 08:43:31.250 | 8 | other | gta_sa.exe | `C:\Documents and Settings\All Users\Application Data` |
| 08:43:31.250 | 8 | other | gta_sa.exe | `C:\Users\All Users\Application Data` |
| 08:43:31.250 | 8 | other | gta_sa.exe | `C:\ProgramData\Application Data` |
| 08:43:21.004 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows` |
| 08:43:21.009 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\WINMM.dll` |
| 08:43:21.010 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\IMM32.DLL` |
| 08:43:21.013 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\CRYPTBASE.DLL` |
| 08:43:21.016 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\windows.storage.dll` |
| 08:43:21.019 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\profapi.dll` |
| 08:43:21.021 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\d3d9.dll` |
| 08:43:21.021 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\dbghelp.dll` |
| 08:43:21.021 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\dwmapi.dll` |
| 08:43:21.024 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\MSASN1.dll` |
| 08:43:21.031 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\bcrypt.dll` |
| 08:43:21.087 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\wbemcomn.dll` |
| 08:43:21.096 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\amsi.dll` |
| 08:43:21.096 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\USERENV.dll` |
| 08:43:21.171 | 7 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.pot` |
| 08:43:21.191 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\CoreMessaging.dll` |
| 08:43:21.210 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\ntmarta.dll` |
| 08:43:21.212 | 7 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll` |
| 08:43:21.213 | 7 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll` |
| 08:43:21.219 | 7 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll` |
| 08:43:22.070 | 7 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DX9_42.dll` |
| 08:43:29.867 | 7 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\rsaenh.dll` |
| 08:43:21.097 | 6 | Windows | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\Windows\TEMP` |
| 08:43:21.171 | 6 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\` |
| 08:43:21.180 | 6 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\testdir\testfile.txt` |
| 08:43:21.182 | 6 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\Common\testdir\testfile.txt` |
| 08:43:21.183 | 6 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\writetest.txt` |
| 08:43:21.187 | 6 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\american.gxt` |
| 08:43:21.187 | 6 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\american.gxt` |
| 08:43:21.932 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\smss.exe` |
| 08:43:21.932 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wininit.exe` |
| 08:43:21.932 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\services.exe` |
| 08:43:21.938 | 6 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Spice Agent\vdservice.exe` |
| 08:43:21.939 | 6 | other | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\MpDefenderCoreService.exe` |
| 08:43:21.939 | 6 | other | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\MsMpEng.exe` |
| 08:43:21.939 | 6 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Cloudflare\Cloudflare WARP\warp-svc.exe` |
| 08:43:21.940 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wbem\` |
| 08:43:21.940 | 6 | other | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\DefenderAiPlatformHost.exe` |
| 08:43:21.941 | 6 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Spice Agent\vdagent.exe` |
| 08:43:21.942 | 6 | other | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\DefenderSessionHelper.exe` |
| 08:43:21.943 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\explorer.exe` |
| 08:43:21.944 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ctfmon.exe` |
| 08:43:21.944 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SystemApps\Microsoft.Windows.Search_cw5n1h2txyewy\SearchApp.exe` |
| 08:43:21.944 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SystemApps\MicrosoftWindows.Client.CBS_cw5n1h2txyewy\TextInputHost.exe` |
| 08:43:21.945 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SystemApps\ShellExperienceHost_cw5n1h2txyewy\ShellExperienceHost.exe` |
| 08:43:21.945 | 6 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\` |
| 08:43:21.946 | 6 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\SPY\Mem Reduct\memreduct.exe` |
| 08:43:21.946 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\SecurityHealthService.exe` |
| 08:43:21.947 | 6 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Cloudflare\Cloudflare WARP\Cloudflare WARP.exe` |
| 08:43:21.947 | 6 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Roaming\rune-opencode.stable\cli\2.6.6-x64-f91d737a6ff1\opencode-cli.exe` |
| 08:43:21.949 | 6 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\ai.opencode.desktop\opencode-desktop.exe` |
| 08:43:21.951 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sppsvc.exe` |
| 08:43:21.990 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\csrss.exe.DLL` |
| 08:43:21.990 | 6 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\csrss.exe.mui` |
| 08:43:30.805 | 6 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\xmll.dll` |
| 08:43:30.918 | 6 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\dxgi.dll` |
| 08:43:30.921 | 6 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DCIMAN32.dll` |
| 08:43:30.926 | 6 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d10warp.dll` |
| 08:43:30.926 | 6 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3d10warp.dll` |
| 08:43:33.649 | 6 | other | gta_sa.exe | `C:\ProgramData:674b7bce` |
| 08:43:34.903 | 6 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\game_sa.dll` |
| 08:43:34.918 | 6 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\multiplayer_sa.dll` |
| 08:43:34.935 | 6 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\cgui.dll` |
| 08:43:36.895 | 6 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\refresh.png` |
| 08:43:36.991 | 6 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\search-servers.png` |
| 08:43:21.016 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta` |
| 08:43:21.020 | 5 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\loader.dll` |
| 08:43:21.164 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\wer.dll` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.pot` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.pot` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.pot` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.pot` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.pot` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.pot` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.pot` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.po` |
| 08:43:21.171 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.po` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.pot` |
| 08:43:21.172 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\srp\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.pot` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.po` |
| 08:43:21.173 | 5 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.pot` |
| 08:43:21.209 | 5 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\eax.dll` |
| 08:43:21.307 | 5 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\AppData\Local\Temp\2\EpR9QtHxC0S1NQMVdViLLcUkLUoXHxpY` |
| 08:43:21.382 | 5 | other | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\` |
| 08:43:21.429 | 5 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\AppData\Local\Temp\2\B7hEte3QfQNvHfhYJWGgXznEbBweof6A` |
| 08:43:21.977 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\OLEAUT32.dll` |
| 08:43:22.070 | 5 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\d3d9.dll` |
| 08:43:22.071 | 5 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass_ac3.dll` |
| 08:43:22.071 | 5 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass_aac.dll` |
| 08:43:22.071 | 5 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass_fx.dll` |
| 08:43:22.071 | 5 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\tags.dll` |
| 08:43:22.102 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\TextShaping.dll` |
| 08:43:29.867 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\CRYPTSP.dll` |
| 08:43:29.886 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\gpapi.dll` |
| 08:43:30.525 | 5 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\d3d10warp.dll` |
| 08:43:30.525 | 5 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3d10warp.dll` |
| 08:43:30.533 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\directxdatabasehelper.dll` |
| 08:43:30.576 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\PROPSYS.dll` |
| 08:43:30.831 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\inputhost.dll` |
| 08:43:30.930 | 5 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\dxcore.dll` |
| 08:43:30.956 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\MMDevApi.dll` |
| 08:43:31.235 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\napinsp.dll` |
| 08:43:31.237 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\mswsock.dll` |
| 08:43:31.238 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\winrnr.dll` |
| 08:43:31.240 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\nlansp_c.dll` |
| 08:43:31.243 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\wshbth.dll` |
| 08:43:31.245 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\fwpuclnt.dll` |
| 08:43:31.246 | 5 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\rasadhlp.dll` |
| 08:43:34.015 | 5 | MTA install | gta_sa.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\wow64_helper.exe` |
| 08:43:34.045 | 5 | other | wow64_helper.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\MpOav.dll` |
| 08:43:36.992 | 5 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\favorite.png` |
| 08:43:36.994 | 5 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\connect.png` |
| 08:43:36.994 | 5 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\info.png` |
| 08:43:36.995 | 5 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\search.png` |
| 08:43:21.013 | 4 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\oleaut32.dll` |
| 08:43:21.014 | 4 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\rpcss.dll` |
| 08:43:21.021 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\VERSION.dll` |
| 08:43:21.021 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\dbgcore.DLL` |
| 08:43:21.082 | 4 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6` |
| 08:43:21.082 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\iertutil.dll` |
| 08:43:21.168 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\XINPUT1_3.dll` |
| 08:43:21.168 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3dx9_42.dll` |
| 08:43:21.180 | 4 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\testdir` |
| 08:43:21.182 | 4 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\Common\testdir` |
| 08:43:21.185 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\textinputframework.dll` |
| 08:43:21.187 | 4 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text` |
| 08:43:21.187 | 4 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text` |
| 08:43:21.209 | 4 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\eax.dll` |
| 08:43:21.209 | 4 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\eax.dll` |
| 08:43:21.221 | 4 | GTA:SA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\data\gta_sa_diff.dat` |
| 08:43:21.307 | 4 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\AppData\Local\Temp\2\` |
| 08:43:21.382 | 4 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\` |
| 08:43:21.382 | 4 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\` |
| 08:43:21.938 | 4 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Virtio-Win\Balloon\blnsvr.exe` |
| 08:43:21.944 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SystemApps\Microsoft.Windows.StartMenuExperienceHost_cw5n1h2txyewy\StartMenuExperienceHost.exe` |
| 08:43:21.945 | 4 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\openhop\tor\tor\tor.exe` |
| 08:43:21.945 | 4 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\` |
| 08:43:21.946 | 4 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\` |
| 08:43:21.951 | 4 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.cache\opencode\bin\opencode-pty\0.6.1-fcfd9be1e292e177\opencode-pty.exe` |
| 08:43:21.952 | 4 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\spoofer\node_modules\@esbuild\win32-x64\esbuild.exe` |
| 08:43:21.953 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\WindowsPowerShell\` |
| 08:43:21.989 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\smss.exe` |
| 08:43:21.991 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\wininit.exe` |
| 08:43:21.992 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\winlogon.exe.DLL` |
| 08:43:21.992 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\winlogon.exe.mui` |
| 08:43:21.992 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\winlogon.exe.mui` |
| 08:43:21.993 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\services.exe` |
| 08:43:21.993 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\lsass.exe` |
| 08:43:21.998 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\LogonUI.exe` |
| 08:43:21.998 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\dwm.exe.DLL` |
| 08:43:21.998 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\dwm.exe.mui` |
| 08:43:21.998 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\dwm.exe.mui` |
| 08:43:22.014 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\spoolsv.exe` |
| 08:43:22.021 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\wlms\wlms.exe` |
| 08:43:22.028 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\msdtc.exe` |
| 08:43:22.033 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\rdpclip.exe` |
| 08:43:22.034 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\sihost.exe` |
| 08:43:22.036 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\taskhostw.exe.DLL` |
| 08:43:22.037 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\taskhostw.exe.mui` |
| 08:43:22.037 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\taskhostw.exe.mui` |
| 08:43:22.044 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\ApplicationFrameHost.exe` |
| 08:43:22.046 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\SecurityHealthService.exe` |
| 08:43:22.055 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\WUDFHost.exe` |
| 08:43:22.062 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\sppsvc.exe` |
| 08:43:22.068 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\en-US\powershell.exe.mui` |
| 08:43:22.070 | 4 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\d3d9.dll` |
| 08:43:29.870 | 4 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\dnsapi.dll` |
| 08:43:30.101 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\chrome_elf.dll` |
| 08:43:30.111 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libcef.dll` |
| 08:43:30.389 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libEGL.dll` |
| 08:43:30.395 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libGLESv2.dll` |
| 08:43:30.410 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\vk_swiftshader.dll` |
| 08:43:30.423 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\vulkan-1.dll` |
| 08:43:30.476 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\en-US\XInput9_1_0_mta.dll.mui` |
| 08:43:30.477 | 4 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\en\XInput9_1_0_mta.dll.mui` |
| 08:43:30.578 | 4 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\propsys.dll` |
| 08:43:30.698 | 4 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\SystemResources\gta_sa.exe.mun` |
| 08:43:30.699 | 4 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\apphelp.dll` |
| 08:43:30.817 | 4 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\tzres.dll` |
| 08:43:30.948 | 4 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\powrprof.dll` |
| 08:43:31.140 | 4 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All:DNS` |
| 08:43:33.649 | 4 | other | gta_sa.exe | `C:\Documents and Settings\All Users\Application Data:674b7bce` |
| 08:43:33.649 | 4 | other | gta_sa.exe | `C:\Users\All Users\Application Data:674b7bce` |
| 08:43:33.649 | 4 | other | gta_sa.exe | `C:\ProgramData\Application Data:674b7bce` |
| 08:43:34.026 | 4 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\libwow64.dll` |
| 08:43:34.036 | 4 | Windows | wow64_helper.exe | `C:\Windows\system32\rpcss.dll` |
| 08:43:34.046 | 4 | Windows | wow64_helper.exe | `C:\Windows\system32\version.dll` |
| 08:43:34.946 | 4 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\d3d10warp.dll` |
| 08:43:36.756 | 4 | Windows | gta_sa.exe | `C:\Windows\fonts\tahoma.ttf` |
| 08:43:36.925 | 4 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\radarset\01.png` |
| 08:43:21.006 | 3 | MTA install | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\` |
| 08:43:21.033 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\QUSEREX.DLL` |
| 08:43:21.082 | 3 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\iertutil.dll` |
| 08:43:21.086 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\Windows\Registration\R000000000006.clb` |
| 08:43:21.185 | 3 | MTA install | Multi Theft Auto.exe, gta_sa.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA` |
| 08:43:21.187 | 3 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\gta_sa.exe` |
| 08:43:21.187 | 3 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\gta_sa.exe` |
| 08:43:21.187 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\french.gxt` |
| 08:43:21.187 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\french.gxt` |
| 08:43:21.189 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\german.gxt` |
| 08:43:21.189 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\german.gxt` |
| 08:43:21.190 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\italian.gxt` |
| 08:43:21.190 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\italian.gxt` |
| 08:43:21.191 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\spanish.gxt` |
| 08:43:21.191 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\spanish.gxt` |
| 08:43:21.212 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\ogg.dll` |
| 08:43:21.212 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\ogg.dll` |
| 08:43:21.213 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\vorbis.dll` |
| 08:43:21.213 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\vorbis.dll` |
| 08:43:21.217 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\vorbisFile.dll` |
| 08:43:21.217 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\vorbisFile.dll` |
| 08:43:21.221 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\audio\CONFIG\PakFiles.dat` |
| 08:43:21.221 | 3 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\audio\CONFIG\PakFiles.dat` |
| 08:43:21.382 | 3 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\` |
| 08:43:21.970 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\KERNEL32.DLL` |
| 08:43:21.971 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\KERNELBASE.dll` |
| 08:43:21.971 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\USER32.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\win32u.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\GDI32.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\gdi32full.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\msvcp_win.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\ucrtbase.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\ADVAPI32.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\msvcrt.dll` |
| 08:43:21.972 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\sechost.dll` |
| 08:43:21.973 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\RPCRT4.dll` |
| 08:43:21.974 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\SHELL32.dll` |
| 08:43:21.974 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\ole32.dll` |
| 08:43:21.975 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\combase.dll` |
| 08:43:21.976 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\bcryptPrimitives.dll` |
| 08:43:21.977 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\shlwapi.dll` |
| 08:43:21.978 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\WINTRUST.dll` |
| 08:43:21.978 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\CRYPT32.dll` |
| 08:43:21.980 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\clbcatq.dll` |
| 08:43:21.981 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\WS2_32.dll` |
| 08:43:21.982 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\SETUPAPI.dll` |
| 08:43:21.983 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\MSCTF.dll` |
| 08:43:21.984 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\Normaliz.dll` |
| 08:43:22.070 | 3 | MTA ProgramData | Multi Theft Auto.exe, gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d9.dll` |
| 08:43:22.070 | 3 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\busy_spinner.png` |
| 08:43:22.079 | 3 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\sa.dat` |
| 08:43:30.007 | 3 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\Certificates\` |
| 08:43:30.559 | 3 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\CFGMGR32.dll` |
| 08:43:30.580 | 3 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\Caches` |
| 08:43:30.721 | 3 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisfile.dll` |
| 08:43:30.721 | 3 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\EAX.DLL` |
| 08:43:30.787 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\Version.dll` |
| 08:43:30.796 | 3 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3dx9_42.dll` |
| 08:43:30.797 | 3 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\XINPUT1_3.dll` |
| 08:43:30.829 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DINPUT8.DLL` |
| 08:43:30.910 | 3 | GTA user files | gta_sa.exe | `C:\Users\Administrator\Documents\GTA San Andreas User Files\Gallery` |
| 08:43:30.910 | 3 | GTA user files | gta_sa.exe | `C:\Users\Administrator\Documents\GTA San Andreas User Files\User Tracks` |
| 08:43:30.916 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DDRAW.DLL` |
| 08:43:30.935 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\D3D8.DLL` |
| 08:43:30.936 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\d3d8thk.dll` |
| 08:43:30.938 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\D3D9.DLL` |
| 08:43:30.939 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DDRAW.dll` |
| 08:43:30.945 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DSOUND.dll` |
| 08:43:30.947 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\ResampleDmo.DLL` |
| 08:43:30.950 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\winmmbase.dll` |
| 08:43:30.951 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\msdmo.dll` |
| 08:43:30.953 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\UMPDC.dll` |
| 08:43:30.960 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DEVOBJ.dll` |
| 08:43:30.961 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\winsta.dll` |
| 08:43:30.963 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\rdpendp.dll` |
| 08:43:30.972 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\AUDIOSES.DLL` |
| 08:43:30.982 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\resourcepolicyclient.dll` |
| 08:43:30.996 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\HID.DLL` |
| 08:43:31.087 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\secur32.dll` |
| 08:43:31.087 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\SSPICLI.DLL` |
| 08:43:31.135 | 3 | User AppData | gta_sa.exe | `C:\Users\Administrator\AppData\Roaming:DNS` |
| 08:43:31.136 | 3 | other | gta_sa.exe | `C:\ProgramData:DNS` |
| 08:43:31.237 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DNSAPI.dll` |
| 08:43:31.247 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\dhcpcsvc.DLL` |
| 08:43:33.652 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\DPAPI.dll` |
| 08:43:34.022 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\WINMM.dll` |
| 08:43:34.025 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\CRYPTBASE.DLL` |
| 08:43:34.026 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\USERENV.dll` |
| 08:43:34.031 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\windows.storage.dll` |
| 08:43:34.033 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\profapi.dll` |
| 08:43:34.036 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\kernel.appcore.dll` |
| 08:43:34.038 | 3 | Windows | wow64_helper.exe | `C:\Windows\system32\wbem\wbemprox.dll` |
| 08:43:34.038 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\wbemcomn.dll` |
| 08:43:34.041 | 3 | Windows | wow64_helper.exe | `C:\Windows\system32\wbem\wbemsvc.dll` |
| 08:43:34.043 | 3 | Windows | wow64_helper.exe | `C:\Windows\system32\wbem\fastprox.dll` |
| 08:43:34.044 | 3 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\amsi.dll` |
| 08:43:34.895 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\dhcpcsvc6.DLL` |
| 08:43:36.812 | 3 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\usp10.dll` |
| 08:43:37.026 | 3 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\mta_filler.png` |
| 08:43:21.005 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\system32\wow64log.dll` |
| 08:43:21.021 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\d3d9.dll` |
| 08:43:21.031 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\WININET.dll` |
| 08:43:21.031 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\WININET.dll` |
| 08:43:21.031 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\IPHLPAPI.DLL` |
| 08:43:21.031 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\IPHLPAPI.DLL` |
| 08:43:21.082 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\en-US\ntdll.dll.mui` |
| 08:43:21.087 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\wbem\wbemcomn.dll` |
| 08:43:21.087 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\wbem\Logs\` |
| 08:43:21.098 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\version.dll` |
| 08:43:21.164 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\wer.dll` |
| 08:43:21.166 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\XInput9_1_0.dll` |
| 08:43:21.166 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\xinput1_3.dll` |
| 08:43:21.177 | 2 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\models\gta3.img` |
| 08:43:21.177 | 2 | GTA:SA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\models\gta3.img` |
| 08:43:21.182 | 2 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\Common` |
| 08:43:21.184 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\Globalization\Sorting\sortdefault.nls` |
| 08:43:21.185 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logs` |
| 08:43:21.185 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\clientscript.log.bak` |
| 08:43:21.186 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logfile_old.txt` |
| 08:43:21.186 | 2 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logs\` |
| 08:43:21.186 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SystemResources\USER32.dll.mun` |
| 08:43:21.187 | 2 | other | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Documents` |
| 08:43:21.187 | 2 | GTA user files | Multi Theft Auto.exe, gta_sa.exe | `C:\Users\Administrator\Documents\GTA San Andreas User Files\gta_sa.set` |
| 08:43:21.188 | 2 | Program Files | Multi Theft Auto.exe | `C:\Program Files (x86)\SystemResources\Multi Theft Auto.exe.mun` |
| 08:43:21.307 | 2 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\AppData\Local\Temp\2` |
| 08:43:21.916 | 2 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netconfig.ini` |
| 08:43:21.916 | 2 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\timeout.longtime` |
| 08:43:21.924 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dumps\private\` |
| 08:43:21.925 | 2 | other | Multi Theft Auto.exe | `C:\Users\` |
| 08:43:21.925 | 2 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\` |
| 08:43:21.925 | 2 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\AppData\` |
| 08:43:21.925 | 2 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\AppData\Local\` |
| 08:43:21.925 | 2 | other | Multi Theft Auto.exe | `C:\Users\ADMINI~1\AppData\Local\Temp\` |
| 08:43:21.932 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\Registry` |
| 08:43:21.938 | 2 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Virtio-Win\` |
| 08:43:21.938 | 2 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Virtio-Win\Balloon\` |
| 08:43:21.939 | 2 | other | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\` |
| 08:43:21.939 | 2 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Cloudflare\Cloudflare WARP\` |
| 08:43:21.941 | 2 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Spice Agent\` |
| 08:43:21.945 | 2 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\openhop\` |
| 08:43:21.945 | 2 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\openhop\tor\` |
| 08:43:21.945 | 2 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\openhop\tor\tor\` |
| 08:43:21.947 | 2 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Roaming\rune-opencode.stable\` |
| 08:43:21.951 | 2 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.cache\` |
| 08:43:21.951 | 2 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.cache\opencode\` |
| 08:43:21.952 | 2 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\spoofer\node_modules\` |
| 08:43:21.952 | 2 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\spoofer\node_modules\@esbuild\win32-x64\` |
| 08:43:21.954 | 2 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\config\coreconfig.xml` |
| 08:43:21.969 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\Wscapi.dll` |
| 08:43:21.969 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\Wscapi.dll` |
| 08:43:21.969 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\Wscapi.dll` |
| 08:43:21.976 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\shcore.dll` |
| 08:43:21.978 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64\en-US\CRYPT32.dll.mui` |
| 08:43:21.978 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\System32\en-US\CRYPT32.dll.mui` |
| 08:43:21.988 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\Registry.DLL` |
| 08:43:21.988 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\Registry.DLL` |
| 08:43:21.989 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\Registry.DLL` |
| 08:43:21.989 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\smss.exe.DLL` |
| 08:43:21.989 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\smss.exe.mui` |
| 08:43:21.989 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\smss.exe.mui` |
| 08:43:21.991 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wininit.exe.DLL` |
| 08:43:21.991 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\wininit.exe.mui` |
| 08:43:21.991 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\wininit.exe.mui` |
| 08:43:21.993 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\services.exe.DLL` |
| 08:43:21.993 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\services.exe.mui` |
| 08:43:21.993 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\services.exe.mui` |
| 08:43:21.993 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\lsass.exe.DLL` |
| 08:43:21.998 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\LogonUI.exe.DLL` |
| 08:43:22.014 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\spoolsv.exe.DLL` |
| 08:43:22.015 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\spoolsv.exe.mui` |
| 08:43:22.015 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\spoolsv.exe.mui` |
| 08:43:22.021 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wlms\wlms.exe.DLL` |
| 08:43:22.021 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wlms\en-US\wlms.exe.mui` |
| 08:43:22.021 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\wlms\en-US\wlms.exe.mui` |
| 08:43:22.028 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\msdtc.exe.DLL` |
| 08:43:22.028 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\msdtc.exe.mui` |
| 08:43:22.028 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\msdtc.exe.mui` |
| 08:43:22.033 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\rdpclip.exe.DLL` |
| 08:43:22.033 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\rdpclip.exe.mui` |
| 08:43:22.033 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\rdpclip.exe.mui` |
| 08:43:22.034 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sihost.exe.DLL` |
| 08:43:22.036 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\en-US\explorer.exe.mui` |
| 08:43:22.038 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\ctfmon.exe.mui` |
| 08:43:22.038 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\ctfmon.exe.mui` |
| 08:43:22.044 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ApplicationFrameHost.exe.DLL` |
| 08:43:22.046 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\SecurityHealthService.exe.DLL` |
| 08:43:22.055 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\WUDFHost.exe.DLL` |
| 08:43:22.055 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\WUDFHost.exe.mui` |
| 08:43:22.056 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\WUDFHost.exe.mui` |
| 08:43:22.062 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sppsvc.exe.DLL` |
| 08:43:22.062 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\sppsvc.exe.mui` |
| 08:43:22.062 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\sppsvc.exe.mui` |
| 08:43:22.070 | 2 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\background_logo.png` |
| 08:43:22.071 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass.dll` |
| 08:43:22.072 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass_aac.dll` |
| 08:43:22.072 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass_ac3.dll` |
| 08:43:22.073 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass_fx.dll` |
| 08:43:22.073 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassflac.dll` |
| 08:43:22.073 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassmidi.dll` |
| 08:43:22.073 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassmix.dll` |
| 08:43:22.074 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassopus.dll` |
| 08:43:22.074 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\basswebm.dll` |
| 08:43:22.074 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\basswma.dll` |
| 08:43:22.074 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3DX9_42.dll` |
| 08:43:22.081 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3DCompiler_42.dll` |
| 08:43:22.085 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\tags.dll` |
| 08:43:22.085 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3dcompiler_43.dll` |
| 08:43:22.090 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\xinput1_3_mta.dll` |
| 08:43:22.090 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3dcompiler_47.dll` |
| 08:43:22.098 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\XInput9_1_0_mta.dll` |
| 08:43:22.099 | 2 | MTA install | Multi Theft Auto.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\` |
| 08:43:22.102 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\TextShaping.dll` |
| 08:43:22.104 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\Fonts\staticcache.dat` |
| 08:43:22.109 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\WinSxS\x86_microsoft.windows.common-controls_6595b64144ccf1df_6.0.20348.1_none_d0810af484aa16f0\comctl32.dll` |
| 08:43:22.111 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\imageres.dll` |
| 08:43:22.112 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\imageres.dll` |
| 08:43:29.839 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\CoreUIComponents.dll` |
| 08:43:29.865 | 2 | MTA install | Multi Theft Auto.exe, gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3d9.dll` |
| 08:43:29.865 | 2 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\CEGUI.log` |
| 08:43:29.865 | 2 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\CEGUI.log` |
| 08:43:29.865 | 2 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\logfile.txt` |
| 08:43:29.866 | 2 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\logfile.txt` |
| 08:43:29.866 | 2 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\shutdown.log` |
| 08:43:29.866 | 2 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\shutdown.log` |
| 08:43:29.867 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\CRYPTSP.dll` |
| 08:43:30.008 | 2 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\CRLs\` |
| 08:43:30.008 | 2 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\CTLs\` |
| 08:43:30.008 | 2 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\cryptnet.dll` |
| 08:43:30.008 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\cryptnet.dll` |
| 08:43:30.009 | 2 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\LocalLow` |
| 08:43:30.555 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wldp.dll` |
| 08:43:30.557 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\drvstore.dll` |
| 08:43:30.557 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\devobj.dll` |
| 08:43:30.578 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\system32\propsys.dll` |
| 08:43:30.586 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\edputil.dll` |
| 08:43:30.595 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\Windows.StateRepositoryPS.dll` |
| 08:43:30.606 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\urlmon.dll` |
| 08:43:30.606 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\srvcli.dll` |
| 08:43:30.606 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\netutils.dll` |
| 08:43:30.607 | 2 | Windows | Multi Theft Auto.exe, gta_sa.exe | `C:\Windows\SysWOW64` |
| 08:43:30.609 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\SspiCli.dll` |
| 08:43:30.615 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wintypes.dll` |
| 08:43:30.629 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\appresolver.dll` |
| 08:43:30.636 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\Bcp47Langs.dll` |
| 08:43:30.645 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\OneCoreUAPCommonProxyStub.dll` |
| 08:43:30.699 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\pcacli.dll` |
| 08:43:30.701 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\MPR.dll` |
| 08:43:30.701 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sfc_os.dll` |
| 08:43:30.702 | 2 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ServicingCommon.dll` |
| 08:43:30.722 | 2 | MTA install | gta_sa.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\WINMM.dll` |
| 08:43:30.730 | 2 | MTA install | gta_sa.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\CRYPTBASE.DLL` |
| 08:43:30.794 | 2 | MTA install | gta_sa.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\profapi.dll` |
| 08:43:30.814 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\console.log` |
| 08:43:30.817 | 2 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\en-US\tzres.dll.mui` |
| 08:43:30.817 | 2 | Windows | gta_sa.exe | `C:\Windows\SYSTEM32\en-US\tzres.dll.mui` |
| 08:43:30.821 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\` |
| 08:43:30.828 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DINPUT8.DLL` |
| 08:43:30.916 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DDRAW.DLL` |
| 08:43:30.918 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\dxgi.dll` |
| 08:43:30.918 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dxgi.dll` |
| 08:43:30.921 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DCIMAN32.dll` |
| 08:43:30.921 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DCIMAN32.dll` |
| 08:43:30.924 | 2 | Windows | gta_sa.exe | `C:\Windows\win.ini` |
| 08:43:30.934 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\D3D8.DLL` |
| 08:43:30.938 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\D3D9.DLL` |
| 08:43:30.939 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DDRAW.dll` |
| 08:43:30.945 | 2 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DSOUND.dll` |
| 08:43:30.998 | 2 | Windows | gta_sa.exe | `C:\Windows\INF\` |
| 08:43:30.998 | 2 | Windows | gta_sa.exe | `C:\Windows\System32\DriverStore\en-US\msmouse.inf_loc` |
| 08:43:30.998 | 2 | Windows | gta_sa.exe | `C:\Windows\System32\DriverStore\en-US\` |
| 08:43:30.998 | 2 | Windows | gta_sa.exe | `C:\Windows\INF\msmouse.PNF` |
| 08:43:31.136 | 2 | other | gta_sa.exe | `C:\Documents and Settings\All Users\Application Data:DNS` |
| 08:43:31.136 | 2 | other | gta_sa.exe | `C:\Users\All Users\Application Data:DNS` |
| 08:43:31.136 | 2 | other | gta_sa.exe | `C:\ProgramData\Application Data:DNS` |
| 08:43:31.140 | 2 | other | gta_sa.exe | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All:DNS` |
| 08:43:31.140 | 2 | other | gta_sa.exe | `C:\Users\All Users\Application Data\MTA San Andreas All:DNS` |
| 08:43:31.140 | 2 | other | gta_sa.exe | `C:\ProgramData\Application Data\MTA San Andreas All:DNS` |
| 08:43:31.253 | 2 | MTA install | gta_sa.exe, wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wbemcomn.dll` |
| 08:43:33.649 | 2 | User AppData | gta_sa.exe | `C:\Users\Administrator\AppData\Roaming:674b7bce` |
| 08:43:34.020 | 2 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\apphelp.dll` |
| 08:43:34.024 | 2 | Windows | wow64_helper.exe | `C:\Windows\system32\IMM32.DLL` |
| 08:43:36.738 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\unifont.ttf` |
| 08:43:36.775 | 2 | Windows | gta_sa.exe | `C:\Windows\fonts\tahomabd.ttf` |
| 08:43:36.785 | 2 | Windows | gta_sa.exe | `C:\Windows\fonts\verdana.ttf` |
| 08:43:36.790 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\saheader.ttf` |
| 08:43:36.793 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\sagothic.ttf` |
| 08:43:36.960 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\config\chatboxpresets.xml` |
| 08:43:36.991 | 2 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\search-players.png` |
| 08:43:21.009 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\WINMM.dll` |
| 08:43:21.013 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\CRYPTBASE.DLL` |
| 08:43:21.018 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\profapi.dll` |
| 08:43:21.021 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\dbghelp.dll` |
| 08:43:21.021 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\VERSION.dll` |
| 08:43:21.021 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\dwmapi.dll` |
| 08:43:21.021 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\dbgcore.DLL` |
| 08:43:21.024 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MSASN1.dll` |
| 08:43:21.031 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\bcrypt.dll` |
| 08:43:21.031 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\pthread.dll` |
| 08:43:21.031 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bcrypt.dll` |
| 08:43:21.087 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\wbemcomn.dll` |
| 08:43:21.164 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dumps\private` |
| 08:43:21.166 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\XInput9_1_0.dll` |
| 08:43:21.166 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\XInput9_1_0.dll` |
| 08:43:21.166 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\xinput1_3.dll` |
| 08:43:21.185 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local` |
| 08:43:21.185 | 1 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\news` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\MTA San Andreas 1.6\news` |
| 08:43:21.185 | 1 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\temp` |
| 08:43:21.185 | 1 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\upcache` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\MTA San Andreas 1.6\upcache` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\config` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\coreconfig.xml` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\chatboxpresets.xml` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\servercache.xml` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEGUI.log` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\console-input.log` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\clientscript.log` |
| 08:43:21.185 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logfile.txt` |
| 08:43:21.186 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\winmm.dll` |
| 08:43:21.186 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vea.dll` |
| 08:43:21.186 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vog.dll` |
| 08:43:21.186 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vvo.dll` |
| 08:43:21.186 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vvof.dll` |
| 08:43:21.186 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\proxy_sa.exe` |
| 08:43:21.186 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\proxy_sa.exe` |
| 08:43:21.925 | 1 | other | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows\WER\ReportArchive\` |
| 08:43:21.925 | 1 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\upcache\` |
| 08:43:21.925 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Temp\2\MTA1.6\upcache\` |
| 08:43:21.925 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Temp\2\MTA1.6\` |
| 08:43:21.927 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\core.log.flag` |
| 08:43:21.954 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\MiniDump\` |
| 08:43:21.969 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\system\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Common Files\Oracle\Java\javapath\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Common Files\Oracle\Java\javapath_target_61117062\Wscapi.dll` |
| 08:43:21.969 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\Wbem\Wscapi.dll` |
| 08:43:21.969 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\Wscapi.dll` |
| 08:43:21.969 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\OpenSSH\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\PyManager\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\dotnet\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files (x86)\Windows Kits\10\Windows Performance Toolkit\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Cloudflare\Cloudflare WARP\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Git\cmd\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\openhop\bin\Wscapi.dll` |
| 08:43:21.969 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.cargo\bin\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Python\bin\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Microsoft\WindowsApps\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\Microsoft VS Code\bin\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\Ollama\Wscapi.dll` |
| 08:43:21.969 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Downloads\OpenCode-Unlimited-1.0.3\bin\Wscapi.dll` |
| 08:43:21.969 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.dotnet\tools\Wscapi.dll` |
| 08:43:21.969 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Java\jdk-25.0.2\bin\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\java\jadx\bin\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\debuggers\x64dbg\release\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\cutter\Wscapi.dll` |
| 08:43:21.969 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\ghidra\support\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\java\jadx\bin\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\x64dbg\release\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\cutter\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\ghidra\support\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\bin\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\android\dex2jar\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\hyperdbg\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\dotnet\de4dot\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\lessmsi\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\officemalscanner\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\processinspection\observer\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\programming\winpython\python\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\utilities\winapiexec\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\network\nmap\Wscapi.dll` |
| 08:43:21.970 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.local\bin\Wscapi.dll` |
| 08:43:21.970 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.local\nodejs\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\Antigravity IDE\bin\Wscapi.dll` |
| 08:43:21.970 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\OpenCursor\bin\Wscapi.dll` |
| 08:43:21.970 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.cache\opencode\bin\ripgrep\16.0.0-65d39237eb9939fd\Wscapi.dll` |
| 08:43:21.971 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\KERNEL32.DLL.mui` |
| 08:43:21.971 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\KERNEL32.DLL.mui` |
| 08:43:21.971 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\KERNELBASE.dll.mui` |
| 08:43:21.971 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\KERNELBASE.dll.mui` |
| 08:43:21.971 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\USER32.dll.mui` |
| 08:43:21.972 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\ADVAPI32.dll.mui` |
| 08:43:21.972 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\ADVAPI32.dll.mui` |
| 08:43:21.973 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\sechost.dll.mui` |
| 08:43:21.973 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\sechost.dll.mui` |
| 08:43:21.973 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\RPCRT4.dll.mui` |
| 08:43:21.973 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\RPCRT4.dll.mui` |
| 08:43:21.974 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\SHELL32.dll.mui` |
| 08:43:21.974 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\SHELL32.dll.mui` |
| 08:43:21.975 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\ole32.dll.mui` |
| 08:43:21.975 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\ole32.dll.mui` |
| 08:43:21.975 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\combase.dll.mui` |
| 08:43:21.975 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\combase.dll.mui` |
| 08:43:21.975 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\WINMM.dll.mui` |
| 08:43:21.976 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\WINMM.dll.mui` |
| 08:43:21.976 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\uxtheme.dll.mui` |
| 08:43:21.976 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\system32\en-US\uxtheme.dll.mui` |
| 08:43:21.977 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\shcore.dll.mui` |
| 08:43:21.977 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\shcore.dll.mui` |
| 08:43:21.977 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\windows.storage.dll.mui` |
| 08:43:21.977 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\windows.storage.dll.mui` |
| 08:43:21.977 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\shlwapi.dll.mui` |
| 08:43:21.977 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\shlwapi.dll.mui` |
| 08:43:21.978 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\OLEAUT32.dll.mui` |
| 08:43:21.978 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\OLEAUT32.dll.mui` |
| 08:43:21.978 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en\OLEAUT32.dll.mui` |
| 08:43:21.978 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en\OLEAUT32.dll.mui` |
| 08:43:21.979 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\dwmapi.dll.mui` |
| 08:43:21.979 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\dwmapi.dll.mui` |
| 08:43:21.979 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\bcrypt.dll.mui` |
| 08:43:21.979 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\bcrypt.dll.mui` |
| 08:43:21.980 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\USERENV.dll.mui` |
| 08:43:21.981 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\USERENV.dll.mui` |
| 08:43:21.981 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\WS2_32.dll.mui` |
| 08:43:21.981 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\WS2_32.dll.mui` |
| 08:43:21.982 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\SETUPAPI.dll.mui` |
| 08:43:21.982 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\SETUPAPI.dll.mui` |
| 08:43:21.983 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\MSCTF.dll.mui` |
| 08:43:21.983 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\System32\en-US\MSCTF.dll.mui` |
| 08:43:21.983 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\ntmarta.dll.mui` |
| 08:43:21.983 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\ntmarta.dll.mui` |
| 08:43:21.984 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\IPHLPAPI.DLL.mui` |
| 08:43:21.984 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\IPHLPAPI.DLL.mui` |
| 08:43:21.984 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\WININET.dll.mui` |
| 08:43:21.984 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\WININET.dll.mui` |
| 08:43:21.988 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\system\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Common Files\Oracle\Java\javapath\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Common Files\Oracle\Java\javapath_target_61117062\Registry.DLL` |
| 08:43:21.989 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\Wbem\Registry.DLL` |
| 08:43:21.989 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\Registry.DLL` |
| 08:43:21.989 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\OpenSSH\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\PyManager\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\dotnet\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files (x86)\Windows Kits\10\Windows Performance Toolkit\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Cloudflare\Cloudflare WARP\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Git\cmd\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\openhop\bin\Registry.DLL` |
| 08:43:21.989 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.cargo\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Python\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Microsoft\WindowsApps\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\Microsoft VS Code\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\Ollama\Registry.DLL` |
| 08:43:21.989 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Downloads\OpenCode-Unlimited-1.0.3\bin\Registry.DLL` |
| 08:43:21.989 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.dotnet\tools\Registry.DLL` |
| 08:43:21.989 | 1 | Program Files | Multi Theft Auto.exe | `C:\Program Files\Java\jdk-25.0.2\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\java\jadx\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\debuggers\x64dbg\release\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\cutter\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\ghidra\support\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\java\jadx\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\x64dbg\release\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\cutter\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\ghidra\support\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\android\dex2jar\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\hyperdbg\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\dotnet\de4dot\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\lessmsi\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\officemalscanner\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\processinspection\observer\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\programming\winpython\python\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\utilities\winapiexec\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\network\nmap\Registry.DLL` |
| 08:43:21.989 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.local\bin\Registry.DLL` |
| 08:43:21.989 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.local\nodejs\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\Antigravity IDE\bin\Registry.DLL` |
| 08:43:21.989 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Programs\OpenCursor\bin\Registry.DLL` |
| 08:43:21.989 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\.cache\opencode\bin\ripgrep\16.0.0-65d39237eb9939fd\Registry.DLL` |
| 08:43:22.070 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\radarset\up.png` |
| 08:43:22.071 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\sa.dat` |
| 08:43:22.071 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\Client.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\xmll.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\xmll.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\cgui.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\cgui.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\netc.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\netc.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\libcurl.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\libcurl.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\pthread.dll` |
| 08:43:22.071 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\pthread.dll` |
| 08:43:22.109 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe.Local\` |
| 08:43:22.109 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\WinSxS\x86_microsoft.windows.common-controls_6595b64144ccf1df_6.0.20348.1_none_d0810af484aa16f0` |
| 08:43:22.110 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\WindowsShell.Manifest` |
| 08:43:22.112 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SystemResources\imageres.dll.mun` |
| 08:43:29.865 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\dxgi.dll` |
| 08:43:29.865 | 1 | GTA:SA install | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\dxgi.dll` |
| 08:43:29.865 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dxgi.dll` |
| 08:43:30.007 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\AppContainerUserCertRead` |
| 08:43:30.008 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My` |
| 08:43:30.009 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\LocalLow\Microsoft\CryptnetUrlCache\MetaData\8555326CC9661C9937DC5053B6C38763` |
| 08:43:30.011 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SystemResources\CRYPT32.dll.mun` |
| 08:43:30.560 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\nvapi.dll` |
| 08:43:30.576 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\PROPSYS.dll` |
| 08:43:30.576 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\PROPSYS.dll` |
| 08:43:30.578 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SysWOW64\en-US\PROPSYS.dll.mui` |
| 08:43:30.579 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\SYSTEM32\en-US\PROPSYS.dll.mui` |
| 08:43:30.580 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\Caches\cversions.1.db` |
| 08:43:30.580 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\Caches\{AFBF9F1A-8EE8-4C77-AF34-C647E37CA0D9}.1.ver0x0000000000000007.db` |
| 08:43:30.580 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Desktop\desktop.ini` |
| 08:43:30.583 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Documents\desktop.ini` |
| 08:43:30.583 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Music\desktop.ini` |
| 08:43:30.583 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Pictures\desktop.ini` |
| 08:43:30.584 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Videos\desktop.ini` |
| 08:43:30.584 | 1 | other | Multi Theft Auto.exe | `C:\Users\Administrator\Downloads\desktop.ini` |
| 08:43:30.586 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\edputil.dll` |
| 08:43:30.586 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\edputil.dll` |
| 08:43:30.606 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\urlmon.dll` |
| 08:43:30.606 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\urlmon.dll` |
| 08:43:30.606 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\iertutil.dll` |
| 08:43:30.606 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\srvcli.dll` |
| 08:43:30.606 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\netutils.dll` |
| 08:43:30.606 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\srvcli.dll` |
| 08:43:30.606 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\netutils.dll` |
| 08:43:30.609 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\SspiCli.dll` |
| 08:43:30.609 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\SspiCli.dll` |
| 08:43:30.611 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\INetCache` |
| 08:43:30.611 | 1 | User AppData | Multi Theft Auto.exe | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\INetCookies` |
| 08:43:30.612 | 1 | MTA ProgramData | Multi Theft Auto.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe:Zone.Identifier` |
| 08:43:30.701 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MPR.dll` |
| 08:43:30.701 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\MPR.dll` |
| 08:43:30.702 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\ServicingCommon.dll` |
| 08:43:30.702 | 1 | MTA install | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\ServicingCommon.dll` |
| 08:43:30.708 | 1 | Windows | Multi Theft Auto.exe | `C:\Windows\WinSxS\FileMaps\programdata.cdf-ms` |
| 08:43:30.722 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\WINMM.dll` |
| 08:43:30.730 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\CRYPTBASE.DLL` |
| 08:43:30.733 | 1 | other | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\MTA\CEF\gta_path.txt` |
| 08:43:30.738 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\WININET.dll` |
| 08:43:30.738 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\WININET.dll` |
| 08:43:30.738 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\pthread.dll` |
| 08:43:30.738 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\bcrypt.dll` |
| 08:43:30.739 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bcrypt.dll` |
| 08:43:30.739 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\IPHLPAPI.DLL` |
| 08:43:30.739 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\IPHLPAPI.DLL` |
| 08:43:30.740 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\MSASN1.dll` |
| 08:43:30.740 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\MSASN1.dll` |
| 08:43:30.787 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\Version.dll` |
| 08:43:30.787 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\Version.dll` |
| 08:43:30.788 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\ntdll.dll` |
| 08:43:30.793 | 1 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\SHCORE.dll` |
| 08:43:30.794 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\profapi.dll` |
| 08:43:30.796 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3dx9_42.dll` |
| 08:43:30.796 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\dbghelp.dll` |
| 08:43:30.797 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dbghelp.dll` |
| 08:43:30.797 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\XINPUT1_3.dll` |
| 08:43:30.797 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\dwmapi.dll` |
| 08:43:30.797 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dwmapi.dll` |
| 08:43:30.807 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\_xml_save.info` |
| 08:43:30.815 | 1 | other | gta_sa.exe | `C:\Users\Administrator` |
| 08:43:30.815 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dumps` |
| 08:43:30.815 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dumps\private` |
| 08:43:30.816 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\wer.dll` |
| 08:43:30.816 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wer.dll` |
| 08:43:30.816 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\debug.txt` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\resources\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\locales\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\radarset\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\transferset\` |
| 08:43:30.817 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\config\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\data\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dumps\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dumps\private\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\` |
| 08:43:30.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\srp\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\` |
| 08:43:30.819 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\logs\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resource-cache\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[admin]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[editor]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[assault]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[assault]\[maps]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[briefcaserace]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[briefcaserace]\[maps]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctf]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctf]\[maps]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctv]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctv]\[maps]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[deathmatch]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[deathmatch]\[maps]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[fallout]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[hay]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[play]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[race]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[race]\[addons]\` |
| 08:43:30.820 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[race]\[maps]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[stealth]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[stealth]\[maps]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[tdm]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[tdm]\[maps]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gameplay]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[managers]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[web]\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Classic\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\GWEN Blue\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\GWEN Orange\` |
| 08:43:30.821 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Lighter black\` |
| 08:43:30.828 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DINPUT8.DLL` |
| 08:43:30.828 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DINPUT8.DLL` |
| 08:43:30.829 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DINPUT8.DLL` |
| 08:43:30.829 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DINPUT8.DLL` |
| 08:43:30.834 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\MODELS\GTA3.IMG` |
| 08:43:30.834 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\CoreMessaging.dll` |
| 08:43:30.834 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CoreMessaging.dll` |
| 08:43:30.911 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\TEXT\` |
| 08:43:30.911 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\TEXT` |
| 08:43:30.911 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\TEXT\AMERICAN.GXT` |
| 08:43:30.916 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DDRAW.DLL` |
| 08:43:30.916 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DDRAW.DLL` |
| 08:43:30.916 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DDRAW.DLL` |
| 08:43:30.916 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DDRAW.DLL` |
| 08:43:30.934 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3D8.DLL` |
| 08:43:30.934 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\D3D8.DLL` |
| 08:43:30.934 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\D3D8.DLL` |
| 08:43:30.935 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3D8.DLL` |
| 08:43:30.936 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d8thk.dll` |
| 08:43:30.936 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3d8thk.dll` |
| 08:43:30.938 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3D9.DLL` |
| 08:43:30.938 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\D3D9.DLL` |
| 08:43:30.938 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\D3D9.DLL` |
| 08:43:30.938 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3D9.DLL` |
| 08:43:30.939 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DDRAW.dll` |
| 08:43:30.939 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DDRAW.dll` |
| 08:43:30.939 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DDRAW.dll` |
| 08:43:30.939 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DDRAW.dll` |
| 08:43:30.944 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DSOUND.dll` |
| 08:43:30.945 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DSOUND.dll` |
| 08:43:30.945 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DSOUND.dll` |
| 08:43:30.945 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DSOUND.dll` |
| 08:43:30.947 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ResampleDmo.DLL` |
| 08:43:30.947 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\ResampleDmo.DLL` |
| 08:43:30.950 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\msdmo.dll` |
| 08:43:30.951 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\msdmo.dll` |
| 08:43:30.952 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\UMPDC.dll` |
| 08:43:30.952 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\UMPDC.dll` |
| 08:43:30.963 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\rdpendp.dll` |
| 08:43:30.963 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\rdpendp.dll` |
| 08:43:30.971 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\PROPSYS.dll` |
| 08:43:30.971 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\PROPSYS.dll` |
| 08:43:30.972 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\AUDIOSES.DLL` |
| 08:43:30.972 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\AUDIOSES.DLL` |
| 08:43:30.996 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\HID.DLL` |
| 08:43:30.996 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\HID.DLL` |
| 08:43:31.002 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3d9.dll` |
| 08:43:31.004 | 1 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\en-US\DINPUT8.DLL.mui` |
| 08:43:31.004 | 1 | Windows | gta_sa.exe | `C:\Windows\SYSTEM32\en-US\DINPUT8.DLL.mui` |
| 08:43:31.013 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\CRYPTSP.dll` |
| 08:43:31.013 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CRYPTSP.dll` |
| 08:43:31.016 | 1 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\imagehlp.dll` |
| 08:43:31.238 | 1 | Windows | gta_sa.exe | `C:\Windows\SysWOW64\NSI.dll` |
| 08:43:33.652 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DPAPI.dll` |
| 08:43:33.652 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DPAPI.dll` |
| 08:43:34.020 | 1 | Windows | wow64_helper.exe | `C:\Windows\SYSTEM32\ntdll.dll` |
| 08:43:34.020 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\KERNEL32.DLL` |
| 08:43:34.020 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\KERNELBASE.dll` |
| 08:43:34.022 | 1 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\WINMM.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\msvcrt.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\sechost.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\RPCRT4.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\ADVAPI32.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\ucrtbase.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\msvcp_win.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\win32u.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\gdi32full.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\GDI32.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\USER32.dll` |
| 08:43:34.023 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\SHELL32.dll` |
| 08:43:34.024 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\IMM32.DLL` |
| 08:43:34.025 | 1 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CRYPTBASE.DLL` |
| 08:43:34.025 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\bcryptPrimitives.dll` |
| 08:43:34.026 | 1 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\USERENV.dll` |
| 08:43:34.026 | 1 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\USERENV.dll` |
| 08:43:34.027 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\combase.dll` |
| 08:43:34.027 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\ole32.dll` |
| 08:43:34.027 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\OLEAUT32.dll` |
| 08:43:34.032 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\SHCORE.dll` |
| 08:43:34.033 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\shlwapi.dll` |
| 08:43:34.033 | 1 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\profapi.dll` |
| 08:43:34.034 | 1 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\models\gta3.img` |
| 08:43:34.034 | 1 | MTA install | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\data\gta.dat` |
| 08:43:34.037 | 1 | Windows | wow64_helper.exe | `C:\Windows\System32\clbcatq.dll` |
| 08:43:34.038 | 1 | Windows | wow64_helper.exe | `C:\Windows\system32\wbem\wbemcomn.dll` |
| 08:43:34.039 | 1 | Windows | wow64_helper.exe | `C:\Windows\system32\wbem\Logs\` |
| 08:43:34.425 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\ANIMGRP.DAT` |
| 08:43:34.425 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\ANIMGRP.DAT` |
| 08:43:34.426 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\AR_STATS.DAT` |
| 08:43:34.426 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\AR_STATS.DAT` |
| 08:43:34.426 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\CARMODS.DAT` |
| 08:43:34.426 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\CARMODS.DAT` |
| 08:43:34.427 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\CLOTHES.DAT` |
| 08:43:34.427 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\CLOTHES.DAT` |
| 08:43:34.427 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\DEFAULT.DAT` |
| 08:43:34.427 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\DEFAULT.DAT` |
| 08:43:34.428 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\DEFAULT.IDE` |
| 08:43:34.428 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\DEFAULT.IDE` |
| 08:43:34.428 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\GTA.DAT` |
| 08:43:34.428 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\GTA.DAT` |
| 08:43:34.431 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe.IDE` |
| 08:43:34.431 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe.IDE` |
| 08:43:34.436 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe.IPL` |
| 08:43:34.436 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe.IPL` |
| 08:43:34.439 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe2.IDE` |
| 08:43:34.439 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe2.IDE` |
| 08:43:34.442 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe2.IPL` |
| 08:43:34.442 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe2.IPL` |
| 08:43:34.447 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAhills.IDE` |
| 08:43:34.447 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAhills.IDE` |
| 08:43:34.450 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAhills.IPL` |
| 08:43:34.450 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAhills.IPL` |
| 08:43:34.453 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn.IDE` |
| 08:43:34.453 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn.IDE` |
| 08:43:34.458 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn.IPL` |
| 08:43:34.458 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn.IPL` |
| 08:43:34.461 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn2.IDE` |
| 08:43:34.461 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn2.IDE` |
| 08:43:34.465 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn2.IPL` |
| 08:43:34.465 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn2.IPL` |
| 08:43:34.470 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs.IDE` |
| 08:43:34.470 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs.IDE` |
| 08:43:34.473 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs.IPL` |
| 08:43:34.473 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs.IPL` |
| 08:43:34.476 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs2.IDE` |
| 08:43:34.476 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs2.IDE` |
| 08:43:34.482 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs2.IPL` |
| 08:43:34.482 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs2.IPL` |
| 08:43:34.486 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw.IDE` |
| 08:43:34.486 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw.IDE` |
| 08:43:34.489 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw.IPL` |
| 08:43:34.489 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw.IPL` |
| 08:43:34.494 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw2.IDE` |
| 08:43:34.494 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw2.IDE` |
| 08:43:34.498 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw2.IPL` |
| 08:43:34.498 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw2.IPL` |
| 08:43:34.503 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAwn.IDE` |
| 08:43:34.503 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAwn.IDE` |
| 08:43:34.507 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAwn.IPL` |
| 08:43:34.507 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAwn.IPL` |
| 08:43:34.511 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAxref.IDE` |
| 08:43:34.511 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAxref.IDE` |
| 08:43:34.519 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFe.IDE` |
| 08:43:34.519 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFe.IDE` |
| 08:43:34.523 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFe.IPL` |
| 08:43:34.523 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFe.IPL` |
| 08:43:34.529 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFn.IDE` |
| 08:43:34.529 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFn.IDE` |
| 08:43:34.534 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFn.IPL` |
| 08:43:34.534 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFn.IPL` |
| 08:43:34.540 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFs.IDE` |
| 08:43:34.540 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFs.IDE` |
| 08:43:34.544 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFs.IPL` |
| 08:43:34.544 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFs.IPL` |
| 08:43:34.550 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFse.IDE` |
| 08:43:34.550 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFse.IDE` |
| 08:43:34.555 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFse.IPL` |
| 08:43:34.555 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFse.IPL` |
| 08:43:34.561 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFw.IDE` |
| 08:43:34.561 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFw.IDE` |
| 08:43:34.566 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFw.IPL` |
| 08:43:34.566 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFw.IPL` |
| 08:43:34.572 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFxref.IDE` |
| 08:43:34.572 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFxref.IDE` |
| 08:43:34.573 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countN2.IDE` |
| 08:43:34.573 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countN2.IDE` |
| 08:43:34.574 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countN2.IPL` |
| 08:43:34.574 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countN2.IPL` |
| 08:43:34.575 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryE.IDE` |
| 08:43:34.575 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryE.IDE` |
| 08:43:34.577 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryE.IPL` |
| 08:43:34.577 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryE.IPL` |
| 08:43:34.578 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryN.IDE` |
| 08:43:34.578 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryN.IDE` |
| 08:43:34.579 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryN.IPL` |
| 08:43:34.579 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryN.IPL` |
| 08:43:34.580 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryS.IDE` |
| 08:43:34.580 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryS.IDE` |
| 08:43:34.581 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryW.IDE` |
| 08:43:34.581 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryW.IDE` |
| 08:43:34.584 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryW.IPL` |
| 08:43:34.584 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryW.IPL` |
| 08:43:34.585 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countrys.IPL` |
| 08:43:34.585 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countrys.IPL` |
| 08:43:34.586 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\counxref.IDE` |
| 08:43:34.586 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\counxref.IDE` |
| 08:43:34.588 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\cull.ipl` |
| 08:43:34.588 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\cull.ipl` |
| 08:43:34.590 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\barriers.IDE` |
| 08:43:34.590 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\barriers.IDE` |
| 08:43:34.591 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\dynamic.IDE` |
| 08:43:34.591 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\dynamic.IDE` |
| 08:43:34.592 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\dynamic2.IDE` |
| 08:43:34.592 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\dynamic2.IDE` |
| 08:43:34.595 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\multiobj.IDE` |
| 08:43:34.595 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\multiobj.IDE` |
| 08:43:34.596 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\procobj.IDE` |
| 08:43:34.596 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\procobj.IDE` |
| 08:43:34.598 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\vegepart.IDE` |
| 08:43:34.598 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\vegepart.IDE` |
| 08:43:34.600 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int1.IDE` |
| 08:43:34.600 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int1.IDE` |
| 08:43:34.601 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int1.IPL` |
| 08:43:34.601 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int1.IPL` |
| 08:43:34.603 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int2.IDE` |
| 08:43:34.603 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int2.IDE` |
| 08:43:34.606 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int2.IPL` |
| 08:43:34.606 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int2.IPL` |
| 08:43:34.608 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int3.IDE` |
| 08:43:34.608 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int3.IDE` |
| 08:43:34.610 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int3.IPL` |
| 08:43:34.610 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int3.IPL` |
| 08:43:34.612 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int4.IDE` |
| 08:43:34.612 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int4.IDE` |
| 08:43:34.614 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int4.IPL` |
| 08:43:34.614 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int4.IPL` |
| 08:43:34.617 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int5.IDE` |
| 08:43:34.617 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int5.IDE` |
| 08:43:34.619 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int5.IPL` |
| 08:43:34.619 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int5.IPL` |
| 08:43:34.621 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_intb.IDE` |
| 08:43:34.621 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_intb.IDE` |
| 08:43:34.623 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_intb.IPL` |
| 08:43:34.623 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_intb.IPL` |
| 08:43:34.627 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_LA.IDE` |
| 08:43:34.627 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_LA.IDE` |
| 08:43:34.629 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_LA.IPL` |
| 08:43:34.629 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_LA.IPL` |
| 08:43:34.631 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_SF.IDE` |
| 08:43:34.631 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_SF.IDE` |
| 08:43:34.634 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_SF.IPL` |
| 08:43:34.634 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_SF.IPL` |
| 08:43:34.637 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_cont.IDE` |
| 08:43:34.637 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_cont.IDE` |
| 08:43:34.639 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_cont.IPL` |
| 08:43:34.639 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_cont.IPL` |
| 08:43:34.642 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_veg.IDE` |
| 08:43:34.642 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_veg.IDE` |
| 08:43:34.644 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_veg.IPL` |
| 08:43:34.644 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_veg.IPL` |
| 08:43:34.648 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\propext.IDE` |
| 08:43:34.648 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\propext.IDE` |
| 08:43:34.651 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\props.IDE` |
| 08:43:34.651 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\props.IDE` |
| 08:43:34.653 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\props2.IDE` |
| 08:43:34.653 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\props2.IDE` |
| 08:43:34.656 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\savehous.IDE` |
| 08:43:34.656 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\savehous.IDE` |
| 08:43:34.660 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\savehous.IPL` |
| 08:43:34.660 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\savehous.IPL` |
| 08:43:34.663 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\stadint.IDE` |
| 08:43:34.663 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\stadint.IDE` |
| 08:43:34.665 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\stadint.IPL` |
| 08:43:34.665 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\stadint.IPL` |
| 08:43:34.671 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\levelmap.IDE` |
| 08:43:34.671 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\levelmap.IDE` |
| 08:43:34.675 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\levelmap.IPL` |
| 08:43:34.675 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\levelmap.IPL` |
| 08:43:34.678 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\levelxre.IDE` |
| 08:43:34.678 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\levelxre.IDE` |
| 08:43:34.684 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\seabed.IDE` |
| 08:43:34.684 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\seabed.IDE` |
| 08:43:34.688 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\seabed.IPL` |
| 08:43:34.688 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\seabed.IPL` |
| 08:43:34.693 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluLA.ipl` |
| 08:43:34.693 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluLA.ipl` |
| 08:43:34.697 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluSF.ipl` |
| 08:43:34.697 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluSF.ipl` |
| 08:43:34.703 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluint.ipl` |
| 08:43:34.703 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluint.ipl` |
| 08:43:34.707 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluveg.ipl` |
| 08:43:34.707 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluveg.ipl` |
| 08:43:34.713 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\tunnels.ipl` |
| 08:43:34.713 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\tunnels.ipl` |
| 08:43:34.717 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasE.IDE` |
| 08:43:34.717 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasE.IDE` |
| 08:43:34.724 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasE.IPL` |
| 08:43:34.724 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasE.IPL` |
| 08:43:34.729 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasN.IDE` |
| 08:43:34.729 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasN.IDE` |
| 08:43:34.736 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasN.IPL` |
| 08:43:34.736 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasN.IPL` |
| 08:43:34.741 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasS.IDE` |
| 08:43:34.741 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasS.IDE` |
| 08:43:34.747 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasS.IPL` |
| 08:43:34.747 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasS.IPL` |
| 08:43:34.752 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasW.IDE` |
| 08:43:34.752 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasW.IDE` |
| 08:43:34.759 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasW.IPL` |
| 08:43:34.759 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasW.IPL` |
| 08:43:34.766 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegaxref.IDE` |
| 08:43:34.766 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegaxref.IDE` |
| 08:43:34.771 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\veh_mods\veh_mods.IDE` |
| 08:43:34.771 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\veh_mods\veh_mods.IDE` |
| 08:43:34.778 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\OBJECT.DAT` |
| 08:43:34.778 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\OBJECT.DAT` |
| 08:43:34.784 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\PEDS.IDE` |
| 08:43:34.784 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\PEDS.IDE` |
| 08:43:34.790 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\PEDSTATS.DAT` |
| 08:43:34.790 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\PEDSTATS.DAT` |
| 08:43:34.796 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\TXDCUT.IDE` |
| 08:43:34.796 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\TXDCUT.IDE` |
| 08:43:34.803 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\VEHICLES.IDE` |
| 08:43:34.803 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\VEHICLES.IDE` |
| 08:43:34.811 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\WEAPON.DAT` |
| 08:43:34.811 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\WEAPON.DAT` |
| 08:43:34.816 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\melee.dat` |
| 08:43:34.816 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\melee.dat` |
| 08:43:34.824 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\water.dat` |
| 08:43:34.824 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\water.dat` |
| 08:43:34.833 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\water1.dat` |
| 08:43:34.833 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\water1.dat` |
| 08:43:34.834 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\HANDLING.CFG` |
| 08:43:34.834 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\HANDLING.CFG` |
| 08:43:34.840 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\MODELS\COLL\WEAPONS.COL` |
| 08:43:34.840 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\MODELS\COLL\WEAPONS.COL` |
| 08:43:34.847 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\PLANTS.DAT` |
| 08:43:34.847 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\PLANTS.DAT` |
| 08:43:34.855 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\TIMECYC.DAT` |
| 08:43:34.855 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\TIMECYC.DAT` |
| 08:43:34.855 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\furnitur.dat` |
| 08:43:34.855 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\furnitur.dat` |
| 08:43:34.861 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\procobj.dat` |
| 08:43:34.861 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\procobj.dat` |
| 08:43:34.868 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\surface.dat` |
| 08:43:34.868 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\surface.dat` |
| 08:43:34.873 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\surfinfo.dat` |
| 08:43:34.873 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\surfinfo.dat` |
| 08:43:34.882 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\ANIM\PED.IFP` |
| 08:43:34.882 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\ANIM\PED.IFP` |
| 08:43:34.894 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\STATDISP.DAT` |
| 08:43:34.894 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\STATDISP.DAT` |
| 08:43:34.916 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\AUDIO\CONFIG\BankLkup.dat` |
| 08:43:34.931 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\audio\CONFIG\TrakLkup.dat` |
| 08:43:36.728 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\models\gta3.img` |
| 08:43:36.737 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logs\CEGUI.log` |
| 08:43:36.797 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\sans.ttf` |
| 08:43:36.799 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\pricedown.ttf` |
| 08:43:36.800 | 1 | MTA install | gta_sa.exe | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\PRICEDOWN.TTF` |
| 08:43:36.802 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\sabankgothic.ttf` |
| 08:43:36.802 | 1 | MTA install | gta_sa.exe | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\SABANKGOTHIC.TTF` |
| 08:43:36.802 | 1 | MTA install | gta_sa.exe | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\SAHEADER.TTF` |
| 08:43:36.802 | 1 | MTA install | gta_sa.exe | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\SAGOTHIC.TTF` |
| 08:43:36.803 | 1 | MTA install | gta_sa.exe | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\UNIFONT.TTF` |
| 08:43:36.812 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\usp10.dll` |
| 08:43:36.812 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\usp10.dll` |
| 08:43:36.818 | 1 | MTA ProgramData | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\TextShaping.dll` |
| 08:43:36.818 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\TextShaping.dll` |
| 08:43:36.875 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.xml` |
| 08:43:36.875 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.is.xml` |
| 08:43:36.876 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.png` |
| 08:43:36.877 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.lnf.xml` |
| 08:43:36.991 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\locked.png` |
| 08:43:37.010 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\trashcan.png` |
| 08:43:37.016 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\config\servercache.xml` |
| 08:43:37.026 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\background.png` |
| 08:43:37.054 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\version.png` |
| 08:43:37.054 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_disconnect.png` |
| 08:43:37.055 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_quick_connect.png` |
| 08:43:37.055 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_browse_servers.png` |
| 08:43:37.056 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_host_game.png` |
| 08:43:37.056 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_map_editor.png` |
| 08:43:37.057 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_settings.png` |
| 08:43:37.057 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_about.png` |
| 08:43:37.057 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_quit.png` |
| 08:43:37.058 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\latest_news.png` |
| 08:43:37.064 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\the_language_icon.png` |
| 08:43:37.094 | 1 | MTA install | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\console-input.log` |
| 08:43:37.098 | 1 | GTA:SA install | gta_sa.exe | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\models\coll\peds.col` |

### C. Every distinct registry key (519)

| ops | key |
| ---: | --- |
| 1573 | `CTLs` |
| 1319 | `Certificates` |
| 1309 | `Software\Microsoft\Cryptography` |
| 1299 | `CRLs` |
| 1027 | `Properties\{83da6326-97a6-4088-9453-a1923f573b29}\0009` |
| 875 | `S-1-5-21-1897122795-3016318715-4289215836-500` |
| 804 | `TreatAs` |
| 674 | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` |
| 527 | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` |
| 344 | `Software\Microsoft\SystemCertificates\Disallowed` |
| 340 | `27748148BBE67A43CDBFEC6C3784862CE134E6EA` |
| 297 | `Software\Policies\Microsoft\SystemCertificates\TrustedPublisher\Safer` |
| 268 | `Software\Policies\Microsoft\SystemCertificates\Disallowed` |
| 195 | `InprocHandler` |
| 194 | `SYSTEM\CurrentControlSet\Control\CI\Config` |
| 180 | `Software\Policies\Microsoft\Control Panel\Desktop` |
| 180 | `InprocServer32` |
| 180 | `InprocHandler32` |
| 180 | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` |
| 171 | `AppID\gta_sa.exe` |
| 168 | `LocalServer32` |
| 164 | `Software\Microsoft\Windows\CurrentVersion\WinTrust\Trust Providers\Software Publishing` |
| 157 | `AppID\Multi Theft Auto.exe` |
| 157 | `Default` |
| 145 | `PropertyBag` |
| 143 | `System\Setup` |
| 138 | `Software\Microsoft\SystemCertificates\AuthRoot\AutoUpdate` |
| 135 | `SYSTEM\CurrentControlSet\Control\Cryptography\ECCParameters` |
| 129 | `Software\Microsoft\SystemCertificates\Disallowed\PhysicalStores` |
| 129 | `System\CurrentControlSet\Services\Tcpip\Parameters\Interfaces` |
| 122 | `Control Panel\Desktop\LanguageConfiguration` |
| 112 | `CLSID\{00000339-0000-0000-C000-000000000046}` |
| 111 | `EncodingType 1` |
| 108 | `exefile` |
| 107 | `LocalServer` |
| 107 | `Elevation` |
| 97 | `System\CurrentControlSet\Control\GraphicsDrivers\Scheduler` |
| 96 | `SilentProcessExit` |
| 90 | `Control Panel\Desktop` |
| 86 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\SystemCertificates\Disallowed` |
| 86 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\EnterpriseCertificates\Disallowed` |
| 85 | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` |
| 84 | `Software\Microsoft\Internet Explorer\Security` |
| 72 | `System\CurrentControlSet\Control\Session Manager\Environment` |
| 64 | `EncodingType 0` |
| 62 | `SYSTEM\CurrentControlSet\Services\Dnscache\Parameters` |
| 60 | `Applications\%1.exe` |
| 59 | `PerfOptions` |
| 56 | `Software\Microsoft\DirectX\UserGpuPreferences` |
| 55 | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` |
| 52 | `ExplorerCLSIDFlags\{66742402-F9B9-11D1-A202-0000F81FEDEE}` |
| 52 | `System\CurrentControlSet\Services\Tcpip\Parameters` |
| 47 | `Software\Microsoft\Windows\CurrentVersion\Explorer\SyncRootManager` |
| 44 | `Software\Multi Theft Auto: San Andreas All\1.6` |
| 43 | `\REGISTRY\MACHINE\SOFTWARE\Policies\Microsoft\SystemCertificates\Disallowed` |
| 43 | `Clsid` |
| 39 | `SYSTEM\CurrentControlSet\Services\crypt32` |
| 38 | `B7AB3308D1EA4477BA1480125A6FBDA936490CBB` |
| 37 | `Software\Microsoft\Ole` |
| 36 | `.exe` |
| 32 | `Software\Microsoft\Windows\CurrentVersion\Policies\Explorer` |
| 32 | `ProxyStubClsid32` |
| 30 | `Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders` |
| 30 | `ShellEx\IconHandler` |
| 30 | `DocObject` |
| 28 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\LanguagePack\SurrogateFallback` |
| 28 | `{714e3838-d496-4978-9006-3ef4e377df5f}` |
| 27 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\proxy_sa.exe` |
| 25 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\gta_sa.exe` |
| 24 | `Software\Microsoft\COM3` |
| 24 | `System\CurrentControlSet\Services\LanmanWorkstation\Parameters` |
| 24 | `SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\RemoteRender\{6C26BA7D-F0B2-4225-B422-8168C5261E45}\Properties` |
| 22 | `NameSpace_Catalog5` |
| 22 | `ZoneMap\Ranges\` |
| 20 | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\general` |
| 19 | `SessionInfo\2` |
| 18 | `Software\Microsoft\Direct3D` |
| 18 | `KnownFolders` |
| 18 | `Software\Classes\Local Settings\MuiCache\175\52C64B7E` |
| 18 | `Software\Microsoft\SystemCertificates\CA` |
| 18 | `Software\Microsoft\SystemCertificates\Root` |
| 18 | `Software\Microsoft\SystemCertificates\TrustedPeople` |
| 18 | `Software\Microsoft\SystemCertificates\trust` |
| 18 | `F40042E2E5F7E8EF8189FED15519AECE42C3BFA2` |
| 18 | `System\CurrentControlSet\Control\ProfileList` |
| 17 | `Software\Multi Theft Auto: San Andreas All\Common` |
| 16 | `Software\Microsoft\Ole\FeatureDevelopmentProperties` |
| 16 | `{9BA61D3F-E73A-11D0-8CD2-00C04FC295EE}` |
| 16 | `{9F3053C5-439D-4BF7-8A77-04F0450A1D9F}` |
| 16 | `{C689AAB8-8E78-11D0-8C47-00C04FC295EE}` |
| 16 | `{C689AAB9-8E78-11D0-8C47-00C04FC295EE}` |
| 16 | `{C689AABA-8E78-11D0-8C47-00C04FC295EE}` |
| 16 | `{DE351A42-8E59-11D0-8C47-00C04FC295EE}` |
| 16 | `{DE351A43-8E59-11D0-8C47-00C04FC295EE}` |
| 16 | `Software\Microsoft\Windows\CurrentVersion\Explorer\MountPoints2\CPC\Volume` |
| 16 | `4` |
| 16 | `Application` |
| 15 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto.exe` |
| 15 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto_d.exe` |
| 15 | `BrowseInPlace` |
| 15 | `ddeexec` |
| 14 | `Software\Multi Theft Auto: San Andreas All\Common\diagnostics` |
| 14 | `Software\Microsoft\SystemCertificates\Root\ProtectedRoots` |
| 13 | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` |
| 13 | `command` |
| 13 | `SYSTEM\Software\Microsoft\TIP\AggregateResults` |
| 12 | `Catalog_Entries` |
| 12 | `{000C10F1-0000-0000-C000-000000000046}` |
| 12 | `{06C9E010-38CE-11D4-A2A3-00104BD35090}` |
| 12 | `{0AC5DF4B-CE07-4DE2-B76E-23C839A09FD1}` |
| 12 | `{0F5F58B3-AADE-4B9A-A434-95742D92ECEB}` |
| 12 | `{1629F04E-2799-4DB5-8FE5-ACE10F17EBAB}` |
| 12 | `{1A610570-38CE-11D4-A2A3-00104BD35090}` |
| 12 | `{5598CFF1-68DB-4340-B57F-1CACF88C9A51}` |
| 12 | `{603BCC1F-4B59-4E08-B724-D2C6297EF351}` |
| 12 | `{CF78C6DE-64A2-4799-B506-89ADFF5D16D6}` |
| 12 | `{D1D04F0C-9ABA-430D-B0E4-D7E96ACCE66C}` |
| 12 | `Software\Policies\Microsoft\SystemCertificates\CA` |
| 12 | `0563B8630D62D75ABBC8AB1E4BDFB5A899B24D43` |
| 12 | `07E032E020B72C3F192F0628A2593A19A70F069E` |
| 12 | `2796BAE63F1801E277261BA0D77770028F20EEE4` |
| 12 | `2B8F1B57330DBBA2D07A6C51F70EE90DDAB9AD8E` |
| 12 | `3679CA35668772304D30A5FB873B0FA77BB70D54` |
| 12 | `465B26BEBE7106DD8544C1139D9FA25700C1D7BD` |
| 12 | `47BEABC922EAE80E78783462A79F45C254FDE68B` |
| 12 | `742C3192E607E424EB4549542BE1BBC53E6174E2` |
| 12 | `7E04DE896A3E666D00E687D33FFAD93BE83D349E` |
| 12 | `8094640EB5A7A1CA119C1FDDD59F810263A7FBD1` |
| 12 | `843573112A3B319344E5E4ECABC9F26C7CD54D07` |
| 12 | `8782C6C304353BCFD29692D2593E7D44D934FF11` |
| 12 | `925A8F8D2C6D04E0665F596AFF22D863E8256F3F` |
| 12 | `9F5FD91A546DF50C71F0EE7ABD1749988473E239` |
| 12 | `A8985D3A65E5E5C4B2D7D66D40C6DD2FB19C5436` |
| 12 | `B1BC968BD4F49D622AA89A81F2150152A41D829C` |
| 12 | `C3197C3924E654AF1BC4AB20957AE2C30E13026A` |
| 12 | `CABD2A79A1076A31F21D253635CB039D4329A5E8` |
| 12 | `CCBBF9E1485AF63CE47ABF8E9E648C2504FC319D` |
| 12 | `D1CBCA5DB2D52A7F693B674DE5F05A1D0C957DF0` |
| 12 | `D69B561148F01C77C54578C10926DF5B856976AD` |
| 12 | `DF3C24F9BFD666761B268073FE06D1CC8D4F82A4` |
| 12 | `EC2C834072AF269510FF0EF203EE3170F6789DCA` |
| 12 | `Software\Policies\Microsoft\SystemCertificates\trust` |
| 12 | `DDFB16CD4931C973A2037D3FC83A4D7D775D05E4` |
| 12 | `D30F05F637E605239C0070D1EA9860D434AC2A94` |
| 12 | `FEE449EE0E3965A5246F000E87FDE2A065FD89D4` |
| 12 | `A377D1B1C0538833035211F4083D00FECC414DAB` |
| 12 | `nistP256` |
| 12 | `CustomAttributes` |
| 12 | `CLSID\{4590F811-1D3A-11D0-891F-00AA004B2E24}` |
| 12 | `CLSID\{7C857801-7381-11CF-884D-00AA004B2E24}` |
| 12 | `CLSID\{D68AF00A-29CB-43FA-8504-CE99A996D9EA}` |
| 12 | `CLSID\{E7D35CFA-348B-485E-B524-252725D697CA}` |
| 12 | `CLSID\{1B1CAD8C-2DAB-11D2-B604-00104B703EFD}` |
| 11 | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` |
| 10 | `Software\Policies\Microsoft\SystemCertificates\TrustedPeople` |
| 10 | `{a1d7af83-b525-4e7e-82a3-a98598e402de}\` |
| 10 | `1` |
| 10 | `2` |
| 10 | `3` |
| 10 | `SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\RemoteRender\{6C26BA7D-F0B2-4225-B422-8168C5261E45}` |
| 9 | `AppId_Catalog` |
| 9 | `0000000B` |
| 9 | `Software\Multi Theft Auto: San Andreas All\1.6\testkeypath` |
| 9 | `CurVer` |
| 9 | `11` |
| 9 | `7` |
| 9 | `8` |
| 9 | `System\CurrentControlSet\Control\MediaResources\` |
| 9 | `Speaker Configuration` |
| 9 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID2\{871C5380-42A0-1069-A2EA-08002B30309D}\ShellFolder` |
| 8 | `System\CurrentControlSet\Services\WinSock2\Parameters` |
| 8 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers` |
| 8 | `0BC5E76773D2E44FC9903D4DFEFE451553BBEC4A` |
| 8 | `109F1CAED645BB78B3EA2B94C0697C740733031C` |
| 8 | `D559A586669B08F46A30A133F8A9ED3D038E2EA8` |
| 8 | `0119E81BE9A14CD8E22F40AC118C687ECBA3F4D8` |
| 8 | `06F1AA330B927B753A40E68CDF22E34BCBEF3352` |
| 8 | `18F7C1FCC3090203FD5BAA2F861A754976C8DD25` |
| 8 | `245C97DF7514E7CF2DF8BE72AE957B9E04741E85` |
| 8 | `31F9FC8BA3805986B721EA7295C65B3A44534274` |
| 8 | `3B1EFD3A66EA28B16697394703A72CA340A05BD5` |
| 8 | `7F88CD7223F3C813818C994614A89C99FA3B5247` |
| 8 | `8F43288AD272F3103B6FB1428485EA3014C0BCFE` |
| 8 | `92B46C76E13054E104F230517E6E504D43AB10B5` |
| 8 | `A43489159A520F0D93D032CCAF37E7FE20A8B419` |
| 8 | `BE36A4562FB2EE05DBB3D32323ADF445084ED656` |
| 8 | `CDD4EEAE6000AC7F40C3802C171E30148030C072` |
| 8 | `Software\Microsoft\SystemCertificates\SmartCardRoot` |
| 8 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\ZoneMap\` |
| 8 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\0` |
| 8 | `Applications\gta_sa.exe` |
| 8 | `gta_sa.exe` |
| 8 | `Software\Microsoft\WBEM\CIMOM` |
| 7 | `Software\Multi Theft Auto: San Andreas All\1.5` |
| 7 | `10` |
| 7 | `5` |
| 7 | `6` |
| 7 | `9` |
| 7 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\Software\Microsoft\Windows\CurrentVersion\Internet Settings\Connections` |
| 6 | `Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced` |
| 6 | `Software\Microsoft\Direct3D\Drivers` |
| 6 | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6` |
| 6 | `000000000001` |
| 6 | `000000000002` |
| 6 | `000000000003` |
| 6 | `000000000004` |
| 6 | `00000012` |
| 6 | `1.2.840.113549.1.9.16.1.1` |
| 6 | `1.2.840.113549.1.9.16.2.1` |
| 6 | `1.2.840.113549.1.9.16.2.11` |
| 6 | `1.2.840.113549.1.9.16.2.12` |
| 6 | `1.2.840.113549.1.9.16.2.2` |
| 6 | `1.2.840.113549.1.9.16.2.3` |
| 6 | `#2000` |
| 6 | `#2001` |
| 6 | `#2002` |
| 6 | `#2003` |
| 6 | `#2004` |
| 6 | `#2005` |
| 6 | `#2006` |
| 6 | `#2007` |
| 6 | `#2008` |
| 6 | `#2009` |
| 6 | `#2010` |
| 6 | `#2011` |
| 6 | `#2012` |
| 6 | `#2130` |
| 6 | `#2221` |
| 6 | `#2222` |
| 6 | `#2223` |
| 6 | `1.3.6.1.4.1.311.12.2.1` |
| 6 | `1.3.6.1.4.1.311.12.2.2` |
| 6 | `1.3.6.1.4.1.311.12.2.3` |
| 6 | `1.3.6.1.4.1.311.16.1.1` |
| 6 | `1.3.6.1.4.1.311.16.4` |
| 6 | `1.3.6.1.4.1.311.2.1.10` |
| 6 | `1.3.6.1.4.1.311.2.1.11` |
| 6 | `1.3.6.1.4.1.311.2.1.12` |
| 6 | `1.3.6.1.4.1.311.2.1.15` |
| 6 | `1.3.6.1.4.1.311.2.1.20` |
| 6 | `1.3.6.1.4.1.311.2.1.25` |
| 6 | `1.3.6.1.4.1.311.2.1.26` |
| 6 | `1.3.6.1.4.1.311.2.1.27` |
| 6 | `1.3.6.1.4.1.311.2.1.28` |
| 6 | `1.3.6.1.4.1.311.2.1.30` |
| 6 | `1.3.6.1.4.1.311.2.1.4` |
| 6 | `1.3.6.1.4.1.311.2.4.2` |
| 6 | `1.3.6.1.4.1.311.2.4.3` |
| 6 | `Software\Microsoft\SystemCertificates\CA\PhysicalStores` |
| 6 | `Software\Microsoft\SystemCertificates\Root\PhysicalStores` |
| 6 | `Software\Microsoft\SystemCertificates\TrustedPeople\PhysicalStores` |
| 6 | `Software\Microsoft\SystemCertificates\trust\PhysicalStores` |
| 6 | `Software\Policies\Microsoft\Windows\Explorer` |
| 6 | `shell\open` |
| 6 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\1` |
| 6 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\2` |
| 6 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\3` |
| 6 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\4` |
| 6 | `Progid` |
| 6 | `CLSID\{0000032A-0000-0000-C000-000000000046}` |
| 6 | `AppID\wow64_helper.exe` |
| 6 | `Software\Microsoft\Windows\CurrentVersion` |
| 5 | `Software\Classes\Local Settings` |
| 5 | `en-US` |
| 5 | `000000000005` |
| 5 | `1.2.840.113549.1.9.16.2.4` |
| 5 | `1.3.6.1.4.1.311.2.4.4` |
| 5 | `Software\Microsoft\SystemCertificates\My` |
| 5 | `system\CurrentControlSet\control\NetworkProvider\ProviderOrder` |
| 5 | `Preference` |
| 5 | `ZiffDavisWinMarkBenchmark` |
| 5 | `System\CurrentControlSet\Control\MediaResources\DirectSound\Application Compatibility\GTA_SA.EXE437101CA00DB7A00\` |
| 5 | `DirectSound\` |
| 5 | `System\CurrentControlSet\Control\MediaProperties\PrivateProperties\DirectInput` |
| 5 | `GTA_SA.EXE437101CA00DB7A00` |
| 4 | `Multi Theft Auto.exe` |
| 4 | `SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize` |
| 4 | `ar-SA` |
| 4 | `Control Panel\Desktop\MuiCached\MachineLanguageConfiguration` |
| 4 | `Control Panel\Desktop\MuiCached` |
| 4 | `\REGISTRY\MACHINE\Software\WOW6432Node\Microsoft\WBEM\CIMOM` |
| 4 | `Software\Classes` |
| 4 | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\gta_sa.exe` |
| 4 | `{62AB5D82-FDC1-4DC3-A9DD-070D1D495D97}` |
| 4 | `Software\Microsoft\Windows\CurrentVersion\Explorer` |
| 4 | `{FDD39AD0-238F-46AF-ADB4-6C85480369C7}` |
| 4 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\LanguagePack\DataStore_V1.0` |
| 4 | `CryptSIPDllPutSignedDataMsg` |
| 4 | `CryptSIPDllGetCaps` |
| 4 | `CryptSIPDllGetSignedDataMsg` |
| 4 | `1.3.6.1.4.1.311.60.3.1!7` |
| 4 | `1.3.6.1.4.1.311.60.3.2!7` |
| 4 | `1.3.6.1.4.1.311.60.3.3!7` |
| 4 | `1.3.6.1.4.1.311.64.1.1!7` |
| 4 | `1.3.6.1.4.1.311.80.1!7` |
| 4 | `#16` |
| 4 | `Ldap` |
| 4 | `CertDllOpenStoreProv` |
| 4 | `CryptDllDecodeObjectEx` |
| 4 | `CryptDllDecodeObject` |
| 4 | `CryptSIPDllVerifyIndirectData` |
| 4 | `CryptDllVerifyEncodedSignature` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\SystemCertificates\CA` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\EnterpriseCertificates\CA` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\SystemCertificates\Root` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\EnterpriseCertificates\Root` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\SystemCertificates\TrustedPeople` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\EnterpriseCertificates\TrustedPeople` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\SystemCertificates\trust` |
| 4 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\EnterpriseCertificates\trust` |
| 4 | `Software\Policies\Microsoft\SystemCertificates` |
| 4 | `CryptDllImportPublicKeyInfoEx2` |
| 4 | `CryptDllImportPublicKeyInfoEx` |
| 4 | `CryptDllConvertPublicKeyInfo` |
| 4 | `Drive\shellex\FolderExtensions` |
| 4 | `Drive\shellex\FolderExtensions\{fbeb8a05-beee-4442-804e-409d6c4515e9}` |
| 4 | `{F38BF404-1D43-42F2-9305-67DE0B28FC23}` |
| 4 | `{3EB685DB-65F9-4CF6-A03A-E3EF65729F3D}` |
| 4 | `Software\Microsoft\Windows\CurrentVersion\Explorer\KnownFolderSettings` |
| 4 | `{5E6C858F-0E22-4760-9AFE-EA3317B67173}` |
| 4 | `{319b81f1-7b55-4379-9421-c98b6f8de19c}\` |
| 4 | `SystemFileAssociations\.exe` |
| 4 | `Directory` |
| 4 | `Folder` |
| 4 | `AllFilesystemObjects` |
| 4 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings` |
| 4 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\` |
| 4 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\` |
| 4 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\` |
| 4 | `Software\Microsoft` |
| 4 | `Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders` |
| 4 | `Bug!` |
| 4 | `DemolitionDerby2` |
| 4 | `Diablo` |
| 4 | `MortalKombat3` |
| 4 | `MsGolf98` |
| 4 | `NHLPowerPlay` |
| 4 | `NortonSystemInfo` |
| 4 | `Rogue Squadron` |
| 4 | `Savage` |
| 4 | `ScorchedPlanet` |
| 4 | `SilentThunder` |
| 4 | `StarCraft100` |
| 4 | `StarCraft115` |
| 4 | `StarCraftDemo` |
| 4 | `Terracide` |
| 4 | `ThirdDimension` |
| 4 | `ZiffDavisQualityBenchmark` |
| 4 | `Software\Microsoft\Direct3D\Shims\EnableOverlays` |
| 4 | `Software\Microsoft\Windows NT\CurrentVersion\ProfileList` |
| 4 | `Interface\{423EC01E-2E35-11D2-B604-00104B703EFD}` |
| 4 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts` |
| 3 | `000000000006` |
| 3 | `000000000007` |
| 3 | `000000000008` |
| 3 | `000000000009` |
| 3 | `000000000010` |
| 3 | `000000000011` |
| 3 | `000000000012` |
| 3 | `000000000013` |
| 3 | `Protocol_Catalog9` |
| 3 | `System\CurrentControlSet\Services\Winsock2\Parameters` |
| 3 | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\Multi Theft Auto.exe` |
| 3 | `Software\Microsoft\CTF\DirectSwitchHotkeys` |
| 3 | `Software\Microsoft\SystemCertificates\My\PhysicalStores` |
| 3 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\ZoneMap` |
| 3 | `DropTarget` |
| 3 | `SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices` |
| 3 | `FileInfo` |
| 3 | `Wof Instance` |
| 3 | `npsvctrig` |
| 3 | `luafv` |
| 3 | `FileCrypt Instance` |
| 3 | `CldFlt` |
| 3 | `wcifs Outer Instance` |
| 3 | `storqosflt` |
| 3 | `WdFilter Instance` |
| 3 | `bindflt Instance` |
| 3 | `System\CurrentControlSet\Services\Tcpip6\Parameters\Interfaces` |
| 3 | `SOFTWARE\Microsoft\OLE` |
| 3 | `CLSID\{8BC3F05E-D86B-11D0-A075-00C04FB68820}` |
| 3 | `Interface\{00000134-0000-0000-C000-000000000046}` |
| 3 | `Interface\{F309AD18-D86A-11D0-A075-00C04FB68820}` |
| 3 | `Interface\{D4781CD6-E5D3-44DF-AD94-930EFE48A887}` |
| 3 | `Interface\{9F6C78EF-FCE5-42FA-ABEA-3E7DF91921DC}` |
| 3 | `Interface\{9556DC99-828C-11CF-A37E-00AA003240C7}` |
| 3 | `Interface\{027947E1-D731-11CE-A357-000000000001}` |
| 3 | `Interface\{1C1C45EE-4395-11D2-B60B-00104B703EFD}` |
| 3 | `Software\Microsoft\AMSI\Providers2` |
| 3 | `DefaultIcon` |
| 3 | `shell\open\command` |
| 2 | `{F1B32785-6FBA-4FCF-9D55-7B8E7F157091}` |
| 2 | `09137E52` |
| 2 | `000000000014` |
| 2 | `SOFTWARE\Classes\Local Settings\Software\Microsoft\Windows\GameUX\ServiceLocation` |
| 2 | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontLink\SystemLink` |
| 2 | `Software\Policies\Microsoft\Cryptography` |
| 2 | `CryptDllFindOIDInfo` |
| 2 | `Software\Microsoft\Cryptography\OID\EncodingType 0\CertDllCreateCertificateChainEngine\Config` |
| 2 | `\REGISTRY\MACHINE\SOFTWARE\Policies\Microsoft\SystemCertificates\CA` |
| 2 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\SystemCertificates\AuthRoot` |
| 2 | `\REGISTRY\MACHINE\SOFTWARE\Policies\Microsoft\SystemCertificates\Root` |
| 2 | `\REGISTRY\MACHINE\SOFTWARE\Microsoft\SystemCertificates\SmartCardRoot` |
| 2 | `\REGISTRY\MACHINE\SOFTWARE\Policies\Microsoft\SystemCertificates\TrustedPeople` |
| 2 | `\REGISTRY\MACHINE\SOFTWARE\Policies\Microsoft\SystemCertificates\trust` |
| 2 | `CertDllVerifyCertificateChainPolicy` |
| 2 | `UrlDllGetObjectUrl` |
| 2 | `SchemeDllRetrieveEncodedObjectW` |
| 2 | `S-1-5-21-1897122795-3016318715-4289215836-500\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders` |
| 2 | `ContextDllCreateObjectContext` |
| 2 | `CryptDllEncodeObjectEx` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID\{20D04FE0-3AEA-1069-A2D8-08002B30309D}\ShellFolder` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Policies\NonEnum` |
| 2 | `{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}` |
| 2 | `{1B3EA5DC-B587-4786-B4EF-BD1DC332AEAE}` |
| 2 | `{F42EE2D3-909F-4907-8871-4C22FC0BF756}` |
| 2 | `{A0C69A99-21C8-4671-8703-7934162FCF1D}` |
| 2 | `{0DDD015D-B06C-45D5-8C4C-F59713854639}` |
| 2 | `{35286A68-3C57-41A1-BBB1-0EAE73D76C95}` |
| 2 | `{7D83EE9B-2244-4E70-B1F5-5393042AF1E4}` |
| 2 | `{A52BBA46-E9E1-435F-B3D9-28DAA648C0F6}` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Explorer\IdListAliasTranslations` |
| 2 | `{0AC0837C-BBF8-452A-850D-79D08E667CA7}` |
| 2 | `{625B53C3-AB48-4EC1-BA1F-A1EF4146FC19}` |
| 2 | `{A4115719-D62E-491D-AA7C-E74B8BE3B067}` |
| 2 | `{AE50C081-EBD2-438A-8655-8A092E34987A}` |
| 2 | `{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}` |
| 2 | `Software\Microsoft\Internet Explorer\Main` |
| 2 | `Software\Policies\Microsoft\Internet Explorer\Main` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings` |
| 2 | `Software\Policies\Microsoft\Internet Explorer\Main\FeatureControl` |
| 2 | `FEATURE_ALLOW_REVERSE_SOLIDUS_IN_USERINFO_KB932562` |
| 2 | `FEATURE_USE_IETLDLIST_FOR_DOMAIN_DETERMINATION` |
| 2 | `FEATURE_URI_DISABLECACHE` |
| 2 | `Software\Microsoft\Internet Explorer\Main\FeatureControl` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\ZoneMap\Domains\` |
| 2 | `FEATURE_IGNORE_POLICIES_ZONEMAP_IF_ESC_ENABLED_KB918915` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\ZoneMap` |
| 2 | `Software\Policies` |
| 2 | `Software` |
| 2 | `FEATURE_ZONES_CHECK_ZONEMAP_POLICY_KB941001` |
| 2 | `FEATURE_INITIALIZE_URLACTION_SHELLEXECUTE_TO_ALLOW_KB936610` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\ZoneMap\` |
| 2 | `System\CurrentControlSet\Control\Hvsi` |
| 2 | `Software\Policies\Microsoft\Internet Explorer` |
| 2 | `0` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\0` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\1` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\2` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\3` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Zones\4` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\0` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\0` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\1` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\1` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\2` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\2` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\3` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\3` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\4` |
| 2 | `Software\Policies\Microsoft\Windows\CurrentVersion\Internet Settings\Lockdown_Zones\4` |
| 2 | `FEATURE_LOCALMACHINE_LOCKDOWN` |
| 2 | `{FD228CB7-AE11-4AE3-864C-16F3910AB8FE}` |
| 2 | `{352481E8-33BE-4251-BA85-6007CAEDCF9D}` |
| 2 | `FEATURE_ZONES_DEFAULT_DRIVE_INTRANET_KB941000` |
| 2 | `SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced` |
| 2 | `{2B0F765D-C0E9-4171-908E-08A611B84FF6}` |
| 2 | `SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\StartPage` |
| 2 | `{B97D20BB-F46A-4C97-BA10-5E3608430854}` |
| 2 | `Control Panel\International\User Profile` |
| 2 | `system\CurrentControlSet\control\NetworkProvider\HwOrder` |
| 2 | `Control Panel\International\Geo` |
| 2 | `Software\Policies\Microsoft\Windows\AppCompat` |
| 2 | `{82A5EA35-D9CD-47C5-9629-E15D2F714E6E}` |
| 2 | `\REGISTRY\MACHINE\Software\WOW6432Node\Microsoft\DirectDraw\MostRecentApplication` |
| 2 | `SYSTEM\CurrentControlSet\Control\DevQuery` |
| 2 | `Calibration` |
| 2 | `Software\Microsoft\DirectInput` |
| 2 | `VID_0627&PID_0001` |
| 2 | `CryptDllEncodeObject` |
| 2 | `wcifs Instance` |
| 2 | `AppCompatFlags\Layers` |
| 2 | `Software\Microsoft\OLE\Tracing` |
| 2 | `Software\Microsoft\Rpc` |
| 2 | `Software\Microsoft\OLE` |
| 2 | `{a8347294-cdb9-11ef-9432-806e6f6e6963}` |
| 2 | `Software\Microsoft\Direct3D\Shims\MaximizedWindowedMode` |
| 2 | `Software\Microsoft\Windows\CurrentVersion\Themes\Personalize` |
| 1 | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\Common` |
| 1 | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\testkeypath` |
| 1 | `Keys` |
| 1 | `Advanced` |
| 1 | `ActivatableClassId` |
| 1 | `Windows.Internal.StateRepository.FileTypeAssociation` |
| 1 | `\REGISTRY\MACHINE\Software\WOW6432Node\Microsoft\Direct3D\MostRecentApplication` |
| 1 | `DeviceInstances` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software\Microsoft` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software\Microsoft\Windows` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software\Microsoft\Windows\CurrentVersion` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software\Microsoft\Windows\CurrentVersion\Explorer` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID2` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID2\{871C5380-42A0-1069-A2EA-08002B30309D}` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID2\{871C5380-42A0-1069-A2EA-08002B30309D}\ShellFolder` |
| 1 | `S-1-5-21-1897122795-3016318715-4289215836-1000` |
| 1 | `S-1-5-21-1897122795-3016318715-4289215836-1001` |
| 1 | `SOFTWARE\Microsoft\OLEAUT` |
| 1 | `Software\Microsoft\Windows\CurrentVersion\Explorer\FolderDescriptions` |
| 1 | `Software\Policies\Microsoft\Windows NT\Rpc` |
| 1 | `Software\Microsoft\OLE\AppCompat` |
| 1 | `Software\Microsoft\WBEM` |
| 1 | `Software\Microsoft\AMSI\Providers` |
| 1 | `Software\Classes\CLSID\{2781761E-28E0-4109-99FE-B9D127C57AFE}\InprocServer32` |
| 1 | `Software\Microsoft\AMSI` |
| 1 | `\REGISTRY\USER\S-1-5-21-1897122795-3016318715-4289215836-500\Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers` |
| 1 | `Software\Classes\discord-468493322583801867` |
| 1 | `shell` |
| 1 | `open` |

### D. Image loads in order (282 events)

| ts | pid | process | image | base | size |
| --- | ---: | --- | --- | --- | ---: |
| 08:43:21.003 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe` | 0xCA0000 | 0xAA000 |
| 08:43:21.003 | 5232 | Multi Theft Auto.exe | `C:\Windows\System32\ntdll.dll` | 0x7FFFE0F30000 | 0x200000 |
| 08:43:21.003 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ntdll.dll` | 0x77A90000 | 0x1A8000 |
| 08:43:21.004 | 5232 | Multi Theft Auto.exe | `C:\Windows\System32\wow64.dll` | 0x7FFFDF2C0000 | 0x57000 |
| 08:43:21.004 | 5232 | Multi Theft Auto.exe | `C:\Windows\System32\wow64base.dll` | 0x7FFFDF500000 | 0x8000 |
| 08:43:21.004 | 5232 | Multi Theft Auto.exe | `C:\Windows\System32\wow64win.dll` | 0x7FFFDFE60000 | 0x8A000 |
| 08:43:21.004 | 5232 | Multi Theft Auto.exe | `C:\Windows\System32\wow64con.dll` | 0x7FFFE0230000 | 0x16000 |
| 08:43:21.005 | 5232 | Multi Theft Auto.exe | `C:\Windows\System32\wow64cpu.dll` | 0x77A80000 | 0x9000 |
| 08:43:21.006 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\kernel32.dll` | 0x77120000 | 0xF0000 |
| 08:43:21.006 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\KernelBase.dll` | 0x76E60000 | 0x243000 |
| 08:43:21.007 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\user32.dll` | 0x76560000 | 0x1A9000 |
| 08:43:21.007 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\win32u.dll` | 0x774E0000 | 0x1A000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\gdi32.dll` | 0x76530000 | 0x23000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\gdi32full.dll` | 0x76330000 | 0xDF000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\msvcp_win.dll` | 0x76DE0000 | 0x7E000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ucrtbase.dll` | 0x77280000 | 0x113000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\advapi32.dll` | 0x75B70000 | 0x7C000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\msvcrt.dll` | 0x77530000 | 0xC2000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sechost.dll` | 0x75C90000 | 0x7B000 |
| 08:43:21.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\rpcrt4.dll` | 0x75D10000 | 0xBB000 |
| 08:43:21.009 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\shell32.dll` | 0x76800000 | 0x5D8000 |
| 08:43:21.009 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ole32.dll` | 0x76710000 | 0xE9000 |
| 08:43:21.009 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\combase.dll` | 0x777A0000 | 0x288000 |
| 08:43:21.009 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\winmm.dll` | 0x75890000 | 0x28000 |
| 08:43:21.010 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\imm32.dll` | 0x77500000 | 0x25000 |
| 08:43:21.013 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\cryptbase.dll` | 0x75880000 | 0xB000 |
| 08:43:21.014 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\bcryptprimitives.dll` | 0x770B0000 | 0x62000 |
| 08:43:21.014 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\kernel.appcore.dll` | 0x75860000 | 0x12000 |
| 08:43:21.015 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\uxtheme.dll` | 0x757E0000 | 0x7C000 |
| 08:43:21.016 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\SHCore.dll` | 0x75E30000 | 0xB4000 |
| 08:43:21.017 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\windows.storage.dll` | 0x75180000 | 0x65D000 |
| 08:43:21.018 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\shlwapi.dll` | 0x77A30000 | 0x4C000 |
| 08:43:21.019 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\profapi.dll` | 0x75160000 | 0x18000 |
| 08:43:21.020 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\loader.dll` | 0x74E80000 | 0x2DB000 |
| 08:43:21.021 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\oleaut32.dll` | 0x75BF0000 | 0x9C000 |
| 08:43:21.021 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wintrust.dll` | 0x77210000 | 0x56000 |
| 08:43:21.021 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\crypt32.dll` | 0x77600000 | 0x103000 |
| 08:43:21.021 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\d3d9.dll` | 0x74D00000 | 0x171000 |
| 08:43:21.021 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\version.dll` | 0x74B30000 | 0x8000 |
| 08:43:21.021 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\dbghelp.dll` | 0x74B40000 | 0x1BB000 |
| 08:43:21.021 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\dwmapi.dll` | 0x74B00000 | 0x27000 |
| 08:43:21.022 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\dbgcore.dll` | 0x74AD0000 | 0x27000 |
| 08:43:21.024 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\msasn1.dll` | 0x74AC0000 | 0xE000 |
| 08:43:21.030 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` | 0x74300000 | 0x7B8000 |
| 08:43:21.031 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ws2_32.dll` | 0x76420000 | 0x65000 |
| 08:43:21.031 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\normaliz.dll` | 0x76410000 | 0x7000 |
| 08:43:21.031 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\bcrypt.dll` | 0x73E70000 | 0x19000 |
| 08:43:21.031 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll` | 0x73E40000 | 0x24000 |
| 08:43:21.031 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\IPHLPAPI.DLL` | 0x73E10000 | 0x24000 |
| 08:43:21.032 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wininet.dll` | 0x73E90000 | 0x46E000 |
| 08:43:21.083 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\iertutil.dll` | 0x73BE0000 | 0x230000 |
| 08:43:21.085 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\clbcatq.dll` | 0x764A0000 | 0x82000 |
| 08:43:21.087 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wbem\wbemprox.dll` | 0x74AB0000 | 0xE000 |
| 08:43:21.087 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wbemcomn.dll` | 0x74A40000 | 0x67000 |
| 08:43:21.092 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wbem\wbemsvc.dll` | 0x74A20000 | 0x11000 |
| 08:43:21.094 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wbem\fastprox.dll` | 0x74950000 | 0xD0000 |
| 08:43:21.096 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\amsi.dll` | 0x74930000 | 0x14000 |
| 08:43:21.096 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\userenv.dll` | 0x74900000 | 0x27000 |
| 08:43:21.097 | 5232 | Multi Theft Auto.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\X86\MpOAV.dll` | 0x74870000 | 0x8E000 |
| 08:43:21.164 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wer.dll` | 0x747B0000 | 0xB5000 |
| 08:43:21.166 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\XInput9_1_0.dll` | 0x74860000 | 0x7000 |
| 08:43:21.166 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3.dll` | 0x74860000 | 0xC000 |
| 08:43:21.166 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\setupapi.dll` | 0x75EF0000 | 0x440000 |
| 08:43:21.168 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll` | 0x74530000 | 0x339000 |
| 08:43:21.168 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ws2_32.dll` | 0x76420000 | 0x65000 |
| 08:43:21.168 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3.dll` | 0x74520000 | 0xC000 |
| 08:43:21.168 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\setupapi.dll` | 0x75EF0000 | 0x440000 |
| 08:43:21.168 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll` | 0x744F0000 | 0x24000 |
| 08:43:21.168 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DX9_42.dll` | 0x74300000 | 0x1E5000 |
| 08:43:21.178 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\msctf.dll` | 0x75A90000 | 0xD9000 |
| 08:43:21.185 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\TextInputFramework.dll` | 0x74220000 | 0xD3000 |
| 08:43:21.191 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\CoreMessaging.dll` | 0x74150000 | 0xC3000 |
| 08:43:21.211 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ntmarta.dll` | 0x74120000 | 0x29000 |
| 08:43:21.836 | 5232 | Multi Theft Auto.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` | 0x736B0000 | 0x7B8000 |
| 08:43:21.837 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\normaliz.dll` | 0x76410000 | 0x7000 |
| 08:43:21.837 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\IPHLPAPI.DLL` | 0x740F0000 | 0x24000 |
| 08:43:21.837 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wininet.dll` | 0x73240000 | 0x46E000 |
| 08:43:22.102 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\TextShaping.dll` | 0x74050000 | 0x96000 |
| 08:43:22.110 | 5232 | Multi Theft Auto.exe | `C:\Windows\WinSxS\x86_microsoft.windows.common-controls_6595b64144ccf1df_6.0.20348.1_none_d0810af484aa16f0\comctl32.dll` | 0x73010000 | 0x223000 |
| 08:43:29.852 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\CoreUIComponents.dll` | 0x72D80000 | 0x28F000 |
| 08:43:29.867 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\cryptsp.dll` | 0x74030000 | 0x13000 |
| 08:43:29.867 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\rsaenh.dll` | 0x74000000 | 0x2F000 |
| 08:43:29.870 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\imagehlp.dll` | 0x77400000 | 0x1A000 |
| 08:43:29.886 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\gpapi.dll` | 0x73FE0000 | 0x1F000 |
| 08:43:30.008 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\cryptnet.dll` | 0x73FB0000 | 0x27000 |
| 08:43:30.528 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x727A0000 | 0x5D3000 |
| 08:43:30.535 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\directxdatabasehelper.dll` | 0x73F70000 | 0x33000 |
| 08:43:30.547 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x727A0000 | 0x5D3000 |
| 08:43:30.551 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x727A0000 | 0x5D3000 |
| 08:43:30.557 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\wldp.dll` | 0x73F40000 | 0x25000 |
| 08:43:30.557 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\drvstore.dll` | 0x72C80000 | 0xFC000 |
| 08:43:30.559 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\devobj.dll` | 0x73F10000 | 0x2A000 |
| 08:43:30.560 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\cfgmgr32.dll` | 0x73ED0000 | 0x3B000 |
| 08:43:30.560 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\cfgmgr32.dll` | 0x5310000 | 0x3B000 |
| 08:43:30.560 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\cfgmgr32.dll` | 0x5350000 | 0x3B000 |
| 08:43:30.576 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\propsys.dll` | 0x72BB0000 | 0xD0000 |
| 08:43:30.588 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\edputil.dll` | 0x73EB0000 | 0x1C000 |
| 08:43:30.600 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\Windows.StateRepositoryPS.dll` | 0x72B20000 | 0x85000 |
| 08:43:30.606 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\urlmon.dll` | 0x72970000 | 0x1A2000 |
| 08:43:30.606 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\srvcli.dll` | 0x73E90000 | 0x1D000 |
| 08:43:30.606 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\netutils.dll` | 0x72730000 | 0xB000 |
| 08:43:30.607 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\iertutil.dll` | 0x72740000 | 0x230000 |
| 08:43:30.610 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sspicli.dll` | 0x72700000 | 0x25000 |
| 08:43:30.621 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\WinTypes.dll` | 0x72610000 | 0xE9000 |
| 08:43:30.634 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\AppResolver.dll` | 0x72590000 | 0x79000 |
| 08:43:30.639 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\BCP47Langs.dll` | 0x72540000 | 0x4A000 |
| 08:43:30.683 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\OneCoreUAPCommonProxyStub.dll` | 0x72160000 | 0x3D3000 |
| 08:43:30.699 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\apphelp.dll` | 0x720B0000 | 0xA2000 |
| 08:43:30.701 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\pcacli.dll` | 0x72090000 | 0x12000 |
| 08:43:30.701 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\mpr.dll` | 0x72070000 | 0x1A000 |
| 08:43:30.702 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\sfc_os.dll` | 0x72060000 | 0x8000 |
| 08:43:30.707 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\ServicingCommon.dll` | 0x71FA0000 | 0xBC000 |
| 08:43:30.713 | 8484 | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe` | 0x400000 | 0x1177000 |
| 08:43:30.713 | 8484 | gta_sa.exe | `C:\Windows\System32\ntdll.dll` | 0x7FFFE0F30000 | 0x200000 |
| 08:43:30.713 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ntdll.dll` | 0x77A90000 | 0x1A8000 |
| 08:43:30.714 | 8484 | gta_sa.exe | `C:\Windows\System32\wow64.dll` | 0x7FFFDF2C0000 | 0x57000 |
| 08:43:30.714 | 8484 | gta_sa.exe | `C:\Windows\System32\wow64base.dll` | 0x7FFFDF500000 | 0x8000 |
| 08:43:30.714 | 8484 | gta_sa.exe | `C:\Windows\System32\wow64win.dll` | 0x7FFFDFE60000 | 0x8A000 |
| 08:43:30.714 | 8484 | gta_sa.exe | `C:\Windows\System32\wow64con.dll` | 0x7FFFE0230000 | 0x16000 |
| 08:43:30.714 | 8484 | gta_sa.exe | `C:\Windows\System32\wow64cpu.dll` | 0x77A80000 | 0x9000 |
| 08:43:30.715 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\kernel32.dll` | 0x77120000 | 0xF0000 |
| 08:43:30.715 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\KernelBase.dll` | 0x76E60000 | 0x243000 |
| 08:43:30.716 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\apphelp.dll` | 0x720B0000 | 0xA2000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ws2_32.dll` | 0x76420000 | 0x65000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\rpcrt4.dll` | 0x75D10000 | 0xBB000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\user32.dll` | 0x76560000 | 0x1A9000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\win32u.dll` | 0x774E0000 | 0x1A000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\gdi32.dll` | 0x76530000 | 0x23000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\gdi32full.dll` | 0x76330000 | 0xDF000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\msvcp_win.dll` | 0x76DE0000 | 0x7E000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ucrtbase.dll` | 0x77280000 | 0x113000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\advapi32.dll` | 0x75B70000 | 0x7C000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\msvcrt.dll` | 0x77530000 | 0xC2000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\sechost.dll` | 0x75C90000 | 0x7B000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ole32.dll` | 0x76710000 | 0xE9000 |
| 08:43:30.719 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\combase.dll` | 0x777A0000 | 0x288000 |
| 08:43:30.720 | 8484 | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll` | 0x71F40000 | 0x5A000 |
| 08:43:30.720 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\shell32.dll` | 0x76800000 | 0x5D8000 |
| 08:43:30.721 | 8484 | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisFile.dll` | 0x10000000 | 0x11000 |
| 08:43:30.721 | 8484 | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\eax.dll` | 0x1850000 | 0x30000 |
| 08:43:30.722 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\winmm.dll` | 0x75890000 | 0x28000 |
| 08:43:30.722 | 8484 | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll` | 0x1880000 | 0x9000 |
| 08:43:30.722 | 8484 | gta_sa.exe | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll` | 0x1BA0000 | 0x108000 |
| 08:43:30.725 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\imm32.dll` | 0x77500000 | 0x25000 |
| 08:43:30.730 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\cryptbase.dll` | 0x75880000 | 0xB000 |
| 08:43:30.730 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\bcryptprimitives.dll` | 0x770B0000 | 0x62000 |
| 08:43:30.737 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` | 0x736B0000 | 0x7B8000 |
| 08:43:30.737 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\oleaut32.dll` | 0x75BF0000 | 0x9C000 |
| 08:43:30.737 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\crypt32.dll` | 0x77600000 | 0x103000 |
| 08:43:30.737 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\normaliz.dll` | 0x76410000 | 0x7000 |
| 08:43:30.737 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wintrust.dll` | 0x77210000 | 0x56000 |
| 08:43:30.738 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wininet.dll` | 0x73240000 | 0x46E000 |
| 08:43:30.738 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll` | 0x744F0000 | 0x24000 |
| 08:43:30.739 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\bcrypt.dll` | 0x73E70000 | 0x19000 |
| 08:43:30.739 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\IPHLPAPI.DLL` | 0x740F0000 | 0x24000 |
| 08:43:30.740 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\msasn1.dll` | 0x74AC0000 | 0xE000 |
| 08:43:30.787 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\version.dll` | 0x74B30000 | 0x8000 |
| 08:43:30.792 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ntmarta.dll` | 0x74120000 | 0x29000 |
| 08:43:30.792 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\windows.storage.dll` | 0x75180000 | 0x65D000 |
| 08:43:30.793 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\SHCore.dll` | 0x75E30000 | 0xB4000 |
| 08:43:30.793 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\shlwapi.dll` | 0x77A30000 | 0x4C000 |
| 08:43:30.794 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\profapi.dll` | 0x75160000 | 0x18000 |
| 08:43:30.796 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll` | 0x74530000 | 0x339000 |
| 08:43:30.796 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DX9_42.dll` | 0x74300000 | 0x1E5000 |
| 08:43:30.797 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dbghelp.dll` | 0x74B40000 | 0x1BB000 |
| 08:43:30.797 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3.dll` | 0x74520000 | 0xC000 |
| 08:43:30.797 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\setupapi.dll` | 0x75EF0000 | 0x440000 |
| 08:43:30.797 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dwmapi.dll` | 0x74B00000 | 0x27000 |
| 08:43:30.805 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xmll.dll` | 0x71EE0000 | 0x58000 |
| 08:43:30.816 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wer.dll` | 0x71E20000 | 0xB5000 |
| 08:43:30.816 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\kernel.appcore.dll` | 0x75860000 | 0x12000 |
| 08:43:30.830 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dinput8.dll` | 0x71EA0000 | 0x38000 |
| 08:43:30.833 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\uxtheme.dll` | 0x757E0000 | 0x7C000 |
| 08:43:30.834 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\InputHost.dll` | 0x71D80000 | 0x11E000 |
| 08:43:30.835 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\CoreMessaging.dll` | 0x74150000 | 0xC3000 |
| 08:43:30.917 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ddraw.dll` | 0x71C90000 | 0xEB000 |
| 08:43:30.920 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dxgi.dll` | 0x71BD0000 | 0xBE000 |
| 08:43:30.921 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dciman32.dll` | 0x71BC0000 | 0x7000 |
| 08:43:30.926 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x715E0000 | 0x5D3000 |
| 08:43:30.931 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\DXCore.dll` | 0x715B0000 | 0x2F000 |
| 08:43:30.936 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d8.dll` | 0x71B00000 | 0xB8000 |
| 08:43:30.937 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d8thk.dll` | 0x71AF0000 | 0x7000 |
| 08:43:30.938 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d9.dll` | 0x74D00000 | 0x171000 |
| 08:43:30.939 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ddraw.dll` | 0x71C90000 | 0xEB000 |
| 08:43:30.940 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dxgi.dll` | 0x71BD0000 | 0xBE000 |
| 08:43:30.940 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dciman32.dll` | 0x71BC0000 | 0x7000 |
| 08:43:30.942 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x715E0000 | 0x5D3000 |
| 08:43:30.946 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dsound.dll` | 0x71B40000 | 0x72000 |
| 08:43:30.948 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\RESAMPLEDMO.DLL` | 0x71AA0000 | 0x98000 |
| 08:43:30.949 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\powrprof.dll` | 0x71A50000 | 0x45000 |
| 08:43:30.950 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\winmmbase.dll` | 0x71A30000 | 0x1E000 |
| 08:43:30.951 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\msdmo.dll` | 0x71A20000 | 0x9000 |
| 08:43:30.953 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\umpdc.dll` | 0x71A10000 | 0xE000 |
| 08:43:30.955 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\clbcatq.dll` | 0x764A0000 | 0x82000 |
| 08:43:30.958 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\MMDevAPI.dll` | 0x71990000 | 0x75000 |
| 08:43:30.960 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\devobj.dll` | 0x73F10000 | 0x2A000 |
| 08:43:30.961 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\cfgmgr32.dll` | 0x73ED0000 | 0x3B000 |
| 08:43:30.961 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\winsta.dll` | 0x71940000 | 0x4E000 |
| 08:43:30.964 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\rdpendp.dll` | 0x718F0000 | 0x43000 |
| 08:43:30.971 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\propsys.dll` | 0x72BB0000 | 0xD0000 |
| 08:43:30.974 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\AudioSes.dll` | 0x71780000 | 0x161000 |
| 08:43:30.983 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ResourcePolicyClient.dll` | 0x71770000 | 0x10000 |
| 08:43:30.994 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\msctf.dll` | 0x75A90000 | 0xD9000 |
| 08:43:30.996 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\hid.dll` | 0x71760000 | 0xA000 |
| 08:43:31.002 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll` | 0x8B70000 | 0x339000 |
| 08:43:31.002 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d9.dll` | 0x74D00000 | 0x171000 |
| 08:43:31.013 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\cryptsp.dll` | 0x74030000 | 0x13000 |
| 08:43:31.014 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\rsaenh.dll` | 0x74000000 | 0x2F000 |
| 08:43:31.016 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\imagehlp.dll` | 0x77400000 | 0x1A000 |
| 08:43:31.027 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\gpapi.dll` | 0x73FE0000 | 0x1F000 |
| 08:43:31.087 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\secur32.dll` | 0x71750000 | 0xA000 |
| 08:43:31.087 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\sspicli.dll` | 0x72700000 | 0x25000 |
| 08:43:31.237 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\NapiNSP.dll` | 0x71730000 | 0x12000 |
| 08:43:31.237 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\mswsock.dll` | 0x716D0000 | 0x51000 |
| 08:43:31.238 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dnsapi.dll` | 0x71620000 | 0xA4000 |
| 08:43:31.238 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\nsi.dll` | 0x76490000 | 0x7000 |
| 08:43:31.240 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\winrnr.dll` | 0x71610000 | 0xE000 |
| 08:43:31.242 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\nlansp_c.dll` | 0x715F0000 | 0x19000 |
| 08:43:31.244 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wshbth.dll` | 0x71590000 | 0x11000 |
| 08:43:31.245 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\FWPUCLNT.DLL` | 0x71530000 | 0x5B000 |
| 08:43:31.247 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\rasadhlp.dll` | 0x715E0000 | 0x8000 |
| 08:43:31.247 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dhcpcsvc.dll` | 0x71510000 | 0x15000 |
| 08:43:31.253 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wbem\wbemprox.dll` | 0x74AB0000 | 0xE000 |
| 08:43:31.253 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wbemcomn.dll` | 0x74A40000 | 0x67000 |
| 08:43:31.345 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wbem\wbemsvc.dll` | 0x74A20000 | 0x11000 |
| 08:43:31.347 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\wbem\fastprox.dll` | 0x74950000 | 0xD0000 |
| 08:43:31.349 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\amsi.dll` | 0x74930000 | 0x14000 |
| 08:43:31.349 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\userenv.dll` | 0x74900000 | 0x27000 |
| 08:43:31.350 | 8484 | gta_sa.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\X86\MpOAV.dll` | 0x74870000 | 0x8E000 |
| 08:43:33.652 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dpapi.dll` | 0x71500000 | 0x8000 |
| 08:43:34.018 | 13240 | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wow64_helper.exe` | 0x7FF7C91B0000 | 0x4A000 |
| 08:43:34.018 | 13240 | wow64_helper.exe | `C:\Windows\System32\ntdll.dll` | 0x7FFFE0F30000 | 0x200000 |
| 08:43:34.019 | 13240 | wow64_helper.exe | `C:\Windows\System32\kernel32.dll` | 0x7FFFDEF30000 | 0xBC000 |
| 08:43:34.019 | 13240 | wow64_helper.exe | `C:\Windows\System32\KernelBase.dll` | 0x7FFFDE620000 | 0x35F000 |
| 08:43:34.020 | 13240 | wow64_helper.exe | `C:\Windows\System32\apphelp.dll` | 0x7FFFDC3A0000 | 0x91000 |
| 08:43:34.021 | 13240 | wow64_helper.exe | `C:\Windows\System32\advapi32.dll` | 0x7FFFDF3D0000 | 0xAE000 |
| 08:43:34.021 | 13240 | wow64_helper.exe | `C:\Windows\System32\msvcrt.dll` | 0x7FFFDEFF0000 | 0xA3000 |
| 08:43:34.021 | 13240 | wow64_helper.exe | `C:\Windows\System32\sechost.dll` | 0x7FFFDEE70000 | 0x9F000 |
| 08:43:34.021 | 13240 | wow64_helper.exe | `C:\Windows\System32\rpcrt4.dll` | 0x7FFFE0BE0000 | 0x11E000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\shell32.dll` | 0x7FFFE0470000 | 0x75B000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\msvcp_win.dll` | 0x7FFFDE9F0000 | 0xA0000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\ucrtbase.dll` | 0x7FFFDEAC0000 | 0x110000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\user32.dll` | 0x7FFFE0250000 | 0x1A5000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\win32u.dll` | 0x7FFFDEA90000 | 0x26000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\gdi32.dll` | 0x7FFFE0D60000 | 0x2B000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\gdi32full.dll` | 0x7FFFDE500000 | 0x111000 |
| 08:43:34.022 | 13240 | wow64_helper.exe | `C:\Windows\System32\winmm.dll` | 0x7FFFD3B60000 | 0x27000 |
| 08:43:34.024 | 13240 | wow64_helper.exe | `C:\Windows\System32\imm32.dll` | 0x7FFFDF280000 | 0x31000 |
| 08:43:34.025 | 13240 | wow64_helper.exe | `C:\Windows\System32\cryptbase.dll` | 0x7FFFDDC50000 | 0xC000 |
| 08:43:34.025 | 13240 | wow64_helper.exe | `C:\Windows\System32\bcryptprimitives.dll` | 0x7FFFDEBD0000 | 0x7D000 |
| 08:43:34.026 | 13240 | wow64_helper.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libwow64.dll` | 0x7FFFC5870000 | 0x6C000 |
| 08:43:34.026 | 13240 | wow64_helper.exe | `C:\Windows\System32\ole32.dll` | 0x7FFFDF510000 | 0x135000 |
| 08:43:34.026 | 13240 | wow64_helper.exe | `C:\Windows\System32\combase.dll` | 0x7FFFDFAE0000 | 0x371000 |
| 08:43:34.026 | 13240 | wow64_helper.exe | `C:\Windows\System32\oleaut32.dll` | 0x7FFFE0E10000 | 0xD7000 |
| 08:43:34.027 | 13240 | wow64_helper.exe | `C:\Windows\System32\userenv.dll` | 0x7FFFDDAE0000 | 0x2E000 |
| 08:43:34.032 | 13240 | wow64_helper.exe | `C:\Windows\System32\windows.storage.dll` | 0x7FFFD1EA0000 | 0x848000 |
| 08:43:34.032 | 13240 | wow64_helper.exe | `C:\Windows\System32\SHCore.dll` | 0x7FFFDF0A0000 | 0xEA000 |
| 08:43:34.033 | 13240 | wow64_helper.exe | `C:\Windows\System32\shlwapi.dll` | 0x7FFFE0D00000 | 0x5F000 |
| 08:43:34.033 | 13240 | wow64_helper.exe | `C:\Windows\System32\profapi.dll` | 0x7FFFDE430000 | 0x21000 |
| 08:43:34.036 | 13240 | wow64_helper.exe | `C:\Windows\System32\kernel.appcore.dll` | 0x7FFFDCEA0000 | 0x17000 |
| 08:43:34.037 | 13240 | wow64_helper.exe | `C:\Windows\System32\clbcatq.dll` | 0x7FFFDF320000 | 0xAF000 |
| 08:43:34.038 | 13240 | wow64_helper.exe | `C:\Windows\System32\wbem\wbemprox.dll` | 0x7FFFD0F90000 | 0x10000 |
| 08:43:34.038 | 13240 | wow64_helper.exe | `C:\Windows\System32\wbemcomn.dll` | 0x7FFFD0E70000 | 0x7F000 |
| 08:43:34.041 | 13240 | wow64_helper.exe | `C:\Windows\System32\wbem\wbemsvc.dll` | 0x7FFFCCA10000 | 0x14000 |
| 08:43:34.043 | 13240 | wow64_helper.exe | `C:\Windows\System32\wbem\fastprox.dll` | 0x7FFFCCAF0000 | 0xF6000 |
| 08:43:34.044 | 13240 | wow64_helper.exe | `C:\Windows\System32\amsi.dll` | 0x7FFFCC930000 | 0x1C000 |
| 08:43:34.045 | 13240 | wow64_helper.exe | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\MpOAV.dll` | 0x7FFFCC880000 | 0xA8000 |
| 08:43:34.046 | 13240 | wow64_helper.exe | `C:\Windows\System32\version.dll` | 0x7FFFD0B50000 | 0xA000 |
| 08:43:34.356 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\ntdll.dll` | 0x7360000 | 0x1A8000 |
| 08:43:34.357 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` | 0x7510000 | 0x7B8000 |
| 08:43:34.895 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\dhcpcsvc6.dll` | 0x714E0000 | 0x15000 |
| 08:43:34.903 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\game_sa.dll` | 0x713B0000 | 0x126000 |
| 08:43:34.919 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\multiplayer_sa.dll` | 0x71340000 | 0x70000 |
| 08:43:34.935 | 8484 | gta_sa.exe | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui.dll` | 0x710F0000 | 0x24F000 |
| 08:43:34.939 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x70B10000 | 0x5D3000 |
| 08:43:34.940 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\directxdatabasehelper.dll` | 0x73F70000 | 0x33000 |
| 08:43:34.941 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x70B10000 | 0x5D3000 |
| 08:43:34.942 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x70B10000 | 0x5D3000 |
| 08:43:34.946 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\d3d10warp.dll` | 0x70B10000 | 0x5D3000 |
| 08:43:36.812 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\usp10.dll` | 0x70AF0000 | 0x17000 |
| 08:43:36.818 | 8484 | gta_sa.exe | `C:\Windows\SysWOW64\TextShaping.dll` | 0x74050000 | 0x96000 |
| 08:43:37.160 | 5232 | Multi Theft Auto.exe | `C:\Windows\SysWOW64\DXCore.dll` | 0x71F70000 | 0x2F000 |

### E. Reproduction

```powershell
# 1. static inventory
python scripts\10-inventory.py target\MTA MTA
python scripts\40-static-graph.py
# 2. traced launch (WPR + snapshots)
powershell -File scripts\20-trace.ps1 -Exe 'C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe' -WorkDir 'C:\Program Files (x86)\MTA San Andreas 1.6' -Seconds 100 -Tag launch01
python scripts\30-reduce.py launch01 --drop-xml
python scripts\60-pathmap.py launch01
# 3. decompile (Ghidra via REA) + digest
powershell -File scripts\50-decompile-all.ps1
python scripts\70-summarize-ghidra.py
python scripts\80-report.py launch01
```

