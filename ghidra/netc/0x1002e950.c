// rea decompile_all
// name: FUN_1002e950
// address: 0x1002e950
// body: available
// range: 0x1002e950-0x1002eb66 inclusive
// non_contiguous: false
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 899659804eab19c379e62bde754c8c6f71acad0842b665d9157c1d42397b3bba
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra read request stops only that request when Ghidra answers it within 2000 ms, as a decompilation does (REA_GHIDRA_CANCEL_GRACE_MS, default). Cancelling an active edit (annotate_native_function, define_native_data_types, set_address_name, set_addresses_names), or a read Ghidra does not answer in time, terminates the ephemeral database and discards session annotations; the selected target remains open and the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; A terminal call in this function targets a callee that Ghidra's Non-Returning Functions - Discovered analyzer inferred cannot return, so Ghidra excluded that call's fall-through from the analyzed body and from the pseudocode and facts derived from it. If the callee returns, code reachable only through that fall-through is missing from this result. To compare, analyze a fresh import with REA_GHIDRA_DISABLED_ANALYZERS='Non-Returning Functions - Discovered'.; Ghidra Listing reports a terminal call at 0x1002eb62 to 0x103af384 __invoke_watson (external=false, thunk=false, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. Ghidra's Non-Returning Functions - Discovered analyzer bookmarked this callee as a non-returning function it found; the flag is an analysis inference, not an independent verification that the callee cannot return.; Windows Ghidra P0 accepts native x86, x86-64, ARMNT (Thumb-2) and ARM64 PE applications and DLLs, DOS MZ images, and explicitly selected raw 6502 images; managed, hostile, sensitive, and mutable-path targets are unsupported.; The Windows bridge uses authenticated IPv4 loopback because Node path-based IPC does not expose Java AF_UNIX sockets; the endpoint file contains no bearer token.; Windows sessions require the matching packaged Windows x64 native addon, local NTFS/ReFS targets and runtimes, and Windows 10 or later. Native handles enforce path admission, private DACLs, and Job Object ownership automatically.; The Ghidra Program references PDB Client Network.pdb (GUID 950bfbfd-31bb-4c92-8fdd-4d0206043bfa, age (hex) 2, signature unknown, version RSDS); Ghidra reports load state unknown. Original names and types may be missing; an empty name search does not prove a procedure is absent. Use list_procedures and address-based analysis to inspect recovered functions. REA does not admit a caller-selected PDB companion.; Pseudocode is Ghidra decompiler output, not original source and not text-equivalent to Hopper output.; External functions and functions without an analyzable body return null; other decompiler failures remain explicit.
// pseudocode: provider-specific; not original source


/* WARNING: Function: __security_check_cookie replaced with injection: security_check_cookie */

void FUN_1002e950(undefined4 param_1,undefined4 param_2,char param_3,int param_4)

{
  char cVar1;
  uint uVar2;
  int iVar3;
  int *in_ECX;
  uint uVar4;
  uint uVar5;
  uint local_44;
  int iStack_40;
  int iStack_3c;
  int iStack_38;
  undefined4 local_34;
  uint uStack_30;
  uint local_2c;
  int iStack_28;
  int iStack_24;
  int iStack_20;
  undefined4 local_1c;
  uint uStack_18;
  uint local_14;
  void *local_10;
  undefined1 *puStack_c;
  undefined4 local_8;
  
  local_8 = 0xffffffff;
  puStack_c = &LAB_103ddeb5;
  local_10 = ExceptionList;
  uVar2 = DAT_10618940 ^ (int)register0x00000010 - 4U;
  ExceptionList = &local_10;
  local_14 = uVar2;
  FUN_10311710();
  iVar3 = FUN_1030ed50(uVar2);
  if (iVar3 == 0) {
    cVar1 = FUN_101db2a0();
    if ((cVar1 != '\0') || (cVar1 = FUN_1030ee00(), cVar1 != '\0')) {
LAB_1002e9da:
      FUN_10056480();
    }
  }
  else if (*in_ECX != iVar3) goto LAB_1002e9da;
  if (in_ECX[0x685] == 0) {
    local_1c = 0;
    iStack_28 = 0;
    iStack_24 = 0;
    iStack_20 = 0;
    in_ECX[0x685] = param_4 + 1;
    uStack_18 = 0xf;
    local_2c = 0;
    local_8 = 0;
    FUN_1004db30(param_1);
    local_8 = 0xffffffff;
    if ((uint *)(in_ECX + 0x678) == &local_2c) {
      uVar2 = uStack_18;
    }
    else {
      FUN_10003520();
      uVar2 = local_2c;
      local_2c = local_2c & 0xffffff00;
      in_ECX[0x678] = uVar2;
      in_ECX[0x679] = iStack_28;
      in_ECX[0x67a] = iStack_24;
      in_ECX[0x67b] = iStack_20;
      *(ulonglong *)(in_ECX + 0x67c) = CONCAT44(uStack_18,local_1c);
      uVar2 = 0xf;
    }
    if (0xf < uVar2) {
      uVar4 = uVar2 + 1;
      uVar5 = local_2c;
      if (0xfff < uVar4) {
        uVar5 = *(uint *)(local_2c - 4);
        uVar4 = uVar2 + 0x24;
        if (0x1f < (local_2c - uVar5) - 4) goto LAB_1002eb58;
      }
      FUN_103a25a1(uVar5,uVar4);
    }
    local_34 = 0;
    iStack_40 = 0;
    iStack_3c = 0;
    iStack_38 = 0;
    uStack_30 = 0xf;
    local_44 = 0;
    local_8 = 1;
    FUN_1004db30(param_2);
    local_8 = 0xffffffff;
    if ((uint *)(in_ECX + 0x67e) == &local_44) {
      uVar2 = uStack_30;
    }
    else {
      FUN_10003520();
      uVar2 = local_44;
      local_44 = local_44 & 0xffffff00;
      in_ECX[0x67e] = uVar2;
      in_ECX[0x67f] = iStack_40;
      in_ECX[0x680] = iStack_3c;
      in_ECX[0x681] = iStack_38;
      *(ulonglong *)(in_ECX + 0x682) = CONCAT44(uStack_30,local_34);
      uVar2 = 0xf;
    }
    if (0xf < uVar2) {
      uVar4 = uVar2 + 1;
      uVar5 = local_44;
      if (0xfff < uVar4) {
        uVar5 = *(uint *)(local_44 - 4);
        uVar4 = uVar2 + 0x24;
        if (0x1f < (local_44 - uVar5) - 4) {
LAB_1002eb58:
                    /* WARNING: Subroutine does not return */
          __invoke_watson((wchar_t *)0x0,(wchar_t *)0x0,(wchar_t *)0x0,0,0);
        }
      }
      FUN_103a25a1(uVar5,uVar4);
    }
    *(undefined1 *)(in_ECX + 0x684) = 0x14;
    if (param_3 != '\0') {
      *(undefined1 *)(in_ECX + 0x684) = 0x13;
    }
    FUN_100557b0();
  }
  ExceptionList = local_10;
  return;
}

