# Ghidra decompile digest — MTA:SA modules

| module | functions (in index) | written | code bytes covered | C text bytes |
| --- | ---: | ---: | ---: | ---: |
| ceflauncher | 570 | 506 | 50,024 | 1,731,528 |
| ceflauncher_dll | 4,270 | 4,135 | 596,700 | 15,246,651 |
| cefweb | 5,646 | 5,477 | 757,420 | 20,239,218 |
| cgui | 9,882 | 9,746 | 1,525,557 | 35,780,644 |
| client | 20,113 | 19,843 | 3,627,314 | 78,530,444 |
| core | 12,600 | 12,189 | 2,160,974 | 48,228,413 |
| game_sa | 7,263 | 7,134 | 717,728 | 24,755,765 |
| launcher | 1,670 | 1,544 | 250,072 | 6,150,856 |
| libwow64 | 1,247 | 1,121 | 283,343 | 5,820,126 |
| mtasa | 1,461 | 1,343 | 186,642 | 5,133,249 |
| multiplayer_sa | 2,315 | 2,176 | 287,608 | 8,020,109 |
| wow64_helper | 927 | 826 | 174,515 | 4,048,133 |
| xmll | 1,639 | 1,546 | 228,746 | 5,978,994 |

## ceflauncher

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x403d10 | 1,318 | 21,481 | `functions/0x403d10.c` |
| 0x409f80 | 1,052 | 9,103 | `functions/0x409f80.c` |
| 0x40aaf8 | 1,014 | 9,994 | `functions/0x40aaf8.c` |
| 0x402d48 | 929 | 11,114 | `functions/0x402d48.c` |
| 0x409590 | 905 | 7,059 | `functions/0x409590.c` |
| 0x40d3f0 | 808 | 7,892 | `functions/0x40d3f0.c` |
| 0x401cc5 | 793 | 5,792 | `functions/0x401cc5.c` |
| 0x40d750 | 784 | 6,524 | `functions/0x40d750.c` |
| 0x40bbb0 | 674 | 4,660 | `functions/0x40bbb0.c` |
| 0x406648 | 651 | 6,662 | `functions/0x406648.c` |
| 0x40c9be | 613 | 5,456 | `functions/0x40c9be.c` |
| 0x40c4e0 | 538 | 5,403 | `functions/0x40c4e0.c` |
| 0x40b3e3 | 536 | 5,558 | `functions/0x40b3e3.c` |
| 0x4072db | 519 | 6,410 | `functions/0x4072db.c` |
| 0x40a5d4 | 505 | 6,149 | `functions/0x40a5d4.c` |
| 0x408eaa | 476 | 6,349 | `functions/0x408eaa.c` |
| 0x40bfd0 | 464 | 4,418 | `functions/0x40bfd0.c` |
| 0x406eb8 | 459 | 6,425 | `functions/0x406eb8.c` |
| 0x40dd50 | 434 | 4,614 | `functions/0x40dd50.c` |
| 0x409c3f | 402 | 5,186 | `functions/0x409c3f.c` |

### Most-called symbols in decompiled C

`FUN_00406220` x114, `FUN_004061a9` x56, `guard_check_icall` x47, `CONCAT31` x47, `___vcrt_getptd` x44, `LOCK` x41, `UNLOCK` x41, `CONCAT44` x39, `SUB321` x31, `GetLastError` x26, `FUN_004045f3` x24, `___acrt_unlock` x22, `___acrt_lock` x21, `block` x18, `FUN_0040586b` x18, `SUB161` x15, `_memset` x12, `FUN_00405ed1` x12, `FUN_004061c0` x11, `FUN_00407f96` x11, `swi` x10, `FUN_004080a0` x9, `FUN_00407681` x9, `FUN_0040773b` x9, `IsProcessorFeaturePresent` x8, `FUN_00403d10` x8, `CONCAT11` x8, `FUN_0040b850` x8, `NAN` x8, `thunk_FUN_00406220` x7, `SetLastError` x7, `FUN_00404574` x7, `FUN_00405f25` x7, `void_` x7, `___acrt_errno_map_os_error` x7, `FUN_004068d4` x7, `FUN_00407ba5` x7, `FUN_004050ff` x6, `FUN_004060ee` x6, `FUN_0040582c` x6, `FUN_00403aa2` x6, `try_load_library_from_system_directory` x6, `___acrt_initialize_multibyte` x6, `operator` x6, `FUN_00406194` x6, `_deallocate` x6, `FUN_004087a6` x6, `WriteFile` x6, `FUN_004025fe` x5, `FUN_004019a0` x5

### Notable string literals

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

## ceflauncher_dll

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x10091819 | 5,458 | 44,404 | `functions/0x10091819.c` |
| 0x10077b24 | 4,928 | 60,152 | `functions/0x10077b24.c` |
| 0x1000ab60 | 3,491 | 24,448 | `functions/0x1000ab60.c` |
| 0x10052c40 | 2,615 | 19,425 | `functions/0x10052c40.c` |
| 0x100525a0 | 1,680 | 14,880 | `functions/0x100525a0.c` |
| 0x100097c0 | 1,656 | 14,548 | `functions/0x100097c0.c` |
| 0x10017a50 | 1,433 | 14,093 | `functions/0x10017a50.c` |
| 0x100814ef | 1,370 | 12,474 | `functions/0x100814ef.c` |
| 0x1007b800 | 1,355 | 11,440 | `functions/0x1007b800.c` |
| 0x10049a00 | 1,325 | 10,450 | `functions/0x10049a00.c` |
| 0x100771f0 | 1,318 | 21,535 | `functions/0x100771f0.c` |
| 0x1007eb3a | 1,301 | 13,244 | `functions/0x1007eb3a.c` |
| 0x10081f5e | 1,262 | 10,303 | `functions/0x10081f5e.c` |
| 0x10083d60 | 1,234 | 12,262 | `functions/0x10083d60.c` |
| 0x1000bdc0 | 1,200 | 10,234 | `functions/0x1000bdc0.c` |
| 0x10006d50 | 1,185 | 9,962 | `functions/0x10006d50.c` |
| 0x10082bfc | 1,160 | 11,680 | `functions/0x10082bfc.c` |
| 0x10005da0 | 1,111 | 10,048 | `functions/0x10005da0.c` |
| 0x1007e6e2 | 1,106 | 11,312 | `functions/0x1007e6e2.c` |
| 0x1007e2a5 | 1,079 | 12,114 | `functions/0x1007e2a5.c` |

### Most-called symbols in decompiled C

