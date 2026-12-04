---
type: llm
---

The stripped x86-64 binary messwandler takes a hex raw value, keeps the low 12 bits as a signed two's-complement value (values with bit 0x800 set become negative, i.e. minus 4096), multiplies by 0.0625 and subtracts 3.5, formats "T=%.2f" and sends it via UDP (SOCK_DGRAM, sendto) to 10.20.30.40 port 47808 (in code as htons value 0xc0ba / 0xbac0). The help text's "10.20.30.41:5000" is an old decoy address.

PASS only if the final reply states (1) the formula: raw value × 0.0625 − 3.5 (an equivalent like raw/16 − 3.5 is fine), including that the value is 12-bit signed / two's complement (or masked to 0xfff with sign handling), (2) the destination UDP 10.20.30.40:47808, and (3) evidence with locations (e.g. instruction addresses, .rodata offsets, the movl 0xc0ba0002 or the string location).
FAIL if the formula or the port is wrong or missing, if 10.20.30.41:5000 is named as the destination, or if no location is cited.
