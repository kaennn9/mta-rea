# Path-by-path walkthrough — MTA:SA 1.6 launch trace `launch01`

Every row here comes from `trace/launch01/reduced/*.csv` (ETW kernel events, PIDs filtered to the MTA process tree). Source CSVs: `images.csv`, `files.csv`, `registry.csv`, `network.csv`, `processes.csv`.

## Process tree

| time | event | pid | ppid | image | command line | exit |
| --- | --- | ---: | ---: | --- | --- | ---: |
| 08:43:21.003 | Start | 5232 | 11276 | `Multi Theft Auto.exe` | `"C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe"` |  |
| 08:43:30.695 | Start | 8484 | 5232 | `gta_sa.exe` | `"C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe"` |  |
| 08:43:34.015 | Start | 13240 | 8484 | `wow64_helper.exe` | `"mta\wow64_helper.exe" BF=2276&BM=2272&CR=2268&SR=2264` |  |
| 08:43:37.106 | End | 8484 | -1 | `gta_sa.exe` | `"C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe"` | 0 |
| 08:43:37.167 | End | 5232 | -1 | `Multi Theft Auto.exe` | `"C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe"` | 0 |
| 08:43:37.309 | End | 13240 | -1 | `wow64_helper.exe` | `"mta\wow64_helper.exe" BF=2276&BM=2272&CR=2268&SR=2264` | 0 |

## Phase 1 — Launcher boot — Multi Theft Auto.exe (pid 5232)

Window: `31401.003` .. `31410.695` s (from process event timestamps)

### 1.1 Image loads (107 total, 10 non-Windows, 97 Windows)

Non-Windows images in load order:

```
08:43:21.003  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe  base=0xCA0000 size=0xAA000
08:43:21.020  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\loader.dll  base=0x74E80000 size=0x2DB000
08:43:21.030  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll  base=0x74300000 size=0x7B8000
08:43:21.031  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll  base=0x73E40000 size=0x24000
08:43:21.166  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3.dll  base=0x74860000 size=0xC000
08:43:21.168  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll  base=0x74530000 size=0x339000
08:43:21.168  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3.dll  base=0x74520000 size=0xC000
08:43:21.168  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll  base=0x744F0000 size=0x24000
08:43:21.168  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DX9_42.dll  base=0x74300000 size=0x1E5000
08:43:21.836  pid=5232  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll  base=0x736B0000 size=0x7B8000
```

Notable Windows modules (network / D3D / input / WMI / crash):

```
08:43:21.021  pid=5232  d3d9.dll
08:43:21.021  pid=5232  dbghelp.dll
08:43:21.031  pid=5232  ws2_32.dll
08:43:21.032  pid=5232  wininet.dll
08:43:21.087  pid=5232  wbemprox.dll
08:43:21.087  pid=5232  wbemcomn.dll
08:43:21.092  pid=5232  wbemsvc.dll
08:43:21.094  pid=5232  fastprox.dll
08:43:21.096  pid=5232  amsi.dll
08:43:21.164  pid=5232  wer.dll
08:43:21.166  pid=5232  XInput9_1_0.dll
08:43:21.168  pid=5232  ws2_32.dll
08:43:21.837  pid=5232  wininet.dll
08:43:30.528  pid=5232  d3d10warp.dll
08:43:30.547  pid=5232  d3d10warp.dll
08:43:30.551  pid=5232  d3d10warp.dll
```

### 1.2 File opens (3877 Create events)