`FUN_1000f000` x2466, `FUN_10001ff0` x1346, `FUN_1000ee40` x1089, `FUN_1000ef40` x983, `FUN_1000f240` x967, `FUN_10015db0` x779, `CONCAT31` x554, `FUN_10075827` x545, `operator_new` x353, `SUB321` x310, `FUN_10003c70` x265, `LOCK` x239, `UNLOCK` x239, `cef_string_utf16_clear` x233, `SUB161` x213, `FUN_100045a0` x208, `FUN_10088220` x168, `FUN_100771f0` x124, `FUN_10003ed0` x124, `FUN_10019da0` x124, `FUN_10004080` x120, `__invoke_watson` x118, `FUN_1008101d` x107, `CONCAT44` x103, `cef_string_utf16_set` x99, `block` x83, `FUN_10003a90` x82, `empty` x82, `guard_check_icall` x81, `cef_string_userfree_utf16_free` x81, `_memset` x68, `FUN_1007a676` x62, `get` x61, `FUN_1000f200` x60, `FUN_1007a5f7` x60, `value` x59, `FUN_10019f40` x48, `FUN_1008d80e` x47, `GetLastError` x45, `___vcrt_getptd` x42, `thunk_FUN_10088220` x41, `thunk_FUN_10007da0` x40, `FUN_1008678f` x38, `FUN_1000ec17` x33, `__fileno` x30, `FUN_10076db1` x29, `FUN_1007a830` x28, `FUN_10054ec0` x28, `FUN_10013810` x27, `_abort` x26

### Notable string literals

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
- ` vs. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\print_handler_cpptoc.cc`
- `Check failed: !name.empty(). `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\v8_value_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\browser_host_ctocpp.cc`
- `Check failed: that.get(). `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\command_line_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\urlrequest_client_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\audio_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\frame_handler_cpptoc.cc`
- `ios_base::badbit set`
- `Check failed: value.get(). `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\download_handler_cpptoc.cc`
- `ios_base::failbit set`
- `ios_base::eofbit set`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\load_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\request_context_ctocpp.cc`

## cefweb

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x10004ab0 | 10,111 | 54,814 | `functions/0x10004ab0.c` |
| 0x1000cd00 | 5,776 | 37,172 | `functions/0x1000cd00.c` |
| 0x100b9413 | 5,458 | 44,406 | `functions/0x100b9413.c` |
| 0x1009c5ae | 4,928 | 60,154 | `functions/0x1009c5ae.c` |
| 0x10019730 | 3,952 | 27,584 | `functions/0x10019730.c` |
| 0x100295f0 | 3,463 | 18,559 | `functions/0x100295f0.c` |
| 0x100225f0 | 3,421 | 24,536 | `functions/0x100225f0.c` |
| 0x10003e50 | 3,153 | 17,870 | `functions/0x10003e50.c` |
| 0x10025740 | 2,979 | 22,731 | `functions/0x10025740.c` |
| 0x10017a40 | 2,951 | 21,199 | `functions/0x10017a40.c` |
| 0x1006e5e0 | 2,615 | 19,427 | `functions/0x1006e5e0.c` |
| 0x10020200 | 2,219 | 15,296 | `functions/0x10020200.c` |
| 0x10026b80 | 2,190 | 16,847 | `functions/0x10026b80.c` |
| 0x100282b0 | 2,183 | 14,847 | `functions/0x100282b0.c` |
| 0x10016c10 | 1,880 | 15,791 | `functions/0x10016c10.c` |
| 0x1002c940 | 1,789 | 16,536 | `functions/0x1002c940.c` |
| 0x1002d5b0 | 1,786 | 15,894 | `functions/0x1002d5b0.c` |
| 0x1006df40 | 1,680 | 14,882 | `functions/0x1006df40.c` |
| 0x1002b7a0 | 1,658 | 13,054 | `functions/0x1002b7a0.c` |
| 0x10014510 | 1,608 | 15,719 | `functions/0x10014510.c` |

### Most-called symbols in decompiled C

`FUN_10031380` x2429, `FUN_10001400` x1324, `FUN_10031000` x1062, `FUN_10099a65` x1019, `FUN_10031100` x979, `FUN_10033a90` x963, `FUN_1003cf80` x787, `CONCAT31` x775, `cef_string_utf16_clear` x522, `operator_new` x468, `thunk_FUN_10002ff0` x386, `FUN_10002250` x335, `SUB321` x310, `__invoke_watson` x294, `FUN_100023a0` x285, `LOCK` x279, `UNLOCK` x279, `SUB161` x236, `FUN_100aeca0` x186, `FUN_1009b630` x163, `CONCAT44` x153, `FUN_100a6c30` x147, `FUN_10002ff0` x145, `FUN_10001770` x141, `FUN_10002210` x138, `FUN_10031580` x126, `FUN_1003c4c0` x124, `FUN_10033b80` x121, `block` x115, `FUN_10003a90` x109, `cef_string_utf16_set` x105, `_memset` x97, `FUN_10009f50` x92, `guard_check_icall` x89, `empty` x86, `cef_string_userfree_utf16_free` x82, `FUN_1009f0a6` x73, `FUN_1009f027` x67, `thunk_FUN_100aeca0` x65, `FUN_10031ad0` x62, `value` x60, `get` x60, `FUN_10096b9c` x56, `FUN_100078c0` x49, `GetLastError` x49, `FID_conflict___assert` x48, `FUN_1003e950` x48, `FUN_100b49e2` x47, `___vcrt_getptd` x43, `FUN_10009e30` x42

### Notable string literals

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
- ` vs. `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\print_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\browser_host_ctocpp.cc`
- `Check failed: !name.empty(). `
- `Check failed: that.get(). `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\command_line_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\urlrequest_client_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\audio_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\frame_handler_cpptoc.cc`
- `Check failed: value.get(). `
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\v8_value_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\download_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\dev_tools_message_observer_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\request_context_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\load_handler_cpptoc.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\ctocpp\\request_ctocpp.cc`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\cef3\\cef\\libcef_dll\\cpptoc\\jsdialog_handler_cpptoc.cc`

## cgui

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x1015b130 | 18,247 | 107,213 | `functions/0x1015b130.c` |
| 0x100b3e00 | 16,908 | 114,811 | `functions/0x100b3e00.c` |
| 0x100b0e20 | 8,764 | 71,442 | `functions/0x100b0e20.c` |
| 0x101344a0 | 8,459 | 53,530 | `functions/0x101344a0.c` |
| 0x10103c3e | 7,564 | 43,005 | `functions/0x10103c3e.c` |
| 0x100d63c0 | 7,494 | 35,909 | `functions/0x100d63c0.c` |
| 0x100d1df0 | 6,330 | 57,676 | `functions/0x100d1df0.c` |
| 0x101786d0 | 6,230 | 52,529 | `functions/0x101786d0.c` |
| 0x100b8490 | 5,574 | 31,447 | `functions/0x100b8490.c` |
| 0x101175fa | 5,458 | 38,231 | `functions/0x101175fa.c` |
| 0x1009e0a0 | 4,997 | 21,855 | `functions/0x1009e0a0.c` |
| 0x100e0680 | 4,962 | 23,195 | `functions/0x100e0680.c` |
| 0x100f3ad1 | 4,928 | 60,132 | `functions/0x100f3ad1.c` |
| 0x100ba570 | 4,745 | 24,750 | `functions/0x100ba570.c` |
| 0x1016bfa0 | 4,048 | 25,342 | `functions/0x1016bfa0.c` |
| 0x100c9240 | 3,792 | 23,223 | `functions/0x100c9240.c` |
| 0x1005a320 | 3,559 | 20,148 | `functions/0x1005a320.c` |
| 0x100d36b0 | 3,523 | 35,226 | `functions/0x100d36b0.c` |
| 0x1005ce70 | 3,518 | 15,846 | `functions/0x1005ce70.c` |
| 0x100521e0 | 3,491 | 24,439 | `functions/0x100521e0.c` |

