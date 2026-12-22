# Static module graph — MTA:SA client tree

modules: 54

## Who loads whom (tree-internal edges)

### MTA/CEF/CEFLauncher.exe
- size 102,768  dll=False  i386  version 1.24139.0.0
- imports (in tree): ceflauncher_dll.dll
- imports (external): kernel32.dll

### MTA/CEF/CEFLauncher_DLL.dll
- size 858,992  dll=True  i386  version 1.6.0.24159
- loaded by: MTA/CEF/CEFLauncher.exe
- imports (in tree): libcef.dll
- imports (external): advapi32.dll, kernel32.dll, winmm.dll
- exports (2): GetLibMtaVersion, InitCEF

### MTA/D3DCompiler_42.dll
- size 1,974,616  dll=True  i386  version 9.27.952.3022
- imports (external): gdi32.dll, kernel32.dll, msvcrt.dll
- exports (13): D3DAssemble, D3DCompile, D3DDisassemble, D3DDisassemble10Effect, D3DGetDebugInfo, D3DGetInputAndOutputSignatureBlob, D3DGetInputSignatureBlob, D3DGetOutputSignatureBlob, D3DPreprocess, D3DReflect, D3DReturnFailure1, D3DStripShader, DebugSetMute

### MTA/D3DX9_42.dll
- size 1,892,184  dll=True  i386  version 9.27.952.3001
- loaded by: MTA/cgui.dll, MTA/core.dll
- imports (external): advapi32.dll, gdi32.dll, kernel32.dll, msvcrt.dll
- exports (329): D3DXAssembleShader, D3DXAssembleShaderFromFileA, D3DXAssembleShaderFromFileW, D3DXAssembleShaderFromResourceA, D3DXAssembleShaderFromResourceW, D3DXBoxBoundProbe, D3DXCheckCubeTextureRequirements, D3DXCheckTextureRequirements, D3DXCheckVersion, D3DXCheckVolumeTextureRequirements, D3DXCleanMesh, D3DXColorAdjustContrast, D3DXColorAdjustSaturation, D3DXCompileShader, D3DXCompileShaderFromFileA, D3DXCompileShaderFromFileW, D3DXCompileShaderFromResourceA, D3DXCompileShaderFromResourceW, D3DXComputeBoundingBox, D3DXComputeBoundingSphere, D3DXComputeIMTFromPerTexelSignal, D3DXComputeIMTFromPerVertexSignal, D3DXComputeIMTFromSignal, D3DXComputeIMTFromTexture, D3DXComputeNormalMap, D3DXComputeNormals, D3DXComputeTangent, D3DXComputeTangentFrame, D3DXComputeTangentFrameEx, D3DXConcatenateMeshes, D3DXConvertMeshSubsetToSingleStrip, D3DXConvertMeshSubsetToStrips, D3DXCreateAnimationController, D3DXCreateBox, D3DXCreateBuffer, D3DXCreateCompressedAnimationSet, D3DXCreateCubeTexture, D3DXCreateCubeTextureFromFileA, D3DXCreateCubeTextureFromFileExA, D3DXCreateCubeTextureFromFileExW ...

### MTA/XInput9_1_0_mta.dll
- size 19,832  dll=True  i386  version 10.0.26100.1 (WinBuild.160101.0800)
- imports (external): kernel32.dll, msvcrt.dll
- exports (5): DllMain, XInputGetCapabilities, XInputGetDSoundAudioDeviceGuids, XInputGetState, XInputSetState

### MTA/bass.dll
- size 143,648  dll=True  i386  version 2.4.17
- loaded by: MTA/bass_aac.dll, MTA/bass_ac3.dll, MTA/bass_fx.dll, MTA/bassflac.dll, MTA/bassmidi.dll, MTA/bassmix.dll, MTA/bassopus.dll, MTA/basswebm.dll, MTA/basswma.dll, MTA/tags.dll, mods/deathmatch/client.dll
- imports (external): kernel32.dll, msacm32.dll, msvcrt.dll, ole32.dll, shlwapi.dll, user32.dll, winmm.dll
- exports (110): BASS_Apply3D, BASS_ChannelBytes2Seconds, BASS_ChannelFlags, BASS_ChannelFree, BASS_ChannelGet3DAttributes, BASS_ChannelGet3DPosition, BASS_ChannelGetAttribute, BASS_ChannelGetAttributeEx, BASS_ChannelGetData, BASS_ChannelGetDevice, BASS_ChannelGetInfo, BASS_ChannelGetLength, BASS_ChannelGetLevel, BASS_ChannelGetLevelEx, BASS_ChannelGetPosition, BASS_ChannelGetTags, BASS_ChannelIsActive, BASS_ChannelIsSliding, BASS_ChannelLock, BASS_ChannelPause, BASS_ChannelPlay, BASS_ChannelRemoveDSP, BASS_ChannelRemoveFX, BASS_ChannelRemoveLink, BASS_ChannelRemoveSync, BASS_ChannelSeconds2Bytes, BASS_ChannelSet3DAttributes, BASS_ChannelSet3DPosition, BASS_ChannelSetAttribute, BASS_ChannelSetAttributeEx, BASS_ChannelSetDSP, BASS_ChannelSetDSPEx, BASS_ChannelSetDevice, BASS_ChannelSetFX, BASS_ChannelSetLink, BASS_ChannelSetPosition, BASS_ChannelSetSync, BASS_ChannelSlideAttribute, BASS_ChannelStart, BASS_ChannelStop ...

### MTA/bass_aac.dll
- size 266,104  dll=True  i386  version 2.4.6
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll
- exports (6): BASS_AAC_StreamCreateFile, BASS_AAC_StreamCreateFileUser, BASS_AAC_StreamCreateURL, BASS_MP4_StreamCreateFile, BASS_MP4_StreamCreateFileUser, BASSplugin

### MTA/bass_ac3.dll
- size 39,288  dll=True  i386  version 2.4.0.7
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll
- exports (4): BASS_AC3_StreamCreateFile, BASS_AC3_StreamCreateFileUser, BASS_AC3_StreamCreateURL, BASSplugin

