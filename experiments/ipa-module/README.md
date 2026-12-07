# RuslanGram IPA module — experimental

Separate proof of concept; this is not the production Telegram 13.5 build.

Goal: compile a small independent iOS arm64 library and test loading it into an authorized, already built, unencrypted test IPA using Feather. No full Telegram build should be necessary for this experiment.

## Stage 1
- Build RuslanGramProbe.dylib with Apple's iPhoneOS SDK.
- Verify architecture, deployment target and exported probe API.
- Load only into our own test IPA via Feather, using the normal signing process.
- Confirm the library loads via the `[RuslanGramProbe]` diagnostic message; the probe reports only public bundle metadata, not messages, credentials, or account data.

## Build
On a macOS machine with Xcode:
```sh
bash experiments/ipa-module/build.sh
```
Output: `experiments/ipa-module/out/RuslanGramProbe.dylib`.

Feather documents dylib support: https://feather.claration.dev/

## Limitations
The App Store IPA is not a suitable input merely because it was downloaded; it may be encrypted and signing/provisioning and licensing constraints apply. This experiment neither decrypts protected binaries nor modifies entitlements. Runtime compatibility with Telegram and Feather must be established on a permitted test IPA and actual device before adding features. Existing Swift source patches are not automatically portable into a library.

The production standard branch, Codemagic workflow, and Telegram 13.5 integration candidate remain untouched.