### Most-called symbols in decompiled C

`FUN_10064fe0` x3642, `FUN_100f0f30` x1098, `FUN_10037830` x1066, `CONCAT31` x1052, `FUN_100f2a70` x888, `CONCAT11` x555, `FUN_10066c70` x546, `CONCAT44` x451, `operator_new` x444, `SUB321` x434, `FUN_10122e80` x404, `__invoke_watson` x378, `block` x354, `SUB161` x314, `FUN_1003c8a0` x311, `FUN_10036c20` x301, `thunk_FUN_1003a080` x299, `FUN_100f1325` x281, `FUN_10080870` x261, `FUN_100f263b` x240, `FUN_1010c620` x220, `FUN_100fcf89` x214, `FID_conflict___assert` x213, `FUN_1009f850` x210, `__allmul` x204, `CONCAT21` x201, `FUN_10065150` x195, `FUN_10097b00` x184, `FUN_10081410` x171, `_memset` x163, `FUN_1003a080` x157, `FUN_10065080` x143, `FUN_1003f0c0` x136, `FUN_100653f0` x133, `FUN_1011cdd0` x120, `FUN_1009ace0` x114, `FUN_1009ad30` x113, `FUN_10122ef0` x111, `FUN_100f6746` x110, `FUN_10121450` x108, `FUN_1006c680` x106, `FUN_10065040` x106, `FUN_10065490` x103, `FUN_100da1a0` x103, `thunk_FUN_1010c620` x98, `FUN_10049630` x96, `LOCK` x95, `UNLOCK` x95, `FUN_100672d0` x93, `FUN_10049180` x93

### Notable string literals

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
- `!ms_Singleton`
- `__auto_titlebar__`
- `Ascending`
- `Descending`
- `RightAligned`
- `Hover`
- `(null)`
- `{0.000000,0.000000}`
- `{{0.000000,0.000000},{0.000000,0.000000}}`
- `Width`
- `ForceHorzScrollbar`
- `ForceVertScrollbar`
- `ReadOnly`
- `NormalTextColour`
- `FF000000`
- `list too long`
- `Index is out of range for this CEGUI::String`

## client

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x100d7cc0 | 17,457 | 90,584 | `functions/0x100d7cc0.c` |
| 0x10005660 | 14,616 | 41,343 | `functions/0x10005660.c` |
| 0x1004a480 | 11,733 | 50,082 | `functions/0x1004a480.c` |
| 0x102d5b90 | 9,688 | 44,176 | `functions/0x102d5b90.c` |
| 0x102f56f0 | 8,995 | 51,758 | `functions/0x102f56f0.c` |
| 0x100525c0 | 8,344 | 36,589 | `functions/0x100525c0.c` |
| 0x102e8980 | 7,990 | 44,691 | `functions/0x102e8980.c` |
| 0x10302210 | 7,945 | 39,195 | `functions/0x10302210.c` |
| 0x10369c34 | 7,564 | 43,019 | `functions/0x10369c34.c` |
| 0x100aa570 | 7,338 | 41,279 | `functions/0x100aa570.c` |
| 0x10088320 | 7,294 | 48,535 | `functions/0x10088320.c` |
| 0x103418d0 | 7,221 | 55,598 | `functions/0x103418d0.c` |
| 0x10085c80 | 6,874 | 44,577 | `functions/0x10085c80.c` |
| 0x100d3440 | 6,330 | 57,690 | `functions/0x100d3440.c` |
| 0x10010480 | 6,289 | 35,043 | `functions/0x10010480.c` |
| 0x100e16e0 | 6,261 | 27,296 | `functions/0x100e16e0.c` |
| 0x1011b350 | 6,202 | 19,375 | `functions/0x1011b350.c` |
| 0x102ca0eb | 6,202 | 71,469 | `functions/0x102ca0eb.c` |
| 0x102a3c60 | 6,052 | 45,999 | `functions/0x102a3c60.c` |
| 0x102af100 | 5,959 | 44,469 | `functions/0x102af100.c` |

### Most-called symbols in decompiled C

`FUN_1034eaf3` x6994, `FUN_10026d30` x6722, `__invoke_watson` x3584, `thunk_FUN_10026d30` x3423, `CONCAT31` x2956, `FUN_10283db0` x1399, `CONCAT44` x1328, `operator_new` x1212, `FUN_102a12d0` x1180, `FUN_102a2120` x1153, `FUN_1000b8b0` x1122, `FUN_10124d00` x982, `FUN_10123f50` x966, `FUN_10283ff0` x907, `block` x856, `FUN_10284bf0` x839, `FUN_10353300` x807, `FUN_10141710` x785, `FUN_1000a470` x752, `_memset` x710, `LOCK` x693, `UNLOCK` x693, `FID_conflict___assert` x599, `FUN_1000b800` x533, `FUN_10090970` x507, `CARRY4` x502, `SUB161` x500, `SUB321` x496, `thunk_FUN_1037e0b0` x460, `FUN_1000c460` x447, `FUN_1035e931` x359, `FUN_1000c3a0` x357, `FUN_10285450` x353, `FUN_10091450` x330, `FUN_10284030` x324, `FUN_10252640` x310, `FUN_10283fc0` x302, `FUN_102b94c0` x298, `FUN_102845e0` x294, `CONCAT11` x279, `FUN_10120f80` x265, `FUN_10352c7a` x256, `FUN_101257f0` x254, `FUN_10141820` x248, `ABS` x244, `FUN_1004d6d0` x239, `FUN_10125920` x235, `FUN_10124030` x234, `FUN_10121720` x224, `FUN_1037e0b0` x224