### MTA/bass_fx.dll
- size 79,736  dll=True  i386  version 2.4
- loaded by: mods/deathmatch/client.dll
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll
- exports (17): BASS_FX_BPM_BeatCallbackReset, BASS_FX_BPM_BeatCallbackSet, BASS_FX_BPM_BeatDecodeGet, BASS_FX_BPM_BeatFree, BASS_FX_BPM_BeatGetParameters, BASS_FX_BPM_BeatSetParameters, BASS_FX_BPM_CallbackReset, BASS_FX_BPM_CallbackSet, BASS_FX_BPM_DecodeGet, BASS_FX_BPM_Free, BASS_FX_BPM_Translate, BASS_FX_GetVersion, BASS_FX_ReverseCreate, BASS_FX_ReverseGetSource, BASS_FX_TempoCreate, BASS_FX_TempoGetRateRatio, BASS_FX_TempoGetSource

### MTA/bassflac.dll
- size 39,296  dll=True  i386  version 2.4.5
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll
- exports (4): BASS_FLAC_StreamCreateFile, BASS_FLAC_StreamCreateFileUser, BASS_FLAC_StreamCreateURL, BASSplugin

### MTA/bassmidi.dll
- size 73,600  dll=True  i386  version 2.4.15
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll, winmm.dll
- exports (41): BASS_MIDI_ConvertEvents, BASS_MIDI_FontCompact, BASS_MIDI_FontFlags, BASS_MIDI_FontFree, BASS_MIDI_FontGetInfo, BASS_MIDI_FontGetPreset, BASS_MIDI_FontGetPresets, BASS_MIDI_FontGetVolume, BASS_MIDI_FontInit, BASS_MIDI_FontInitUser, BASS_MIDI_FontLoad, BASS_MIDI_FontLoadEx, BASS_MIDI_FontPack, BASS_MIDI_FontSetVolume, BASS_MIDI_FontUnload, BASS_MIDI_FontUnpack, BASS_MIDI_GetVersion, BASS_MIDI_InFree, BASS_MIDI_InGetDeviceInfo, BASS_MIDI_InInit, BASS_MIDI_InStart, BASS_MIDI_InStop, BASS_MIDI_StreamCreate, BASS_MIDI_StreamCreateEvents, BASS_MIDI_StreamCreateFile, BASS_MIDI_StreamCreateFileUser, BASS_MIDI_StreamCreateURL, BASS_MIDI_StreamEvent, BASS_MIDI_StreamEvents, BASS_MIDI_StreamGetChannel, BASS_MIDI_StreamGetEvent, BASS_MIDI_StreamGetEvents, BASS_MIDI_StreamGetEventsEx, BASS_MIDI_StreamGetFonts, BASS_MIDI_StreamGetMark, BASS_MIDI_StreamGetMarks, BASS_MIDI_StreamGetPreset, BASS_MIDI_StreamLoadSamples, BASS_MIDI_StreamSetFilter, BASS_MIDI_StreamSetFonts ...

### MTA/bassmix.dll
- size 33,440  dll=True  i386  version 2.4.12
- loaded by: mods/deathmatch/client.dll
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll, winmm.dll
- exports (30): BASS_Mixer_ChannelFlags, BASS_Mixer_ChannelGetData, BASS_Mixer_ChannelGetEnvelopePos, BASS_Mixer_ChannelGetLevel, BASS_Mixer_ChannelGetLevelEx, BASS_Mixer_ChannelGetMatrix, BASS_Mixer_ChannelGetMixer, BASS_Mixer_ChannelGetPosition, BASS_Mixer_ChannelGetPositionEx, BASS_Mixer_ChannelIsActive, BASS_Mixer_ChannelRemove, BASS_Mixer_ChannelRemoveSync, BASS_Mixer_ChannelSetEnvelope, BASS_Mixer_ChannelSetEnvelopePos, BASS_Mixer_ChannelSetMap, BASS_Mixer_ChannelSetMatrix, BASS_Mixer_ChannelSetMatrixEx, BASS_Mixer_ChannelSetPosition, BASS_Mixer_ChannelSetSync, BASS_Mixer_GetVersion, BASS_Mixer_StreamAddChannel, BASS_Mixer_StreamAddChannelEx, BASS_Mixer_StreamCreate, BASS_Mixer_StreamGetChannels, BASS_Split_StreamCreate, BASS_Split_StreamGetAvailable, BASS_Split_StreamGetSource, BASS_Split_StreamGetSplits, BASS_Split_StreamReset, BASS_Split_StreamResetEx

### MTA/bassopus.dll
- size 79,296  dll=True  i386  version 2.4.3
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll
- exports (6): BASS_OPUS_StreamCreate, BASS_OPUS_StreamCreateFile, BASS_OPUS_StreamCreateFileUser, BASS_OPUS_StreamCreateURL, BASS_OPUS_StreamPutData, BASSplugin

### MTA/basswebm.dll
- size 33,424  dll=True  i386  version 2.4
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, user32.dll
- exports (4): BASS_WEBM_StreamCreateFile, BASS_WEBM_StreamCreateFileUser, BASS_WEBM_StreamCreateURL, BASSplugin

### MTA/basswma.dll
- size 26,016  dll=True  i386  version 2.4.5
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcrt.dll, ole32.dll, user32.dll
- exports (19): BASS_WMA_EncodeClose, BASS_WMA_EncodeGetClients, BASS_WMA_EncodeGetPort, BASS_WMA_EncodeGetRates, BASS_WMA_EncodeOpen, BASS_WMA_EncodeOpenFile, BASS_WMA_EncodeOpenNetwork, BASS_WMA_EncodeOpenNetworkMulti, BASS_WMA_EncodeOpenPublish, BASS_WMA_EncodeOpenPublishMulti, BASS_WMA_EncodeSetNotify, BASS_WMA_EncodeSetTag, BASS_WMA_EncodeWrite, BASS_WMA_GetTags, BASS_WMA_GetWMObject, BASS_WMA_StreamCreateFile, BASS_WMA_StreamCreateFileAuth, BASS_WMA_StreamCreateFileUser, BASSplugin

### MTA/cefweb.dll
- size 1,078,640  dll=True  i386  version 1.6.0.24159
- imports (in tree): libcef.dll
- imports (external): advapi32.dll, kernel32.dll, psapi.dll, shell32.dll, user32.dll, winmm.dll
- exports (2): GetLibMtaVersion, InitWebCoreInterface

### MTA/cgui.dll
- size 2,280,816  dll=True  i386  version 1.6.0.24159
- imports (in tree): d3dx9_42.dll
- imports (external): advapi32.dll, kernel32.dll, shell32.dll, user32.dll, winmm.dll
- exports (2): GetLibMtaVersion, InitGUIInterface

