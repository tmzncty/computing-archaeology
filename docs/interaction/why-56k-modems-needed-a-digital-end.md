# Why 56k modems needed a digital end — and how D-Modem preserves that boundary

**Status:** first treatment; contemporary preservation lead recorded 2026-12-02. No local modem or public telephone test performed.

## Historical record: the network became part of the modem

Dial-up access reused a voice telephone service whose subscriber loop and switching network were not necessarily built from the same technology. The useful distinction is not simply copper versus fibre, but where conversion between analogue waveforms and digital PCM occurs.

| Recommendation | Endpoint arrangement | Maximum signalling rate (bit/s) |
| --- | --- | --- |
| V.32bis (1991) | voice-band modem pair | 14,400 |
| V.34 (later revisions) | voice-band modem pair | 33,600 |
| V.90 (1998) | digital server, analogue client | 56,000 downstream; 33,600 upstream |
| V.91 (1999) | digital ends | 64,000 in each direction |
| V.92 (2000) | digital server, analogue client | 56,000 downstream; 48,000 upstream |

These are standard ceilings, not guaranteed measured throughput.[^v32][^v34][^v90][^v91][^v92] The G.711 voice channel represents audio at 8,000 samples per second with eight-bit companded PCM codewords, or 64,000 bit/s per direction.[^g711]

## Engineering reconstruction: why the topology matters

A conventional analogue modem bank has a second analogue subscriber interface. The transmitted waveform may be sampled and quantized at the server's telephone interface before crossing the digital trunk and being converted to an analogue signal at the receiver. V.34 handles this voice-band channel; 33.6 kbit/s is its specified limit, not a universal mathematical capacity of every telephone line.

```text
V.34 typical analogue-to-analogue path:
PC -- modem -- analogue -- codec -- PCM network -- codec -- analogue -- modem -- host

V.90 typical downstream path:
ISP digital modem -- PCM network -- codec -- analogue local loop -- client modem -- PC

V.91 digital-to-digital reconstruction:
softmodem -- G.711/RTP -- digital PBX -- G.711/RTP -- softmodem
```

With a digital ISP endpoint, the transmitter can select network PCM codewords rather than generate an analogue waveform that will be quantized again. The receiving analogue modem estimates the transmitted symbols from the reconstructed signal. This changes the channel model, not the copper's fundamental physics. An additional analogue conversion, digital gain adjustment, robbed-bit signalling or severe distortion can defeat the assumptions. The subscriber still needs a compatible modem and usable line. V.92 extends the upstream method under appropriate conditions; it does not make every call symmetric at 56 kbit/s.

Historical ISP equipment therefore included not just modems but digital trunks, switching/termination equipment, remote-access servers, authentication and IP connectivity. A modem's negotiated connection is not yet Internet access: PPP (standardized in RFC 1661, 1994) supplies the point-to-point link layer; authentication, address assignment and forwarding are further tasks.[^ppp] A large ISP bank also faced call occupancy, provisioning, service reliability, cabling and maintenance. These are engineering inferences and research directions, not a cost or deployment chronology backed by specific ISP records yet.

## Modern preservation lead: D-Modem

A video description circulated on 2026-12-02 reports a Chinese hobbyist exploring software modems because another enthusiast wanted to send fax without modem hardware. After compilation the author reports a V.90 dial-up server, successful Internet access, and V.91 connections near 62.7 kbit/s. The description advertised dial-in extensions and handshake recordings. This repository has only the forwarded description, not the original video URL, date of publication, raw recordings, build hash, call logs, or independent verification. The author's reported results are a lead, not a measured result of this project. Personal contact information is not reproduced.

There is an important source-identification issue. The earlier strozfriedberg/D-Modem README recommends V.32bis and slower for reliability, with occasional V.34 success.[^old] The current D-Modem/D-Modem project documents V.90, V.92, V.91, V.34, older modes, fax and virtual serial interfaces.[^new] The wording in the video may refer to an older README or another revision; without a source URL or commit hash we cannot identify the exact tested tree. Do not assign current capabilities retrospectively to the 2021 implementation.

The current project's documented architecture is a software data pump plus modem link protocols and AT command interface, attached to a SIP call by dmodemd or integrated with a PBX. SIP is signalling; the media path carries PCM via RTP. The operating system or application sees a pseudo-terminal, COM port or socket. The software eliminates the need for a physical modem at that digital endpoint, not for physical telephone termination if a real analogue caller is connected.[^new][^usage]

The project's V.91 documentation reports 62,667 bit/s in both directions over clean G.711, and roughly 58,700 bit/s of data after error correction. It reports lower signalling rates with some impairments, including robbed bits or attenuation.[^v91impl] These figures describe the maintainer's implementation tests, not independent measurements. At 62,667 bit/s, the signalling rate is about 97.9% of the nominal 64 kbit/s PCM bearer; that ratio is not application throughput or utilization of the underlying IP network.

### Do not conflate V.91 with ISDN