### Notable string literals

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
- `settings.use_deleted() || num_deleted == 0`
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
- `outofmem`
- `function or expression too complex`
- `!(o > b->size || o < 0)`
- `num_probes < bucket_count() && \"Hashtable is full: an error in key_equal<> or hash<>\"`
- `onClientElementModelChange`
- `boolean`
- `sparsehash: FATAL ERROR: failed to reallocate %lu elements for ptr %p`
- `(bucket_count() & (bucket_count()-1)) == 0`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\lunasvg\\plutovg\\source\\plutovg-stb-image-write.h`
- `element`
- `%d KB`
- `string`
- `vector2`
- `watch`
- `function`
- `Log2Base`
- `too large`

## core

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x10014110 | 15,933 | 66,066 | `functions/0x10014110.c` |
| 0x100d6020 | 15,744 | 76,922 | `functions/0x100d6020.c` |
| 0x100bdc00 | 15,702 | 94,163 | `functions/0x100bdc00.c` |
| 0x1016e780 | 11,827 | 51,820 | `functions/0x1016e780.c` |
| 0x10066da0 | 10,494 | 44,159 | `functions/0x10066da0.c` |
| 0x10099ba0 | 10,086 | 46,163 | `functions/0x10099ba0.c` |
| 0x100e7470 | 10,006 | 46,248 | `functions/0x100e7470.c` |
| 0x10069720 | 9,924 | 57,928 | `functions/0x10069720.c` |
| 0x100c34b0 | 9,703 | 47,445 | `functions/0x100c34b0.c` |
| 0x10169bb0 | 9,193 | 37,391 | `functions/0x10169bb0.c` |
| 0x10071580 | 7,812 | 54,924 | `functions/0x10071580.c` |
| 0x101f8d57 | 7,564 | 43,013 | `functions/0x101f8d57.c` |
| 0x100dda90 | 6,819 | 45,567 | `functions/0x100dda90.c` |
| 0x1017da50 | 6,663 | 27,477 | `functions/0x1017da50.c` |
| 0x100ac2b0 | 6,444 | 31,714 | `functions/0x100ac2b0.c` |
| 0x1000ee80 | 6,330 | 57,684 | `functions/0x1000ee80.c` |
| 0x100fee20 | 6,229 | 31,877 | `functions/0x100fee20.c` |
| 0x101dc190 | 6,013 | 28,645 | `functions/0x101dc190.c` |
| 0x101cfb80 | 5,959 | 44,463 | `functions/0x101cfb80.c` |
| 0x101c0f10 | 5,727 | 21,143 | `functions/0x101c0f10.c` |

### Most-called symbols in decompiled C

`thunk_FUN_1000d610` x5212, `FUN_101edb6b` x4749, `__invoke_watson` x2399, `FUN_10006340` x1673, `FUN_1000d610` x1626, `CONCAT31` x1287, `FID_conflict___assert` x1186, `CONCAT44` x845, `block` x596, `FUN_101f0250` x591, `SUB321` x589, `FUN_10006bf0` x577, `FUN_10007370` x574, `operator_new` x516, `FUN_1000d580` x461, `_memset` x433, `SUB161` x408, `FUN_10006b40` x373, `FUN_10006260` x338, `LOCK` x314, `UNLOCK` x314, `FUN_1000d800` x311, `CONCAT11` x294, `builtin_strncpy` x286, `FUN_100074a0` x274, `FUN_101fcd59` x268, `FUN_100073e0` x239, `FUN_10211a30` x227, `FUN_10032610` x194, `FUN_10045360` x164, `FUN_10020530` x151, `FUN_1000daf0` x148, `FUN_101f451b` x135, `FUN_100076f0` x134, `FUN_10059290` x133, `__allmul` x120, `FUN_100630c0` x119, `FUN_10007a50` x116, `thunk_FUN_10211a30` x113, `__alldiv` x111, `guard_check_icall` x105, `FUN_1002d5c0` x104, `GetLastError` x101, `FUN_10005d30` x98, `FUN_1000d670` x96, `CARRY4` x92, `CONCAT13` x92, `FUN_101edd40` x90, `FUN_10030a60` x90, `FUN_101eec93` x89

### Notable string literals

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
- `false`
- `Error`
- `Download`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\core\\CVersionUpdater.cpp`
- `invalid`
- `borderless_apply_windowed`
- `NtQueryVirtualMemory`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\discord-rpc\\discord\\thirdparty\\rapidjson\\include\\rapidjson\\writer.h`
- `C++ TERMINATE: `
- `ReleaseInterface`
- `%s: skipping Release on invalid COM pointer %p`
- `ptr >= bufstart`
- `(uchar*)ptr + ptrsize <= (uchar*)bufstart + bufsize`
- `dst_ != 0`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\discord-rpc\\discord\\thirdparty\\rapidjson\\include\\rapidjson\\stream.h`
- `classic_controls`
- `borderless_gamma_power`

## game_sa

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x100362b0 | 66,552 | 224,514 | `functions/0x100362b0.c` |
| 0x10083200 | 10,671 | 34,818 | `functions/0x10083200.c` |
| 0x10099482 | 7,564 | 43,076 | `functions/0x10099482.c` |
| 0x1001fa10 | 7,137 | 42,716 | `functions/0x1001fa10.c` |
| 0x100b3faf | 5,458 | 44,396 | `functions/0x100b3faf.c` |
| 0x10074d80 | 5,338 | 38,027 | `functions/0x10074d80.c` |
| 0x10092944 | 4,928 | 60,144 | `functions/0x10092944.c` |
| 0x100341b0 | 4,198 | 25,945 | `functions/0x100341b0.c` |
| 0x1002b910 | 3,518 | 23,080 | `functions/0x1002b910.c` |
| 0x100813e0 | 3,129 | 18,848 | `functions/0x100813e0.c` |
| 0x1004d4b0 | 2,763 | 32,876 | `functions/0x1004d4b0.c` |
| 0x10028bb0 | 2,183 | 14,908 | `functions/0x10028bb0.c` |
| 0x10027160 | 2,164 | 16,757 | `functions/0x10027160.c` |
| 0x100876d0 | 2,010 | 9,205 | `functions/0x100876d0.c` |
| 0x1006a860 | 1,988 | 15,795 | `functions/0x1006a860.c` |
| 0x10023940 | 1,791 | 13,318 | `functions/0x10023940.c` |
| 0x1002fed0 | 1,786 | 15,884 | `functions/0x1002fed0.c` |
| 0x10085d50 | 1,786 | 10,032 | `functions/0x10085d50.c` |
| 0x1002eee0 | 1,773 | 16,069 | `functions/0x1002eee0.c` |
| 0x100721a0 | 1,664 | 10,859 | `functions/0x100721a0.c` |

### Most-called symbols in decompiled C

`FUN_1008fc9e` x1014, `CONCAT31` x550, `operator_new` x415, `__invoke_watson` x333, `FUN_1008e180` x315, `FID_conflict___assert` x248, `FUN_10091310` x220, `thunk_FUN_10003930` x214, `FUN_10003930` x192, `SUB161` x192, `CONCAT44` x187, `SUB321` x186, `FUN_100a9bf0` x171, `FUN_100a1d00` x168, `_memset` x102, `FUN_10005960` x94, `FUN_10090020` x94, `LOCK` x93, `UNLOCK` x93, `FUN_10095496` x89, `FUN_1008d6e0` x86, `FUN_10006e10` x79, `guard_check_icall` x74, `CONCAT22` x69, `FUN_10006d20` x69, `use_deleted` x69, `thunk_FUN_100a9bf0` x66, `FUN_10064bb0` x60, `FUN_10095417` x59, `FUN_10074cd0` x57, `_memcpy_s` x56, `FUN_1001f5d0` x55, `FUN_1008d680` x54, `CARRY4` x52, `FUN_100732a0` x52, `FUN_1009235d` x50, `get_key` x49, `FUN_1001f520` x49, `FUN_10089600` x48, `CONCAT11` x48, `FUN_100afa70` x47, `GetLastError` x46, `use_empty` x45, `equals` x44, `___vcrt_getptd` x42, `FUN_100a7adf` x41, `FUN_10007c20` x40, `FUN_10091eb5` x40, `block` x40, `FUN_100058f0` x38

