# The Real Tours and Travels – iPhone and iPad app
Loads the live website (branch `main`) and adds native features: trip reminders, offline screen, printing/saving PDFs,
Home Screen quick actions, pull to refresh. Website changes appear in the app without an app update.

- Project file is generated from `project.yml` with XcodeGen. Every push to this branch builds and runs the app in an iPhone simulator.
- Keep `MARKETING_VERSION` the same as `versionName` on the `android-app` branch.
- Google sign-in is hidden here: Google blocks it inside app web views. Email login works.
- This repository is public: never commit certificates, keys or profiles.

Before App Store submission: Apple Developer membership and signing, account deletion decision (guideline 5.1.1(v)), final screenshots.