V.91 is a modem recommendation for digital circuits; it is not the ISDN bearer service. An unrestricted 64 kbit/s ISDN B-channel can carry digital bits without voice-band modulation. The current D-Modem documentation distinguishes its V.91 mode from a separate CLEAR mode transporting 64 kbit/s through SIP CLEARMODE or a digital ISDN bearer.[^features] The reported 62.7 kbit/s is consistent with the V.91 implementation, but cannot establish that the video author actually used native ISDN.

## Proposed experiment (not executed)

Use a private isolated lab, with permission for any external telephone trunks. Record the software commit, compiler/build settings, SIP/PBX configuration, endpoint types, negotiated media codec, modem mode, DCE rates in both directions, retrains, error counts, data compression settings and elapsed time. Preserve a lawful capture of the lab's own handshake and a hash of the test payload. Keep credentials and unrelated call metadata out of the archive.

1. Establish two software endpoints and a local SIP PBX; use a clean G.711 path with no transcoding or avoidable sample slips. Verify basic AT commands and call setup before adding PPP.
2. Restrict both ends to V.34 for a baseline. Log the negotiated speed and send the same incompressible test payload in both directions.
3. Enable V.91 and repeat. Compare CONNECT signalling speed, error-corrected data throughput and application throughput separately.
4. If a hardware V.90/V.92 client and suitable analogue gateway are available, test the asymmetric analogue-client/digital-server topology separately. Do not assume a generic virtual serial adapter emulates an analogue modem.
5. On the isolated media path only, introduce one controlled impairment at a time (packet loss, jitter/sample slip, transcoding, or digital gain). Record failures, fallback and retraining. A G.711 codec name alone is not proof of an intact PCM path.
6. Add PPP with private addresses and local routing. Verify link establishment and transfer of a known file. An optional Windows 98 VM can exercise a serial/AT client or use an appropriate real modem interface; do not expose an unsupported OS directly to the Internet.

Synthetic lower bounds for a 1 MiB payload, excluding all framing, retransmissions and setup, are 249.7 s at 33,600 bit/s, 149.8 s at 56,000 bit/s and 133.9 s at 62,667 bit/s. At the project's reported 58,700 bit/s error-corrected data rate the corresponding bound is 142.9 s. These calculations are explanatory, not benchmark results.

## Why preserve this?

The packet network that displaced dial-up can now carry a simulated telephone bearer inside which a modem link and PPP carry packets again. This is not a reconstruction of every historical physical component, tariff, maintenance practice or user experience. It does make the old boundary executable: a software replacement still needs to satisfy the timing, sample and protocol contract of a telephone system.

For the connection between the computer and modem, [The character the IBM PC never sent](../io/why-the-first-pc-could-miss-a-serial-timeout.md) follows RS-232 signals into an 8250 UART and the PC BIOS.

Further research: Bell 103/212 and acoustic coupling; Hayes commands; K56flex/x2 interoperability; primary remote-access-server manuals, PRI/T1/E1 channel allocation, call admission and ISP operations; the transition from hardware DSP banks to software implementations. Credit the hobbyist preservation community and modem/PBX maintainers without treating their reports as archival proof of earlier practice.

[^v32]: D-Modem, V.32bis standard summary (1991 recommendation), https://d-modem.github.io/D-Modem/standards/v32bis/ (modern technical summary).
[^v34]: ITU-T V.34 recommendation, https://www.itu.int/rec/T-REC-V.34/en (primary standard).
[^v90]: ITU-T V.90 (09/1998), https://www.itu.int/rec/T-REC-V.90-199809-I/en (primary standard).
[^v91]: ITU-T V.91 (05/1999), https://www.itu.int/rec/T-REC-V.91-199905-I/en (primary standard).
[^v92]: ITU-T V.92 (11/2000), https://www.itu.int/ITU-T/recommendations/rec.aspx?lang=en&rec=5246 (primary standard).
[^g711]: ITU-T G.711 (11/1988), https://www.itu.int/rec/T-REC-G.711-198811-I/en (primary standard).
[^ppp]: W. Simpson, RFC 1661, July 1994, https://www.rfc-editor.org/info/rfc1661/ (primary protocol specification).
[^old]: strozfriedberg/D-Modem, repository README, https://github.com/strozfriedberg/D-Modem (earlier project documentation, accessed 2026-12-02).
[^new]: D-Modem authors, project repository https://github.com/D-Modem/D-Modem and documentation https://d-modem.github.io/D-Modem/ (current project documentation, accessed 2026-12-02).
[^usage]: D-Modem, Using dmodemd, https://d-modem.github.io/D-Modem/usage/ (implementation documentation, accessed 2026-12-02).
[^v91impl]: D-Modem, V.91 digital to digital, https://d-modem.github.io/D-Modem/dsp/v91/ and technical details https://d-modem.github.io/D-Modem/dsp/v91-details/ (maintainer measurements, accessed 2026-12-02).
[^features]: D-Modem, What the modem does, https://d-modem.github.io/D-Modem/features/ (implementation documentation, accessed 2026-12-02).