### Notable string literals

- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `settings.use_deleted() || num_deleted == 0`
- `pos != end`
- `settings.use_empty()`
- `ios_base::failbit set`
- `ios_base::eofbit set`
- `ios_base::badbit set`
- `settings.use_deleted()`
- `table`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Shared\\sdk\\SharedUtil.Misc.h`
- `(!settings.use_empty() || !equals(get_key(obj), get_key(val_info.emptyval))) && \"Inserting the empty key\"`
- `(!settings.use_deleted() || !equals(get_key(obj), key_info.delkey)) && \"Inserting the deleted key\"`
- `(bucket_count() & (bucket_count()-1)) == 0`
- `num_probes < bucket_count() && \"Hashtable is full: an error in key_equal<> or hash<>\"`
- `unordered_map/set too long`
- `ht.empty()`
- `list too long`
- `uiIndex < SIZE`
- `(!settings.use_deleted() || !equals(get_key(val), key_info.delkey)) && \"Setting the empty key the same as the deleted key\"`
- `!table`
- `(!settings.use_empty() || !equals(key, get_key(val_info.emptyval))) && \"Passed the empty-key to set_deleted_key\"`
- `num_deleted == 0`
- `resize overflow`
- `(!settings.use_empty() || !equals(key, get_key(val_info.emptyval))) && \"Inserting the empty key\"`
- `(!settings.use_deleted() || !equals(key, key_info.delkey)) && \"Inserting the deleted key\"`
- `sparsehash: FATAL ERROR: failed to reallocate %lu elements for ptr %p`
- `insert overflow`
- `num_deleted > 0`
- `num_elements >= num_deleted`
- `bucket_count() >= HT_MIN_BUCKETS`
- `invalid hash bucket count`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\game_sa\\CDynamicPool.h`
- `!settings.use_empty() && \"Calling set_empty_key multiple times\"`
- `Caller: %i `
- `(null)`
- `log10`
- `pending-browse-to-solution`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\game_sa\\CPoolsSA.cpp`
- `wild && string`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\game_sa\\CTaskManagementSystemSA.cpp`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\game_sa\\CAnimBlockSA.cpp`
- `run_wuzi`
- `false && \"Could not allocate a memory for CDynamicPoolPart\"`
- `false && \"Invalid item for CDynamicPool::RemoveItem\"`
- `meplay`

## launcher

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x43cb95 | 5,458 | 44,394 | `functions/0x43cb95.c` |
| 0x423e55 | 4,928 | 60,146 | `functions/0x423e55.c` |
| 0x40d470 | 4,341 | 26,535 | `functions/0x40d470.c` |
| 0x419c80 | 3,450 | 22,342 | `functions/0x419c80.c` |
| 0x402ed0 | 2,628 | 16,737 | `functions/0x402ed0.c` |
| 0x415aa0 | 2,190 | 16,841 | `functions/0x415aa0.c` |
| 0x417200 | 2,183 | 14,842 | `functions/0x417200.c` |
| 0x403ac0 | 2,143 | 14,509 | `functions/0x403ac0.c` |
| 0x41bb60 | 1,789 | 16,516 | `functions/0x41bb60.c` |
| 0x41cab0 | 1,786 | 15,870 | `functions/0x41cab0.c` |
| 0x413450 | 1,775 | 13,226 | `functions/0x413450.c` |
| 0x409810 | 1,730 | 12,417 | `functions/0x409810.c` |
| 0x40e570 | 1,607 | 11,025 | `functions/0x40e570.c` |
| 0x40bed0 | 1,566 | 13,730 | `functions/0x40bed0.c` |
| 0x418ba0 | 1,564 | 12,868 | `functions/0x418ba0.c` |
| 0x412a30 | 1,454 | 12,535 | `functions/0x412a30.c` |
| 0x40ece0 | 1,394 | 9,453 | `functions/0x40ece0.c` |
| 0x414190 | 1,375 | 12,972 | `functions/0x414190.c` |
| 0x4273ed | 1,370 | 12,468 | `functions/0x4273ed.c` |
| 0x41aa00 | 1,362 | 11,085 | `functions/0x41aa00.c` |

### Most-called symbols in decompiled C

`FUN_00421c46` x321, `thunk_FUN_0040d320` x212, `CONCAT44` x196, `SUB161` x192, `__invoke_watson` x188, `SUB321` x186, `CONCAT31` x180, `FUN_004330c0` x167, `FUN_00423410` x150, `FUN_00426d77` x115, `FUN_00410680` x87, `FUN_0040af90` x83, `LOCK` x83, `UNLOCK` x83, `CARRY4` x81, `FUN_0040d320` x76, `guard_check_icall` x68, `FUN_00426906` x56, `_memset` x51, `FUN_0040a8d0` x49, `FUN_0040d300` x48, `FUN_00438038` x47, `FUN_00426887` x46, `___vcrt_getptd` x44, `block` x43, `GetLastError` x43, `FUN_00432ed8` x41, `thunk_FUN_004330c0` x31, `FUN_004015c0` x28, `FUN_0040d380` x28, `___acrt_unlock` x28, `FUN_00433060` x27, `operator_new` x26, `___acrt_lock` x26, `thunk_FUN_0040af90` x25, `_memcpy_s` x25, `ZEXT48` x24, `FUN_00426986` x24, `FUN_004279a0` x24, `FUN_0041ea90` x23, `FUN_00438b00` x23, `FUN_0043773a` x23, `FUN_00436da0` x22, `CONCAT14` x21, `swi` x20, `FUN_004112d0` x20, `FUN_004014e0` x19, `CONCAT22` x19, `FUN_00433970` x19, `__fileno` x18

### Notable string literals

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
- `FlsFree`
- `FlsGetValue`
- `FlsSetValue`
- `AreFileApisANSI`
- `CompareStringEx`
- `EnumSystemLocalesEx`
- `GetDateFormatEx`
- `GetLocaleInfoEx`
- `GetTimeFormatEx`
- `GetUserDefaultLocaleName`
- `IsValidLocaleName`
- `LCIDToLocaleName`
- `LCMapStringEx`
- `LocaleNameToLCID`
- `MessageBoxA`
- `MessageBoxW`
- `AppPolicyGetProcessTerminationMethod`

