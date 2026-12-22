// rea decompile_all
// name: FUN_102f9e00
// address: 0x102f9e00
// body: available
// range: 0x102f9e00-0x102fa570 inclusive
// range: 0x102fa59f-0x102fa5e3 inclusive
// range: 0x102fa5ea-0x102fa9bb inclusive
// range: 0x102fa9d4-0x102faa15 inclusive
// non_contiguous: true
// provider: Ghidra 12.2 (ghidra)
// analysis_profile: 899659804eab19c379e62bde754c8c6f71acad0842b665d9157c1d42397b3bba
// limitations: The session serves operations only after Ghidra reports default auto-analysis complete; incomplete analysis does not expose partial results.; Ghidra Program checkpoint mode is disabled: closing discards metadata edits; original executable bytes are unchanged. For stock ELF/PE/Mach-O on Linux/macOS, set REA_GHIDRA_CHECKPOINT_DIR to a private absolute directory before starting REA (restart MCP after changing its startup environment).; Cancelling an active Ghidra read request stops only that request when Ghidra answers it within 2000 ms, as a decompilation does (REA_GHIDRA_CANCEL_GRACE_MS, default). Cancelling an active edit (annotate_native_function, define_native_data_types, set_address_name, set_addresses_names), or a read Ghidra does not answer in time, terminates the ephemeral database and discards session annotations; the selected target remains open and the next provider query imports the original artifact again.; Default-space addresses use lowercase 0x-prefixed hexadecimal; other address spaces use <percent-encoded-space>:0x<hex>.; A terminal call in this function targets a callee that Ghidra's Non-Returning Functions - Discovered analyzer inferred cannot return, so Ghidra excluded that call's fall-through from the analyzed body and from the pseudocode and facts derived from it. If the callee returns, code reachable only through that fall-through is missing from this result. To compare, analyze a fresh import with REA_GHIDRA_DISABLED_ANALYZERS='Non-Returning Functions - Discovered'.; Ghidra Listing reports a terminal call at 0x102fa73b to 0x102f9050 FUN_102f9050 (external=false, thunk=false, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. Ghidra's Non-Returning Functions - Discovered analyzer bookmarked this callee as a non-returning function it found; the flag is an analysis inference, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x102fa76d to 0x102f9050 FUN_102f9050 (external=false, thunk=false, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. Ghidra's Non-Returning Functions - Discovered analyzer bookmarked this callee as a non-returning function it found; the flag is an analysis inference, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x102fa79f to 0x102f9050 FUN_102f9050 (external=false, thunk=false, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. Ghidra's Non-Returning Functions - Discovered analyzer bookmarked this callee as a non-returning function it found; the flag is an analysis inference, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x102fa7d1 to 0x102f9050 FUN_102f9050 (external=false, thunk=false, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. Ghidra's Non-Returning Functions - Discovered analyzer bookmarked this callee as a non-returning function it found; the flag is an analysis inference, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x102fa803 to 0x102f9050 FUN_102f9050 (external=false, thunk=false, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. Ghidra's Non-Returning Functions - Discovered analyzer bookmarked this callee as a non-returning function it found; the flag is an analysis inference, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x102fa835 to 0x102f9050 FUN_102f9050 (external=false, thunk=false, hasNoReturn=true); fallthrough is excluded by Ghidra's flow model. Ghidra's Non-Returning Functions - Discovered analyzer bookmarked this callee as a non-returning function it found; the flag is an analysis inference, not an independent verification that the callee cannot return.; Ghidra Listing reports a terminal call at 0x102fa862 to 0x102f9050 FUN_102f9050 (external=false, thunk=false, hasNoReturn=true); fall
// limitations_truncated: true; decompile-index.json keeps the complete list
// pseudocode: provider-specific; not original source


/* WARNING: Function: __security_check_cookie replaced with injection: security_check_cookie */

int FUN_102f9e00(void)

