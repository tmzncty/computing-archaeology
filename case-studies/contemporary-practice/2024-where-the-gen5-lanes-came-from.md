# Why did a new SSD cut the graphics slot to x8?

A builder fits one PCIe 5.0 x4 SSD in the first M.2 socket of an ASUS ROG Strix Z790-E Gaming WiFi. The graphics card still fills a full-length slot. Its electrical connection, however, is now at most eight lanes wide. ASUS documents that result in a footnote under **Expansion Slots**, several lines above the description of the socket that causes it.[^board7]

On the similarly named Z890-E, the warning moves to a different pair of sockets.[^board8] Where did the extra room come from?

## What the specifications count

Intel lists two kinds of ports on a chipset specification page. One field describes configurations supported on the **processor**. A separate field gives the lane count of the companion chip, the platform controller hub (PCH). A heading with a chipset name above both fields can make the two easy to conflate.[^ark7][^ark8]

| Maximum PCIe lane budget by origin | Z790 platform | Z890 platform |
|---|---:|---:|
| Processor, Gen5 | 16 | 20 |
| Processor, Gen4 | 4 | 4 |
| PCH, Gen4 | 20 | 24 |
| PCH, Gen3-only allocation in this count | 8 | 0 |
| Sum of these maxima | 48 | 48 |

Intel's 700-series brief gives the older PCH split.[^brief7] In October 2024, Intel announced the Core Ultra 200S desktop processors with the new CPU allocation and up to 24 Gen4 lanes on the companion chip. Retail availability was scheduled for October 24.[^release] The Z890 PCH itself lists **Gen4**, not Gen5.[^ark8]

The last row is just arithmetic. It excludes the Direct Media Interface (DMI) connecting the PCH to the processor. Devices behind the PCH share that path when communicating with the CPU. The sum does not promise 48 lanes of direct CPU bandwidth, 48 lanes accessible in slots, or a particular combination of enabled ports.

## Follow one drive through the two board layouts

On the **Z790-E**, the first socket takes a Gen5 x4 drive. The second takes Gen4 x4 from the CPU. ASUS assigns sockets 3 through 5 to the chipset. Its warning says that occupying the first socket with an SSD reduces the graphics slot to x8. It does not restrict the warning to SSDs that actually negotiate Gen5.[^board7]

On the **Z890-E**, ASUS lists sockets 1, 3 and 4 as CPU Gen5 x4 and socket 2 as CPU Gen4 x4. The other three sockets are on the PCH. The sharing note names sockets 3 and 4: with both occupied, the graphics slot runs at x8.[^board8] That wording alone does not settle every single-socket combination.

## Reconstruction: try to spend the lanes

Hold the graphics card at Gen5 x16 and require a direct Gen5 x4 path to one SSD. Assume native links, with no added PCIe switch. The test is whether the processor can supply those links at once.

- **Older platform:** 16 + 4 exceeds 16. The four dedicated Gen4 lanes cannot carry a Gen5 link. Intel lists the Gen5 group as one x16 or two x8 ports, not x12 plus x4. That explains why a four-lane drive can cost the card eight lanes. The published slot widths do not tell us how the board treats every remaining signal.
- **Newer platform:** 16 + 4 fits 20, and Intel explicitly lists that port combination. It accounts for the first socket without borrowing from the graphics link. Fill all three CPU Gen5 sockets and the calculation changes: 8 + 4 + 4 + 4 = 20. Intel lists that configuration too. The board's sharing warning now makes sense.

This is a wiring-budget check, not a throughput test or an account of ASUS's design meetings. It predicts neither a frame-rate loss nor how a particular firmware negotiates links. A useful bench check would move the same SSD between sockets 1 and 2 on the older board, keep the same card under load, and record **negotiated width and generation separately**. No such measurement was made here.

The first SSD gained its own fast path even though the last row of the table did not change. The decisive four lanes were the ones that moved onto the CPU side of the ledger at Gen5.

[^board7]: ASUS, [ROG Strix Z790-E Gaming WiFi specifications](https://rog.asus.com/motherboards/rog-strix/rog-strix-z790-e-gaming-wifi-model/spec/), Expansion Slots and Storage. Original model, not the WiFi II.
[^board8]: ASUS, [ROG Strix Z890-E Gaming WiFi specifications](https://rog.asus.com/motherboards/rog-strix/rog-strix-z890-e-gaming-wifi/spec/?config=90MB1IM0-M0AAY0), Expansion Slots and Storage, especially the note on M.2_3 and M.2_4.
[^ark7]: Intel, [Z790 chipset specifications](https://www.intel.com/content/www/us/en/products/sku/229721/intel-z790-chipset/specifications.html), Expansion Options, including supported processor port configurations.
[^ark8]: Intel, [Z890 chipset specifications](https://www.intel.com/content/www/us/en/products/sku/237777/intel-z890-chipset/specifications.html), Expansion Options.
[^brief7]: Intel, [700 Series Chipset with Intel Core Desktop Processors](https://cdrdv2-public.intel.com/786840/700-series-chipset-brief.pdf#page=2), Z790 overview.
[^release]: Intel, [Intel Launches First AI PC Intel Core Ultra Desktop Processors](https://www.intel.com/content/www/us/en/newsroom/news/core-ultra-200s-series-desktop.html), October 2024, chipset, connectivity and availability sections.