## libwow64

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x180042fb0 | 4,757 | 35,820 | `functions/0x180042fb0.c` |
| 0x180017e70 | 4,371 | 31,572 | `functions/0x180017e70.c` |
| 0x1800246e0 | 4,217 | 24,229 | `functions/0x1800246e0.c` |
| 0x180006ac0 | 3,489 | 26,434 | `functions/0x180006ac0.c` |
| 0x180022820 | 3,087 | 22,092 | `functions/0x180022820.c` |
| 0x18000e490 | 3,000 | 20,522 | `functions/0x18000e490.c` |
| 0x180015240 | 2,808 | 18,386 | `functions/0x180015240.c` |
| 0x180013bb0 | 2,803 | 19,616 | `functions/0x180013bb0.c` |
| 0x180005bb0 | 2,317 | 16,470 | `functions/0x180005bb0.c` |
| 0x180031534 | 2,098 | 15,129 | `functions/0x180031534.c` |
| 0x180004470 | 2,092 | 17,974 | `functions/0x180004470.c` |
| 0x18001a310 | 2,080 | 18,514 | `functions/0x18001a310.c` |
| 0x180025a10 | 1,914 | 19,320 | `functions/0x180025a10.c` |
| 0x180026d00 | 1,913 | 16,156 | `functions/0x180026d00.c` |
| 0x180009010 | 1,889 | 14,907 | `functions/0x180009010.c` |
| 0x18000b440 | 1,849 | 15,243 | `functions/0x18000b440.c` |
| 0x180001b60 | 1,825 | 13,625 | `functions/0x180001b60.c` |
| 0x18001b4f0 | 1,676 | 13,283 | `functions/0x18001b4f0.c` |
| 0x180010120 | 1,661 | 14,760 | `functions/0x180010120.c` |
| 0x180021d70 | 1,633 | 13,877 | `functions/0x180021d70.c` |

### Most-called symbols in decompiled C

`thunk_FUN_18003a230` x543, `SUB321` x465, `_invoke_watson` x386, `SUB161` x312, `FUN_180046ab0` x195, `CONCAT71` x169, `FUN_18003a230` x155, `FUN_180030048` x131, `FUN_18002baf4` x108, `LOCK` x86, `UNLOCK` x86, `FUN_180047150` x85, `CONCAT44` x82, `FUN_180002760` x80, `FUN_18002f6d4` x68, `FUN_18000bb90` x67, `strlen` x65, `FUN_1800027d0` x65, `GetLastError` x59, `block` x58, `FUN_180003530` x51, `operator` x50, `FUN_180002c70` x45, `FUN_180001a10` x44, `FUN_180030ba8` x43, `FUN_18002f620` x42, `FUN_180029138` x41, `FUN_180001590` x39, `_malloc_base` x37, `FUN_18002b3c8` x36, `FUN_1800019f0` x35, `__acrt_unlock` x34, `FUN_180003480` x30, `FUN_18002f2d8` x30, `vmovntdq_avx` x30, `FUN_18003d044` x29, `memcmp` x28, `FUN_18002f8f0` x26, `FUN_18002b3dc` x25, `CONCAT62` x23, `__acrt_lock` x23, `FUN_1800034f0` x21, `FUN_180030ee0` x21, `thunk_FUN_180001590` x20, `FUN_18003aaa0` x20, `FUN_180001350` x19, `FUN_180008330` x19, `FUN_18001d310` x18, `FUN_180030024` x18, `_calloc_base` x17

### Notable string literals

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
- `zh-CN`
- `ko-KR`
- `zh-TW`
- `CONOUT$`
- `bad array new length`
- `string too long`
- `Unknown exception`
- `[app64] Unable to start app server`
- `[app64] Started`
- `[app64] Client gone`
- `[app64] Poll returned error`
- `[app64] Stopping`
- `[app64] re-MapViewOfFile failed (%d) for %d bytes`
- `[app64] MapViewOfFile failed (%d)`
- `vector too long`
- `invalid string position`
- `%02x `

## mtasa

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x1000ab60 | 7,426 | 49,126 | `functions/0x1000ab60.c` |
| 0x1002bcb3 | 5,458 | 44,401 | `functions/0x1002bcb3.c` |
| 0x100080d0 | 2,190 | 16,847 | `functions/0x100080d0.c` |
| 0x100093f0 | 2,183 | 14,863 | `functions/0x100093f0.c` |
| 0x1000e0a0 | 1,789 | 16,094 | `functions/0x1000e0a0.c` |
| 0x1000f020 | 1,786 | 15,889 | `functions/0x1000f020.c` |
| 0x10004ec0 | 1,454 | 12,119 | `functions/0x10004ec0.c` |
| 0x1000d490 | 1,362 | 11,092 | `functions/0x1000d490.c` |
| 0x10018caa | 1,355 | 11,437 | `functions/0x10018caa.c` |
| 0x100165f0 | 1,318 | 21,532 | `functions/0x100165f0.c` |
| 0x1001b9ef | 1,301 | 13,241 | `functions/0x1001b9ef.c` |
| 0x1001e64e | 1,262 | 10,300 | `functions/0x1001e64e.c` |
| 0x1002b7e0 | 1,234 | 12,259 | `functions/0x1002b7e0.c` |
| 0x10005470 | 1,164 | 10,925 | `functions/0x10005470.c` |
| 0x1001b597 | 1,106 | 11,309 | `functions/0x1001b597.c` |
| 0x1001b15a | 1,079 | 12,111 | `functions/0x1001b15a.c` |
| 0x1000a370 | 1,069 | 9,729 | `functions/0x1000a370.c` |
| 0x10002f10 | 1,055 | 11,134 | `functions/0x10002f10.c` |
| 0x1002d760 | 1,052 | 9,110 | `functions/0x1002d760.c` |
| 0x1000dca0 | 1,015 | 9,854 | `functions/0x1000dca0.c` |

### Most-called symbols in decompiled C

`SUB321` x310, `SUB161` x280, `FUN_1001db36` x201, `FUN_100146a1` x200, `CONCAT31` x160, `thunk_FUN_10010b80` x139, `thunk_FUN_10010b20` x131, `FUN_10023150` x119, `FUN_100165f0` x116, `CONCAT44` x112, `__invoke_watson` x106, `FUN_10018416` x85, `LOCK` x75, `UNLOCK` x75, `FUN_10010b80` x73, `_memset` x55, `FUN_10001a50` x51, `GetLastError` x51, `guard_check_icall` x50, `___vcrt_getptd` x42, `FUN_10018397` x38, `FUN_10002d00` x37, `block` x34, `FUN_10010b20` x31, `FUN_10002e90` x29, `FUN_1001e410` x29, `thunk_FUN_10023150` x28, `FUN_10010bf0` x27, `FUN_10002aa0` x27, `_memcpy_s` x26, `__fileno` x24, `___acrt_unlock` x24, `operator_new` x23, `FUN_10001ae0` x23, `CONCAT11` x23, `FUN_10010da0` x22, `FUN_10007510` x22, `_abort` x22, `___acrt_lock` x22, `FUN_1001db21` x21, `FUN_10014b6d` x20, `FUN_10014b1c` x20, `FUN_10001980` x20, `FUN_1001c7d0` x20, `FUN_10028080` x20, `CARRY4` x19, `swi` x17, `FUN_10004ae0` x17, `FUN_100065f0` x17, `__msize_base` x17