### MTA/chrome_elf.dll
- size 1,250,672  dll=True  i386  version 144.0.7559.133
- loaded by: MTA/libcef.dll
- imports (external): advapi32.dll, dbghelp.dll, kernel32.dll, ntdll.dll, ole32.dll, shell32.dll, winmm.dll
- exports (29): ClearReportsBetween_ExportThunk, CrashForException_ExportThunk, DisableHook, DrainLog, DumpHungProcessWithPtype_ExportThunk, DumpProcessWithoutCrash, GetApplyHookResult, GetBlockedModulesCount, GetCrashReports_ExportThunk, GetCrashpadDatabasePath_ExportThunk, GetHandleVerifier, GetInstallDetailsPayload, GetProductInfo_ExportThunk, GetUniqueBlockedModulesCount, GetUploadConsent_ExportThunk, GetUserDataDirectoryThunk, InjectDumpForHungInput_ExportThunk, IsBrowserProcess, IsCrashReportingEnabledImpl, IsExtensionPointDisableSet, IsTemporaryUserDataDirectoryCreatedForHeadless, IsThirdPartyInitialized, RegisterLogNotification, RequestSingleCrashUpload_ExportThunk, SetCrashKeyValueImpl, SetMetricsClientId, SetUploadConsent_ExportThunk, SignalChromeElf, SignalInitializeCrashReporting

### MTA/core.dll
- size 2,996,592  dll=True  i386  version 1.6.0.24159
- imports (in tree): d3dx9_42.dll, pthread.dll, xinput1_3.dll
- imports (external): advapi32.dll, bcrypt.dll, crypt32.dll, dbghelp.dll, dwmapi.dll, gdi32.dll, imm32.dll, kernel32.dll, ole32.dll, oleaut32.dll, shell32.dll, shlwapi.dll, user32.dll, version.dll, winmm.dll, wintrust.dll, ws2_32.dll
- exports (23): GetLibMtaVersion, InitializeCore, L10n_CreateLocalization, MtaAcKillGate_GetSelfSecImageViewBase, NcGetNetcSecImageViewBase, SetGTADirectory, SetMTADirectory, _CaptureCurrentException@0, _CaptureUnifiedStackTrace@12, _ConfigureWerForFailFast@0, _EnableAllHandlersAfterInitialization@0, _EnableSehExceptionHandler@0, _EnableStackCookieFailureCapture@4, _GetCrashHandlerConfiguration@4, _GetEnhancedExceptionInfo@4, _GetInitializationPhase@0, _IsFatalException@4, _LogExceptionDetails@4, _SetCrashHandlerFilter@4, _SetInitializationPhase@4, _StartWatchdogThread@8, _StopWatchdogThread@0, _UpdateWatchdogHeartbeat@0

### MTA/d3dcompiler_43.dll
- size 2,109,336  dll=True  i386  version 9.29.952.3111
- imports (external): gdi32.dll, kernel32.dll, msvcrt.dll
- exports (17): D3DAssemble, D3DCompile, D3DCompressShaders, D3DCreateBlob, D3DDecompressShaders, D3DDisassemble, D3DDisassemble10Effect, D3DGetBlobPart, D3DGetDebugInfo, D3DGetInputAndOutputSignatureBlob, D3DGetInputSignatureBlob, D3DGetOutputSignatureBlob, D3DPreprocess, D3DReflect, D3DReturnFailure1, D3DStripShader, DebugSetMute

### MTA/d3dcompiler_47.dll
- size 4,109,368  dll=True  i386  version 10.0.26100.3037 (WinBuild.160101.0800)
- imports (external): api-ms-win-core-debug-l1-1-0.dll, api-ms-win-core-errorhandling-l1-1-0.dll, api-ms-win-core-file-l1-1-0.dll, api-ms-win-core-file-l1-2-0.dll, api-ms-win-core-handle-l1-1-0.dll, api-ms-win-core-heap-l1-1-0.dll, api-ms-win-core-heap-obsolete-l1-1-0.dll, api-ms-win-core-interlocked-l1-1-0.dll, api-ms-win-core-io-l1-1-0.dll, api-ms-win-core-kernel32-legacy-l1-1-0.dll, api-ms-win-core-libraryloader-l1-1-0.dll, api-ms-win-core-localization-l1-2-0.dll, api-ms-win-core-memory-l1-1-0.dll, api-ms-win-core-processenvironment-l1-1-0.dll, api-ms-win-core-processthreads-l1-1-0.dll, api-ms-win-core-processthreads-l1-1-1.dll, api-ms-win-core-profile-l1-1-0.dll, api-ms-win-core-registry-l1-1-0.dll, api-ms-win-core-string-l1-1-0.dll, api-ms-win-core-string-obsolete-l1-1-0.dll, api-ms-win-core-synch-l1-1-0.dll, api-ms-win-core-synch-l1-2-0.dll, api-ms-win-core-sysinfo-l1-1-0.dll, api-ms-win-core-sysinfo-l1-2-0.dll, api-ms-win-core-threadpool-l1-2-0.dll, api-ms-win-crt-math-l1-1-0.dll, api-ms-win-crt-private-l1-1-0.dll, api-ms-win-crt-runtime-l1-1-0.dll, api-ms-win-crt-string-l1-1-0.dll, api-ms-win-crt-time-l1-1-0.dll, cryptsp.dll, rpcrt4.dll
- exports (29): D3DAssemble, D3DCompile, D3DCompile2, D3DCompileFromFile, D3DCompressShaders, D3DCreateBlob, D3DCreateFunctionLinkingGraph, D3DCreateLinker, D3DDecompressShaders, D3DDisassemble, D3DDisassemble10Effect, D3DDisassemble11Trace, D3DDisassembleRegion, D3DGetBlobPart, D3DGetDebugInfo, D3DGetInputAndOutputSignatureBlob, D3DGetInputSignatureBlob, D3DGetOutputSignatureBlob, D3DGetTraceInstructionOffsets, D3DLoadModule, D3DPreprocess, D3DReadFileToBlob, D3DReflect, D3DReflectLibrary, D3DReturnFailure1, D3DSetBlobPart, D3DStripShader, D3DWriteBlobToFile, DebugSetMute

### MTA/game_sa.dll
- size 1,107,824  dll=True  i386  version 1.6.0.24159
- imports (external): advapi32.dll, kernel32.dll, shell32.dll, user32.dll, winmm.dll
- exports (2): GetGameInterface, GetLibMtaVersion

