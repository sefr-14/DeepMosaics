# Windows runtime isolation

Use a disposable guest and a standard user for inference. A virtual environment separates packages. A guest boundary, access permissions and disabled networking protect host data from native decoders and tooling. These procedures assume the necessary Windows features are already available. Feature enablement and administrator changes require separate owner approval.

| Option | Procedure and constraints |
|---|---|
| Hyper-V | Prefer a dedicated Windows 11 guest when standard-user acceptance and repeatable offline runs are required. Use a clean guest with a local standard account and synthetic data. Keep Enhanced Session drive and clipboard redirection disabled. Do not attach unrelated host volumes. Provision runtime dependencies while connected to approved repositories, take a guest checkpoint if appropriate, then disconnect the virtual network adapter before runtime. Use a dedicated guest-local input, output and scratch directory. Export reports or approved results via a separately controlled transfer. Hyper-V availability depends on Windows edition, hardware and organizational policy. |
| Windows Sandbox | Use a custom WSB profile with networking and clipboard redirection disabled. Map at most a dedicated read-only host staging folder and copy reviewed inputs, source and cached prerequisites into guest-local storage. Use guest-local output. A dedicated writable export folder is optional and gives the guest write access to that folder. Keep writable host mappings empty of existing data. Do not map personal folders or credential stores. The default sandbox account may have administrative privileges. Use a Hyper-V standard-user guest to verify the no-admin acceptance requirement. |

For a Sandbox profile, begin with the following and substitute a dedicated staging folder containing only reviewed material. The example leaves output in the disposable guest. Save only authorized outputs through a controlled export route.

```xml
<Configuration>
  <Networking>Disable</Networking>
  <ClipboardRedirection>Disable</ClipboardRedirection>
  <PrinterRedirection>Disable</PrinterRedirection>
  <AudioInput>Disable</AudioInput>
  <VideoInput>Disable</VideoInput>
  <MappedFolders>
    <MappedFolder>
      <HostFolder>C:\DeepMosaics-Staging</HostFolder>
      <SandboxFolder>C:\Staging</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
  </MappedFolders>
</Configuration>
```

Stage trusted tool installers, source and the uv cache separately from runtime. Keep personal accounts, tokens, mounted documents, host package credentials and shared tool directories out of the guest. Run the online dependency audit on the connected staging system. Run acceptance in Runtime mode after egress is disabled. There are no automatic firewall, Sandbox, or Hyper-V changes in this project. [Microsoft Windows Sandbox configuration](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file) · [Microsoft Hyper-V guidance](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/hyper-v-overview)
