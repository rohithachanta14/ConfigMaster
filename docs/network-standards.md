# Network Standards

ConfigMaster enforces the following network configuration standards across all Linux-based network infrastructure. These standards reduce configuration drift, improve security posture, and enable automated validation.

## Hostname Convention

All devices must follow the pattern: `{role}-{function}-{number}`

| Component | Description | Examples |
|-----------|-------------|----------|
| role | 2–4 letter device role | `sw`, `rtr`, `fw` |
| function | Descriptive function | `core`, `dist`, `edge`, `dmz` |
| number | Two-digit identifier | `01`, `02` |

**Valid:** `sw-core-01`, `rtr-edge-02`, `fw-dmz-01`  
**Invalid:** `switch1`, `CoreSwitch01`, `sw_core_1`

## VLAN Standards

| Rule | Requirement |
|------|-------------|
| Naming | Lowercase alphanumeric with hyphens/underscores, 2–32 chars |
| Management VLAN | VLAN 100 reserved for out-of-band management |
| Minimum VLANs | Switches must define at least 2 user VLANs |

## Security Baseline

All devices must comply with these security requirements:

### SSH Hardening
- Protocol version 2 only
- Root login disabled
- Password authentication disabled (key-based only)
- Maximum 3 authentication attempts

### Prohibited Services
The following services must be explicitly disabled:
- Telnet
- FTP
- HTTP (unencrypted web management)

### SNMP
- SNMPv3 with authentication required
- Default community strings (`public`, `private`) must be removed

### Logging
- Remote syslog to `10.10.0.50`
- Log level: informational minimum
- Firewalls must log dropped packets

## Device-Type Requirements

### Switches
- Spanning Tree: `rapid-pvst` or `mst` only
- Port security enabled on access ports
- Minimum 2 VLANs configured

### Routers
- BGP ASN defined
- Minimum 2 interfaces configured
- OSPF area assignment required

### Firewalls
- Minimum 3 security zones (trust, dmz, untrust)
- Explicit allow policies only (default deny)
- All dropped traffic logged

## NTP

All devices synchronize to:
- `0.pool.ntp.org`
- `1.pool.ntp.org`

## Compliance Validation

Standards are encoded in `config/standards/baseline.yaml` and enforced automatically:

```bash
python scripts/validate.py
perl perl/bin/cm-validate.pl
```

Non-compliant configurations are blocked from deployment until violations are resolved.