### MTA/libEGL.dll
- size 423,280  dll=True  i386  version 2.1.26625 git hash: a96fca8d5ee2
- imports (external): kernel32.dll
- exports (115): eglAcquireExternalContextANGLE, eglBindAPI, eglBindTexImage, eglChooseConfig, eglClientWaitSync, eglClientWaitSyncKHR, eglCopyBuffers, eglCopyMetalSharedEventANGLE, eglCreateContext, eglCreateDeviceANGLE, eglCreateImage, eglCreateImageKHR, eglCreateNativeClientBufferANDROID, eglCreatePbufferFromClientBuffer, eglCreatePbufferSurface, eglCreatePixmapSurface, eglCreatePlatformPixmapSurface, eglCreatePlatformPixmapSurfaceEXT, eglCreatePlatformWindowSurface, eglCreatePlatformWindowSurfaceEXT, eglCreateStreamKHR, eglCreateStreamProducerD3DTextureANGLE, eglCreateSync, eglCreateSyncKHR, eglCreateWindowSurface, eglDebugMessageControlKHR, eglDestroyContext, eglDestroyImage, eglDestroyImageKHR, eglDestroyStreamKHR, eglDestroySurface, eglDestroySync, eglDestroySyncKHR, eglDupNativeFenceFDANDROID, eglExportVkImageANGLE, eglForceGPUSwitchANGLE, eglGetCompositorTimingANDROID, eglGetCompositorTimingSupportedANDROID, eglGetConfigAttrib, eglGetConfigs ...

### MTA/libGLESv2.dll
- size 7,127,408  dll=True  i386  version 2.1.26625 git hash: a96fca8d5ee2
- imports (external): d3d9.dll, dxgi.dll, gdi32.dll, kernel32.dll, user32.dll
- exports (1924): EGL_AcquireExternalContextANGLE, EGL_BindAPI, EGL_BindTexImage, EGL_ChooseConfig, EGL_ClientWaitSync, EGL_ClientWaitSyncKHR, EGL_CopyBuffers, EGL_CopyMetalSharedEventANGLE, EGL_CreateContext, EGL_CreateDeviceANGLE, EGL_CreateImage, EGL_CreateImageKHR, EGL_CreateNativeClientBufferANDROID, EGL_CreatePbufferFromClientBuffer, EGL_CreatePbufferSurface, EGL_CreatePixmapSurface, EGL_CreatePlatformPixmapSurface, EGL_CreatePlatformPixmapSurfaceEXT, EGL_CreatePlatformWindowSurface, EGL_CreatePlatformWindowSurfaceEXT, EGL_CreateStreamKHR, EGL_CreateStreamProducerD3DTextureANGLE, EGL_CreateSync, EGL_CreateSyncKHR, EGL_CreateWindowSurface, EGL_DebugMessageControlKHR, EGL_DestroyContext, EGL_DestroyImage, EGL_DestroyImageKHR, EGL_DestroyStreamKHR, EGL_DestroySurface, EGL_DestroySync, EGL_DestroySyncKHR, EGL_DupNativeFenceFDANDROID, EGL_ExportVkImageANGLE, EGL_ForceGPUSwitchANGLE, EGL_GetCompositorTimingANDROID, EGL_GetCompositorTimingSupportedANDROID, EGL_GetConfigAttrib, EGL_GetConfigs ...

### MTA/libcef.dll
- size 214,575,472  dll=True  i386  version 144.0.13+g9f739aa+chromium-144.0.7559.133
- loaded by: MTA/CEF/CEFLauncher_DLL.dll, MTA/cefweb.dll
- imports (in tree): chrome_elf.dll
- imports (external): advapi32.dll, api-ms-win-core-handle-l1-1-0.dll, api-ms-win-core-realtime-l1-1-1.dll, api-ms-win-core-synch-l1-2-0.dll, api-ms-win-core-winrt-l1-1-0.dll, api-ms-win-core-winrt-string-l1-1-0.dll, api-ms-win-power-base-l1-1-0.dll, api-ms-win-power-setting-l1-1-0.dll, api-ms-win-shcore-scaling-l1-1-1.dll, bcryptprimitives.dll, bthprops.cpl, cfgmgr32.dll, comctl32.dll, comdlg32.dll, credui.dll, crypt32.dll, cryptui.dll, d3d11.dll, d3d12.dll, dbghelp.dll, dcomp.dll, dhcpcsvc.dll, dwmapi.dll, dwrite.dll, dxgi.dll, esent.dll, fontsub.dll, gdi32.dll, hid.dll, imm32.dll, iphlpapi.dll, kernel32.dll, mf.dll, mfplat.dll, mfreadwrite.dll, mmdevapi.dll, ncrypt.dll, ndfapi.dll, netapi32.dll, ntdll.dll ...
- exports (245): GetHandleVerifier, IsCrashReportingEnabledImpl, IsSandboxedProcess, RelaunchChromeBrowserWithNewCommandLineIfNeeded, SetCrashKeyValueImpl, cef_add_cross_origin_whitelist_entry, cef_api_hash, cef_api_version, cef_api_version_test_create, cef_api_version_test_ref_ptr_library_child_child_create, cef_api_version_test_ref_ptr_library_child_child_v1_create, cef_api_version_test_ref_ptr_library_child_child_v1_create_with_default, cef_api_version_test_ref_ptr_library_child_child_v2_create, cef_api_version_test_ref_ptr_library_child_child_v2_create_with_default, cef_api_version_test_ref_ptr_library_child_create, cef_api_version_test_ref_ptr_library_child_create_with_default, cef_api_version_test_ref_ptr_library_create, cef_api_version_test_ref_ptr_library_create_with_default, cef_api_version_test_scoped_library_child_child_create, cef_api_version_test_scoped_library_child_child_v1_create, cef_api_version_test_scoped_library_child_child_v1_create_with_default, cef_api_version_test_scoped_library_child_child_v2_create, cef_api_version_test_scoped_library_child_child_v2_create_with_default, cef_api_version_test_scoped_library_child_create, cef_api_version_test_scoped_library_child_create_with_default, cef_api_version_test_scoped_library_create, cef_api_version_test_scoped_library_create_with_default, cef_base64_decode, cef_base64_encode, cef_basetime_now, cef_begin_tracing, cef_binary_value_create, cef_browser_host_create_browser, cef_browser_host_create_browser_sync, cef_browser_host_get_browser_by_identifier, cef_browser_view_create, cef_browser_view_get_for_browser, cef_clear_cross_origin_whitelist, cef_clear_scheme_handler_factories, cef_command_line_create ...