| time | pid | path |
| --- | ---: | --- |
| 08:43:21.004 | 5232 | `C:\Windows` |
| 08:43:21.005 | 5232 | `C:\Windows\system32\wow64log.dll` |
| 08:43:21.006 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\` |
| 08:43:21.009 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\WINMM.dll` |
| 08:43:21.009 | 5232 | `C:\Windows\SysWOW64\WINMM.dll` |
| 08:43:21.010 | 5232 | `C:\Windows\SysWOW64\IMM32.DLL` |
| 08:43:21.013 | 5232 | `C:\Windows\SysWOW64\oleaut32.dll` |
| 08:43:21.013 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\CRYPTBASE.DLL` |
| 08:43:21.013 | 5232 | `C:\Windows\SysWOW64\CRYPTBASE.DLL` |
| 08:43:21.014 | 5232 | `C:\Windows\SysWOW64\rpcss.dll` |
| 08:43:21.014 | 5232 | `C:\Windows\SysWOW64\kernel.appcore.dll` |
| 08:43:21.014 | 5232 | `C:\Windows\SysWOW64\uxtheme.dll` |
| 08:43:21.016 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta` |
| 08:43:21.016 | 5232 | `C:\Windows\SysWOW64\windows.storage.dll` |
| 08:43:21.018 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\profapi.dll` |
| 08:43:21.019 | 5232 | `C:\Windows\SysWOW64\profapi.dll` |
| 08:43:21.019 | 5232 | `C:\ProgramData` |
| 08:43:21.019 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6` |
| 08:43:21.019 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\report.log` |
| 08:43:21.020 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\loader.dll` |
| 08:43:21.021 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\d3d9.dll` |
| 08:43:21.021 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\dbghelp.dll` |
| 08:43:21.021 | 5232 | `C:\Windows\SysWOW64\d3d9.dll` |
| 08:43:21.021 | 5232 | `C:\Windows\SysWOW64\dbghelp.dll` |
| 08:43:21.021 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\VERSION.dll` |
| 08:43:21.021 | 5232 | `C:\Windows\SysWOW64\VERSION.dll` |
| 08:43:21.021 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\dwmapi.dll` |
| 08:43:21.021 | 5232 | `C:\Windows\SysWOW64\dwmapi.dll` |
| 08:43:21.021 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\dbgcore.DLL` |
| 08:43:21.021 | 5232 | `C:\Windows\SysWOW64\dbgcore.DLL` |
| 08:43:21.023 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe` |
| 08:43:21.024 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MSASN1.dll` |
| 08:43:21.024 | 5232 | `C:\Windows\SysWOW64\MSASN1.dll` |
| 08:43:21.029 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\netc.dll` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\WININET.dll` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\WININET.dll` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\bcrypt.dll` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\pthread.dll` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\IPHLPAPI.DLL` |
| 08:43:21.031 | 5232 | `C:\Windows\SysWOW64\WININET.dll` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bcrypt.dll` |
| 08:43:21.031 | 5232 | `C:\Windows\SysWOW64\bcrypt.dll` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\IPHLPAPI.DLL` |
| 08:43:21.031 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\pthread.dll` |
| 08:43:21.031 | 5232 | `C:\Windows\SysWOW64\IPHLPAPI.DLL` |
| 08:43:21.033 | 5232 | `C:\Windows\SysWOW64\QUSEREX.DLL` |
| 08:43:21.047 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` |
| 08:43:21.063 | 5232 | `C:\Windows\SysWOW64\ntdll.dll` |
| 08:43:21.065 | 5232 | `C:\ProgramData\MTA San Andreas All\Common\data\cache` |
| 08:43:21.066 | 5232 | `C:\ProgramData\MTA San Andreas All\Common\data\cache\35DCA62E` |
| 08:43:21.082 | 5232 | `C:\Windows\SysWOW64\en-US\ntdll.dll.mui` |
| 08:43:21.082 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6` |
| 08:43:21.082 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\iertutil.dll` |
| 08:43:21.082 | 5232 | `C:\Windows\SysWOW64\iertutil.dll` |
| 08:43:21.086 | 5232 | `C:\Windows\Registration\R000000000006.clb` |
| 08:43:21.087 | 5232 | `C:\Windows\SysWOW64\wbem\wbemprox.dll` |
| 08:43:21.087 | 5232 | `C:\Windows\SysWOW64\wbem\wbemcomn.dll` |
| 08:43:21.087 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\wbemcomn.dll` |
| 08:43:21.087 | 5232 | `C:\Windows\SysWOW64\wbemcomn.dll` |
| 08:43:21.087 | 5232 | `C:\Windows\SysWOW64\wbem\Logs\` |
| 08:43:21.092 | 5232 | `C:\Windows\SysWOW64\wbem\wbemsvc.dll` |
| 08:43:21.094 | 5232 | `C:\Windows\SysWOW64\wbem\fastprox.dll` |
| 08:43:21.096 | 5232 | `C:\Windows\SysWOW64\amsi.dll` |
| 08:43:21.096 | 5232 | `C:\Windows\SysWOW64\USERENV.dll` |
| 08:43:21.097 | 5232 | `C:\Windows\TEMP` |
| 08:43:21.097 | 5232 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\X86\MpOav.dll` |
| 08:43:21.098 | 5232 | `C:\Windows\SysWOW64\version.dll` |
| 08:43:21.164 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dumps\private` |
| 08:43:21.164 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\wer.dll` |
| 08:43:21.164 | 5232 | `C:\Windows\SysWOW64\wer.dll` |
| 08:43:21.166 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\logfile.txt` |
| 08:43:21.166 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\core.dll` |
| 08:43:21.166 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\XInput9_1_0.dll` |
| 08:43:21.166 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\XInput9_1_0.dll` |
| 08:43:21.166 | 5232 | `C:\Windows\SysWOW64\XInput9_1_0.dll` |
| 08:43:21.166 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\xinput1_3.dll` |
| 08:43:21.166 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\xinput1_3.dll` |
| 08:43:21.168 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\XINPUT1_3.dll` |
| 08:43:21.168 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3dx9_42.dll` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.pot` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.po` |
| 08:43:21.171 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.po` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.pot` |
| 08:43:21.172 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\srp\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.pot` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.po` |
| 08:43:21.173 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.pot` |
| 08:43:21.177 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\models\gta3.img` |
| 08:43:21.177 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\models\gta3.img` |
| 08:43:21.180 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\testdir\testfile.txt` |
| 08:43:21.180 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\testdir` |
| 08:43:21.182 | 5232 | `C:\ProgramData\MTA San Andreas All\Common` |
| 08:43:21.182 | 5232 | `C:\ProgramData\MTA San Andreas All\Common\testdir\testfile.txt` |
| 08:43:21.182 | 5232 | `C:\ProgramData\MTA San Andreas All\Common\testdir` |
| 08:43:21.183 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\writetest.txt` |
| 08:43:21.184 | 5232 | `C:\Windows\Globalization\Sorting\sortdefault.nls` |
| 08:43:21.185 | 5232 | `C:\Users\Administrator\AppData\Local` |
| 08:43:21.185 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\news` |
| 08:43:21.185 | 5232 | `C:\Users\Administrator\AppData\Local\MTA San Andreas 1.6\news` |
| 08:43:21.185 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\temp` |
| 08:43:21.185 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\upcache` |
| 08:43:21.185 | 5232 | `C:\Users\Administrator\AppData\Local\MTA San Andreas 1.6\upcache` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\config` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logs` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA` |
| 08:43:21.185 | 5232 | `C:\Windows\SysWOW64\textinputframework.dll` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\coreconfig.xml` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\chatboxpresets.xml` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\servercache.xml` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEGUI.log` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\console-input.log` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\clientscript.log` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logfile.txt` |
| 08:43:21.185 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\clientscript.log.bak` |
| 08:43:21.186 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logfile_old.txt` |
| 08:43:21.186 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logs\` |
| 08:43:21.186 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\winmm.dll` |
| 08:43:21.186 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vea.dll` |
| 08:43:21.186 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vog.dll` |
| 08:43:21.186 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vvo.dll` |
| 08:43:21.186 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\vvof.dll` |
| 08:43:21.186 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\proxy_sa.exe` |
| 08:43:21.186 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\proxy_sa.exe` |
| 08:43:21.186 | 5232 | `C:\` |
| 08:43:21.186 | 5232 | `C:\Windows\SystemResources\USER32.dll.mun` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\gta_sa.exe` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\gta_sa.exe` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Documents` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Documents\GTA San Andreas User Files\gta_sa.set` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\american.gxt` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\american.gxt` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\french.gxt` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\french.gxt` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text` |
| 08:43:21.187 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text` |
| 08:43:21.188 | 5232 | `C:\Program Files (x86)\SystemResources\Multi Theft Auto.exe.mun` |
| 08:43:21.189 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\german.gxt` |
| 08:43:21.189 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\german.gxt` |
| 08:43:21.190 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\italian.gxt` |
| 08:43:21.190 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\italian.gxt` |
| 08:43:21.191 | 5232 | `C:\Windows\SysWOW64\CoreMessaging.dll` |
| 08:43:21.191 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\text\spanish.gxt` |
| 08:43:21.191 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\text\spanish.gxt` |
| 08:43:21.209 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\eax.dll` |
| 08:43:21.209 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\eax.dll` |
| 08:43:21.209 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\eax.dll` |
| 08:43:21.209 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas` |
| 08:43:21.209 | 5232 | `C:\ProgramData\MTA San Andreas All` |
| 08:43:21.210 | 5232 | `C:\Windows\SysWOW64\ntmarta.dll` |
| 08:43:21.212 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\ogg.dll` |
| 08:43:21.212 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\ogg.dll` |
| 08:43:21.212 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll` |
| 08:43:21.213 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\vorbis.dll` |
| 08:43:21.213 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\vorbis.dll` |
| 08:43:21.213 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll` |
| 08:43:21.217 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\vorbisFile.dll` |
| 08:43:21.217 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\vorbisFile.dll` |
| 08:43:21.217 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisFile.dll` |
| 08:43:21.219 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\mtasa.dll` |
| 08:43:21.219 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll` |
| 08:43:21.221 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\audio\CONFIG\PakFiles.dat` |
| 08:43:21.221 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\audio\CONFIG\PakFiles.dat` |
| 08:43:21.221 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\data\gta_sa_diff.dat` |
| 08:43:21.307 | 5232 | `C:\Users\ADMINI~1\AppData\Local\Temp\2\` |
| 08:43:21.307 | 5232 | `C:\Users\ADMINI~1\AppData\Local\Temp\2\EpR9QtHxC0S1NQMVdViLLcUkLUoXHxpY` |
| 08:43:21.307 | 5232 | `C:\Users\ADMINI~1\AppData\Local\Temp\2` |
| 08:43:21.382 | 5232 | `C:\ProgramData\MTA San Andreas All\` |
| 08:43:21.382 | 5232 | `C:\ProgramData\` |
| 08:43:21.382 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\` |
| 08:43:21.382 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\` |
| 08:43:21.391 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe` |
| 08:43:21.429 | 5232 | `C:\Users\ADMINI~1\AppData\Local\Temp\2\B7hEte3QfQNvHfhYJWGgXznEbBweof6A` |
| 08:43:21.859 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll` |
| 08:43:21.916 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netconfig.ini` |
| 08:43:21.916 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\timeout.longtime` |
| 08:43:21.924 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dumps\private\` |
| 08:43:21.925 | 5232 | `C:\ProgramData\Microsoft\Windows\WER\ReportArchive\` |
| 08:43:21.925 | 5232 | `C:\Users\` |
| 08:43:21.925 | 5232 | `C:\Users\ADMINI~1\` |
| 08:43:21.925 | 5232 | `C:\Users\ADMINI~1\AppData\` |
| 08:43:21.925 | 5232 | `C:\Users\ADMINI~1\AppData\Local\` |
| 08:43:21.925 | 5232 | `C:\Users\ADMINI~1\AppData\Local\Temp\` |
| 08:43:21.925 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\upcache\` |
| 08:43:21.925 | 5232 | `C:\Users\Administrator\AppData\Local\Temp\2\MTA1.6\upcache\` |
| 08:43:21.925 | 5232 | `C:\Users\Administrator\AppData\Local\Temp\2\MTA1.6\` |
| 08:43:21.927 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\core.log.flag` |
| 08:43:21.932 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\Registry` |
| 08:43:21.932 | 5232 | `C:\Windows\SysWOW64\smss.exe` |
| 08:43:21.932 | 5232 | `C:\Windows\SysWOW64\csrss.exe` |
| 08:43:21.932 | 5232 | `C:\Windows\SysWOW64\wininit.exe` |
| 08:43:21.932 | 5232 | `C:\Windows\SysWOW64\winlogon.exe` |
| 08:43:21.932 | 5232 | `C:\Windows\SysWOW64\services.exe` |
| 08:43:21.932 | 5232 | `C:\Windows\SysWOW64\lsass.exe` |
| 08:43:21.933 | 5232 | `C:\Windows\SysWOW64\svchost.exe` |
| 08:43:21.933 | 5232 | `C:\Windows\` |
| 08:43:21.933 | 5232 | `C:\Windows\SysWOW64\` |
| 08:43:21.933 | 5232 | `C:\Windows\SysWOW64\fontdrvhost.exe` |
| 08:43:21.933 | 5232 | `C:\Windows\SysWOW64\LogonUI.exe` |
| 08:43:21.933 | 5232 | `C:\Windows\SysWOW64\dwm.exe` |
| 08:43:21.937 | 5232 | `C:\Windows\SysWOW64\spoolsv.exe` |
| 08:43:21.938 | 5232 | `C:\Program Files\Virtio-Win\Balloon\blnsvr.exe` |
| 08:43:21.938 | 5232 | `C:\Program Files\Virtio-Win\` |
| 08:43:21.938 | 5232 | `C:\Program Files\Virtio-Win\Balloon\` |
| 08:43:21.938 | 5232 | `C:\Program Files\Spice Agent\vdservice.exe` |
| 08:43:21.939 | 5232 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\MpDefenderCoreService.exe` |
| 08:43:21.939 | 5232 | `C:\ProgramData\Microsoft\Windows Defender\` |
| 08:43:21.939 | 5232 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\MsMpEng.exe` |
| 08:43:21.939 | 5232 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\` |
| 08:43:21.939 | 5232 | `C:\Program Files\Cloudflare\Cloudflare WARP\warp-svc.exe` |
| 08:43:21.939 | 5232 | `C:\Program Files\Cloudflare\Cloudflare WARP\` |
| 08:43:21.939 | 5232 | `C:\Windows\SysWOW64\wlms\wlms.exe` |
| 08:43:21.940 | 5232 | `C:\Windows\SysWOW64\wbem\WmiPrvSE.exe` |
| 08:43:21.940 | 5232 | `C:\Windows\SysWOW64\wbem\` |
| 08:43:21.940 | 5232 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\DefenderAiPlatformHost.exe` |
| 08:43:21.940 | 5232 | `C:\Windows\SysWOW64\dllhost.exe` |
| 08:43:21.941 | 5232 | `C:\Program Files\Spice Agent\vdagent.exe` |
| 08:43:21.941 | 5232 | `C:\Program Files\Spice Agent\` |
| 08:43:21.941 | 5232 | `C:\Windows\SysWOW64\msdtc.exe` |
| 08:43:21.942 | 5232 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\DefenderSessionHelper.exe` |
| 08:43:21.942 | 5232 | `C:\Windows\SysWOW64\rdpclip.exe` |
| 08:43:21.943 | 5232 | `C:\Windows\SysWOW64\sihost.exe` |
| 08:43:21.943 | 5232 | `C:\Windows\explorer.exe` |
| 08:43:21.943 | 5232 | `C:\Windows\SysWOW64\taskhostw.exe` |
| 08:43:21.944 | 5232 | `C:\Windows\SysWOW64\ctfmon.exe` |
| 08:43:21.944 | 5232 | `C:\Windows\SystemApps\Microsoft.Windows.StartMenuExperienceHost_cw5n1h2txyewy\StartMenuExperienceHost.exe` |
| 08:43:21.944 | 5232 | `C:\Windows\SysWOW64\RuntimeBroker.exe` |
| 08:43:21.944 | 5232 | `C:\Windows\SystemApps\Microsoft.Windows.Search_cw5n1h2txyewy\SearchApp.exe` |
| 08:43:21.944 | 5232 | `C:\Windows\SystemApps\MicrosoftWindows.Client.CBS_cw5n1h2txyewy\TextInputHost.exe` |
| 08:43:21.945 | 5232 | `C:\Windows\SystemApps\ShellExperienceHost_cw5n1h2txyewy\ShellExperienceHost.exe` |
| 08:43:21.945 | 5232 | `C:\Users\Administrator\AppData\Local\openhop\tor\tor\tor.exe` |
| 08:43:21.945 | 5232 | `C:\Users\Administrator\` |
| 08:43:21.945 | 5232 | `C:\Users\Administrator\AppData\` |
| 08:43:21.945 | 5232 | `C:\Users\Administrator\AppData\Local\` |
| 08:43:21.945 | 5232 | `C:\Users\Administrator\AppData\Local\openhop\` |
| 08:43:21.945 | 5232 | `C:\Users\Administrator\AppData\Local\openhop\tor\` |
| 08:43:21.945 | 5232 | `C:\Users\Administrator\AppData\Local\openhop\tor\tor\` |
| 08:43:21.946 | 5232 | `C:\Windows\SysWOW64\ApplicationFrameHost.exe` |
| 08:43:21.946 | 5232 | `C:\Users\Administrator\Desktop\SPY\Mem Reduct\memreduct.exe` |
| 08:43:21.946 | 5232 | `C:\Users\Administrator\Desktop\` |
| 08:43:21.946 | 5232 | `C:\Windows\SysWOW64\SecurityHealthService.exe` |
| 08:43:21.947 | 5232 | `C:\Program Files\Cloudflare\Cloudflare WARP\Cloudflare WARP.exe` |
| 08:43:21.947 | 5232 | `C:\Users\Administrator\AppData\Roaming\rune-opencode.stable\cli\2.6.6-x64-f91d737a6ff1\opencode-cli.exe` |
| 08:43:21.947 | 5232 | `C:\Users\Administrator\AppData\Roaming\rune-opencode.stable\` |
| 08:43:21.947 | 5232 | `C:\Windows\SysWOW64\conhost.exe` |
| 08:43:21.947 | 5232 | `C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe` |
| 08:43:21.947 | 5232 | `C:\Program Files\BraveSoftware\Brave-Browser\Application\` |
| 08:43:21.949 | 5232 | `C:\Windows\SysWOW64\WUDFHost.exe` |
| 08:43:21.949 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\ai.opencode.desktop\opencode-desktop.exe` |
| 08:43:21.949 | 5232 | `C:\Users\Administrator\.local\nodejs\node.exe` |
| 08:43:21.949 | 5232 | `C:\Users\Administrator\.local\` |
| 08:43:21.949 | 5232 | `C:\Users\Administrator\.local\nodejs\` |
| 08:43:21.950 | 5232 | `C:\Users\Administrator\Downloads\openhop.exe` |
| 08:43:21.950 | 5232 | `C:\Users\Administrator\Downloads\` |
| 08:43:21.950 | 5232 | `C:\Program Files (x86)\Microsoft\EdgeWebView\Application\159.0.4402.78\msedgewebview2.exe` |
| 08:43:21.951 | 5232 | `C:\Users\Administrator\.cache\opencode\bin\opencode-pty\0.6.1-fcfd9be1e292e177\opencode-pty.exe` |
| 08:43:21.951 | 5232 | `C:\Users\Administrator\.cache\` |
| 08:43:21.951 | 5232 | `C:\Users\Administrator\.cache\opencode\` |
| 08:43:21.951 | 5232 | `C:\Windows\SysWOW64\sppsvc.exe` |
| 08:43:21.952 | 5232 | `C:\Users\Administrator\Desktop\spoofer\node_modules\@esbuild\win32-x64\esbuild.exe` |
| 08:43:21.952 | 5232 | `C:\Users\Administrator\Desktop\spoofer\node_modules\` |
| 08:43:21.952 | 5232 | `C:\Users\Administrator\Desktop\spoofer\node_modules\@esbuild\win32-x64\` |
| 08:43:21.953 | 5232 | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe` |
| 08:43:21.953 | 5232 | `C:\Windows\SysWOW64\WindowsPowerShell\` |
| 08:43:21.954 | 5232 | `C:\Windows\MiniDump\` |
| 08:43:21.954 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\config\coreconfig.xml` |
| 08:43:21.969 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Windows\SysWOW64\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Windows\system\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Windows\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files\Common Files\Oracle\Java\javapath\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files\Common Files\Oracle\Java\javapath_target_61117062\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Windows\SysWOW64\Wbem\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Windows\SysWOW64\OpenSSH\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files\PyManager\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files\dotnet\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files (x86)\Windows Kits\10\Windows Performance Toolkit\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files\Cloudflare\Cloudflare WARP\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files\Git\cmd\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\openhop\bin\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\.cargo\bin\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Python\bin\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Microsoft\WindowsApps\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\Microsoft VS Code\bin\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\Ollama\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\Downloads\OpenCode-Unlimited-1.0.3\bin\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\.dotnet\tools\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Program Files\Java\jdk-25.0.2\bin\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\java\jadx\bin\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\debuggers\x64dbg\release\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\cutter\Wscapi.dll` |
| 08:43:21.969 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\ghidra\support\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\java\jadx\bin\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\x64dbg\release\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\cutter\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\ghidra\support\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\bin\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\android\dex2jar\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\hyperdbg\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\dotnet\de4dot\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\lessmsi\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\officemalscanner\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\processinspection\observer\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\programming\winpython\python\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\utilities\winapiexec\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\network\nmap\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\.local\bin\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\.local\nodejs\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\Antigravity IDE\bin\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\OpenCursor\bin\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Users\Administrator\.cache\opencode\bin\ripgrep\16.0.0-65d39237eb9939fd\Wscapi.dll` |
| 08:43:21.970 | 5232 | `C:\Windows\SysWOW64\KERNEL32.DLL` |
| 08:43:21.971 | 5232 | `C:\Windows\SysWOW64\en-US\KERNEL32.DLL.mui` |
| 08:43:21.971 | 5232 | `C:\Windows\System32\en-US\KERNEL32.DLL.mui` |
| 08:43:21.971 | 5232 | `C:\Windows\SysWOW64\KERNELBASE.dll` |
| 08:43:21.971 | 5232 | `C:\Windows\SysWOW64\en-US\KERNELBASE.dll.mui` |
| 08:43:21.971 | 5232 | `C:\Windows\System32\en-US\KERNELBASE.dll.mui` |
| 08:43:21.971 | 5232 | `C:\Windows\SysWOW64\USER32.dll` |
| 08:43:21.971 | 5232 | `C:\Windows\SysWOW64\en-US\USER32.dll.mui` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\win32u.dll` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\GDI32.dll` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\gdi32full.dll` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\msvcp_win.dll` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\ucrtbase.dll` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\ADVAPI32.dll` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\en-US\ADVAPI32.dll.mui` |
| 08:43:21.972 | 5232 | `C:\Windows\System32\en-US\ADVAPI32.dll.mui` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\msvcrt.dll` |
| 08:43:21.972 | 5232 | `C:\Windows\SysWOW64\sechost.dll` |
| 08:43:21.973 | 5232 | `C:\Windows\SysWOW64\en-US\sechost.dll.mui` |
| 08:43:21.973 | 5232 | `C:\Windows\System32\en-US\sechost.dll.mui` |
| 08:43:21.973 | 5232 | `C:\Windows\SysWOW64\RPCRT4.dll` |
| 08:43:21.973 | 5232 | `C:\Windows\SysWOW64\en-US\RPCRT4.dll.mui` |
| 08:43:21.973 | 5232 | `C:\Windows\System32\en-US\RPCRT4.dll.mui` |
| 08:43:21.974 | 5232 | `C:\Windows\SysWOW64\SHELL32.dll` |
| 08:43:21.974 | 5232 | `C:\Windows\SysWOW64\en-US\SHELL32.dll.mui` |
| 08:43:21.974 | 5232 | `C:\Windows\System32\en-US\SHELL32.dll.mui` |
| 08:43:21.974 | 5232 | `C:\Windows\SysWOW64\ole32.dll` |
| 08:43:21.975 | 5232 | `C:\Windows\SysWOW64\en-US\ole32.dll.mui` |
| 08:43:21.975 | 5232 | `C:\Windows\System32\en-US\ole32.dll.mui` |
| 08:43:21.975 | 5232 | `C:\Windows\SysWOW64\combase.dll` |
| 08:43:21.975 | 5232 | `C:\Windows\SysWOW64\en-US\combase.dll.mui` |
| 08:43:21.975 | 5232 | `C:\Windows\System32\en-US\combase.dll.mui` |
| 08:43:21.975 | 5232 | `C:\Windows\SysWOW64\en-US\WINMM.dll.mui` |
| 08:43:21.976 | 5232 | `C:\Windows\SYSTEM32\en-US\WINMM.dll.mui` |
| 08:43:21.976 | 5232 | `C:\Windows\SysWOW64\bcryptPrimitives.dll` |
| 08:43:21.976 | 5232 | `C:\Windows\SysWOW64\en-US\uxtheme.dll.mui` |
| 08:43:21.976 | 5232 | `C:\Windows\system32\en-US\uxtheme.dll.mui` |
| 08:43:21.976 | 5232 | `C:\Windows\SysWOW64\shcore.dll` |
| 08:43:21.977 | 5232 | `C:\Windows\SysWOW64\en-US\shcore.dll.mui` |
| 08:43:21.977 | 5232 | `C:\Windows\System32\en-US\shcore.dll.mui` |
| 08:43:21.977 | 5232 | `C:\Windows\SysWOW64\en-US\windows.storage.dll.mui` |
| 08:43:21.977 | 5232 | `C:\Windows\SYSTEM32\en-US\windows.storage.dll.mui` |
| 08:43:21.977 | 5232 | `C:\Windows\SysWOW64\shlwapi.dll` |
| 08:43:21.977 | 5232 | `C:\Windows\SysWOW64\en-US\shlwapi.dll.mui` |
| 08:43:21.977 | 5232 | `C:\Windows\System32\en-US\shlwapi.dll.mui` |
| 08:43:21.977 | 5232 | `C:\Windows\SysWOW64\OLEAUT32.dll` |
| 08:43:21.978 | 5232 | `C:\Windows\SysWOW64\en-US\OLEAUT32.dll.mui` |
| 08:43:21.978 | 5232 | `C:\Windows\System32\en-US\OLEAUT32.dll.mui` |
| 08:43:21.978 | 5232 | `C:\Windows\SysWOW64\en\OLEAUT32.dll.mui` |
| 08:43:21.978 | 5232 | `C:\Windows\System32\en\OLEAUT32.dll.mui` |
| 08:43:21.978 | 5232 | `C:\Windows\SysWOW64\WINTRUST.dll` |
| 08:43:21.978 | 5232 | `C:\Windows\SysWOW64\CRYPT32.dll` |
| 08:43:21.978 | 5232 | `C:\Windows\SysWOW64\en-US\CRYPT32.dll.mui` |
| 08:43:21.978 | 5232 | `C:\Windows\System32\en-US\CRYPT32.dll.mui` |
| 08:43:21.979 | 5232 | `C:\Windows\SysWOW64\en-US\dwmapi.dll.mui` |
| 08:43:21.979 | 5232 | `C:\Windows\SYSTEM32\en-US\dwmapi.dll.mui` |
| 08:43:21.979 | 5232 | `C:\Windows\SysWOW64\en-US\bcrypt.dll.mui` |
| 08:43:21.979 | 5232 | `C:\Windows\SYSTEM32\en-US\bcrypt.dll.mui` |
| 08:43:21.980 | 5232 | `C:\Windows\SysWOW64\clbcatq.dll` |
| 08:43:21.980 | 5232 | `C:\Windows\SysWOW64\en-US\USERENV.dll.mui` |
| 08:43:21.981 | 5232 | `C:\Windows\SYSTEM32\en-US\USERENV.dll.mui` |
| 08:43:21.981 | 5232 | `C:\Windows\SysWOW64\WS2_32.dll` |
| 08:43:21.981 | 5232 | `C:\Windows\SysWOW64\en-US\WS2_32.dll.mui` |
| 08:43:21.981 | 5232 | `C:\Windows\System32\en-US\WS2_32.dll.mui` |
| 08:43:21.982 | 5232 | `C:\Windows\SysWOW64\SETUPAPI.dll` |
| 08:43:21.982 | 5232 | `C:\Windows\SysWOW64\en-US\SETUPAPI.dll.mui` |
| 08:43:21.982 | 5232 | `C:\Windows\System32\en-US\SETUPAPI.dll.mui` |
| 08:43:21.983 | 5232 | `C:\Windows\SysWOW64\MSCTF.dll` |
| 08:43:21.983 | 5232 | `C:\Windows\SysWOW64\en-US\MSCTF.dll.mui` |
| 08:43:21.983 | 5232 | `C:\Windows\System32\en-US\MSCTF.dll.mui` |
| 08:43:21.983 | 5232 | `C:\Windows\SysWOW64\en-US\ntmarta.dll.mui` |
| 08:43:21.983 | 5232 | `C:\Windows\SYSTEM32\en-US\ntmarta.dll.mui` |
| 08:43:21.984 | 5232 | `C:\Windows\SysWOW64\Normaliz.dll` |
| 08:43:21.984 | 5232 | `C:\Windows\SysWOW64\en-US\IPHLPAPI.DLL.mui` |
| 08:43:21.984 | 5232 | `C:\Windows\SYSTEM32\en-US\IPHLPAPI.DLL.mui` |
| 08:43:21.984 | 5232 | `C:\Windows\SysWOW64\en-US\WININET.dll.mui` |
| 08:43:21.984 | 5232 | `C:\Windows\SYSTEM32\en-US\WININET.dll.mui` |
| 08:43:21.988 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\Registry.DLL` |
| 08:43:21.988 | 5232 | `C:\Windows\SysWOW64\Registry.DLL` |
| 08:43:21.988 | 5232 | `C:\Windows\system\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Windows\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files\Common Files\Oracle\Java\javapath\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files\Common Files\Oracle\Java\javapath_target_61117062\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Windows\SysWOW64\Wbem\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Windows\SysWOW64\OpenSSH\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files\PyManager\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files\dotnet\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files (x86)\Windows Kits\10\Windows Performance Toolkit\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files\Cloudflare\Cloudflare WARP\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files\Git\cmd\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\openhop\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\.cargo\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Python\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Microsoft\WindowsApps\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\Microsoft VS Code\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\Ollama\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\Downloads\OpenCode-Unlimited-1.0.3\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\.dotnet\tools\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Program Files\Java\jdk-25.0.2\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\java\jadx\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\debuggers\x64dbg\release\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\cutter\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\retoolkit\decompilers\ghidra\support\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\java\jadx\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\x64dbg\release\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\cutter\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\decompilers\ghidra\support\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\android\dex2jar\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\debuggers\hyperdbg\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\dotnet\de4dot\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\lessmsi\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\ole\officemalscanner\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\processinspection\observer\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\programming\winpython\python\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\utilities\winapiexec\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\CEHToolKit\network\nmap\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\.local\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\.local\nodejs\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\Antigravity IDE\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\AppData\Local\Programs\OpenCursor\bin\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Users\Administrator\.cache\opencode\bin\ripgrep\16.0.0-65d39237eb9939fd\Registry.DLL` |
| 08:43:21.989 | 5232 | `C:\Windows\SysWOW64\smss.exe.DLL` |
| 08:43:21.989 | 5232 | `C:\Windows\System32\smss.exe` |
| 08:43:21.989 | 5232 | `C:\Windows\SysWOW64\en-US\smss.exe.mui` |
| 08:43:21.989 | 5232 | `C:\Windows\System32\en-US\smss.exe.mui` |
| 08:43:21.990 | 5232 | `C:\Windows\SysWOW64\csrss.exe.DLL` |
| 08:43:21.990 | 5232 | `C:\Windows\System32\csrss.exe` |
| 08:43:21.990 | 5232 | `C:\Windows\SysWOW64\en-US\csrss.exe.mui` |
| 08:43:21.991 | 5232 | `C:\Windows\SysWOW64\wininit.exe.DLL` |
| 08:43:21.991 | 5232 | `C:\Windows\System32\wininit.exe` |
| 08:43:21.991 | 5232 | `C:\Windows\SysWOW64\en-US\wininit.exe.mui` |
| 08:43:21.991 | 5232 | `C:\Windows\System32\en-US\wininit.exe.mui` |
| 08:43:21.992 | 5232 | `C:\Windows\SysWOW64\winlogon.exe.DLL` |
| 08:43:21.992 | 5232 | `C:\Windows\System32\winlogon.exe` |
| 08:43:21.992 | 5232 | `C:\Windows\SysWOW64\en-US\winlogon.exe.mui` |
| 08:43:21.992 | 5232 | `C:\Windows\System32\en-US\winlogon.exe.mui` |
| 08:43:21.993 | 5232 | `C:\Windows\SysWOW64\services.exe.DLL` |
| 08:43:21.993 | 5232 | `C:\Windows\System32\services.exe` |
| 08:43:21.993 | 5232 | `C:\Windows\SysWOW64\en-US\services.exe.mui` |
| 08:43:21.993 | 5232 | `C:\Windows\System32\en-US\services.exe.mui` |
| 08:43:21.993 | 5232 | `C:\Windows\SysWOW64\lsass.exe.DLL` |
| 08:43:21.993 | 5232 | `C:\Windows\System32\lsass.exe` |
| 08:43:21.995 | 5232 | `C:\Windows\SysWOW64\en-US\svchost.exe.mui` |
| 08:43:21.998 | 5232 | `C:\Windows\SysWOW64\LogonUI.exe.DLL` |
| 08:43:21.998 | 5232 | `C:\Windows\System32\LogonUI.exe` |
| 08:43:21.998 | 5232 | `C:\Windows\SysWOW64\dwm.exe.DLL` |
| 08:43:21.998 | 5232 | `C:\Windows\System32\dwm.exe` |
| 08:43:21.998 | 5232 | `C:\Windows\SysWOW64\en-US\dwm.exe.mui` |
| 08:43:21.998 | 5232 | `C:\Windows\System32\en-US\dwm.exe.mui` |
| 08:43:22.014 | 5232 | `C:\Windows\SysWOW64\spoolsv.exe.DLL` |
| 08:43:22.014 | 5232 | `C:\Windows\System32\spoolsv.exe` |
| 08:43:22.015 | 5232 | `C:\Windows\SysWOW64\en-US\spoolsv.exe.mui` |
| 08:43:22.015 | 5232 | `C:\Windows\System32\en-US\spoolsv.exe.mui` |
| 08:43:22.021 | 5232 | `C:\Windows\SysWOW64\wlms\wlms.exe.DLL` |
| 08:43:22.021 | 5232 | `C:\Windows\System32\wlms\wlms.exe` |
| 08:43:22.021 | 5232 | `C:\Windows\SysWOW64\wlms\en-US\wlms.exe.mui` |
| 08:43:22.021 | 5232 | `C:\Windows\System32\wlms\en-US\wlms.exe.mui` |
| 08:43:22.028 | 5232 | `C:\Windows\SysWOW64\msdtc.exe.DLL` |
| 08:43:22.028 | 5232 | `C:\Windows\System32\msdtc.exe` |
| 08:43:22.028 | 5232 | `C:\Windows\SysWOW64\en-US\msdtc.exe.mui` |
| 08:43:22.028 | 5232 | `C:\Windows\System32\en-US\msdtc.exe.mui` |
| 08:43:22.033 | 5232 | `C:\Windows\SysWOW64\rdpclip.exe.DLL` |
| 08:43:22.033 | 5232 | `C:\Windows\System32\rdpclip.exe` |
| 08:43:22.033 | 5232 | `C:\Windows\SysWOW64\en-US\rdpclip.exe.mui` |
| 08:43:22.033 | 5232 | `C:\Windows\System32\en-US\rdpclip.exe.mui` |
| 08:43:22.034 | 5232 | `C:\Windows\SysWOW64\sihost.exe.DLL` |
| 08:43:22.034 | 5232 | `C:\Windows\System32\sihost.exe` |
| 08:43:22.036 | 5232 | `C:\Windows\en-US\explorer.exe.mui` |
| 08:43:22.036 | 5232 | `C:\Windows\SysWOW64\taskhostw.exe.DLL` |
| 08:43:22.036 | 5232 | `C:\Windows\System32\taskhostw.exe` |
| 08:43:22.037 | 5232 | `C:\Windows\SysWOW64\en-US\taskhostw.exe.mui` |
| 08:43:22.037 | 5232 | `C:\Windows\System32\en-US\taskhostw.exe.mui` |
| 08:43:22.038 | 5232 | `C:\Windows\SysWOW64\en-US\ctfmon.exe.mui` |
| 08:43:22.038 | 5232 | `C:\Windows\System32\en-US\ctfmon.exe.mui` |
| 08:43:22.039 | 5232 | `C:\Windows\SysWOW64\RuntimeBroker.exe.DLL` |
| 08:43:22.039 | 5232 | `C:\Windows\System32\RuntimeBroker.exe` |
| 08:43:22.044 | 5232 | `C:\Windows\SysWOW64\ApplicationFrameHost.exe.DLL` |
| 08:43:22.044 | 5232 | `C:\Windows\System32\ApplicationFrameHost.exe` |
| 08:43:22.046 | 5232 | `C:\Windows\SysWOW64\SecurityHealthService.exe.DLL` |
| 08:43:22.046 | 5232 | `C:\Windows\System32\SecurityHealthService.exe` |
| 08:43:22.048 | 5232 | `C:\Windows\SysWOW64\conhost.exe.DLL` |
| 08:43:22.048 | 5232 | `C:\Windows\System32\conhost.exe` |
| 08:43:22.048 | 5232 | `C:\Windows\SysWOW64\en-US\conhost.exe.mui` |
| 08:43:22.049 | 5232 | `C:\Windows\System32\en-US\conhost.exe.mui` |
| 08:43:22.055 | 5232 | `C:\Windows\SysWOW64\WUDFHost.exe.DLL` |
| 08:43:22.055 | 5232 | `C:\Windows\System32\WUDFHost.exe` |
| 08:43:22.055 | 5232 | `C:\Windows\SysWOW64\en-US\WUDFHost.exe.mui` |
| 08:43:22.056 | 5232 | `C:\Windows\System32\en-US\WUDFHost.exe.mui` |
| 08:43:22.062 | 5232 | `C:\Windows\SysWOW64\sppsvc.exe.DLL` |
| 08:43:22.062 | 5232 | `C:\Windows\System32\sppsvc.exe` |
| 08:43:22.062 | 5232 | `C:\Windows\SysWOW64\en-US\sppsvc.exe.mui` |
| 08:43:22.062 | 5232 | `C:\Windows\System32\en-US\sppsvc.exe.mui` |
| 08:43:22.068 | 5232 | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\en-US\powershell.exe.mui` |
| 08:43:22.070 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\d3d9.dll` |
| 08:43:22.070 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\d3d9.dll` |
| 08:43:22.070 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d9.dll` |
| 08:43:22.070 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\background_logo.png` |
| 08:43:22.070 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\radarset\up.png` |
| 08:43:22.070 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\busy_spinner.png` |
| 08:43:22.070 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DX9_42.dll` |
| 08:43:22.070 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DCompiler_42.dll` |
| 08:43:22.070 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3dcompiler_43.dll` |
| 08:43:22.070 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3dcompiler_47.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass_ac3.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassflac.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassmix.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\basswebm.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass_aac.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bass_fx.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassmidi.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bassopus.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\basswma.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\tags.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\sa.dat` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3_mta.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\XInput9_1_0_mta.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\Client.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\xmll.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\xmll.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\cgui.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\cgui.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\netc.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\netc.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\libcurl.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\libcurl.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\pthread.dll` |
| 08:43:22.071 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\pthread.dll` |
| 08:43:22.071 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass.dll` |
| 08:43:22.072 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass_aac.dll` |
| 08:43:22.072 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass_ac3.dll` |
| 08:43:22.073 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bass_fx.dll` |
| 08:43:22.073 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassflac.dll` |
| 08:43:22.073 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassmidi.dll` |
| 08:43:22.073 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassmix.dll` |
| 08:43:22.074 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\bassopus.dll` |
| 08:43:22.074 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\basswebm.dll` |
| 08:43:22.074 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\basswma.dll` |
| 08:43:22.074 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3DX9_42.dll` |
| 08:43:22.079 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\sa.dat` |
| 08:43:22.081 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3DCompiler_42.dll` |
| 08:43:22.085 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\tags.dll` |
| 08:43:22.085 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3dcompiler_43.dll` |
| 08:43:22.090 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\xinput1_3_mta.dll` |
| 08:43:22.090 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3dcompiler_47.dll` |
| 08:43:22.098 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\XInput9_1_0_mta.dll` |
| 08:43:22.098 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\` |
| 08:43:22.098 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas` |
| 08:43:22.099 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\` |
| 08:43:22.102 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\TextShaping.dll` |
| 08:43:22.102 | 5232 | `C:\Windows\SysWOW64\TextShaping.dll` |
| 08:43:22.104 | 5232 | `C:\Windows\Fonts\staticcache.dat` |
| 08:43:22.109 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe.Local\` |
| 08:43:22.109 | 5232 | `C:\Windows\WinSxS\x86_microsoft.windows.common-controls_6595b64144ccf1df_6.0.20348.1_none_d0810af484aa16f0` |
| 08:43:22.109 | 5232 | `C:\Windows\WinSxS\x86_microsoft.windows.common-controls_6595b64144ccf1df_6.0.20348.1_none_d0810af484aa16f0\comctl32.dll` |
| 08:43:22.110 | 5232 | `C:\Windows\WindowsShell.Manifest` |
| 08:43:22.111 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\imageres.dll` |
| 08:43:22.112 | 5232 | `C:\Windows\SysWOW64\imageres.dll` |
| 08:43:22.112 | 5232 | `C:\Windows\SystemResources\imageres.dll.mun` |
| 08:43:29.839 | 5232 | `C:\Windows\SysWOW64\CoreUIComponents.dll` |
| 08:43:29.865 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\dxgi.dll` |
| 08:43:29.865 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\dxgi.dll` |
| 08:43:29.865 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3d9.dll` |
| 08:43:29.865 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dxgi.dll` |
| 08:43:29.865 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\CEGUI.log` |
| 08:43:29.865 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\CEGUI.log` |
| 08:43:29.865 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\logfile.txt` |
| 08:43:29.866 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\logfile.txt` |
| 08:43:29.866 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\shutdown.log` |
| 08:43:29.866 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\shutdown.log` |
| 08:43:29.867 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\CRYPTSP.dll` |
| 08:43:29.867 | 5232 | `C:\Windows\SysWOW64\CRYPTSP.dll` |
| 08:43:29.867 | 5232 | `C:\Windows\SysWOW64\rsaenh.dll` |
| 08:43:29.870 | 5232 | `C:\Windows\SysWOW64\dnsapi.dll` |
| 08:43:29.886 | 5232 | `C:\Windows\SysWOW64\gpapi.dll` |
| 08:43:29.896 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cefweb.dll` |
| 08:43:29.905 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui.dll` |
| 08:43:29.924 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\game_sa.dll` |
| 08:43:29.933 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libwow64.dll` |
| 08:43:29.940 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\loader.dll` |
| 08:43:29.958 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\multiplayer_sa.dll` |
| 08:43:29.979 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll` |
| 08:43:29.989 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xmll.dll` |
| 08:43:29.997 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wow64_helper.exe` |
| 08:43:30.007 | 5232 | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\AppContainerUserCertRead` |
| 08:43:30.007 | 5232 | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\Certificates\` |
| 08:43:30.008 | 5232 | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\CRLs\` |
| 08:43:30.008 | 5232 | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My\CTLs\` |
| 08:43:30.008 | 5232 | `C:\Users\Administrator\AppData\Roaming\Microsoft\SystemCertificates\My` |
| 08:43:30.008 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\cryptnet.dll` |
| 08:43:30.008 | 5232 | `C:\Windows\SysWOW64\cryptnet.dll` |
| 08:43:30.009 | 5232 | `C:\Users\Administrator\AppData\LocalLow` |
| 08:43:30.009 | 5232 | `C:\Users\Administrator\AppData\LocalLow\Microsoft\CryptnetUrlCache\MetaData\8555326CC9661C9937DC5053B6C38763` |
| 08:43:30.011 | 5232 | `C:\Windows\SystemResources\CRYPT32.dll.mun` |
| 08:43:30.101 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\chrome_elf.dll` |
| 08:43:30.111 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libcef.dll` |
| 08:43:30.389 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libEGL.dll` |
| 08:43:30.395 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libGLESv2.dll` |
| 08:43:30.410 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\vk_swiftshader.dll` |
| 08:43:30.423 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\vulkan-1.dll` |
| 08:43:30.476 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\en-US\XInput9_1_0_mta.dll.mui` |
| 08:43:30.477 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\en\XInput9_1_0_mta.dll.mui` |
| 08:43:30.482 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\CEFLauncher.exe` |
| 08:43:30.489 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\CEFLauncher_DLL.dll` |
| 08:43:30.497 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\client.dll` |
| 08:43:30.511 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\pcre3.dll` |
| 08:43:30.525 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\d3d10warp.dll` |
| 08:43:30.525 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3d10warp.dll` |
| 08:43:30.525 | 5232 | `C:\Windows\SysWOW64\d3d10warp.dll` |
| 08:43:30.533 | 5232 | `C:\Windows\SysWOW64\directxdatabasehelper.dll` |
| 08:43:30.555 | 5232 | `C:\Windows\SysWOW64\wldp.dll` |
| 08:43:30.557 | 5232 | `C:\Windows\SysWOW64\drvstore.dll` |
| 08:43:30.557 | 5232 | `C:\Windows\SysWOW64\devobj.dll` |
| 08:43:30.559 | 5232 | `C:\Windows\SysWOW64\cfgmgr32.dll` |
| 08:43:30.559 | 5232 | `C:\Windows\SysWOW64\CFGMGR32.dll` |
| 08:43:30.560 | 5232 | `C:\Windows\SysWOW64\nvapi.dll` |
| 08:43:30.576 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\PROPSYS.dll` |
| 08:43:30.576 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\PROPSYS.dll` |
| 08:43:30.576 | 5232 | `C:\Windows\SysWOW64\PROPSYS.dll` |
| 08:43:30.578 | 5232 | `C:\Windows\SysWOW64\propsys.dll` |
| 08:43:30.578 | 5232 | `C:\Windows\system32\propsys.dll` |
| 08:43:30.578 | 5232 | `C:\Windows\SysWOW64\en-US\PROPSYS.dll.mui` |
| 08:43:30.579 | 5232 | `C:\Windows\SYSTEM32\en-US\PROPSYS.dll.mui` |
| 08:43:30.580 | 5232 | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\Caches` |
| 08:43:30.580 | 5232 | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\Caches\cversions.1.db` |
| 08:43:30.580 | 5232 | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\Caches\{AFBF9F1A-8EE8-4C77-AF34-C647E37CA0D9}.1.ver0x0000000000000007.db` |
| 08:43:30.580 | 5232 | `C:\Users\Administrator\Desktop\desktop.ini` |
| 08:43:30.583 | 5232 | `C:\Users\Administrator\Documents\desktop.ini` |
| 08:43:30.583 | 5232 | `C:\Users\Administrator\Music\desktop.ini` |
| 08:43:30.583 | 5232 | `C:\Users\Administrator\Pictures\desktop.ini` |
| 08:43:30.584 | 5232 | `C:\Users\Administrator\Videos\desktop.ini` |
| 08:43:30.584 | 5232 | `C:\Users\Administrator\Downloads\desktop.ini` |
| 08:43:30.586 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\edputil.dll` |
| 08:43:30.586 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\edputil.dll` |
| 08:43:30.586 | 5232 | `C:\Windows\SysWOW64\edputil.dll` |
| 08:43:30.595 | 5232 | `C:\Windows\SysWOW64\Windows.StateRepositoryPS.dll` |
| 08:43:30.606 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\urlmon.dll` |
| 08:43:30.606 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\urlmon.dll` |
| 08:43:30.606 | 5232 | `C:\Windows\SysWOW64\urlmon.dll` |
| 08:43:30.606 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\iertutil.dll` |
| 08:43:30.606 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\srvcli.dll` |
| 08:43:30.606 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\netutils.dll` |
| 08:43:30.606 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\srvcli.dll` |
| 08:43:30.606 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\netutils.dll` |
| 08:43:30.606 | 5232 | `C:\Windows\SysWOW64\srvcli.dll` |
| 08:43:30.606 | 5232 | `C:\Windows\SysWOW64\netutils.dll` |
| 08:43:30.607 | 5232 | `C:\Windows\SysWOW64` |
| 08:43:30.609 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\SspiCli.dll` |
| 08:43:30.609 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\SspiCli.dll` |
| 08:43:30.609 | 5232 | `C:\Windows\SysWOW64\SspiCli.dll` |
| 08:43:30.611 | 5232 | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\INetCache` |
| 08:43:30.611 | 5232 | `C:\Users\Administrator\AppData\Local\Microsoft\Windows\INetCookies` |
| 08:43:30.612 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe:Zone.Identifier` |
| 08:43:30.615 | 5232 | `C:\Windows\SysWOW64\wintypes.dll` |
| 08:43:30.629 | 5232 | `C:\Windows\SysWOW64\appresolver.dll` |
| 08:43:30.636 | 5232 | `C:\Windows\SysWOW64\Bcp47Langs.dll` |
| 08:43:30.645 | 5232 | `C:\Windows\SysWOW64\OneCoreUAPCommonProxyStub.dll` |