{
  code *pcVar1;
  undefined8 uVar2;
  undefined8 uVar3;
  uint *puVar4;
  char cVar5;
  byte bVar6;
  code cVar7;
  int iVar8;
  uint uVar9;
  undefined4 *puVar10;
  int iVar11;
  uint uVar12;
  uint uVar13;
  uint uVar14;
  byte *pbVar15;
  undefined4 uVar16;
  uint uStack_468;
  LARGE_INTEGER local_440;
  uint local_438;
  uint local_434;
  uint local_430;
  uint *local_42c;
  uint local_428;
  byte local_421;
  byte local_420 [512];
  byte local_220 [512];
  uint local_20;
  undefined1 *local_1c;
  void *local_14;
  code *pcStack_10;
  uint local_c;
  undefined4 local_8;
  
  local_8 = 0xfffffffe;
  pcStack_10 = FUN_103a3246;
  local_14 = ExceptionList;
  local_c = DAT_10618940 ^ 0x10606980;
  uStack_468 = DAT_10618940 ^ (uint)(local_220 + 0x21c);
  local_1c = (undefined1 *)&uStack_468;
  ExceptionList = &local_14;
  local_20 = uStack_468;
  FUN_102fae70();
  uVar9 = DAT_1064b168;
  LOCK();
  if (DAT_1064b16c == 0) {
    DAT_1064b16c = 0;
  }
  UNLOCK();
  LOCK();
  if (DAT_1064b170 == 0) {
    DAT_1064b170 = 0;
  }
  UNLOCK();
  if (DAT_1064b16c == 0) {
    if (DAT_1064b170 != 0) {
      LOCK();
      DAT_1064b390 = 1;
      UNLOCK();
      FUN_102fb290(0xacba5e15,0,0);
      pcVar1 = (code *)swi(0x29);
      (*pcVar1)();
      uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
      FUN_102f9050(0xacba5e15,0);
    }
  }
  else if (DAT_1064b170 == 0) {
    LOCK();
    DAT_1064b390 = 1;
    UNLOCK();
    FUN_102fb290(0xacba5e16,0,0);
    pcVar1 = (code *)swi(0x29);
    (*pcVar1)();
    uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
    FUN_102f9050(0xacba5e16,0);
  }
  LOCK();
  if (DAT_1064ab1c == 0) {
    DAT_1064ab1c = 0;
  }
  UNLOCK();
  if ((DAT_1064ab1c != 0) != ((DAT_1064ab24 ^ DAT_1064ab20) == 0xacba50ff)) {
    LOCK();
    DAT_1064b390 = 1;
    UNLOCK();
    FUN_102fb290(0xacba5e18,0,0);
    pcVar1 = (code *)swi(0x29);
    (*pcVar1)();
    uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
    FUN_102f9050(0xacba5e18,0);
  }
  if ((DAT_1064ab1c != 0) || ((DAT_1064ab24 ^ DAT_1064ab20) == 0xacba50ff)) {
    if ((code *)(DAT_1064ab14 ^ DAT_1064ab10) != FUN_102f9d90) {
      LOCK();
      DAT_1064b390 = 1;
      UNLOCK();
      FUN_102fb290(0xacba5e17,0,0);
      pcVar1 = (code *)swi(0x29);
      (*pcVar1)();
      uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
      FUN_102f9050(0xacba5e17,0);
    }
  }
  else if (((DAT_1064ab10 != 0) || (DAT_1064ab14 != 0)) &&
          ((code *)(DAT_1064ab14 ^ DAT_1064ab10) != FUN_102f9d90)) {
    LOCK();
    DAT_1064b390 = 1;
    UNLOCK();
    FUN_102fb290(0xacba5e17,0,0);
    pcVar1 = (code *)swi(0x29);
    (*pcVar1)();
    uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
    FUN_102f9050(0xacba5e17,0);
  }
  if (DAT_1064b16c == 0) {
    iVar8 = 0;
    LOCK();
    if (DAT_1064b170 == 0) {
      DAT_1064b170 = 1;
    }
    else {
      iVar8 = DAT_1064b170;
    }
    UNLOCK();
    if (iVar8 == 0) {
      _memset(local_420,0,0x200);
      _memset(local_220,0,0x200);
      cVar5 = FUN_102fbcc0(local_420,0x200,local_220);
      iVar8 = DAT_1064b170;
      if (cVar5 == '\0') {
        LOCK();
        UNLOCK();
        if (9 < DAT_1064b3c8 + 1) {
          LOCK();
          DAT_1064b390 = 1;
          UNLOCK();
          DAT_1064b3c8 = DAT_1064b3c8 + 1;
          FUN_102fb290(0xacba5e22,0,0);
          pcVar1 = (code *)swi(0x29);
          (*pcVar1)();
          uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
          FUN_102f9050(0xacba5e22,0);
        }
        LOCK();
        DAT_1064b170 = 0;
        UNLOCK();
        DAT_1064b3c8 = DAT_1064b3c8 + 1;
      }
      else {
        LOCK();
        DAT_1064b3c8 = 0;
        UNLOCK();
        local_440.QuadPart = 0.0;
        QueryPerformanceCounter(&local_440);
        uVar2 = rdtsc();
        uVar9 = thunk_FUN_10038550();
        DAT_1064b168 = local_440.s.HighPart * -0x61c8864f ^ (uint)uVar2 ^
                       uVar9 ^ (int)((ulonglong)uVar2 >> 0x20) * -0x7a143595 ^ local_440.s.LowPart ^
                       0x10000000;
        if (DAT_1064b168 == 0) {
          DAT_1064b168 = 0xc3a5c85c;
        }
        uVar14 = DAT_1064b168 ^ 0x811c9dc5;
        uVar12 = 0;
        uVar9 = uVar14;
        do {
          if (local_220[uVar12] == 0) {
            bVar6 = local_420[uVar12];
          }
          else {
            bVar6 = 0;
          }
          uVar9 = ((bVar6 ^ uVar9) * 0x1000193 ^ (uint)local_220[uVar12]) * 0x1000193;
          uVar12 = uVar12 + 1;
        } while (uVar12 < 0x200);
        uVar9 = (uVar9 >> 0x10 ^ uVar9) * -0x7a143595;
        local_42c = (uint *)(uVar9 ^ uVar9 >> 0xd);
        uVar9 = 0;
        do {
          local_421 = local_220[uVar9];
          if (local_421 == 0) {
            cVar7 = FUN_102fca10[uVar9];
          }
          else {
            cVar7 = (code)0x0;
          }
          uVar14 = (((byte)cVar7 ^ uVar14) * 0x1000193 ^ (uint)local_421) * 0x1000193;
          uVar9 = uVar9 + 1;
        } while (uVar9 < 0x200);
        uVar9 = (uVar14 >> 0x10 ^ uVar14) * -0x7a143595;
        pbVar15 = local_220;
        puVar10 = (undefined4 *)&DAT_1064b178;
        for (iVar11 = 0x80; iVar8 = DAT_1064b3c0, iVar11 != 0; iVar11 = iVar11 + -1) {
          *puVar10 = *(undefined4 *)pbVar15;
          pbVar15 = pbVar15 + 4;
          puVar10 = puVar10 + 1;
        }
        DAT_1064af64 = (uint)local_42c ^ DAT_1064b168;
        LOCK();
        DAT_1064b16c = 1;
        UNLOCK();
        LOCK();
        DAT_1064b3c0 = 1;
        UNLOCK();
        if ((uint *)(uVar9 ^ uVar9 >> 0xd) != local_42c) {
          LOCK();
          DAT_1064b390 = 1;
          UNLOCK();
          local_430 = DAT_1064b168;
          FUN_102fb290(0xacba5e10,0,0);
          pcVar1 = (code *)swi(0x29);
          (*pcVar1)();
          uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
          FUN_102f9050(0xacba5e10,0);
        }
      }
    }
  }
  else {
    if (DAT_1064b168 == 0) {
      LOCK();
      DAT_1064b390 = 1;
      UNLOCK();
      FUN_102fb290(0xacba5e14,0,0);
      pcVar1 = (code *)swi(0x29);
      (*pcVar1)();
      uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
      FUN_102f9050(0xacba5e14,0);
    }
    uVar12 = DAT_1064af64 ^ DAT_1064b168;
    LOCK();
    if (DAT_1064b3c0 == 0) {
      DAT_1064b3c0 = 0;
    }
    UNLOCK();
    local_430 = uVar12;
    if (DAT_1064b3c0 == 0) {
      LOCK();
      if (DAT_1064b3c4 == 0) {
        DAT_1064b3c4 = 1;
        iVar8 = 0;
      }
      else {
        iVar8 = DAT_1064b3c4;
      }
      UNLOCK();
      if (iVar8 == 0) {
        _memset(local_220,0,0x200);
        _memset(local_420,0,0x200);
        cVar5 = FUN_102fbcc0(local_220,0x200,local_420);
        if (cVar5 == '\0') {
          LOCK();
          UNLOCK();
          if (9 < DAT_1064b3c8 + 1) {
            LOCK();
            DAT_1064b390 = 1;
            UNLOCK();
            DAT_1064b3c8 = DAT_1064b3c8 + 1;
            FUN_102fb290(0xacba5e22,0,0);
            pcVar1 = (code *)swi(0x29);
            (*pcVar1)();
            uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
            FUN_102f9050(0xacba5e22,0);
          }
          LOCK();
          DAT_1064b3c4 = 0;
          UNLOCK();
          DAT_1064b3c8 = DAT_1064b3c8 + 1;
        }
        else {
          uVar14 = uVar9 ^ 0x811c9dc5;
          uVar13 = 0;
          do {
            local_421 = local_420[uVar13];
            if (local_421 == 0) {
              bVar6 = local_220[uVar13];
            }
            else {
              bVar6 = 0;
            }
            uVar14 = ((bVar6 ^ uVar14) * 0x1000193 ^ (uint)local_421) * 0x1000193;
            uVar13 = uVar13 + 1;
          } while (uVar13 < 0x200);
          uVar14 = (uVar14 >> 0x10 ^ uVar14) * -0x7a143595;
          LOCK();
          DAT_1064b3c0 = 1;
          UNLOCK();
          if ((uVar14 ^ uVar14 >> 0xd) != uVar12) {
            LOCK();
            DAT_1064b390 = 1;
            UNLOCK();
            FUN_102fb290(0xacba5e10,0,0);
            pcVar1 = (code *)swi(0x29);
            (*pcVar1)();
            uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
            FUN_102f9050(0xacba5e10,0);
          }
        }
      }
    }
    uVar2 = rdtsc();
    uVar9 = uVar9 ^ 0x811c9dc5;
    uVar12 = 0;
    do {
      if ((&DAT_1064b178)[uVar12] == 0) {
        cVar7 = FUN_102fca10[uVar12];
      }
      else {
        cVar7 = (code)0x0;
      }
      uVar9 = (((byte)cVar7 ^ uVar9) * 0x1000193 ^ (uint)(byte)(&DAT_1064b178)[uVar12]) * 0x1000193;
      uVar12 = uVar12 + 1;
    } while (uVar12 < 0x200);
    uVar9 = (uVar9 >> 0x10 ^ uVar9) * -0x7a143595;
    if ((uVar9 ^ uVar9 >> 0xd) != local_430) {
      LOCK();
      DAT_1064b390 = 1;
      UNLOCK();
      FUN_102fb290(0xacba5e11,0,0);
      pcVar1 = (code *)swi(0x29);
      (*pcVar1)();
      uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
      FUN_102f9050(0xacba5e11,0);
    }
    LOCK();
    if (DAT_1064ab3c == 0) {
      DAT_1064ab3c = 0;
    }
    UNLOCK();
    if ((DAT_1064ab3c != 0) && (DAT_1064ab38 != 0)) {
      uVar9 = DAT_1064ab38 ^ 0x811c9dc5;
      uVar12 = 0;
      do {
        local_421 = (&DAT_1064ab48)[uVar12];
        if (local_421 == 0) {
          cVar7 = FUN_102f9050[uVar12];
        }
        else {
          cVar7 = (code)0x0;
        }
        uVar9 = (((byte)cVar7 ^ uVar9) * 0x1000193 ^ (uint)local_421) * 0x1000193;
        uVar12 = uVar12 + 1;
      } while (uVar12 < 0x200);
      uVar9 = (uVar9 >> 0x10 ^ uVar9) * -0x7a143595;
      if ((uVar9 ^ uVar9 >> 0xd) != (DAT_1064ab34 ^ DAT_1064ab38)) {
        LOCK();
        DAT_1064b390 = 1;
        UNLOCK();
        FUN_102fb290(0xacba5e1a,0,0);
        pcVar1 = (code *)swi(0x29);
        (*pcVar1)();
        uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
        FUN_102f9050(0xacba5e1a,0);
      }
    }
    LOCK();
    if (DAT_1064ad4c == 0) {
      DAT_1064ad4c = 0;
    }
    UNLOCK();
    if ((DAT_1064ad4c != 0) && (DAT_1064ad48 != 0)) {
      uVar9 = DAT_1064ad48 ^ 0x811c9dc5;
      uVar12 = 0;
      do {
        local_421 = (&DAT_1064ad58)[uVar12];
        if (local_421 == 0) {
          cVar7 = FUN_102f9d90[uVar12];
        }
        else {
          cVar7 = (code)0x0;
        }
        uVar9 = (((byte)cVar7 ^ uVar9) * 0x1000193 ^ (uint)local_421) * 0x1000193;
        uVar12 = uVar12 + 1;
      } while (uVar12 < 0x200);
      uVar9 = (uVar9 >> 0x10 ^ uVar9) * -0x7a143595;
      if ((uVar9 ^ uVar9 >> 0xd) != (DAT_1064ab44 ^ DAT_1064ad48)) {
        LOCK();
        DAT_1064b390 = 1;
        UNLOCK();
        FUN_102fb290(0xacba5e1b,0,0);
        pcVar1 = (code *)swi(0x29);
        (*pcVar1)();
        uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
        FUN_102f9050(0xacba5e1b,0);
      }
    }
    LOCK();
    if (DAT_1064af5c == 0) {
      DAT_1064af5c = 0;
    }
    UNLOCK();
    if ((DAT_1064af5c != 0) && (DAT_1064af58 != 0)) {
      local_428 = DAT_1064ad54 ^ DAT_1064af58;
      uVar12 = DAT_1064af58 ^ 0x811c9dc5;
      uVar9 = 0;
      do {
        local_421 = (&DAT_1064af68)[uVar9];
        if (local_421 == 0) {
          cVar7 = FUN_102fcbc0[uVar9];
        }
        else {
          cVar7 = (code)0x0;
        }
        uVar12 = (((byte)cVar7 ^ uVar12) * 0x1000193 ^ (uint)local_421) * 0x1000193;
        uVar9 = uVar9 + 1;
      } while (uVar9 < 0x200);
      local_440.s.HighPart = uVar12;
      if (DAT_1064b3b8 == 2) {
        local_42c = (uint *)0x0;
        cVar5 = FUN_102f9b20(&local_42c);
        puVar4 = local_42c;
        if ((cVar5 != '\0') && (local_42c != (uint *)0x0)) {
          local_42c = (uint *)FUN_102fc360(local_42c,"NtQueryVirtualMemory");
          iVar8 = FUN_102fc360(puVar4,"NtDelayExecution");
          if ((local_42c == (uint *)0x0) || (iVar8 == 0)) {
            pcVar1 = (code *)swi(0x29);
            (*pcVar1)();
            uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
            FUN_102f9050(0xacba5e35,0);
          }
          local_430 = DAT_1064b3b4 ^ DAT_1064b3a8 ^ *local_42c;
          local_438 = (local_430 ^ 0x811c9dc5) * 0x1000193;
          local_421 = 0;
          local_434 = local_438;
          for (uVar9 = 0; uVar9 < 0x20; uVar9 = uVar9 + 1) {
            local_434 = (local_434 ^ *(byte *)(uVar9 + (int)local_42c)) * 0x1000193;
            local_438 = (local_438 ^ *(byte *)(uVar9 + local_430)) * 0x1000193;
          }
          for (uVar9 = 0; uVar9 < 0x20; uVar9 = uVar9 + 1) {
            local_434 = (local_434 ^ *(byte *)(uVar9 + iVar8)) * 0x1000193;
            local_438 = (local_438 ^ *(byte *)(uVar9 + 0x20 + local_430)) * 0x1000193;
          }
          local_8 = 0xfffffffe;
          uVar9 = (local_434 >> 0x10 ^ local_434) * -0x7a143595;
          uVar14 = (local_438 >> 0x10 ^ local_438) * -0x7a143595;
          if ((uVar14 ^ uVar14 >> 0xd) != (uVar9 ^ uVar9 >> 0xd)) {
            pcVar1 = (code *)swi(0x29);
            (*pcVar1)();
            uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
            FUN_102f9050(0xacba5e34,0);
          }
        }
      }
      uVar9 = (uVar12 >> 0x10 ^ uVar12) * -0x7a143595;
      if ((uVar9 >> 0xd ^ uVar9) != local_428) {
        LOCK();
        DAT_1064b390 = 1;
        UNLOCK();
        FUN_102fb290(0xacba5e1c,0,0);
        pcVar1 = (code *)swi(0x29);
        (*pcVar1)();
        uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
        FUN_102f9050(0xacba5e1c,0);
      }
    }
    uVar3 = rdtsc();
    if (((int)((ulonglong)uVar3 >> 0x20) - (int)((ulonglong)uVar2 >> 0x20) ==
         (uint)((uint)uVar3 < (uint)uVar2)) && ((uint)uVar3 - (uint)uVar2 < 0x4c4b41)) {
      LOCK();
      DAT_1064b394 = 0;
      UNLOCK();
    }
    else {
      LOCK();
      iVar8 = DAT_1064b394 + 1;
      UNLOCK();
      iVar11 = DAT_1064b394 + 1;
      DAT_1064b394 = iVar8;
      if (0xb < iVar11) {
        LOCK();
        DAT_1064b390 = 1;
        UNLOCK();
        FUN_102fb290(0xacba5e21,0,0);
        pcVar1 = (code *)swi(0x29);
        (*pcVar1)();
        uStack_468 = 0;
                    /* WARNING: Subroutine does not return */
        FUN_102f9050(0xacba5e21,0);
      }
    }
    local_428 = 0;
    uVar16 = 0;
    cVar5 = FUN_102f9b20(&local_428);
    uVar9 = local_428;
    if (((cVar5 != '\0') && (local_428 != 0)) &&
       (puVar10 = (undefined4 *)FUN_102fc360(local_428,"NtQueryVirtualMemory"),
       puVar10 != (undefined4 *)0x0)) {
      uVar16 = *puVar10;
    }
    FUN_102fabf0(FUN_102faa20,0xacba5e23,uVar9,uVar16);
    FUN_102fabf0(FUN_102f9d90,0xacba5e24,uVar9,uVar16);
    FUN_102fabf0(MtaAcKillGate_IsTamperSignaled,0xacba5e25,uVar9,uVar16);
    FUN_102fabf0(FUN_102fcbc0,0xacba5e26,uVar9,uVar16);
    FUN_102fabf0(FUN_102fcb90,0xacba5e27,uVar9,uVar16);
    iVar8 = FUN_102fabf0(FUN_102f9050,0xacba5e28,uVar9,uVar16);
  }
  ExceptionList = local_14;
  return iVar8;
}