### MTA/libwow64.dll
- size 419,696  dll=True  x64  version 1.6.0.24159
- imports (external): advapi32.dll, kernel32.dll, ole32.dll, oleaut32.dll, shell32.dll, user32.dll, userenv.dll, winmm.dll
- exports (2): DoWinMain, GetLibMtaVersion

### MTA/loader.dll
- size 2,932,080  dll=True  i386  version 1.6.0.24159
- imports (external): advapi32.dll, crypt32.dll, d3d9.dll, dbghelp.dll, gdi32.dll, kernel32.dll, ole32.dll, oleaut32.dll, shell32.dll, shlwapi.dll, user32.dll, version.dll, winmm.dll, wintrust.dll
- exports (2): DoWinMain, GetLibMtaVersion

### MTA/mtasa.dll
- size 287,600  dll=True  i386  version 1.6.0.24159
- imports (external): advapi32.dll, kernel32.dll, shell32.dll, user32.dll, winmm.dll
- exports (5): GetLibMtaVersion, timeBeginPeriod, timeEndPeriod, timeGetDevCaps, timeGetTime

### MTA/multiplayer_sa.dll
- size 439,664  dll=True  i386  version 1.6.0.24159
- imports (external): advapi32.dll, kernel32.dll, ole32.dll, oleaut32.dll, shell32.dll, user32.dll, winmm.dll
- exports (2): GetLibMtaVersion, InitMultiplayerInterface

### MTA/netc.dll
- size 7,796,616  dll=True  i386  version 1.6.0.24159
- imports (in tree): pthread.dll
- imports (external): advapi32.dll, bcrypt.dll, crypt32.dll, iphlpapi.dll, kernel32.dll, normaliz.dll, ole32.dll, oleaut32.dll, shell32.dll, user32.dll, wininet.dll, winmm.dll, wintrust.dll, ws2_32.dll
- exports (21): C94_SealSelfMacWitnessed, CheckCompatibility, CheckService, GetLibMtaVersion, GetNetRel, GetNetRev, InitNetInterface, InitNetRev, MtaAcKillGate_IsTamperSignaled, MtaAcKillGate_SignalTamper, NtTerminateProcess, ReleaseNetInterface, SetGTADirectory, SetMTADirectory, WaitForObject

### MTA/pthread.dll
- size 135,024  dll=True  i386  version 1.6.0.24159
- loaded by: MTA/core.dll, MTA/netc.dll, server/mods/deathmatch/deathmatch.dll, server/net.dll
- imports (external): kernel32.dll
- exports (120): pthreadCancelableTimedWait, pthreadCancelableWait, pthread_attr_destroy, pthread_attr_getdetachstate, pthread_attr_getinheritsched, pthread_attr_getschedparam, pthread_attr_getschedpolicy, pthread_attr_getscope, pthread_attr_getstackaddr, pthread_attr_getstacksize, pthread_attr_init, pthread_attr_setdetachstate, pthread_attr_setinheritsched, pthread_attr_setschedparam, pthread_attr_setschedpolicy, pthread_attr_setscope, pthread_attr_setstackaddr, pthread_attr_setstacksize, pthread_barrier_destroy, pthread_barrier_init, pthread_barrier_wait, pthread_barrierattr_destroy, pthread_barrierattr_getpshared, pthread_barrierattr_init, pthread_barrierattr_setpshared, pthread_cancel, pthread_cond_broadcast, pthread_cond_destroy, pthread_cond_init, pthread_cond_signal, pthread_cond_timedwait, pthread_cond_wait, pthread_condattr_destroy, pthread_condattr_getpshared, pthread_condattr_init, pthread_condattr_setpshared, pthread_create, pthread_delay_np, pthread_detach, pthread_equal ...

### MTA/tags.dll
- size 41,336  dll=True  i386  version 19
- loaded by: mods/deathmatch/client.dll
- imports (in tree): bass.dll
- imports (external): kernel32.dll, msvcp60.dll, msvcrt.dll
- exports (5): TAGS_GetLastErrorDesc, TAGS_GetVersion, TAGS_Read, TAGS_ReadEx, TAGS_SetUTF8

### MTA/vk_swiftshader.dll
- size 4,874,608  dll=True  i386  version 5.0.0
- imports (external): gdi32.dll, kernel32.dll, user32.dll
- exports (239): vkAcquireNextImage2KHR, vkAcquireNextImageKHR, vkAllocateCommandBuffers, vkAllocateDescriptorSets, vkAllocateMemory, vkBeginCommandBuffer, vkBindBufferMemory, vkBindBufferMemory2, vkBindImageMemory, vkBindImageMemory2, vkCmdBeginQuery, vkCmdBeginRenderPass, vkCmdBeginRenderPass2, vkCmdBeginRendering, vkCmdBindDescriptorSets, vkCmdBindIndexBuffer, vkCmdBindPipeline, vkCmdBindVertexBuffers, vkCmdBindVertexBuffers2, vkCmdBlitImage, vkCmdBlitImage2, vkCmdClearAttachments, vkCmdClearColorImage, vkCmdClearDepthStencilImage, vkCmdCopyBuffer, vkCmdCopyBuffer2, vkCmdCopyBufferToImage, vkCmdCopyBufferToImage2, vkCmdCopyImage, vkCmdCopyImage2, vkCmdCopyImageToBuffer, vkCmdCopyImageToBuffer2, vkCmdCopyQueryPoolResults, vkCmdDispatch, vkCmdDispatchBase, vkCmdDispatchIndirect, vkCmdDraw, vkCmdDrawIndexed, vkCmdDrawIndexedIndirect, vkCmdDrawIndexedIndirectCount ...

### MTA/vulkan-1.dll
- size 844,656  dll=True  i386  version Vulkan Loader
- imports (external): advapi32.dll, cfgmgr32.dll, kernel32.dll
- exports (265): vkAcquireNextImage2KHR, vkAcquireNextImageKHR, vkAllocateCommandBuffers, vkAllocateDescriptorSets, vkAllocateMemory, vkBeginCommandBuffer, vkBindBufferMemory, vkBindBufferMemory2, vkBindImageMemory, vkBindImageMemory2, vkCmdBeginQuery, vkCmdBeginRenderPass, vkCmdBeginRenderPass2, vkCmdBeginRendering, vkCmdBindDescriptorSets, vkCmdBindDescriptorSets2, vkCmdBindIndexBuffer, vkCmdBindIndexBuffer2, vkCmdBindPipeline, vkCmdBindVertexBuffers, vkCmdBindVertexBuffers2, vkCmdBlitImage, vkCmdBlitImage2, vkCmdClearAttachments, vkCmdClearColorImage, vkCmdClearDepthStencilImage, vkCmdCopyBuffer, vkCmdCopyBuffer2, vkCmdCopyBufferToImage, vkCmdCopyBufferToImage2, vkCmdCopyImage, vkCmdCopyImage2, vkCmdCopyImageToBuffer, vkCmdCopyImageToBuffer2, vkCmdCopyQueryPoolResults, vkCmdDispatch, vkCmdDispatchBase, vkCmdDispatchIndirect, vkCmdDraw, vkCmdDrawIndexed ...

