# System/360 channel completion and recovery — source map

| Source | Type/date | Precise locator | Supports | Limits |
| --- | --- | --- | --- | --- |
| [IBM *System/360 Principles of Operation*, GA22-6821-8](https://vtda.org/docs/computing/IBM/Mainframe/Hardware/System/GA22-6821-8_System360PrinciplesOperation_Nov70.pdf) | IBM architecture manual, November 1970 | START I/O: printed p. 94 (PDF p. 114); CAW/CCW: p. 99 (PDF p. 119); chaining: pp. 101–103 (PDF pp. 121–123); CSW, channel and device end: pp. 113–116 (PDF pp. 133–136) | CPU/channel/device boundaries, conditional chaining, separate channel-end/device-end, residual count | Architecture-level contract; not measured performance or a specific model's implementation |
| [IBM *DOS Operating Guide*, C24-5022-8](https://bitsavers.trailing-edge.com/pdf/ibm/360/dos/C24-5022-8_Disk_Operating_System_Operating_Guide_Release_21_Nov1969.pdf) | IBM operations manual, November 1969 | “How to Analyze Input/Output Commands,” printed and PDF pp. 66–68 | CAW hex 48, CSW hex 40, status and residual-count diagnostics | DOS-specific procedures, not all installations or all OS/360 variants |

**Evidence classes:** The table is historical record. CPU-overhead and failure-boundary reasoning in the companion article is engineering reconstruction. The [runnable trace](../../experiments/channel-completion-boundaries/) models event ordering with synthetic buffers and an injected unit check. The [printer source map](hasp-printer-recovery-source-map.md) adds the 2821 device manual and later HASP documentation.

**Verification caution:** Printed page numbers and the matching positions were checked on both scans. For example, see [command chaining](https://vtda.org/docs/computing/IBM/Mainframe/Hardware/System/GA22-6821-8_System360PrinciplesOperation_Nov70.pdf#page=123), [channel and device end](https://vtda.org/docs/computing/IBM/Mainframe/Hardware/System/GA22-6821-8_System360PrinciplesOperation_Nov70.pdf#page=135), and [DOS diagnostic workflow](https://bitsavers.trailing-edge.com/pdf/ibm/360/dos/C24-5022-8_Disk_Operating_System_Operating_Guide_Release_21_Nov1969.pdf#page=66). Do not equate the 1969 DOS guide with the November 1970 architecture revision.

[Companion article: Why a channel program needed two kinds of completion](../io/why-channel-programs-needed-completion-status.md).
