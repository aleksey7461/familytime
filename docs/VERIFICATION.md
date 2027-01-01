# Release verification

## Version 1.2.0

All 26 tests passed on Linux with Python 3.14.4 and aiohttp 3.14.4. Simulated sessions covered an upgraded client with no saved idle setting, ten minutes without input, a delayed sample crossing midnight, sleep, locking and the optional idle pause. API tests covered existing rules, multiple lists of each type, switching, editing, validation, deletion and the policy delivered to the agent.

A headless Firefox check against a temporary dashboard exercised creating, activating, renaming and deleting lists and saving the idle setting. The rebuilt Windows ZIP passed an integrity check. Windows service behavior still needs the [Windows acceptance checks](WINDOWS.md).

## Version 1.1.0

Version 1.1.0 was exercised on Linux using Python 3.12.14 and aiohttp 3.14.4.

| Check | Result |
|---|---|
| Automated suite | 23 tests passed. Run `python -m unittest discover -s tests -v` from the project root. |
| Real HTTP integration | Paired the production agent transport with the production API on a local HTTP socket, stopped the listener, recorded offline usage, restarted the listener and synchronized the retained total. An existing agent configuration was successfully migrated to the HTTP transport. |
| Accounting and enforcement decisions | Simulated Windows session states exercised warnings, lock/sleep exclusion, budget exhaustion, persisted account gating, recovery, policy changes and proxy failure. Separate tests covered weekday changes, daily adjustments, midnight and DST. |
| Filtering | Real TCP proxy connections to a test upstream exercised allowed CONNECT traffic, live tunnel revocation, expired exceptions and denial. Other tests cover hostname boundaries, private LAN handling, loopback denial and ambiguous HTTP framing. |
| Dashboard/API | Login/logout, CSRF/origin checks, token separation, single-use enrollment, multiple devices, stale-edit conflict, usage retries, daily/weekly aggregation, exception management and deletion were exercised against the API. Dashboard JavaScript passed a syntax check. A simulated DOM smoke test rendered all four views, applied a time adjustment and opened pairing. |
| Packaging | Shell syntax and Python compilation checked. Parsed the Compose YAML and compiled its healthcheck command. Generated and inspected a Windows client ZIP from a temporary setup. The final source archive was extracted and the automated suite rerun. |

### Boundaries of the 1.1.0 verification

A Windows VM, PowerShell runtime, Docker daemon and graphical browser were unavailable in the build environment. Windows installation and C# compilation, actual WTS/account behavior, browser enterprise policy adoption, live firewall traffic attribution, browser visual layout, and a real Docker image build/start remain unverified here. Local HTTP and service logic were exercised outside Docker. Follow the Windows acceptance procedure before using the system for enforcement on the real PC.
