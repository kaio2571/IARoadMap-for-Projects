# Browser Extension — Native Messaging Spike

Status: experimental Firefox vertical slice; not a production integration.

## What this proves

The Firefox extension popup can ask the background script to open a Native Messaging port to the local host and request the single read-only operation `project.status`.

The host:
- accepts only the configured Firefox add-on ID;
- reads the project root from local configuration, never from request arguments;
- returns only the root display name, Git HEAD, tracked-file dirty state and a provisional snapshot identifier;
- rejects unknown operations and malformed envelopes;
- does not expose file reads, writes, shell commands or arbitrary execution.

This is a browser-extension ↔ local-process transport spike. It does **not** yet connect ChatGPT's page/DOM to the extension, and it does not make ChatGPT web a native tool caller.

## Firefox development setup (Linux)

From the repository checkout:

```bash
python3 experiments/prototypes/install_firefox_native_host.py \
  --project-root "/absolute/path/to/a/project" \
  --extension-id "browser-repository-bridge@kaio.dev"
```

The installer:
- makes the Python host executable;
- writes the Firefox Native Messaging manifest under `~/.mozilla/native-messaging-hosts/`;
- writes the local config under `$XDG_CONFIG_HOME/browser-repository-bridge/config.json` (or `~/.config`);
- restricts the config file to mode `0600`.

Then:
1. Open `about:debugging#/runtime/this-firefox`.
2. Select **Load Temporary Add-on…**.
3. Select `experiments/browser-extension/firefox/manifest.json`.
4. Restart Firefox if it was already running when the native host manifest was installed.
5. Open the extension popup and select **Consultar projeto local**.

The extension ID in the manifest is fixed to `browser-repository-bridge@kaio.dev`; the installer must use the same ID. Do not expose the native host manifest to other add-on IDs.

## Expected result

The popup should display:
- configured project directory name (not its absolute path);
- Git HEAD, when the configured directory is a Git repository;
- tracked-file dirty state, or `unknown` if Git status could not be read;
- a provisional snapshot identifier.

## Important limitations

- Firefox only. Chromium/Chrome needs a distinct native host manifest using `allowed_origins` and a browser-specific registration path.
- The host's current `project.status` request is a transport-spike envelope, not the complete `bridge-protocol-v0` envelope. It does not yet include session ID, nonce, capability token or replay protection.
- The snapshot identifier is provisional: it hashes Git HEAD and a coarse dirty-state value. It is not an immutable filesystem manifest and must not be used to authorize later reads.
- Untracked files are currently excluded from the Git dirty-state query.
- No `repo.manifest`, `repo.read`, `repo.read_range` or `repo.search` yet.
- No DOM adapter or automatic injection into ChatGPT or any other AI web interface.
- No security certification or sandbox claim. The host is a read-only prototype and runs with the user's account permissions.

## Next engineering gates

1. Execute a real Firefox handshake on a Linux host and record browser/OS versions.
2. Add protocol session, nonce, capability and replay protections before expanding operations.
3. Implement a deterministic, complete read-only manifest with explicit exclusions and file hashes.
4. Implement safe file/range reads with symlink, hardlink, mount-point and concurrent-change tests.
5. Add Chromium host manifest and verify cross-browser parity.
6. Only then investigate platform-specific AI page adapters and delivery channels.