### MTA/wow64_helper.exe
- size 285,552  dll=False  x64  version 1.24139.0.0
- imports (external): advapi32.dll, kernel32.dll, shell32.dll, winmm.dll
- exports (1): GetLibMtaVersion

### MTA/xinput1_3.dll
- size 46,512  dll=True  i386  version 9.29
- loaded by: MTA/core.dll
- imports (external): advapi32.dll, kernel32.dll, msvcrt.dll, setupapi.dll
- exports (12): DllMain, XInputEnable, XInputGetBatteryInformation, XInputGetCapabilities, XInputGetDSoundAudioDeviceGuids, XInputGetKeystroke, XInputGetState, XInputSetState

### MTA/xinput1_3_mta.dll
- size 46,512  dll=True  i386  version 9.29
- imports (external): advapi32.dll, kernel32.dll, msvcrt.dll, setupapi.dll
- exports (12): DllMain, XInputEnable, XInputGetBatteryInformation, XInputGetCapabilities, XInputGetDSoundAudioDeviceGuids, XInputGetKeystroke, XInputGetState, XInputSetState

### MTA/xmll.dll
- size 341,872  dll=True  i386  version 1.6.0.24159
- imports (external): kernel32.dll, winmm.dll
- exports (3): GetLibMtaVersion, InitXMLInterface, ReleaseXMLInterface

### Multi Theft Auto.exe
- size 685,936  dll=False  i386  version 1.24139.0.0
- imports (external): advapi32.dll, kernel32.dll, ole32.dll, shell32.dll, user32.dll, winmm.dll
- exports (1): GetLibMtaVersion

### Uninstall.exe
- size 476,993  dll=False  i386  version 1.6.0.24159
- imports (external): advapi32.dll, comctl32.dll, gdi32.dll, kernel32.dll, ole32.dll, shell32.dll, user32.dll

### mods/deathmatch/client.dll
- size 5,194,608  dll=True  i386  version 1.6.0.24159
- imports (in tree): bass.dll, bass_fx.dll, bassmix.dll, pcre3.dll, tags.dll
- imports (external): advapi32.dll, kernel32.dll, ole32.dll, oleaut32.dll, shell32.dll, user32.dll, winmm.dll
- exports (326): ??0Bitmap@lunasvg@@QAE@$$QAV01@@Z, ??0Bitmap@lunasvg@@QAE@ABV01@@Z, ??0Bitmap@lunasvg@@QAE@HH@Z, ??0Bitmap@lunasvg@@QAE@PAEHHH@Z, ??0Bitmap@lunasvg@@QAE@PAUplutovg_surface@@@Z, ??0Bitmap@lunasvg@@QAE@XZ, ??0Box@lunasvg@@QAE@ABVRect@1@@Z, ??0Box@lunasvg@@QAE@MMMM@Z, ??0Box@lunasvg@@QAE@XZ, ??0Document@lunasvg@@AAE@XZ, ??0Document@lunasvg@@QAE@$$QAV01@@Z, ??0Element@lunasvg@@AAE@PAVSVGElement@1@@Z, ??0Element@lunasvg@@QAE@XZ, ??0Matrix@lunasvg@@QAE@ABUplutovg_matrix@@@Z, ??0Matrix@lunasvg@@QAE@ABVTransform@1@@Z, ??0Matrix@lunasvg@@QAE@MMMMMM@Z, ??0Matrix@lunasvg@@QAE@XZ, ??0Node@lunasvg@@IAE@PAVSVGNode@1@@Z, ??0Node@lunasvg@@QAE@XZ, ??0TextNode@lunasvg@@AAE@PAVSVGTextNode@1@@Z, ??0TextNode@lunasvg@@QAE@XZ, ??1Bitmap@lunasvg@@QAE@XZ, ??1Document@lunasvg@@QAE@XZ, ??4Bitmap@lunasvg@@QAEAAV01@$$QAV01@@Z, ??4Bitmap@lunasvg@@QAEAAV01@ABV01@@Z, ??4Box@lunasvg@@QAEAAV01@$$QAV01@@Z, ??4Box@lunasvg@@QAEAAV01@ABV01@@Z, ??4Document@lunasvg@@QAEAAV01@$$QAV01@@Z, ??4Element@lunasvg@@QAEAAV01@$$QAV01@@Z, ??4Element@lunasvg@@QAEAAV01@ABV01@@Z, ??4Matrix@lunasvg@@QAEAAV01@$$QAV01@@Z, ??4Matrix@lunasvg@@QAEAAV01@ABV01@@Z, ??4Node@lunasvg@@QAEAAV01@$$QAV01@@Z, ??4Node@lunasvg@@QAEAAV01@ABV01@@Z, ??4TextNode@lunasvg@@QAEAAV01@$$QAV01@@Z, ??4TextNode@lunasvg@@QAEAAV01@ABV01@@Z, ??8Node@lunasvg@@QBE_NABV01@@Z, ??9Node@lunasvg@@QBE_NABV01@@Z, ??BNode@lunasvg@@QBE_NXZ, ??DMatrix@lunasvg@@QBE?AV01@ABV01@@Z ...