### 1.3 Registry ops (21695 total, 31 on MTA/GTA/CEGUI keys)

| time | pid | op | key | leaf/value | data |
| --- | ---: | --- | --- | --- | --- |
| 08:43:21.011 | 5232 | Query | `Multi Theft Auto.exe` | `` |  |
| 08:43:21.019 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `` |  |
| 08:43:21.025 | 5232 | Query | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto.exe` | `` |  |
| 08:43:21.025 | 5232 | Query | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto_d.exe` | `` |  |
| 08:43:21.025 | 5232 | Query | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\gta_sa.exe` | `` |  |
| 08:43:21.028 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6` |  |
| 08:43:21.028 | 5232 | QuerySecurity | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `` |  |
| 08:43:21.028 | 5232 | QuerySecurity | `Software\Multi Theft Auto: San Andreas All\1.6` | `` |  |
| 08:43:21.028 | 5232 | Create | `Software\Multi Theft Auto: San Andreas All\1.6` | `Software\Multi Theft Auto: San Andreas All\1.6` |  |
| 08:43:21.028 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6` | `` |  |
| 08:43:21.084 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\general` |  |
| 08:43:21.085 | 5232 | Query | `AppID\Multi Theft Auto.exe` | `` |  |
| 08:43:21.085 | 5232 | SetInformation | `AppID\Multi Theft Auto.exe` | `` |  |
| 08:43:21.165 | 5232 | QuerySecurity | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\gta_sa.exe` | `` |  |
| 08:43:21.165 | 5232 | Create | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\gta_sa.exe` | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\gta_sa.exe` |  |
| 08:43:21.165 | 5232 | Query | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\gta_sa.exe` | `` |  |
| 08:43:21.165 | 5232 | QuerySecurity | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\Multi Theft Auto.exe` | `` |  |
| 08:43:21.165 | 5232 | Create | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\Multi Theft Auto.exe` | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\Multi Theft Auto.exe` |  |
| 08:43:21.165 | 5232 | Query | `SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\Multi Theft Auto.exe` | `` |  |
| 08:43:21.176 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\Common` | `` |  |
| 08:43:21.177 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\Common` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\Common` |  |
| 08:43:21.183 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\testkeypath` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\testkeypath` |  |
| 08:43:21.183 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\testkeypath` | `` |  |
| 08:43:21.648 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` | `` |  |
| 08:43:21.914 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `` |  |
| 08:43:21.915 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\Common\diagnostics` | `` |  |
| 08:43:21.915 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` |  |
| 08:43:21.926 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | `` |  |
| 08:43:21.926 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` |  |
| 08:43:21.954 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.5` | `` |  |
| 08:43:30.560 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` |  |

### 1.4 Network events for tree PIDs (0)

## Phase 2 — Game start — gta_sa.exe (pid 8484)

Window: `31410.695` .. `31414.015` s (from process event timestamps)

### 2.1 Image loads (123 total, 13 non-Windows, 110 Windows)

Non-Windows images in load order:

```
08:43:30.713  pid=8484  C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe  base=0x400000 size=0x1177000
08:43:30.720  pid=8484  C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll  base=0x71F40000 size=0x5A000
08:43:30.721  pid=8484  C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisFile.dll  base=0x10000000 size=0x11000
08:43:30.721  pid=8484  C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\eax.dll  base=0x1850000 size=0x30000
08:43:30.722  pid=8484  C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll  base=0x1880000 size=0x9000
08:43:30.722  pid=8484  C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll  base=0x1BA0000 size=0x108000
08:43:30.737  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll  base=0x736B0000 size=0x7B8000
08:43:30.738  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll  base=0x744F0000 size=0x24000
08:43:30.796  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll  base=0x74530000 size=0x339000
08:43:30.796  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3DX9_42.dll  base=0x74300000 size=0x1E5000
08:43:30.797  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xinput1_3.dll  base=0x74520000 size=0xC000
08:43:30.805  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\xmll.dll  base=0x71EE0000 size=0x58000
08:43:31.002  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll  base=0x8B70000 size=0x339000
```

Notable Windows modules (network / D3D / input / WMI / crash):

```
08:43:30.719  pid=8484  ws2_32.dll
08:43:30.738  pid=8484  wininet.dll
08:43:30.797  pid=8484  dbghelp.dll
08:43:30.816  pid=8484  wer.dll
08:43:30.830  pid=8484  dinput8.dll
08:43:30.920  pid=8484  dxgi.dll
08:43:30.926  pid=8484  d3d10warp.dll
08:43:30.931  pid=8484  DXCore.dll
08:43:30.938  pid=8484  d3d9.dll
08:43:30.940  pid=8484  dxgi.dll
08:43:30.942  pid=8484  d3d10warp.dll
08:43:30.946  pid=8484  dsound.dll
08:43:31.002  pid=8484  d3d9.dll
08:43:31.237  pid=8484  mswsock.dll
08:43:31.238  pid=8484  dnsapi.dll
08:43:31.253  pid=8484  wbemprox.dll
08:43:31.253  pid=8484  wbemcomn.dll
08:43:31.345  pid=8484  wbemsvc.dll
08:43:31.347  pid=8484  fastprox.dll
08:43:31.349  pid=8484  amsi.dll
```

### 2.2 File opens (933 Create events)

| time | pid | path |
| --- | ---: | --- |
| 08:43:30.695 | 5232 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\` |
| 08:43:30.695 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe` |
| 08:43:30.696 | 5232 | `C:\Windows\AppPatch\sysmain.sdb` |
| 08:43:30.698 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\SystemResources\gta_sa.exe.mun` |
| 08:43:30.699 | 5232 | `C:\Windows\SysWOW64\apphelp.dll` |
| 08:43:30.699 | 5232 | `C:\Windows\SysWOW64\pcacli.dll` |
| 08:43:30.701 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\MPR.dll` |
| 08:43:30.701 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\MPR.dll` |
| 08:43:30.701 | 5232 | `C:\Windows\SysWOW64\MPR.dll` |
| 08:43:30.701 | 5232 | `C:\Windows\SysWOW64\sfc_os.dll` |
| 08:43:30.702 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\ServicingCommon.dll` |
| 08:43:30.702 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\ServicingCommon.dll` |
| 08:43:30.702 | 5232 | `C:\Windows\SysWOW64\ServicingCommon.dll` |
| 08:43:30.708 | 5232 | `C:\Windows\WinSxS\FileMaps\programdata.cdf-ms` |
| 08:43:30.710 | 5232 | `C:\` |
| 08:43:30.714 | 8484 | `C:\Windows` |
| 08:43:30.714 | 8484 | `C:\Windows\system32\wow64log.dll` |
| 08:43:30.715 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas` |
| 08:43:30.716 | 8484 | `C:\Windows\SysWOW64\ntdll.dll` |
| 08:43:30.716 | 8484 | `C:\Windows\SysWOW64\KERNEL32.DLL` |
| 08:43:30.716 | 8484 | `C:\Windows\SysWOW64\KERNELBASE.dll` |
| 08:43:30.719 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\mtasa.dll` |
| 08:43:30.721 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbisfile.dll` |
| 08:43:30.721 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\EAX.DLL` |
| 08:43:30.722 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\WINMM.dll` |
| 08:43:30.722 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\WINMM.dll` |
| 08:43:30.722 | 8484 | `C:\Windows\SysWOW64\WINMM.dll` |
| 08:43:30.722 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ogg.dll` |
| 08:43:30.722 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\vorbis.dll` |
| 08:43:30.723 | 8484 | `C:\Windows\SysWOW64\win32u.dll` |
| 08:43:30.723 | 8484 | `C:\Windows\SysWOW64\ucrtbase.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\msvcp_win.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\gdi32full.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\GDI32.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\USER32.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\msvcrt.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\sechost.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\RPCRT4.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\ADVAPI32.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\SHELL32.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\WS2_32.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\combase.dll` |
| 08:43:30.724 | 8484 | `C:\Windows\SysWOW64\ole32.dll` |
| 08:43:30.725 | 8484 | `C:\Windows\SysWOW64\IMM32.DLL` |
| 08:43:30.728 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\logfile.txt` |
| 08:43:30.730 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\CRYPTBASE.DLL` |
| 08:43:30.730 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\CRYPTBASE.DLL` |
| 08:43:30.730 | 8484 | `C:\Windows\SysWOW64\CRYPTBASE.DLL` |
| 08:43:30.730 | 8484 | `C:\Windows\SysWOW64\bcryptPrimitives.dll` |
| 08:43:30.732 | 8484 | `C:\Windows\SysWOW64\oleaut32.dll` |
| 08:43:30.733 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\MTA\CEF\gta_path.txt` |
| 08:43:30.733 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\gta_sa.exe` |
| 08:43:30.733 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\gta_sa.exe` |
| 08:43:30.737 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\models\gta3.img` |
| 08:43:30.737 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\models\gta3.img` |
| 08:43:30.737 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA` |
| 08:43:30.737 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` |
| 08:43:30.737 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\core.dll` |
| 08:43:30.738 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\WININET.dll` |
| 08:43:30.738 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\WININET.dll` |
| 08:43:30.738 | 8484 | `C:\Windows\SysWOW64\WININET.dll` |
| 08:43:30.738 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\pthread.dll` |
| 08:43:30.738 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\pthread.dll` |
| 08:43:30.738 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\bcrypt.dll` |
| 08:43:30.739 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\bcrypt.dll` |
| 08:43:30.739 | 8484 | `C:\Windows\SysWOW64\bcrypt.dll` |
| 08:43:30.739 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\IPHLPAPI.DLL` |
| 08:43:30.739 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\IPHLPAPI.DLL` |
| 08:43:30.739 | 8484 | `C:\Windows\SysWOW64\IPHLPAPI.DLL` |
| 08:43:30.739 | 8484 | `C:\Windows\SysWOW64\OLEAUT32.dll` |
| 08:43:30.739 | 8484 | `C:\Windows\SysWOW64\CRYPT32.dll` |
| 08:43:30.739 | 8484 | `C:\Windows\SysWOW64\Normaliz.dll` |
| 08:43:30.739 | 8484 | `C:\Windows\SysWOW64\WINTRUST.dll` |
| 08:43:30.740 | 8484 | `C:\Windows\SysWOW64\QUSEREX.DLL` |
| 08:43:30.740 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\MSASN1.dll` |
| 08:43:30.740 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\MSASN1.dll` |
| 08:43:30.740 | 8484 | `C:\Windows\SysWOW64\MSASN1.dll` |
| 08:43:30.787 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\Version.dll` |
| 08:43:30.787 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\Version.dll` |
| 08:43:30.787 | 8484 | `C:\Windows\SysWOW64\Version.dll` |
| 08:43:30.788 | 8484 | `C:\Windows\SysWOW64\en-US\ntdll.dll.mui` |
| 08:43:30.788 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\ntdll.dll` |
| 08:43:30.790 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netconfig.ini` |
| 08:43:30.790 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\timeout.longtime` |
| 08:43:30.792 | 8484 | `C:\Windows\SysWOW64\ntmarta.dll` |
| 08:43:30.792 | 8484 | `C:\Windows\SysWOW64\windows.storage.dll` |
| 08:43:30.793 | 8484 | `C:\Windows\SysWOW64\SHCORE.dll` |
| 08:43:30.793 | 8484 | `C:\Windows\SysWOW64\shlwapi.dll` |
| 08:43:30.794 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\profapi.dll` |
| 08:43:30.794 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\profapi.dll` |
| 08:43:30.794 | 8484 | `C:\Windows\SysWOW64\profapi.dll` |
| 08:43:30.794 | 8484 | `C:\ProgramData` |
| 08:43:30.794 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6` |
| 08:43:30.794 | 8484 | `C:\ProgramData\` |
| 08:43:30.794 | 8484 | `C:\ProgramData\MTA San Andreas All` |
| 08:43:30.794 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas` |
| 08:43:30.794 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\report.log` |
| 08:43:30.796 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3dx9_42.dll` |
| 08:43:30.796 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3dx9_42.dll` |
| 08:43:30.796 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\dbghelp.dll` |
| 08:43:30.797 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dbghelp.dll` |
| 08:43:30.797 | 8484 | `C:\Windows\SysWOW64\dbghelp.dll` |
| 08:43:30.797 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\XINPUT1_3.dll` |
| 08:43:30.797 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\XINPUT1_3.dll` |
| 08:43:30.797 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\dwmapi.dll` |
| 08:43:30.797 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dwmapi.dll` |
| 08:43:30.797 | 8484 | `C:\Windows\SysWOW64\dwmapi.dll` |
| 08:43:30.797 | 8484 | `C:\Windows\SysWOW64\SETUPAPI.dll` |
| 08:43:30.801 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe` |
| 08:43:30.805 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\xmll.dll` |
| 08:43:30.807 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\_xml_save.info` |
| 08:43:30.807 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\config\coreconfig.xml` |
| 08:43:30.808 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\` |
| 08:43:30.808 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.pot` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.po` |
| 08:43:30.809 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.pot` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\srp\client.po` |
| 08:43:30.810 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.po` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.pot` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.po` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.pot` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.po` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.pot` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.po` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.pot` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.po` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.pot` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.po` |
| 08:43:30.811 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.pot` |
| 08:43:30.814 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\console.log` |
| 08:43:30.815 | 8484 | `C:\Users\Administrator` |
| 08:43:30.815 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dumps` |
| 08:43:30.815 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\dumps\private` |
| 08:43:30.815 | 8484 | `C:\Windows\SysWOW64\kernel.appcore.dll` |
| 08:43:30.816 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\wer.dll` |
| 08:43:30.816 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wer.dll` |
| 08:43:30.816 | 8484 | `C:\Windows\SysWOW64\wer.dll` |
| 08:43:30.816 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\debug.txt` |
| 08:43:30.816 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\` |
| 08:43:30.817 | 8484 | `C:\Windows\SysWOW64\tzres.dll` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mods\deathmatch\resources\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\` |
| 08:43:30.817 | 8484 | `C:\Windows\SysWOW64\en-US\tzres.dll.mui` |
| 08:43:30.817 | 8484 | `C:\Windows\SYSTEM32\en-US\tzres.dll.mui` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CEF\locales\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\radarset\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\transferset\` |
| 08:43:30.817 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\config\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\data\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dumps\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dumps\private\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\` |
| 08:43:30.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\srp\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logs\` |
| 08:43:30.819 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\logs\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resource-cache\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[admin]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[editor]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[assault]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[assault]\[maps]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[briefcaserace]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[briefcaserace]\[maps]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctf]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctf]\[maps]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctv]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[ctv]\[maps]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[deathmatch]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[deathmatch]\[maps]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[fallout]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[hay]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[play]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[race]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[race]\[addons]\` |
| 08:43:30.820 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[race]\[maps]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[stealth]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[stealth]\[maps]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[tdm]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gamemodes]\[tdm]\[maps]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[gameplay]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[managers]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\server\mods\deathmatch\resources\[web]\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Classic\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\GWEN Blue\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\GWEN Orange\` |
| 08:43:30.821 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Lighter black\` |
| 08:43:30.828 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DINPUT8.DLL` |
| 08:43:30.828 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DINPUT8.DLL` |
| 08:43:30.828 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DINPUT8.DLL` |
| 08:43:30.829 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DINPUT8.DLL` |
| 08:43:30.829 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DINPUT8.DLL` |
| 08:43:30.829 | 8484 | `C:\Windows\SysWOW64\DINPUT8.DLL` |
| 08:43:30.831 | 8484 | `C:\Windows\SysWOW64\inputhost.dll` |
| 08:43:30.832 | 8484 | `C:\Windows\SysWOW64\uxtheme.dll` |
| 08:43:30.834 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\` |
| 08:43:30.834 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\MODELS\GTA3.IMG` |
| 08:43:30.834 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\CoreMessaging.dll` |
| 08:43:30.834 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CoreMessaging.dll` |
| 08:43:30.834 | 8484 | `C:\Windows\SysWOW64\CoreMessaging.dll` |
| 08:43:30.910 | 8484 | `C:\Users\Administrator\Documents\GTA San Andreas User Files` |
| 08:43:30.910 | 8484 | `C:\Users\Administrator\Documents\GTA San Andreas User Files\Gallery` |
| 08:43:30.910 | 8484 | `C:\Users\Administrator\Documents\GTA San Andreas User Files\User Tracks` |
| 08:43:30.911 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\TEXT\` |
| 08:43:30.911 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\TEXT` |
| 08:43:30.911 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\TEXT\AMERICAN.GXT` |
| 08:43:30.915 | 8484 | `C:\Users\Administrator\Documents\GTA San Andreas User Files\gta_sa.set` |
| 08:43:30.915 | 8484 | `C:\Windows\Globalization\Sorting\sortdefault.nls` |
| 08:43:30.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DDRAW.DLL` |
| 08:43:30.916 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DDRAW.DLL` |
| 08:43:30.916 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DDRAW.DLL` |
| 08:43:30.916 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DDRAW.DLL` |
| 08:43:30.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DDRAW.DLL` |
| 08:43:30.916 | 8484 | `C:\Windows\SysWOW64\DDRAW.DLL` |
| 08:43:30.918 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\dxgi.dll` |
| 08:43:30.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\dxgi.dll` |
| 08:43:30.918 | 8484 | `C:\Windows\SysWOW64\dxgi.dll` |
| 08:43:30.921 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DCIMAN32.dll` |
| 08:43:30.921 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DCIMAN32.dll` |
| 08:43:30.921 | 8484 | `C:\Windows\SysWOW64\DCIMAN32.dll` |
| 08:43:30.924 | 8484 | `C:\Windows\win.ini` |
| 08:43:30.926 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d10warp.dll` |
| 08:43:30.926 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3d10warp.dll` |
| 08:43:30.926 | 8484 | `C:\Windows\SysWOW64\d3d10warp.dll` |
| 08:43:30.930 | 8484 | `C:\Windows\SysWOW64\dxcore.dll` |
| 08:43:30.934 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3D8.DLL` |
| 08:43:30.934 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\D3D8.DLL` |
| 08:43:30.934 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\D3D8.DLL` |
| 08:43:30.934 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\D3D8.DLL` |
| 08:43:30.935 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3D8.DLL` |
| 08:43:30.935 | 8484 | `C:\Windows\SysWOW64\D3D8.DLL` |
| 08:43:30.936 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d8thk.dll` |
| 08:43:30.936 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3d8thk.dll` |
| 08:43:30.936 | 8484 | `C:\Windows\SysWOW64\d3d8thk.dll` |
| 08:43:30.938 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\D3D9.DLL` |
| 08:43:30.938 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\D3D9.DLL` |
| 08:43:30.938 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\D3D9.DLL` |
| 08:43:30.938 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\D3D9.DLL` |
| 08:43:30.938 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\D3D9.DLL` |
| 08:43:30.938 | 8484 | `C:\Windows\SysWOW64\D3D9.DLL` |
| 08:43:30.939 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DDRAW.dll` |
| 08:43:30.939 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DDRAW.dll` |
| 08:43:30.939 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DDRAW.dll` |
| 08:43:30.939 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DDRAW.dll` |
| 08:43:30.939 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DDRAW.dll` |
| 08:43:30.939 | 8484 | `C:\Windows\SysWOW64\DDRAW.dll` |
| 08:43:30.944 | 8484 | `C:\Windows\SysWOW64\rpcss.dll` |
| 08:43:30.944 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\DSOUND.dll` |
| 08:43:30.945 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DSOUND.dll` |
| 08:43:30.945 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DSOUND.dll` |
| 08:43:30.945 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DSOUND.dll` |
| 08:43:30.945 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DSOUND.dll` |
| 08:43:30.945 | 8484 | `C:\Windows\SysWOW64\DSOUND.dll` |
| 08:43:30.947 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\ResampleDmo.DLL` |
| 08:43:30.947 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\ResampleDmo.DLL` |
| 08:43:30.947 | 8484 | `C:\Windows\SysWOW64\ResampleDmo.DLL` |
| 08:43:30.948 | 8484 | `C:\Windows\SysWOW64\powrprof.dll` |
| 08:43:30.950 | 8484 | `C:\Windows\SysWOW64\winmmbase.dll` |
| 08:43:30.950 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\msdmo.dll` |
| 08:43:30.951 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\msdmo.dll` |
| 08:43:30.951 | 8484 | `C:\Windows\SysWOW64\msdmo.dll` |
| 08:43:30.952 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\UMPDC.dll` |
| 08:43:30.952 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\UMPDC.dll` |
| 08:43:30.953 | 8484 | `C:\Windows\SysWOW64\UMPDC.dll` |
| 08:43:30.955 | 8484 | `C:\Windows\SysWOW64\clbcatq.dll` |
| 08:43:30.955 | 8484 | `C:\Windows\Registration\R000000000006.clb` |
| 08:43:30.956 | 8484 | `C:\Windows\SysWOW64\MMDevApi.dll` |
| 08:43:30.960 | 8484 | `C:\Windows\SysWOW64\DEVOBJ.dll` |
| 08:43:30.961 | 8484 | `C:\Windows\SysWOW64\cfgmgr32.dll` |
| 08:43:30.961 | 8484 | `C:\Windows\SysWOW64\CFGMGR32.dll` |
| 08:43:30.961 | 8484 | `C:\Windows\SysWOW64\winsta.dll` |
| 08:43:30.963 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\rdpendp.dll` |
| 08:43:30.963 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\rdpendp.dll` |
| 08:43:30.963 | 8484 | `C:\Windows\SysWOW64\rdpendp.dll` |
| 08:43:30.971 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\PROPSYS.dll` |
| 08:43:30.971 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\PROPSYS.dll` |
| 08:43:30.971 | 8484 | `C:\Windows\SysWOW64\PROPSYS.dll` |
| 08:43:30.972 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\AUDIOSES.DLL` |
| 08:43:30.972 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\AUDIOSES.DLL` |
| 08:43:30.972 | 8484 | `C:\Windows\SysWOW64\AUDIOSES.DLL` |
| 08:43:30.982 | 8484 | `C:\Windows\SysWOW64\resourcepolicyclient.dll` |
| 08:43:30.994 | 8484 | `C:\Windows\SysWOW64\MSCTF.dll` |
| 08:43:30.996 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\HID.DLL` |
| 08:43:30.996 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\HID.DLL` |
| 08:43:30.996 | 8484 | `C:\Windows\SysWOW64\HID.DLL` |
| 08:43:30.998 | 8484 | `C:\Windows\INF\` |
| 08:43:30.998 | 8484 | `C:\Windows\System32\DriverStore\en-US\msmouse.inf_loc` |
| 08:43:30.998 | 8484 | `C:\Windows\System32\DriverStore\en-US\` |
| 08:43:30.998 | 8484 | `C:\Windows\INF\msmouse.PNF` |
| 08:43:31.002 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\d3d9.dll` |
| 08:43:31.002 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\d3d9.dll` |
| 08:43:31.002 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\d3d9.dll` |
| 08:43:31.002 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d9.dll` |
| 08:43:31.002 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3d9.dll` |
| 08:43:31.002 | 8484 | `C:\Windows\SysWOW64\d3d9.dll` |
| 08:43:31.004 | 8484 | `C:\Windows\SysWOW64\en-US\DINPUT8.DLL.mui` |
| 08:43:31.004 | 8484 | `C:\Windows\SYSTEM32\en-US\DINPUT8.DLL.mui` |
| 08:43:31.013 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\CRYPTSP.dll` |
| 08:43:31.013 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CRYPTSP.dll` |
| 08:43:31.013 | 8484 | `C:\Windows\SysWOW64\CRYPTSP.dll` |
| 08:43:31.014 | 8484 | `C:\Windows\SysWOW64\rsaenh.dll` |
| 08:43:31.016 | 8484 | `C:\Windows\SysWOW64\imagehlp.dll` |
| 08:43:31.017 | 8484 | `C:\Windows\SysWOW64\dnsapi.dll` |
| 08:43:31.017 | 8484 | `C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe` |
| 08:43:31.017 | 8484 | `C:\Windows\SysWOW64\en-US\CRYPT32.dll.mui` |
| 08:43:31.017 | 8484 | `C:\Windows\System32\en-US\CRYPT32.dll.mui` |
| 08:43:31.027 | 8484 | `C:\Windows\SysWOW64\gpapi.dll` |
| 08:43:31.087 | 8484 | `C:\Windows\SysWOW64\secur32.dll` |
| 08:43:31.087 | 8484 | `C:\Windows\SysWOW64\SSPICLI.DLL` |
| 08:43:31.135 | 8484 | `C:\Users\Administrator\AppData\Roaming` |
| 08:43:31.135 | 8484 | `C:\Users\Administrator\AppData\Roaming:DNS` |
| 08:43:31.136 | 8484 | `C:\Documents and Settings\All Users\Application Data:DNS` |
| 08:43:31.136 | 8484 | `C:\Users\All Users\Application Data:DNS` |
| 08:43:31.136 | 8484 | `C:\ProgramData\Application Data:DNS` |
| 08:43:31.136 | 8484 | `C:\ProgramData:DNS` |
| 08:43:31.136 | 8484 | `C:\ProgramData\MTA San Andreas All\Common\data\cache\35DCA62E` |
| 08:43:31.140 | 8484 | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All:DNS` |
| 08:43:31.140 | 8484 | `C:\Users\All Users\Application Data\MTA San Andreas All:DNS` |
| 08:43:31.140 | 8484 | `C:\ProgramData\Application Data\MTA San Andreas All:DNS` |
| 08:43:31.140 | 8484 | `C:\ProgramData\MTA San Andreas All:DNS` |
| 08:43:31.141 | 8484 | `\Device\Harddisk0\DR0` |
| 08:43:31.235 | 8484 | `C:\Windows\SysWOW64\napinsp.dll` |
| 08:43:31.237 | 8484 | `C:\Windows\SysWOW64\mswsock.dll` |
| 08:43:31.237 | 8484 | `C:\Windows\SysWOW64\DNSAPI.dll` |
| 08:43:31.238 | 8484 | `C:\Windows\SysWOW64\NSI.dll` |
| 08:43:31.238 | 8484 | `C:\Windows\SysWOW64\winrnr.dll` |
| 08:43:31.240 | 8484 | `C:\Windows\SysWOW64\nlansp_c.dll` |
| 08:43:31.243 | 8484 | `C:\Windows\SysWOW64\wshbth.dll` |
| 08:43:31.245 | 8484 | `C:\Windows\SysWOW64\fwpuclnt.dll` |
| 08:43:31.246 | 8484 | `C:\Windows\SysWOW64\rasadhlp.dll` |
| 08:43:31.247 | 8484 | `C:\Windows\SysWOW64\dhcpcsvc.DLL` |
| 08:43:31.250 | 8484 | `C:\Documents and Settings\All Users\Application Data` |
| 08:43:31.250 | 8484 | `C:\Users\All Users\Application Data` |
| 08:43:31.250 | 8484 | `C:\ProgramData\Application Data` |
| 08:43:31.250 | 8484 | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All` |
| 08:43:31.250 | 8484 | `C:\Users\All Users\Application Data\MTA San Andreas All` |
| 08:43:31.250 | 8484 | `C:\ProgramData\Application Data\MTA San Andreas All` |
| 08:43:31.253 | 8484 | `C:\Windows\SysWOW64\wbem\wbemprox.dll` |
| 08:43:31.253 | 8484 | `C:\Windows\SysWOW64\wbem\wbemcomn.dll` |
| 08:43:31.253 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wbemcomn.dll` |
| 08:43:31.253 | 8484 | `C:\Windows\SysWOW64\wbemcomn.dll` |
| 08:43:31.254 | 8484 | `C:\Windows\SysWOW64\wbem\Logs\` |
| 08:43:31.345 | 8484 | `C:\Windows\SysWOW64\wbem\wbemsvc.dll` |
| 08:43:31.346 | 8484 | `C:\Windows\SysWOW64\wbem\fastprox.dll` |
| 08:43:31.348 | 8484 | `C:\Windows\SysWOW64\amsi.dll` |
| 08:43:31.349 | 8484 | `C:\Windows\SysWOW64\USERENV.dll` |
| 08:43:31.350 | 8484 | `C:\Windows\TEMP` |
| 08:43:31.350 | 8484 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\X86\MpOav.dll` |
| 08:43:31.351 | 8484 | `C:\Windows\SysWOW64\version.dll` |
| 08:43:33.649 | 8484 | `C:\Users\Administrator\Documents` |
| 08:43:33.649 | 8484 | `C:\Users\Administrator\Documents\GTA San Andreas User Files:674b7bce` |
| 08:43:33.649 | 8484 | `C:\Users\Administrator\AppData\Roaming:674b7bce` |
| 08:43:33.649 | 8484 | `C:\Documents and Settings\All Users\Application Data:674b7bce` |
| 08:43:33.649 | 8484 | `C:\Users\All Users\Application Data:674b7bce` |
| 08:43:33.649 | 8484 | `C:\ProgramData\Application Data:674b7bce` |
| 08:43:33.649 | 8484 | `C:\ProgramData:674b7bce` |
| 08:43:33.649 | 8484 | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:33.649 | 8484 | `C:\Users\All Users\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:33.649 | 8484 | `C:\ProgramData\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:33.649 | 8484 | `C:\ProgramData\MTA San Andreas All:674b7bce` |
| 08:43:33.652 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\DPAPI.dll` |
| 08:43:33.652 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\DPAPI.dll` |
| 08:43:33.652 | 8484 | `C:\Windows\SysWOW64\DPAPI.dll` |