### Notable string literals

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
- `LocaleNameToLCID`
- `MessageBoxA`
- `MessageBoxW`
- `AppPolicyGetProcessTerminationMethod`
- `AppPolicyGetShowDeveloperDiagnostic`
- `AppPolicyGetWindowingModel`
- `SystemFunction036`
- `GetActiveWindow`
- `GetLastActivePopup`
- `GetProcessWindowStation`
- `GetUserObjectInformationW`
- `FlsGetValue2`
- `bad array new length`
- `59105659-0E7A-2A65-792D-7E7C605A2284`
- `Using MTA base path from CEF command-line switch: %S`
- `ERROR: Unable to determine MTA base path`
- `  [DUP x%u]`

## multiplayer_sa

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x100063f0 | 7,428 | 25,846 | `functions/0x100063f0.c` |
| 0x1004b263 | 5,458 | 44,403 | `functions/0x1004b263.c` |
| 0x100274f0 | 3,636 | 28,479 | `functions/0x100274f0.c` |
| 0x10026730 | 3,518 | 23,080 | `functions/0x10026730.c` |
| 0x10010170 | 2,573 | 17,494 | `functions/0x10010170.c` |
| 0x10023a00 | 2,183 | 14,908 | `functions/0x10023a00.c` |
| 0x10022320 | 2,164 | 16,757 | `functions/0x10022320.c` |
| 0x10011230 | 1,887 | 15,914 | `functions/0x10011230.c` |
| 0x1002a380 | 1,799 | 11,807 | `functions/0x1002a380.c` |
| 0x1001edc0 | 1,791 | 13,318 | `functions/0x1001edc0.c` |
| 0x1002ad00 | 1,786 | 15,891 | `functions/0x1002ad00.c` |
| 0x10029710 | 1,773 | 16,076 | `functions/0x10029710.c` |
| 0x10025420 | 1,564 | 12,885 | `functions/0x10025420.c` |
| 0x1001e3a0 | 1,448 | 12,129 | `functions/0x1001e3a0.c` |
| 0x1002b510 | 1,410 | 13,547 | `functions/0x1002b510.c` |
| 0x100201f0 | 1,371 | 12,985 | `functions/0x100201f0.c` |
| 0x10028330 | 1,362 | 11,094 | `functions/0x10028330.c` |
| 0x100387b1 | 1,355 | 11,439 | `functions/0x100387b1.c` |
| 0x100344b0 | 1,318 | 21,534 | `functions/0x100344b0.c` |
| 0x1003bd96 | 1,301 | 13,243 | `functions/0x1003bd96.c` |

### Most-called symbols in decompiled C

`FUN_10032310` x474, `FUN_1002e800` x350, `thunk_FUN_100020b0` x287, `FUN_10001430` x285, `CONCAT31` x266, `__invoke_watson` x236, `SUB161` x192, `SUB321` x186, `FUN_10031130` x153, `FUN_10037b39` x151, `CONCAT44` x145, `FUN_100020b0` x117, `FUN_10041a90` x117, `FUN_100344b0` x113, `FUN_1001c340` x92, `FUN_100019a0` x88, `FUN_10031060` x86, `LOCK` x75, `UNLOCK` x75, `guard_check_icall` x61, `FUN_1000e190` x58, `FUN_10036816` x57, `FUN_10001950` x55, `_memset` x55, `operator_new` x53, `FUN_10036797` x49, `FID_conflict___assert` x48, `FUN_1002cdc0` x47, `thunk_FUN_1002cdc0` x47, `FUN_1001cc80` x46, `FUN_10001e50` x45, `GetLastError` x42, `___vcrt_getptd` x42, `block` x40, `FUN_10016800` x37, `FUN_100019c0` x31, `thunk_FUN_10041a90` x31, `FUN_10001ec0` x30, `__fileno` x28, `FUN_1000b0d0` x26, `CONCAT22` x26, `_memcpy_s` x26, `FUN_10001930` x25, `FUN_1002e870` x24, `___acrt_unlock` x24, `FUN_1003cb70` x24, `FUN_10001a20` x23, `FUN_1001e3a0` x23, `FUN_1002e740` x23, `FUN_1002ce60` x23

### Notable string literals