### mods/deathmatch/pcre3.dll
- size 336,752  dll=True  i386  version 1.6.0.24159
- loaded by: mods/deathmatch/client.dll, server/mods/deathmatch/deathmatch.dll
- imports (external): kernel32.dll
- exports (214): ??0Arg@pcrecpp@@QAE@PAD@Z, ??0Arg@pcrecpp@@QAE@PADP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAE@Z, ??0Arg@pcrecpp@@QAE@PAEP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAF@Z, ??0Arg@pcrecpp@@QAE@PAFP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAG@Z, ??0Arg@pcrecpp@@QAE@PAGP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAH@Z, ??0Arg@pcrecpp@@QAE@PAHP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAI@Z, ??0Arg@pcrecpp@@QAE@PAIP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAJ@Z, ??0Arg@pcrecpp@@QAE@PAJP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAK@Z, ??0Arg@pcrecpp@@QAE@PAKP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAM@Z, ??0Arg@pcrecpp@@QAE@PAMP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAN@Z, ??0Arg@pcrecpp@@QAE@PANP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@@Z, ??0Arg@pcrecpp@@QAE@PAV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@P6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAVStringPiece@1@@Z, ??0Arg@pcrecpp@@QAE@PAVStringPiece@1@P6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAX@Z, ??0Arg@pcrecpp@@QAE@PA_J@Z, ??0Arg@pcrecpp@@QAE@PA_JP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PA_K@Z, ??0Arg@pcrecpp@@QAE@PA_KP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@XZ, ??0RE@pcrecpp@@QAE@ABV01@@Z, ??0RE@pcrecpp@@QAE@ABV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@@Z, ??0RE@pcrecpp@@QAE@ABV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@ABVRE_Options@1@@Z, ??0RE@pcrecpp@@QAE@PBD@Z, ??0RE@pcrecpp@@QAE@PBDABVRE_Options@1@@Z, ??0RE@pcrecpp@@QAE@PBE@Z, ??0RE@pcrecpp@@QAE@PBEABVRE_Options@1@@Z, ??0RE_Options@pcrecpp@@QAE@H@Z, ??0RE_Options@pcrecpp@@QAE@XZ, ??0Scanner@pcrecpp@@QAE@ABV01@@Z ...

### server/MTA Server.exe
- size 344,432  dll=False  i386  version 1.24139.0.0
- imports (external): kernel32.dll, shlwapi.dll, winmm.dll
- exports (1): GetLibMtaVersion

### server/core.dll
- size 319,344  dll=True  i386  version 1.6.0.24159
- imports (external): gdi32.dll, kernel32.dll, shell32.dll, winmm.dll
- exports (3): GetLibMtaVersion, Run, SendServerCommand

### server/mods/deathmatch/dbconmy.dll
- size 211,312  dll=True  i386  version 1.6.0.24159
- imports (in tree): libmysql.dll
- imports (external): kernel32.dll, winmm.dll
- exports (2): GetLibMtaVersion, NewDatabaseConnectionMySql

### server/mods/deathmatch/deathmatch.dll
- size 5,081,968  dll=True  i386  version 1.6.0.24159
- imports (in tree): lua5.1.dll, pcre3.dll, pthread.dll
- imports (external): advapi32.dll, kernel32.dll, user32.dll, winmm.dll, ws2_32.dll
- exports (3): GetLibMtaVersion, InitServer, ReleaseServer

### server/mods/deathmatch/libcrypto-3.dll
- size 4,771,704  dll=True  i386  version 3.4.2
- loaded by: server/mods/deathmatch/libmysql.dll, server/mods/deathmatch/libssl-3.dll
- imports (external): advapi32.dll, crypt32.dll, kernel32.dll, user32.dll, ws2_32.dll
- exports (5682): ACCESS_DESCRIPTION_free, ACCESS_DESCRIPTION_it, ACCESS_DESCRIPTION_new, ADMISSIONS_free, ADMISSIONS_get0_admissionAuthority, ADMISSIONS_get0_namingAuthority, ADMISSIONS_get0_professionInfos, ADMISSIONS_it, ADMISSIONS_new, ADMISSIONS_set0_admissionAuthority, ADMISSIONS_set0_namingAuthority, ADMISSIONS_set0_professionInfos, ADMISSION_SYNTAX_free, ADMISSION_SYNTAX_get0_admissionAuthority, ADMISSION_SYNTAX_get0_contentsOfAdmissions, ADMISSION_SYNTAX_it, ADMISSION_SYNTAX_new, ADMISSION_SYNTAX_set0_admissionAuthority, ADMISSION_SYNTAX_set0_contentsOfAdmissions, AES_bi_ige_encrypt, AES_cbc_encrypt, AES_cfb128_encrypt, AES_cfb1_encrypt, AES_cfb8_encrypt, AES_decrypt, AES_ecb_encrypt, AES_encrypt, AES_ige_encrypt, AES_ofb128_encrypt, AES_options, AES_set_decrypt_key, AES_set_encrypt_key, AES_unwrap_key, AES_wrap_key, ASIdOrRange_free, ASIdOrRange_it, ASIdOrRange_new, ASIdentifierChoice_free, ASIdentifierChoice_it, ASIdentifierChoice_new ...

### server/mods/deathmatch/libmysql.dll
- size 7,504,248  dll=True  i386  version 8.4.6.0
- loaded by: server/mods/deathmatch/dbconmy.dll
- imports (in tree): libcrypto-3.dll, libssl-3.dll
- imports (external): advapi32.dll, dnsapi.dll, kernel32.dll, secur32.dll, ws2_32.dll
- exports (137): get_tty_password, handle_options, my_load_defaults, my_make_scrambled_password, mysql_affected_rows, mysql_autocommit, mysql_bind_param, mysql_binlog_close, mysql_binlog_fetch, mysql_binlog_open, mysql_change_user, mysql_character_set_name, mysql_client_find_plugin, mysql_client_register_plugin, mysql_close, mysql_commit, mysql_data_seek, mysql_debug, mysql_dump_debug_info, mysql_eof, mysql_errno, mysql_error, mysql_escape_string, mysql_fetch_field, mysql_fetch_field_direct, mysql_fetch_fields, mysql_fetch_lengths, mysql_fetch_row, mysql_fetch_row_nonblocking, mysql_field_count, mysql_field_seek, mysql_field_tell, mysql_free_result, mysql_free_result_nonblocking, mysql_free_ssl_session_data, mysql_get_character_set_info, mysql_get_client_info, mysql_get_client_version, mysql_get_connect_nonblocking_stage, mysql_get_host_info ...