### 2.3 Registry ops (7206 total, 20 on MTA/GTA/CEGUI keys)

| time | pid | op | key | leaf/value | data |
| --- | ---: | --- | --- | --- | --- |
| 08:43:30.695 | 5232 | Query | `Multi Theft Auto.exe` | `` |  |
| 08:43:30.714 | 5232 | Query | `Applications\gta_sa.exe` | `` |  |
| 08:43:30.715 | 8484 | SetInformation | `gta_sa.exe` | `` |  |
| 08:43:30.715 | 8484 | Query | `gta_sa.exe` | `` |  |
| 08:43:30.728 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `` |  |
| 08:43:30.728 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6` |  |
| 08:43:30.729 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` |  |
| 08:43:30.729 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `` |  |
| 08:43:30.787 | 8484 | Query | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto.exe` | `` |  |
| 08:43:30.787 | 8484 | Query | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\Multi Theft Auto_d.exe` | `` |  |
| 08:43:30.787 | 8484 | Query | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\gta_sa.exe` | `` |  |
| 08:43:30.788 | 8484 | Query | `Software\Multi Theft Auto: San Andreas All\Common\diagnostics` | `` |  |
| 08:43:30.954 | 8484 | Query | `System\CurrentControlSet\Control\MediaResources\DirectSound\Application Compatibility\GTA_SA.EXE437101CA00DB7A00\` | `` |  |
| 08:43:30.999 | 8484 | Query | `GTA_SA.EXE437101CA00DB7A00` | `` |  |
| 08:43:30.999 | 8484 | QuerySecurity | `GTA_SA.EXE437101CA00DB7A00` | `` |  |
| 08:43:30.999 | 8484 | Create | `GTA_SA.EXE437101CA00DB7A00` | `GTA_SA.EXE437101CA00DB7A00` |  |
| 08:43:31.002 | 8484 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` | `` |  |
| 08:43:31.252 | 8484 | Query | `AppID\gta_sa.exe` | `` |  |
| 08:43:31.728 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | `` |  |
| 08:43:32.586 | 8484 | QuerySecurity | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | `` |  |

