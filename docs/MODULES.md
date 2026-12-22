# MTA:SA 1.6 — module table (every PE in `target/MTA`)

54 PE modules: 13 decompiled to C with Ghidra 12.2, 6 queued, 35 third-party / vendor DLLs not queued.

| # | module | type | arch | size (MB) | exports | decompiled functions | C text (KB) | code span (KB) | status |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | `mods/deathmatch/client.dll` | DLL | i386 | 5.19 | 326 | 19,843 | 76,690 | 3,542 | decompiled |
| 2 | `mods/deathmatch/pcre3.dll` | DLL | i386 | 0.34 | 214 |  |  |  | - |
| 3 | `MTA/bass.dll` | DLL | i386 | 0.14 | 110 |  |  |  | - |
| 4 | `MTA/bass_aac.dll` | DLL | i386 | 0.27 | 6 |  |  |  | - |
| 5 | `MTA/bass_ac3.dll` | DLL | i386 | 0.04 | 4 |  |  |  | - |
| 6 | `MTA/bass_fx.dll` | DLL | i386 | 0.08 | 17 |  |  |  | - |
| 7 | `MTA/bassflac.dll` | DLL | i386 | 0.04 | 4 |  |  |  | - |
| 8 | `MTA/bassmidi.dll` | DLL | i386 | 0.07 | 41 |  |  |  | - |
| 9 | `MTA/bassmix.dll` | DLL | i386 | 0.03 | 30 |  |  |  | - |
| 10 | `MTA/bassopus.dll` | DLL | i386 | 0.08 | 6 |  |  |  | - |
| 11 | `MTA/basswebm.dll` | DLL | i386 | 0.03 | 4 |  |  |  | - |
| 12 | `MTA/basswma.dll` | DLL | i386 | 0.03 | 19 |  |  |  | - |
| 13 | `MTA/CEF/CEFLauncher.exe` | EXE | i386 | 0.1 | 0 | 506 | 1,691 | 49 | decompiled |
| 14 | `MTA/CEF/CEFLauncher_DLL.dll` | DLL | i386 | 0.86 | 2 | 4,135 | 14,889 | 583 | decompiled |
| 15 | `MTA/cefweb.dll` | DLL | i386 | 1.08 | 2 | 5,477 | 19,765 | 740 | decompiled |
| 16 | `MTA/cgui.dll` | DLL | i386 | 2.28 | 2 | 9,746 | 34,942 | 1,490 | decompiled |
| 17 | `MTA/chrome_elf.dll` | DLL | i386 | 1.25 | 29 |  |  |  | - |
| 18 | `MTA/core.dll` | DLL | i386 | 3.0 | 23 | 12,189 | 47,098 | 2,110 | decompiled |
| 19 | `MTA/D3DCompiler_42.dll` | DLL | i386 | 1.97 | 13 |  |  |  | - |
| 20 | `MTA/d3dcompiler_43.dll` | DLL | i386 | 2.11 | 17 |  |  |  | - |
| 21 | `MTA/d3dcompiler_47.dll` | DLL | i386 | 4.11 | 29 |  |  |  | - |
| 22 | `MTA/D3DX9_42.dll` | DLL | i386 | 1.89 | 329 |  |  |  | - |
| 23 | `MTA/game_sa.dll` | DLL | i386 | 1.11 | 2 | 7,134 | 24,176 | 701 | decompiled |
| 24 | `MTA/libcef.dll` | DLL | i386 | 214.58 | 245 |  |  |  | - |
| 25 | `MTA/libEGL.dll` | DLL | i386 | 0.42 | 115 |  |  |  | - |
| 26 | `MTA/libGLESv2.dll` | DLL | i386 | 7.13 | 1924 |  |  |  | - |
| 27 | `MTA/libwow64.dll` | DLL | x64 | 0.42 | 2 | 1,121 | 5,684 | 277 | decompiled |
| 28 | `MTA/loader.dll` | DLL | i386 | 2.93 | 2 |  |  |  | queued |
| 29 | `MTA/mtasa.dll` | DLL | i386 | 0.29 | 5 | 1,343 | 5,013 | 182 | decompiled |
| 30 | `MTA/multiplayer_sa.dll` | DLL | i386 | 0.44 | 2 | 2,176 | 7,832 | 281 | decompiled |
| 31 | `MTA/netc.dll` | DLL | i386 | 7.8 | 21 |  |  |  | queued |
| 32 | `MTA/pthread.dll` | DLL | i386 | 0.14 | 120 |  |  |  | - |
| 33 | `MTA/tags.dll` | DLL | i386 | 0.04 | 5 |  |  |  | - |
| 34 | `MTA/vk_swiftshader.dll` | DLL | i386 | 4.87 | 239 |  |  |  | - |
| 35 | `MTA/vulkan-1.dll` | DLL | i386 | 0.84 | 265 |  |  |  | - |
| 36 | `MTA/wow64_helper.exe` | EXE | x64 | 0.29 | 1 | 826 | 3,953 | 170 | decompiled |
| 37 | `MTA/xinput1_3.dll` | DLL | i386 | 0.05 | 12 |  |  |  | - |
| 38 | `MTA/xinput1_3_mta.dll` | DLL | i386 | 0.05 | 12 |  |  |  | - |
| 39 | `MTA/XInput9_1_0_mta.dll` | DLL | i386 | 0.02 | 5 |  |  |  | - |
| 40 | `MTA/xmll.dll` | DLL | i386 | 0.34 | 3 | 1,546 | 5,839 | 223 | decompiled |
| 41 | `Multi Theft Auto.exe` | EXE | i386 | 0.69 | 1 | 1,544 | 6,007 | 244 | decompiled |
| 42 | `server/core.dll` | DLL | i386 | 0.32 | 3 |  |  |  | queued |
| 43 | `server/mods/deathmatch/dbconmy.dll` | DLL | i386 | 0.21 | 2 |  |  |  | - |
| 44 | `server/mods/deathmatch/deathmatch.dll` | DLL | i386 | 5.08 | 3 |  |  |  | queued |
| 45 | `server/mods/deathmatch/libcrypto-3.dll` | DLL | i386 | 4.77 | 5682 |  |  |  | - |
| 46 | `server/mods/deathmatch/libmysql.dll` | DLL | i386 | 7.5 | 137 |  |  |  | - |
| 47 | `server/mods/deathmatch/libssl-3.dll` | DLL | i386 | 1.53 | 584 |  |  |  | - |
| 48 | `server/mods/deathmatch/lua5.1.dll` | DLL | i386 | 0.44 | 135 |  |  |  | - |
| 49 | `server/mods/deathmatch/pcre3.dll` | DLL | i386 | 0.34 | 214 |  |  |  | - |
| 50 | `server/MTA Server.exe` | EXE | i386 | 0.34 | 1 |  |  |  | queued |
| 51 | `server/net.dll` | DLL | i386 | 2.11 | 5 |  |  |  | queued |
| 52 | `server/pthread.dll` | DLL | i386 | 0.14 | 120 |  |  |  | - |
| 53 | `server/xmll.dll` | DLL | i386 | 0.34 | 3 |  |  |  | - |
| 54 | `Uninstall.exe` | EXE | i386 | 0.48 | 0 |  |  |  | - |

