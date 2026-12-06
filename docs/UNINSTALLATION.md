# Windows uninstallation and rollback

Close the application and keep the checkout on a private local drive. Run the preview from the repository root.

```powershell
pwsh -NoProfile -File scripts/uninstall-windows.ps1
```

To request deletion and answer the interactive confirmation prompt, run

```powershell
pwsh -NoProfile -File scripts/uninstall-windows.ps1 -RemoveProjectEnvironment -Confirm
```

The script accepts only the fixed project environment root with the expected marker and layout, checks its tree for links or reparse points, and refuses unexpected root entries. Preserve inputs, reports and outputs outside that root. The script leaves the checkout, acceptance reports, prior manually created environments, package cache, and all shared system tools in place. The environment is disposable. Use installation with the same lock and reviewed tools to recreate it.

If validation fails or a removal is interrupted, stop running the application. Inspect the named environment directory from the trusted account. Move any independently verified personal files out of it before attempting further cleanup. Preserve the marker and inspect the tree again. For rollback of source changes, use a clean checkout of the baseline revision `e5885ac3e3013638682de9ae003b59012e266000` and keep outputs and media outside the checkout. Only delete an isolated VM or Sandbox instance after authorized outputs have been exported.