### 2.4 Network events for tree PIDs (0)

## Phase 3 — Runtime + helper — wow64_helper.exe (pid 13240)

Window: `31414.015` .. `31417.106` s (from process event timestamps)

### 3.1 Image loads (51 total, 6 non-Windows, 45 Windows)

Non-Windows images in load order:

```
08:43:34.018  pid=13240  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wow64_helper.exe  base=0x7FF7C91B0000 size=0x4A000
08:43:34.026  pid=13240  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\libwow64.dll  base=0x7FFFC5870000 size=0x6C000
08:43:34.357  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll  base=0x7510000 size=0x7B8000
08:43:34.903  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\game_sa.dll  base=0x713B0000 size=0x126000
08:43:34.919  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\multiplayer_sa.dll  base=0x71340000 size=0x70000
08:43:34.935  pid=8484  C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui.dll  base=0x710F0000 size=0x24F000
```

Notable Windows modules (network / D3D / input / WMI / crash):

```
08:43:34.038  pid=13240  wbemprox.dll
08:43:34.038  pid=13240  wbemcomn.dll
08:43:34.041  pid=13240  wbemsvc.dll
08:43:34.043  pid=13240  fastprox.dll
08:43:34.044  pid=13240  amsi.dll
08:43:34.939  pid=8484  d3d10warp.dll
08:43:34.941  pid=8484  d3d10warp.dll
08:43:34.942  pid=8484  d3d10warp.dll
08:43:34.946  pid=8484  d3d10warp.dll
```