Queued decompile order (batch `scripts/50-decompile-all.ps1`, resumable): `loader`, `netc`, `server_core`, `server_net`, `server_main`, `server_deathmatch`

Decompile map (`scripts/50-decompile-all.ps1`):

| module | ghidra dir |
| --- | --- |
| `Multi Theft Auto.exe` | `ghidra\launcher` |
| `MTA/mtasa.dll` | `ghidra\mtasa` |
| `MTA/game_sa.dll` | `ghidra\game_sa` |
| `MTA/multiplayer_sa.dll` | `ghidra\multiplayer_sa` |
| `MTA/xmll.dll` | `ghidra\xmll` |
| `MTA/libwow64.dll` | `ghidra\libwow64` |
| `MTA/wow64_helper.exe` | `ghidra\wow64_helper` |
| `MTA/core.dll` | `ghidra\core` |
| `MTA/cgui.dll` | `ghidra\cgui` |
| `MTA/cefweb.dll` | `ghidra\cefweb` |
| `MTA/CEF/CEFLauncher.exe` | `ghidra\ceflauncher` |
| `MTA/CEF/CEFLauncher_DLL.dll` | `ghidra\ceflauncher_dll` |
| `mods/deathmatch/client.dll` | `ghidra\client` |
| `MTA/loader.dll` | `ghidra\loader` |
| `MTA/netc.dll` | `ghidra\netc` |
| `server/core.dll` | `ghidra\server_core` |
| `server/net.dll` | `ghidra\server_net` |
| `server/MTA Server.exe` | `ghidra\server_main` |
| `server/mods/deathmatch/deathmatch.dll` | `ghidra\server_deathmatch` |

