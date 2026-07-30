# Motor electrical signature workflow

The executed Vicena Compute cases use ngspice 45.2 and a generic three-phase RL winding equivalent at 230 V phase peak and 50 Hz. Nominal per-phase parameters are 2 ohm and 20 mH. The modeled electrical fault increases phase-A resistance to 3 ohm. The higher-load case reduces effective impedance to 1.6 ohm and 16 mH.

This abstraction produces voltage and current signatures for analytics integration. It does not model bearing-fault physics, electromagnetic finite elements, torque ripple, inverter switching, saturation, or validated motor thermal behavior.
