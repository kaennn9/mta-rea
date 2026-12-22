// rea decompile_all
// name: FUN_1013e8a0
// address: 0x1013e8a0
// body: available
// range: 0x1013e8a0-0x1013ea1d inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 899659804eab19c379e62bde754c8c6f71acad0842b665d9157c1d42397b3bba
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra read request stops only that request when Ghidra answers it within 2000 ms, as a decompilation does (REA_GHIDRA_CANCEL_GRACE_MS, default). Cancelling an active edit (annotate_native_function, define_native_data_types, set_address_name, set_addresses_names), or a read Ghidra does not answer in time, terminates the ephemeral database and discards session annotations; the selected target remains open and the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; Windows Ghidra P0 accepts native x86, x86-64, ARMNT (Thumb-2) and ARM64 PE applications and DLLs, DOS MZ images, and explicitly selected raw 6502 images; managed, hostile, sensitive, and mutable-path targets are unsupported.; The Windows bridge uses authenticated IPv4 loopback because Node path-based IPC does not expose Java AF_UNIX sockets; the endpoint file contains no bearer token.; Windows sessions require the matching packaged Windows x64 native addon, local NTFS/ReFS targets and runtimes, and Windows 10 or later. Native handles enforce path admission, private DACLs, and Job Object ownership automatically.; The Ghidra Program references PDB Client Core.pdb (GUID 95a581a0-1812-4bff-9044-f05ad212316d, age (hex) 2, signature unknown, version RSDS); Ghidra reports load state unknown. Original names and types may be missing; an empty name search does not prove a procedure is absent. Use list_procedures and address-based analysis to inspect recovered functions. REA does not admit a caller-selected PDB companion.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Function: __security_check_cookie replaced with injection: security_check_cookie */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_1013e8a0(float *param_1,float *param_2)

{
  float fVar1;
  float fVar2;
  undefined4 local_a0;
  undefined4 uStack_9c;
  undefined4 uStack_98;
  undefined4 uStack_94;
  undefined4 local_90;
  undefined4 uStack_8c;
  undefined4 uStack_88;
  undefined4 uStack_84;
  undefined4 local_80;
  undefined4 uStack_7c;
  undefined4 uStack_78;
  undefined4 uStack_74;
  undefined4 local_70;
  undefined4 uStack_6c;
  undefined4 uStack_68;
  undefined4 uStack_64;
  float local_60;
  float local_5c;
  float local_58;
  float local_50;
  float local_4c;
  float local_48;
  float local_40;
  float local_3c;
  float local_38;
  float local_30;
  float local_2c;
  float local_28;
  undefined4 local_14;
  
  local_14 = DAT_102a8b40 ^ (int)register0x00000010 - 0x10U;
  local_a0 = _DAT_00b6fa2c;
  uStack_9c = uRam00b6fa30;
  uStack_98 = uRam00b6fa34;
  uStack_94 = uRam00b6fa38;
  local_90 = _DAT_00b6fa3c;
  uStack_8c = uRam00b6fa40;
  uStack_88 = uRam00b6fa44;
  uStack_84 = uRam00b6fa48;
  local_80 = _DAT_00b6fa4c;
  uStack_7c = uRam00b6fa50;
  uStack_78 = uRam00b6fa54;
  uStack_74 = uRam00b6fa58;
  local_70 = _DAT_00b6fa5c;
  uStack_6c = uRam00b6fa60;
  uStack_68 = uRam00b6fa64;
  uStack_64 = uRam00b6fa68;
  _memset(&local_60,0,0x40);
  uStack_64 = 0x3f800000;
  D3DXMatrixInverse(&local_60,0,&local_a0);
  fVar1 = 1.0 / param_1[2];
  fVar2 = *param_1 /
          ((float)((double)_DAT_00c17044 + (double)(&DAT_1023ef30)[-(_DAT_00c17044 >> 0x1f)]) *
          fVar1);
  *param_1 = fVar2;
  fVar1 = param_1[1] /
          ((float)((double)_DAT_00c17048 + (double)(&DAT_1023ef30)[-(_DAT_00c17048 >> 0x1f)]) *
          fVar1);
  param_1[1] = fVar1;
  *param_2 = fVar1 * local_50 + param_1[2] * local_40 + fVar2 * local_60 + local_30;
  param_2[1] = local_4c * param_1[1] + local_3c * param_1[2] + local_5c * *param_1 + local_2c;
  param_2[2] = local_48 * param_1[1] + local_38 * param_1[2] + local_58 * *param_1 + local_28;
  return;
}

