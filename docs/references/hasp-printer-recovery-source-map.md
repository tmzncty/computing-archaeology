# Reading the manuals behind a HASP print restart

[Companion article](../io/when-one-page-meant-a-whole-data-set.md) · [Channel trace](../../experiments/channel-completion-boundaries/) · [Page replay](../../experiments/hasp-page-replay/)

## Which edition?

IBM's *OS/VS2 HASP II Version 4* titles here cover **HASP II 4.1 on OS/VS2 SVS Release 1.7**. Two scans include replacement pages. The filenames alone can misdate the evidence.

- *Operator's Guide*, GC27-6993-0. The [edition statement](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=4) dates the first edition to March 1973 and lists amendments GN25-0120 and GN27-1554. The [September 15, 1976 newsletter](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=7) lists both 50.1–50.2 as added pages and 55–56 among the replacements. That is why the PDF offset changes inside the example. Dating the one-page rule to unamended 1973 would require an earlier copy.
- *Logic*, GY27-7255-0. The [edition statement](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=2) gives March 1973, amended by SN25-0122 and SN27-1555. Page 3-42 carries the September 15, 1976 revision.
- *User's Guide*, GC27-0052-0. [First edition, September 1976](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-0052-0_HASP_II_Version_4_Users_Guide_Sep76.pdf#page=2).

## Cross-checks

All sources below are IBM manuals. Links open at the first cited scan page, counting the first PDF image as 1.

| Question | Printed pages | PDF pages | Evidence and limit |
| --- | --- | --- | --- |
| Why can a write fail after the transfer? | *IBM 2821 Control Unit Component Description*, A24-3312-7, eighth edition, November 1969, 34–38 | [34–38](https://bitsavers.trailing-edge.com/pdf/ibm/2821/A24-3312-7_2821_Component_Descr_Nov69.pdf#page=34) | Follow buffer loading, status bits 4–6, sense bits 1 and 3, then status combination 5. Applies to the documented printer path. |
| Which event can start a chained command? | *System/360 Principles of Operation*, GA22-6821-8, November 1970, 101–103, 115 | [121–123](https://vtda.org/docs/computing/IBM/Mainframe/Hardware/System/GA22-6821-8_System360PrinciplesOperation_Nov70.pdf#page=121), [135](https://vtda.org/docs/computing/IBM/Mainframe/Hardware/System/GA22-6821-8_System360PrinciplesOperation_Nov70.pdf#page=135) | Page 103 specifies exceptional status and visibility to the program. Page 115 uses a 1443 as its buffered example. Use the separate 2821 manual for the 1403. |
| What did the programmer request? | *User's Guide*, 11, 13, 15 | [11](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-0052-0_HASP_II_Version_4_Users_Guide_Sep76.pdf#page=11), [13](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-0052-0_HASP_II_Version_4_Users_Guide_Sep76.pdf#page=13), [15](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-0052-0_HASP_II_Version_4_Users_Guide_Sep76.pdf#page=15) | Compare output classes and direct assignment, page overflow control and carriage tape selection. The restart meaning of zero comes from the operator manual. |
| Could the job move to a different printer? | *Operator's Guide*, 45–48 | [53–56](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=53) | Normal routing of Job 25, alternatives after rerouting, local printers, separators and local error handling. The example is instructional. No installation log accompanies it. |
| How far back does work resume? | *Operator's Guide*, 54–56 | [64–66](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=64) | Compare restart, repeat, interrupt and backspace. The backspace text explicitly borrows the interrupt definition. Avoid extrapolating to arbitrary mixtures of program ejects and automatic overflow. |
| How long do the records persist? | *Logic*, 3-25 and 3-45 | [87](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=87), [107](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=107) | Separate allocation maps and the purge processor explain how output can outlive execution. These pages give no site retention interval. |
| What state is kept? | *Logic*, 3-40 to 3-43 and 2-20 to 2-21 | [102–105](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=102), [38–39](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GY27-7255-0_HASP_II_Version_4_Logic_Sep76.pdf#page=38) | Read the print loop alongside the checkpoint processor. Issuing a skip, updating a progress element and writing a checkpoint are distinct actions. The manuals provide no measurement of their separation in time. |

The [earlier channel source map](system360-channel-completion-source-map.md) also describes DOS diagnostics. The DOS procedures, the System/360 hardware example and the later OS/VS2 software documents come from different contexts. No single machine-room configuration is inferred from their combination.