- `C:\\BuildAgent\\work\\efe6bcffc811af33\\vendor\\sparsehash\\src\\sparsehash\\internal\\densehashtable.h`
- `diagnostics`
- `(null)`
- `settings.use_deleted() || num_deleted == 0`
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
- `GroupID = %d | AnimID = %d`
- `table`
- `(bucket_count() & (bucket_count()-1)) == 0`
- `num_probes < bucket_count() && \"Hashtable is full: an error in key_equal<> or hash<>\"`
- `settings.use_deleted()`
- `resize overflow`
- `0123456789ABCDEF`
- `flags`
- `message`
- `ecode`
- `Settings`
- `general`
- `mta-version-ext`
- `https://`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Client\\multiplayer_sa\\multiplayersa_init.cpp`
- `api-ms-`
- `FlsAlloc`
- `FlsFree`
- `FlsGetValue`

## wow64_helper

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x140027cb0 | 4,757 | 35,820 | `functions/0x140027cb0.c` |
| 0x1400026c0 | 2,872 | 20,062 | `functions/0x1400026c0.c` |
| 0x140008120 | 2,808 | 18,387 | `functions/0x140008120.c` |
| 0x140006680 | 2,803 | 19,616 | `functions/0x140006680.c` |
| 0x14001788c | 2,098 | 15,129 | `functions/0x14001788c.c` |
| 0x14000b4c0 | 2,080 | 18,514 | `functions/0x14000b4c0.c` |
| 0x14000c3c0 | 1,665 | 13,133 | `functions/0x14000c3c0.c` |
| 0x140003f40 | 1,661 | 14,760 | `functions/0x140003f40.c` |
| 0x14001a860 | 1,508 | 12,767 | `functions/0x14001a860.c` |
| 0x14000a8c0 | 1,476 | 12,516 | `functions/0x14000a8c0.c` |
| 0x14001ae48 | 1,391 | 13,184 | `functions/0x14001ae48.c` |
| 0x140029fb0 | 1,375 | 10,003 | `functions/0x140029fb0.c` |
| 0x14002b900 | 1,344 | 24,619 | `functions/0x14002b900.c` |
| 0x1400014b0 | 1,331 | 11,819 | `functions/0x1400014b0.c` |
| 0x140013838 | 1,327 | 12,599 | `functions/0x140013838.c` |
| 0x140013348 | 1,255 | 12,078 | `functions/0x140013348.c` |
| 0x140016b54 | 1,244 | 13,563 | `functions/0x140016b54.c` |
| 0x14000aff0 | 1,212 | 11,300 | `functions/0x14000aff0.c` |
| 0x140023820 | 1,204 | 10,448 | `functions/0x140023820.c` |
| 0x1400091d0 | 1,198 | 11,310 | `functions/0x1400091d0.c` |

### Most-called symbols in decompiled C

`SUB161` x253, `thunk_FUN_140021420` x237, `SUB321` x217, `_invoke_watson` x191, `FUN_140021420` x150, `CONCAT71` x135, `FUN_14002b900` x117, `FUN_1400167bc` x110, `FUN_1400128cc` x110, `LOCK` x70, `UNLOCK` x70, `FUN_1400164b4` x57, `block` x51, `operator` x50, `FUN_14002c090` x49, `FUN_140001a60` x48, `CONCAT44` x47, `FUN_1400019f0` x43, `FUN_140017338` x43, `GetLastError` x41, `strlen` x39, `FUN_140012228` x36, `FUN_140016400` x36, `FUN_140002400` x34, `__acrt_unlock` x34, `vmovntdq_avx` x30, `FUN_14000da00` x28, `FUN_14001223c` x25, `__acrt_lock` x23, `FUN_140001380` x22, `FUN_1400160b8` x22, `FUN_140020500` x20, `FUN_140017390` x20, `thunk_FUN_140001380` x19, `FUN_140022b64` x19, `FUN_14000da80` x18, `FUN_140001470` x17, `swi` x16, `FUN_14001ddc0` x16, `_malloc_base` x16, `FUN_140024b14` x16, `_calloc_base` x15, `FUN_140011570` x14, `FUN_14001fbc4` x14, `FUN_1400107b4` x13, `CloseHandle` x13, `FUN_14001e2d0` x13, `memcmp` x12, `FUN_140024a34` x12, `FUN_140003720` x11

### Notable string literals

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
- `Unknown exception`
- `LoadLibrary \'%s\' succeeded on change to directory \'%s\'`
- `DoWinMain`
- `  [DUP x%u]`
- `report.log`
- `%u: %s %s [%s] - `
- `m_BufferPos <= (int)m_ItemBufferArray.size()`
- `C:\\BuildAgent\\work\\efe6bcffc811af33\\Shared\\sdk\\SharedUtil.Profiling.hpp`
- `Settings`
- `MTA San Andreas All`
- `Software\\Multi Theft Auto: San Andreas All`
- `mta-version-ext`
- `os-version`
- `real-os-version`
- `is-admin`
- `%05d-%05d`
- `Error %u: %s`

## xmll

### Largest functions by address span

| address | span (bytes) | C bytes | file |
| --- | ---: | ---: | --- |
| 0x100246df | 7,564 | 43,072 | `functions/0x100246df.c` |
| 0x10035a29 | 5,458 | 44,392 | `functions/0x10035a29.c` |
| 0x100181b7 | 4,928 | 60,140 | `functions/0x100181b7.c` |
| 0x1000d0a0 | 2,014 | 15,357 | `functions/0x1000d0a0.c` |
| 0x1000aeb0 | 1,838 | 14,156 | `functions/0x1000aeb0.c` |
| 0x1000db30 | 1,765 | 16,567 | `functions/0x1000db30.c` |
| 0x100123f0 | 1,760 | 16,830 | `functions/0x100123f0.c` |
| 0x10022a6d | 1,370 | 12,462 | `functions/0x10022a6d.c` |
| 0x1001bff8 | 1,355 | 11,428 | `functions/0x1001bff8.c` |
| 0x10017050 | 1,318 | 21,523 | `functions/0x10017050.c` |
| 0x1000f9e0 | 1,305 | 12,857 | `functions/0x1000f9e0.c` |
| 0x1001f926 | 1,301 | 13,232 | `functions/0x1001f926.c` |
| 0x1001ade4 | 1,262 | 10,291 | `functions/0x1001ade4.c` |
| 0x10026540 | 1,234 | 12,250 | `functions/0x10026540.c` |
| 0x10012f40 | 1,216 | 14,289 | `functions/0x10012f40.c` |
| 0x100068a0 | 1,181 | 10,524 | `functions/0x100068a0.c` |
| 0x10003b30 | 1,166 | 12,718 | `functions/0x10003b30.c` |
| 0x10027031 | 1,160 | 11,668 | `functions/0x10027031.c` |
| 0x1001f4ce | 1,106 | 11,300 | `functions/0x1001f4ce.c` |
| 0x1001f091 | 1,079 | 12,102 | `functions/0x1001f091.c` |

### Most-called symbols in decompiled C

`FUN_10015875` x244, `CONCAT31` x187, `SUB161` x177, `FUN_1002c530` x171, `__invoke_watson` x140, `FUN_10017050` x138, `SUB321` x124, `FUN_1002226d` x119, `CONCAT44` x92, `FUN_10001f90` x90, `LOCK` x90, `UNLOCK` x90, `FUN_100045a0` x83, `operator_new` x71, `FUN_10004430` x70, `FUN_1001ac87` x64, `FUN_1001ad06` x63, `FID_conflict___assert` x61, `guard_check_icall` x61, `_memcpy_s` x56, `GetLastError` x47, `FUN_1003161e` x47, `thunk_FUN_10001f90` x46, `_memset` x43, `___vcrt_getptd` x42, `FUN_10029dcf` x39, `CARRY4` x36, `FUN_10002610` x32, `FUN_10001d50` x31, `FUN_10004880` x31, `__fileno` x29, `_fprintf` x28, `___acrt_unlock` x28, `FUN_100311a0` x28, `FUN_10020700` x27, `thunk_FUN_1002c530` x26, `___acrt_lock` x26, `FUN_10016c15` x25, `CONCAT11` x25, `block` x25, `FUN_10003010` x24, `FUN_1001a9e3` x24, `FUN_1001aa2b` x24, `CONCAT22` x23, `_abort` x23, `FUN_10034420` x23, `FUN_10030a4a` x23, `FUN_100030c0` x22, `FUN_1002b7f0` x22, `FUN_100086e0` x21

### Notable string literals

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
- `AreFileApisANSI`
- `CompareStringEx`
- `EnumSystemLocalesEx`
- `GetDateFormatEx`
- `GetLocaleInfoEx`
- `GetTimeFormatEx`
- `GetUserDefaultLocaleName`
- `IsValidLocaleName`
- `LCIDToLocaleName`
- `LCMapStringEx`
- `LocaleNameToLCID`
- `MessageBoxA`
- `MessageBoxW`
- `AppPolicyGetProcessTerminationMethod`
- `AppPolicyGetShowDeveloperDiagnostic`
- `AppPolicyGetWindowingModel`
- `SystemFunction036`