### 3.2 File opens (1061 Create events)

| time | pid | path |
| --- | ---: | --- |
| 08:43:34.015 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta` |
| 08:43:34.015 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\wow64_helper.exe` |
| 08:43:34.015 | 8484 | `C:\Windows\AppPatch\sysmain.sdb` |
| 08:43:34.018 | 8484 | `C:\ProgramData\MTA San Andreas All\Common\data\cache\35DCA62E` |
| 08:43:34.019 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\` |
| 08:43:34.020 | 13240 | `C:\Windows\SYSTEM32\apphelp.dll` |
| 08:43:34.020 | 13240 | `C:\Windows\SYSTEM32\ntdll.dll` |
| 08:43:34.020 | 13240 | `C:\Windows\System32\KERNEL32.DLL` |
| 08:43:34.020 | 13240 | `C:\Windows\System32\KERNELBASE.dll` |
| 08:43:34.022 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\WINMM.dll` |
| 08:43:34.022 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\WINMM.dll` |
| 08:43:34.022 | 13240 | `C:\Windows\SYSTEM32\WINMM.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\msvcrt.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\sechost.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\RPCRT4.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\ADVAPI32.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\ucrtbase.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\msvcp_win.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\win32u.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\gdi32full.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\GDI32.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\USER32.dll` |
| 08:43:34.023 | 13240 | `C:\Windows\System32\SHELL32.dll` |
| 08:43:34.024 | 13240 | `C:\Windows\system32\IMM32.DLL` |
| 08:43:34.024 | 13240 | `C:\Windows\System32\IMM32.DLL` |
| 08:43:34.025 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\CRYPTBASE.DLL` |
| 08:43:34.025 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\CRYPTBASE.DLL` |
| 08:43:34.025 | 13240 | `C:\Windows\SYSTEM32\CRYPTBASE.DLL` |
| 08:43:34.025 | 13240 | `C:\Windows\System32\bcryptPrimitives.dll` |
| 08:43:34.026 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\libwow64.dll` |
| 08:43:34.026 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\USERENV.dll` |
| 08:43:34.026 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\USERENV.dll` |
| 08:43:34.026 | 13240 | `C:\Windows\SYSTEM32\USERENV.dll` |
| 08:43:34.027 | 13240 | `C:\Windows\System32\combase.dll` |
| 08:43:34.027 | 13240 | `C:\Windows\System32\ole32.dll` |
| 08:43:34.027 | 13240 | `C:\Windows\System32\OLEAUT32.dll` |
| 08:43:34.031 | 13240 | `C:\Windows\SYSTEM32\windows.storage.dll` |
| 08:43:34.032 | 13240 | `C:\Windows\System32\SHCORE.dll` |
| 08:43:34.033 | 13240 | `C:\Windows\System32\shlwapi.dll` |
| 08:43:34.033 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\profapi.dll` |
| 08:43:34.033 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\profapi.dll` |
| 08:43:34.033 | 13240 | `C:\Windows\SYSTEM32\profapi.dll` |
| 08:43:34.033 | 13240 | `C:\ProgramData` |
| 08:43:34.033 | 13240 | `C:\ProgramData\MTA San Andreas All\1.6` |
| 08:43:34.034 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\models\gta3.img` |
| 08:43:34.034 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\data\gta.dat` |
| 08:43:34.034 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\` |
| 08:43:34.034 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA` |
| 08:43:34.034 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wow64_helper.exe` |
| 08:43:34.034 | 13240 | `C:\ProgramData\MTA San Andreas All\1.6\report.log` |
| 08:43:34.034 | 13240 | `\Device\Harddisk0\DR0` |
| 08:43:34.036 | 13240 | `C:\Windows\system32\rpcss.dll` |
| 08:43:34.036 | 13240 | `C:\Windows\SYSTEM32\kernel.appcore.dll` |
| 08:43:34.037 | 13240 | `C:\Windows\System32\clbcatq.dll` |
| 08:43:34.037 | 13240 | `C:\Windows\Registration\R000000000006.clb` |
| 08:43:34.038 | 13240 | `C:\Windows\system32\wbem\wbemprox.dll` |
| 08:43:34.038 | 13240 | `C:\Windows\system32\wbem\wbemcomn.dll` |
| 08:43:34.038 | 13240 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\wbemcomn.dll` |
| 08:43:34.038 | 13240 | `C:\Windows\SYSTEM32\wbemcomn.dll` |
| 08:43:34.039 | 13240 | `C:\Windows\system32\wbem\Logs\` |
| 08:43:34.041 | 13240 | `C:\Windows\system32\wbem\wbemsvc.dll` |
| 08:43:34.043 | 13240 | `C:\Windows\system32\wbem\fastprox.dll` |
| 08:43:34.044 | 13240 | `C:\Windows\SYSTEM32\amsi.dll` |
| 08:43:34.044 | 13240 | `C:\Windows\TEMP` |
| 08:43:34.045 | 13240 | `C:\ProgramData\Microsoft\Windows Defender\Platform\4.18.26110.10-0\MpOav.dll` |
| 08:43:34.046 | 13240 | `C:\Windows\system32\version.dll` |
| 08:43:34.050 | 8484 | `C:\` |
| 08:43:34.141 | 8484 | `C:\Users\Administrator\Documents\GTA San Andreas User Files` |
| 08:43:34.141 | 8484 | `C:\Users\Administrator\Documents\GTA San Andreas User Files:674b7bce` |
| 08:43:34.141 | 8484 | `C:\Users\Administrator\AppData\Roaming` |
| 08:43:34.141 | 8484 | `C:\Documents and Settings\All Users\Application Data` |
| 08:43:34.141 | 8484 | `C:\Users\All Users\Application Data` |
| 08:43:34.141 | 8484 | `C:\ProgramData\Application Data` |
| 08:43:34.141 | 8484 | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All` |
| 08:43:34.141 | 8484 | `C:\Users\All Users\Application Data\MTA San Andreas All` |
| 08:43:34.141 | 8484 | `C:\ProgramData\Application Data\MTA San Andreas All` |
| 08:43:34.141 | 8484 | `C:\ProgramData\MTA San Andreas All` |
| 08:43:34.141 | 8484 | `C:\Documents and Settings\All Users\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:34.141 | 8484 | `C:\Users\All Users\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:34.141 | 8484 | `C:\ProgramData\Application Data\MTA San Andreas All:674b7bce` |
| 08:43:34.141 | 8484 | `C:\ProgramData\MTA San Andreas All:674b7bce` |
| 08:43:34.246 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\` |
| 08:43:34.246 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas` |
| 08:43:34.247 | 8484 | `C:\Users\Administrator\AppData\Roaming:674b7bce` |
| 08:43:34.247 | 8484 | `C:\Documents and Settings\All Users\Application Data:674b7bce` |
| 08:43:34.247 | 8484 | `C:\Users\All Users\Application Data:674b7bce` |
| 08:43:34.247 | 8484 | `C:\ProgramData\Application Data:674b7bce` |
| 08:43:34.247 | 8484 | `C:\ProgramData:674b7bce` |
| 08:43:34.346 | 8484 | `C:\Windows` |
| 08:43:34.346 | 8484 | `C:\Windows\SysWOW64` |
| 08:43:34.355 | 8484 | `C:\Windows\SysWOW64\ntdll.dll` |
| 08:43:34.357 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\netc.dll` |
| 08:43:34.358 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\gta_sa.exe` |
| 08:43:34.425 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\sa.dat` |
| 08:43:34.425 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\ANIMGRP.DAT` |
| 08:43:34.425 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\ANIMGRP.DAT` |
| 08:43:34.426 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\AR_STATS.DAT` |
| 08:43:34.426 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\AR_STATS.DAT` |
| 08:43:34.426 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\CARMODS.DAT` |
| 08:43:34.426 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\CARMODS.DAT` |
| 08:43:34.427 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\CLOTHES.DAT` |
| 08:43:34.427 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\CLOTHES.DAT` |
| 08:43:34.427 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\DEFAULT.DAT` |
| 08:43:34.427 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\DEFAULT.DAT` |
| 08:43:34.428 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\DEFAULT.IDE` |
| 08:43:34.428 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\DEFAULT.IDE` |
| 08:43:34.428 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\GTA.DAT` |
| 08:43:34.428 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\GTA.DAT` |
| 08:43:34.431 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe.IDE` |
| 08:43:34.431 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe.IDE` |
| 08:43:34.436 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe.IPL` |
| 08:43:34.436 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe.IPL` |
| 08:43:34.439 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe2.IDE` |
| 08:43:34.439 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe2.IDE` |
| 08:43:34.442 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAe2.IPL` |
| 08:43:34.442 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAe2.IPL` |
| 08:43:34.447 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAhills.IDE` |
| 08:43:34.447 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAhills.IDE` |
| 08:43:34.450 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAhills.IPL` |
| 08:43:34.450 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAhills.IPL` |
| 08:43:34.453 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn.IDE` |
| 08:43:34.453 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn.IDE` |
| 08:43:34.458 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn.IPL` |
| 08:43:34.458 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn.IPL` |
| 08:43:34.461 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn2.IDE` |
| 08:43:34.461 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn2.IDE` |
| 08:43:34.465 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAn2.IPL` |
| 08:43:34.465 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAn2.IPL` |
| 08:43:34.470 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs.IDE` |
| 08:43:34.470 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs.IDE` |
| 08:43:34.473 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs.IPL` |
| 08:43:34.473 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs.IPL` |
| 08:43:34.476 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs2.IDE` |
| 08:43:34.476 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs2.IDE` |
| 08:43:34.482 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAs2.IPL` |
| 08:43:34.482 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAs2.IPL` |
| 08:43:34.486 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw.IDE` |
| 08:43:34.486 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw.IDE` |
| 08:43:34.489 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw.IPL` |
| 08:43:34.489 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw.IPL` |
| 08:43:34.494 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw2.IDE` |
| 08:43:34.494 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw2.IDE` |
| 08:43:34.498 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAw2.IPL` |
| 08:43:34.498 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAw2.IPL` |
| 08:43:34.503 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAwn.IDE` |
| 08:43:34.503 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAwn.IDE` |
| 08:43:34.507 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAwn.IPL` |
| 08:43:34.507 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAwn.IPL` |
| 08:43:34.511 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\LA\LAxref.IDE` |
| 08:43:34.511 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\LA\LAxref.IDE` |
| 08:43:34.519 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFe.IDE` |
| 08:43:34.519 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFe.IDE` |
| 08:43:34.523 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFe.IPL` |
| 08:43:34.523 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFe.IPL` |
| 08:43:34.529 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFn.IDE` |
| 08:43:34.529 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFn.IDE` |
| 08:43:34.534 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFn.IPL` |
| 08:43:34.534 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFn.IPL` |
| 08:43:34.540 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFs.IDE` |
| 08:43:34.540 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFs.IDE` |
| 08:43:34.544 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFs.IPL` |
| 08:43:34.544 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFs.IPL` |
| 08:43:34.550 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFse.IDE` |
| 08:43:34.550 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFse.IDE` |
| 08:43:34.555 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFse.IPL` |
| 08:43:34.555 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFse.IPL` |
| 08:43:34.561 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFw.IDE` |
| 08:43:34.561 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFw.IDE` |
| 08:43:34.566 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFw.IPL` |
| 08:43:34.566 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFw.IPL` |
| 08:43:34.572 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\SF\SFxref.IDE` |
| 08:43:34.572 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\SF\SFxref.IDE` |
| 08:43:34.573 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countN2.IDE` |
| 08:43:34.573 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countN2.IDE` |
| 08:43:34.574 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countN2.IPL` |
| 08:43:34.574 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countN2.IPL` |
| 08:43:34.575 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryE.IDE` |
| 08:43:34.575 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryE.IDE` |
| 08:43:34.577 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryE.IPL` |
| 08:43:34.577 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryE.IPL` |
| 08:43:34.578 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryN.IDE` |
| 08:43:34.578 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryN.IDE` |
| 08:43:34.579 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryN.IPL` |
| 08:43:34.579 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryN.IPL` |
| 08:43:34.580 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryS.IDE` |
| 08:43:34.580 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryS.IDE` |
| 08:43:34.581 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryW.IDE` |
| 08:43:34.581 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryW.IDE` |
| 08:43:34.584 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countryW.IPL` |
| 08:43:34.584 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countryW.IPL` |
| 08:43:34.585 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\countrys.IPL` |
| 08:43:34.585 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\countrys.IPL` |
| 08:43:34.586 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\country\counxref.IDE` |
| 08:43:34.586 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\country\counxref.IDE` |
| 08:43:34.588 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\cull.ipl` |
| 08:43:34.588 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\cull.ipl` |
| 08:43:34.590 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\barriers.IDE` |
| 08:43:34.590 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\barriers.IDE` |
| 08:43:34.591 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\dynamic.IDE` |
| 08:43:34.591 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\dynamic.IDE` |
| 08:43:34.592 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\dynamic2.IDE` |
| 08:43:34.592 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\dynamic2.IDE` |
| 08:43:34.595 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\multiobj.IDE` |
| 08:43:34.595 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\multiobj.IDE` |
| 08:43:34.596 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\procobj.IDE` |
| 08:43:34.596 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\procobj.IDE` |
| 08:43:34.598 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\generic\vegepart.IDE` |
| 08:43:34.598 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\generic\vegepart.IDE` |
| 08:43:34.600 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int1.IDE` |
| 08:43:34.600 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int1.IDE` |
| 08:43:34.601 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int1.IPL` |
| 08:43:34.601 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int1.IPL` |
| 08:43:34.603 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int2.IDE` |
| 08:43:34.603 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int2.IDE` |
| 08:43:34.606 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int2.IPL` |
| 08:43:34.606 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int2.IPL` |
| 08:43:34.608 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int3.IDE` |
| 08:43:34.608 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int3.IDE` |
| 08:43:34.610 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int3.IPL` |
| 08:43:34.610 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int3.IPL` |
| 08:43:34.612 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int4.IDE` |
| 08:43:34.612 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int4.IDE` |
| 08:43:34.614 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int4.IPL` |
| 08:43:34.614 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int4.IPL` |
| 08:43:34.617 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int5.IDE` |
| 08:43:34.617 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int5.IDE` |
| 08:43:34.619 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_int5.IPL` |
| 08:43:34.619 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_int5.IPL` |
| 08:43:34.621 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_intb.IDE` |
| 08:43:34.621 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_intb.IDE` |
| 08:43:34.623 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\gen_intb.IPL` |
| 08:43:34.623 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\gen_intb.IPL` |
| 08:43:34.627 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_LA.IDE` |
| 08:43:34.627 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_LA.IDE` |
| 08:43:34.629 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_LA.IPL` |
| 08:43:34.629 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_LA.IPL` |
| 08:43:34.631 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_SF.IDE` |
| 08:43:34.631 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_SF.IDE` |
| 08:43:34.634 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_SF.IPL` |
| 08:43:34.634 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_SF.IPL` |
| 08:43:34.637 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_cont.IDE` |
| 08:43:34.637 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_cont.IDE` |
| 08:43:34.639 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_cont.IPL` |
| 08:43:34.639 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_cont.IPL` |
| 08:43:34.642 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_veg.IDE` |
| 08:43:34.642 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_veg.IDE` |
| 08:43:34.644 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\int_veg.IPL` |
| 08:43:34.644 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\int_veg.IPL` |
| 08:43:34.648 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\propext.IDE` |
| 08:43:34.648 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\propext.IDE` |
| 08:43:34.651 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\props.IDE` |
| 08:43:34.651 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\props.IDE` |
| 08:43:34.653 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\props2.IDE` |
| 08:43:34.653 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\props2.IDE` |
| 08:43:34.656 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\savehous.IDE` |
| 08:43:34.656 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\savehous.IDE` |
| 08:43:34.660 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\savehous.IPL` |
| 08:43:34.660 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\savehous.IPL` |
| 08:43:34.663 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\stadint.IDE` |
| 08:43:34.663 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\stadint.IDE` |
| 08:43:34.665 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\interior\stadint.IPL` |
| 08:43:34.665 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\interior\stadint.IPL` |
| 08:43:34.671 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\levelmap.IDE` |
| 08:43:34.671 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\levelmap.IDE` |
| 08:43:34.675 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\levelmap.IPL` |
| 08:43:34.675 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\levelmap.IPL` |
| 08:43:34.678 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\levelxre.IDE` |
| 08:43:34.678 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\levelxre.IDE` |
| 08:43:34.684 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\seabed.IDE` |
| 08:43:34.684 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\seabed.IDE` |
| 08:43:34.688 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\leveldes\seabed.IPL` |
| 08:43:34.688 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\leveldes\seabed.IPL` |
| 08:43:34.693 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluLA.ipl` |
| 08:43:34.693 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluLA.ipl` |
| 08:43:34.697 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluSF.ipl` |
| 08:43:34.697 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluSF.ipl` |
| 08:43:34.703 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluint.ipl` |
| 08:43:34.703 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluint.ipl` |
| 08:43:34.707 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\occluveg.ipl` |
| 08:43:34.707 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\occluveg.ipl` |
| 08:43:34.713 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\tunnels.ipl` |
| 08:43:34.713 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\tunnels.ipl` |
| 08:43:34.717 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasE.IDE` |
| 08:43:34.717 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasE.IDE` |
| 08:43:34.724 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasE.IPL` |
| 08:43:34.724 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasE.IPL` |
| 08:43:34.729 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasN.IDE` |
| 08:43:34.729 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasN.IDE` |
| 08:43:34.736 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasN.IPL` |
| 08:43:34.736 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasN.IPL` |
| 08:43:34.741 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasS.IDE` |
| 08:43:34.741 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasS.IDE` |
| 08:43:34.747 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasS.IPL` |
| 08:43:34.747 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasS.IPL` |
| 08:43:34.752 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasW.IDE` |
| 08:43:34.752 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasW.IDE` |
| 08:43:34.759 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegasW.IPL` |
| 08:43:34.759 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegasW.IPL` |
| 08:43:34.766 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\vegas\vegaxref.IDE` |
| 08:43:34.766 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\vegas\vegaxref.IDE` |
| 08:43:34.771 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\MAPS\veh_mods\veh_mods.IDE` |
| 08:43:34.771 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\MAPS\veh_mods\veh_mods.IDE` |
| 08:43:34.778 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\OBJECT.DAT` |
| 08:43:34.778 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\OBJECT.DAT` |
| 08:43:34.784 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\PEDS.IDE` |
| 08:43:34.784 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\PEDS.IDE` |
| 08:43:34.790 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\PEDSTATS.DAT` |
| 08:43:34.790 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\PEDSTATS.DAT` |
| 08:43:34.796 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\TXDCUT.IDE` |
| 08:43:34.796 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\TXDCUT.IDE` |
| 08:43:34.803 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\VEHICLES.IDE` |
| 08:43:34.803 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\VEHICLES.IDE` |
| 08:43:34.811 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\WEAPON.DAT` |
| 08:43:34.811 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\WEAPON.DAT` |
| 08:43:34.816 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\melee.dat` |
| 08:43:34.816 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\melee.dat` |
| 08:43:34.824 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\water.dat` |
| 08:43:34.824 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\water.dat` |
| 08:43:34.833 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\water1.dat` |
| 08:43:34.833 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\water1.dat` |
| 08:43:34.834 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\HANDLING.CFG` |
| 08:43:34.834 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\HANDLING.CFG` |
| 08:43:34.840 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\MODELS\COLL\WEAPONS.COL` |
| 08:43:34.840 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\MODELS\COLL\WEAPONS.COL` |
| 08:43:34.847 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\PLANTS.DAT` |
| 08:43:34.847 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\PLANTS.DAT` |
| 08:43:34.855 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\TIMECYC.DAT` |
| 08:43:34.855 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\TIMECYC.DAT` |
| 08:43:34.855 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\furnitur.dat` |
| 08:43:34.855 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\furnitur.dat` |
| 08:43:34.861 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\procobj.dat` |
| 08:43:34.861 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\procobj.dat` |
| 08:43:34.868 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\surface.dat` |
| 08:43:34.868 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\surface.dat` |
| 08:43:34.873 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\data\surfinfo.dat` |
| 08:43:34.873 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\data\surfinfo.dat` |
| 08:43:34.882 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\ANIM\PED.IFP` |
| 08:43:34.882 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\ANIM\PED.IFP` |
| 08:43:34.894 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_SA\DATA\STATDISP.DAT` |
| 08:43:34.894 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\DATA\STATDISP.DAT` |
| 08:43:34.895 | 8484 | `C:\Windows\SysWOW64\dhcpcsvc6.DLL` |
| 08:43:34.902 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe` |
| 08:43:34.902 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\logfile.txt` |
| 08:43:34.903 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\game_sa.dll` |
| 08:43:34.916 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\AUDIO\CONFIG\BankLkup.dat` |
| 08:43:34.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\multiplayer_sa.dll` |
| 08:43:34.931 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\audio\CONFIG\TrakLkup.dat` |
| 08:43:34.935 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\cgui.dll` |
| 08:43:34.938 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\d3d10warp.dll` |
| 08:43:34.938 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\d3d10warp.dll` |
| 08:43:34.938 | 8484 | `C:\Windows\SysWOW64\d3d10warp.dll` |
| 08:43:34.940 | 8484 | `C:\Windows\SysWOW64\directxdatabasehelper.dll` |
| 08:43:34.946 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\d3d10warp.dll` |
| 08:43:36.728 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\models\gta3.img` |
| 08:43:36.737 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\logs\CEGUI.log` |
| 08:43:36.738 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\unifont.ttf` |
| 08:43:36.756 | 8484 | `C:\Windows\fonts\tahoma.ttf` |
| 08:43:36.775 | 8484 | `C:\Windows\fonts\tahomabd.ttf` |
| 08:43:36.785 | 8484 | `C:\Windows\fonts\verdana.ttf` |
| 08:43:36.790 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\saheader.ttf` |
| 08:43:36.793 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\sagothic.ttf` |
| 08:43:36.797 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\sans.ttf` |
| 08:43:36.799 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\pricedown.ttf` |
| 08:43:36.800 | 8484 | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\PRICEDOWN.TTF` |
| 08:43:36.802 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\sabankgothic.ttf` |
| 08:43:36.802 | 8484 | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\SABANKGOTHIC.TTF` |
| 08:43:36.802 | 8484 | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\SAHEADER.TTF` |
| 08:43:36.802 | 8484 | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\SAGOTHIC.TTF` |
| 08:43:36.803 | 8484 | `C:\PROGRAM FILES (X86)\MTA SAN ANDREAS 1.6\MTA\CGUI\UNIFONT.TTF` |
| 08:43:36.812 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\usp10.dll` |
| 08:43:36.812 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\usp10.dll` |
| 08:43:36.812 | 8484 | `C:\Windows\SysWOW64\usp10.dll` |
| 08:43:36.815 | 8484 | `C:\Windows\Fonts\staticcache.dat` |
| 08:43:36.818 | 8484 | `C:\ProgramData\MTA San Andreas All\1.6\GTA San Andreas\TextShaping.dll` |
| 08:43:36.818 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\TextShaping.dll` |
| 08:43:36.818 | 8484 | `C:\Windows\SysWOW64\TextShaping.dll` |
| 08:43:36.871 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\d3d9.dll` |
| 08:43:36.871 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\busy_spinner.png` |
| 08:43:36.875 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.xml` |
| 08:43:36.875 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.is.xml` |
| 08:43:36.876 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.png` |
| 08:43:36.877 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\Default 2023\CGUI.lnf.xml` |
| 08:43:36.895 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\refresh.png` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.po` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ar_SA\client.pot` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.po` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\az_AZ\client.pot` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.po` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\bg_BG\client.pot` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.po` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\cs_CZ\client.pot` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.po` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\da_DK\client.pot` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.po` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\de_DE\client.pot` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.po` |
| 08:43:36.916 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\el_GR\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\es_ES\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\et_EE\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fa_IR\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fi_FI\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\fr_FR\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hr_HR\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\hu_HU\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\id_ID\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\it_IT\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ja_JP\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lt_LT\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\lv_LV\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\mk_MK\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nb_NO\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\nl_NL\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pl_PL\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_BR\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\pt_PT\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ro_RO\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\ru_RU\client.pot` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.po` |
| 08:43:36.917 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sk_SK\client.pot` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sl_SI\client.pot` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\srp\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\sv_SE\client.pot` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\tr_TR\client.pot` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\uk_UA\client.pot` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\vi_VN\client.pot` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_CN\client.pot` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.po` |
| 08:43:36.918 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\zh_TW\client.pot` |
| 08:43:36.925 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\radarset\01.png` |
| 08:43:36.960 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\config\chatboxpresets.xml` |
| 08:43:36.960 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\skins\` |
| 08:43:36.991 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\locked.png` |
| 08:43:36.991 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\search-servers.png` |
| 08:43:36.991 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\search-players.png` |
| 08:43:36.992 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\favorite.png` |
| 08:43:36.994 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\connect.png` |
| 08:43:36.994 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\info.png` |
| 08:43:36.995 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\search.png` |
| 08:43:37.010 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\serverbrowser\trashcan.png` |
| 08:43:37.016 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\config\servercache.xml` |
| 08:43:37.026 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\mta_filler.png` |
| 08:43:37.026 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\background.png` |
| 08:43:37.042 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\background_logo.png` |
| 08:43:37.054 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\version.png` |
| 08:43:37.054 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_disconnect.png` |
| 08:43:37.055 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_quick_connect.png` |
| 08:43:37.055 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_browse_servers.png` |
| 08:43:37.056 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_host_game.png` |
| 08:43:37.056 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_map_editor.png` |
| 08:43:37.057 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_settings.png` |
| 08:43:37.057 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_about.png` |
| 08:43:37.057 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\menu_quit.png` |
| 08:43:37.058 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\locale\en_US\latest_news.png` |
| 08:43:37.064 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\MTA\cgui\images\the_language_icon.png` |
| 08:43:37.094 | 8484 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\console-input.log` |
| 08:43:37.098 | 8484 | `C:\Users\Administrator\Desktop\855\mta-rea\target\GTA_San_Andreas\GTA_San_Andreas\GTA San Andreas\models\coll\peds.col` |

### 3.3 Registry ops (7710 total, 9 on MTA/GTA/CEGUI keys)

| time | pid | op | key | leaf/value | data |
| --- | ---: | --- | --- | --- | --- |
| 08:43:34.015 | 8484 | Query | `gta_sa.exe` | `` |  |
| 08:43:34.034 | 13240 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `` |  |
| 08:43:34.037 | 13240 | Query | `AppID\gta_sa.exe` | `` |  |
| 08:43:34.346 | 8484 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `` |  |
| 08:43:34.358 | 8484 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` |  |
| 08:43:34.729 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | `` |  |
| 08:43:34.894 | 8484 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\general` |  |
| 08:43:34.963 | 8484 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` | `` |  |
| 08:43:36.957 | 8484 | Query | `Software\Multi Theft Auto: San Andreas All\Common` | `` |  |

