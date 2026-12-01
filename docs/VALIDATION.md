# Local validation

Prepared 1 December 2026. Python 3.12; installed versions: {"numpy": "2.3.5", "scipy": "1.17.1", "pandas": "2.2.3"}.

Five existing unit tests passed: noiseless circuit recovery, analytical RC step response, EIS CSV/sign handling, resistor-only fit, and voltage metrics/invalid time. The existing socket-free smoke check passed both EIS and time API handlers. Synthetic relative EIS RMSE was approximately 0.258%; pulse RMSE was approximately 1.003 mV. These are generated-data checks, not evidence of field accuracy.

No graphical browser interaction has been checked in this preparation.

A live HTTP check was attempted but this environment rejected binding a loopback socket (Operation not permitted). Live HTTP and browser behavior therefore remain unverified. The numerical and direct-handler checks above do not require sockets.
