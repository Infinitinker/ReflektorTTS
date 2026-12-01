<!-- shared-start [public]: the text up to shared-end is the same in every project; change it only where all projects change together. -->
# Security
<!-- shared-end -->

ReflektorTTS loads code into running apps, reads their memory, downloads voices and translation models, and serves a local API, so security problems in it matter. Thank you for reporting them.

<!-- shared-start [github, public]: the text up to shared-end is the same in every project; change it only where all projects change together. -->
## Reporting a vulnerability

Please do not open a public issue. Report it privately through GitHub instead: open the repository’s **Security** tab and choose **Report a vulnerability**. Describe what is affected, how to reproduce it, and what an attacker could do with it.
<!-- shared-end -->

## What is in scope

- The local API on `127.0.0.1:47821` (47822 and 47823 for runs from source and the end-to-end test), including what a web page or another program on the same computer can make it do.
- The overlay DLL and the injector that loads it into apps.
- Downloads: lists, archives and the files they install.
- Profiles, which other users share: anything a crafted profile can make ReflektorTTS do.

<!-- shared-start [public]: the text up to shared-end is the same in every project; change it only where all projects change together. -->
## Supported versions

Only the latest release is supported: fixes go into the `main` branch and the next release. Before the first release, fixes go into `main`.
<!-- shared-end -->