### server/mods/deathmatch/libssl-3.dll
- size 1,528,696  dll=True  i386  version 3.4.2
- loaded by: server/mods/deathmatch/libmysql.dll
- imports (in tree): libcrypto-3.dll
- imports (external): kernel32.dll, ws2_32.dll
- exports (584): BIO_f_ssl, BIO_new_buffer_ssl_connect, BIO_new_ssl, BIO_new_ssl_connect, BIO_ssl_copy_session_id, BIO_ssl_shutdown, DTLS_client_method, DTLS_get_data_mtu, DTLS_method, DTLS_server_method, DTLS_set_timer_cb, DTLSv1_2_client_method, DTLSv1_2_method, DTLSv1_2_server_method, DTLSv1_client_method, DTLSv1_listen, DTLSv1_method, DTLSv1_server_method, ERR_load_SSL_strings, OPENSSL_cipher_name, OPENSSL_init_ssl, OSSL_QUIC_client_method, OSSL_QUIC_client_thread_method, OSSL_default_cipher_list, OSSL_default_ciphersuites, PEM_read_SSL_SESSION, PEM_read_bio_SSL_SESSION, PEM_write_SSL_SESSION, PEM_write_bio_SSL_SESSION, SRP_Calc_A_param, SSL_CIPHER_description, SSL_CIPHER_find, SSL_CIPHER_get_auth_nid, SSL_CIPHER_get_bits, SSL_CIPHER_get_cipher_nid, SSL_CIPHER_get_digest_nid, SSL_CIPHER_get_handshake_digest, SSL_CIPHER_get_id, SSL_CIPHER_get_kx_nid, SSL_CIPHER_get_name ...

### server/mods/deathmatch/lua5.1.dll
- size 443,248  dll=True  i386  version 1.6.0.24159
- loaded by: server/mods/deathmatch/deathmatch.dll
- imports (external): kernel32.dll
- exports (135): luaL_addlstring, luaL_addstring, luaL_addvalue, luaL_argerror, luaL_buffinit, luaL_callmeta, luaL_checkany, luaL_checkinteger, luaL_checklstring, luaL_checknumber, luaL_checkoption, luaL_checkstack, luaL_checktype, luaL_checkudata, luaL_error, luaL_findtable, luaL_getmetafield, luaL_gsub, luaL_loadbuffer, luaL_loadfile, luaL_loadstring, luaL_newmetatable, luaL_newstate, luaL_openlib, luaL_openlibs, luaL_optinteger, luaL_optlstring, luaL_optnumber, luaL_prepbuffer, luaL_pushresult, luaL_ref, luaL_register, luaL_typerror, luaL_unref, luaL_where, luaS_hash, lua_addtotalbytes, lua_atpanic, lua_call, lua_checkstack ...

### server/mods/deathmatch/pcre3.dll
- size 336,752  dll=True  i386  version 1.6.0.24159
- loaded by: mods/deathmatch/client.dll, server/mods/deathmatch/deathmatch.dll
- imports (external): kernel32.dll
- exports (214): ??0Arg@pcrecpp@@QAE@PAD@Z, ??0Arg@pcrecpp@@QAE@PADP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAE@Z, ??0Arg@pcrecpp@@QAE@PAEP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAF@Z, ??0Arg@pcrecpp@@QAE@PAFP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAG@Z, ??0Arg@pcrecpp@@QAE@PAGP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAH@Z, ??0Arg@pcrecpp@@QAE@PAHP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAI@Z, ??0Arg@pcrecpp@@QAE@PAIP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAJ@Z, ??0Arg@pcrecpp@@QAE@PAJP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAK@Z, ??0Arg@pcrecpp@@QAE@PAKP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAM@Z, ??0Arg@pcrecpp@@QAE@PAMP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAN@Z, ??0Arg@pcrecpp@@QAE@PANP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@@Z, ??0Arg@pcrecpp@@QAE@PAV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@P6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAVStringPiece@1@@Z, ??0Arg@pcrecpp@@QAE@PAVStringPiece@1@P6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PAX@Z, ??0Arg@pcrecpp@@QAE@PA_J@Z, ??0Arg@pcrecpp@@QAE@PA_JP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@PA_K@Z, ??0Arg@pcrecpp@@QAE@PA_KP6A_NPBDHPAX@Z@Z, ??0Arg@pcrecpp@@QAE@XZ, ??0RE@pcrecpp@@QAE@ABV01@@Z, ??0RE@pcrecpp@@QAE@ABV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@@Z, ??0RE@pcrecpp@@QAE@ABV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@ABVRE_Options@1@@Z, ??0RE@pcrecpp@@QAE@PBD@Z, ??0RE@pcrecpp@@QAE@PBDABVRE_Options@1@@Z, ??0RE@pcrecpp@@QAE@PBE@Z, ??0RE@pcrecpp@@QAE@PBEABVRE_Options@1@@Z, ??0RE_Options@pcrecpp@@QAE@H@Z, ??0RE_Options@pcrecpp@@QAE@XZ, ??0Scanner@pcrecpp@@QAE@ABV01@@Z ...

### server/net.dll
- size 2,106,736  dll=True  i386  version 1.6.0.24159
- imports (in tree): pthread.dll
- imports (external): advapi32.dll, bcrypt.dll, crypt32.dll, kernel32.dll, normaliz.dll, winmm.dll, ws2_32.dll
- exports (5): CheckCompatibility, GetLibMtaVersion, InitNetServerInterface, NetServer_NotifyHqReachable, ReleaseNetServerInterface

### server/pthread.dll
- size 135,024  dll=True  i386  version 1.6.0.24159
- loaded by: MTA/core.dll, MTA/netc.dll, server/mods/deathmatch/deathmatch.dll, server/net.dll
- imports (external): kernel32.dll
- exports (120): pthreadCancelableTimedWait, pthreadCancelableWait, pthread_attr_destroy, pthread_attr_getdetachstate, pthread_attr_getinheritsched, pthread_attr_getschedparam, pthread_attr_getschedpolicy, pthread_attr_getscope, pthread_attr_getstackaddr, pthread_attr_getstacksize, pthread_attr_init, pthread_attr_setdetachstate, pthread_attr_setinheritsched, pthread_attr_setschedparam, pthread_attr_setschedpolicy, pthread_attr_setscope, pthread_attr_setstackaddr, pthread_attr_setstacksize, pthread_barrier_destroy, pthread_barrier_init, pthread_barrier_wait, pthread_barrierattr_destroy, pthread_barrierattr_getpshared, pthread_barrierattr_init, pthread_barrierattr_setpshared, pthread_cancel, pthread_cond_broadcast, pthread_cond_destroy, pthread_cond_init, pthread_cond_signal, pthread_cond_timedwait, pthread_cond_wait, pthread_condattr_destroy, pthread_condattr_getpshared, pthread_condattr_init, pthread_condattr_setpshared, pthread_create, pthread_delay_np, pthread_detach, pthread_equal ...

### server/xmll.dll
- size 341,872  dll=True  i386  version 1.6.0.24159
- imports (external): kernel32.dll, winmm.dll
- exports (3): GetLibMtaVersion, InitXMLInterface, ReleaseXMLInterface