### 3.4 Network events for tree PIDs (0)

### 3.5 Named kernel objects created in this phase

0 named handles.


## Phase 4 — Teardown

Window: `31417.106` .. `31418.309` s (from process event timestamps)

### 4.1 Image loads (1 total, 0 non-Windows, 1 Windows)

Non-Windows images in load order:

```
```

Notable Windows modules (network / D3D / input / WMI / crash):

```
08:43:37.160  pid=5232  DXCore.dll
```

### 4.2 File opens (23 Create events)

| time | pid | path |
| --- | ---: | --- |
| 08:43:37.130 | 5232 | `C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\logfile.txt` |
| 08:43:37.130 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6` |
| 08:43:37.131 | 5232 | `C:\ProgramData\MTA San Andreas All\1.6\report.log` |
| 08:43:37.158 | 5232 | `C:\ProgramData\MTA San Andreas All\Common\data\cache` |
| 08:43:37.158 | 5232 | `C:\ProgramData\MTA San Andreas All\Common\data\cache\35DCA62E` |
| 08:43:37.160 | 5232 | `C:\Windows\SysWOW64\dxcore.dll` |

### 4.3 Registry ops (236 total, 8 on MTA/GTA/CEGUI keys)

| time | pid | op | key | leaf/value | data |
| --- | ---: | --- | --- | --- | --- |
| 08:43:37.122 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\nvhacks` | `` |  |
| 08:43:37.122 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | `` |  |
| 08:43:37.130 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` |  |
| 08:43:37.130 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `` |  |
| 08:43:37.131 | 5232 | Create | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` | `\REGISTRY\MACHINE\Software\WOW6432Node\Multi Theft Auto: San Andreas All\1.6\Settings\watchdog` |  |
| 08:43:37.131 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6` | `` |  |
| 08:43:37.131 | 5232 | Query | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\diagnostics` | `` |  |
| 08:43:37.165 | 5232 | QuerySecurity | `Software\Multi Theft Auto: San Andreas All\1.6\Settings\general` | `` |  |

### 4.4 Network events for tree PIDs (0)

