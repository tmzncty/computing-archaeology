# Manufacturing Is Part of Computing History

A computer history that jumps from transistor invention to integrated circuits and then to microprocessors skips the industrial substrate that made the transition possible.

This repository treats manufacturing as a first-class historical track.

- [Manufacturing overview](docs/manufacturing/README.md) and the [first five sets of experiments](docs/manufacturing/README.md#experiments)
- [Materials, consumables and reliability](MATERIALS.md) and the [materials experiments](MATERIALS.md#runnable-experiments)
- [Post-scaling integration](POST-SCALING.md) from transistor geometry to rack cooling
- [Speed infrastructure](SPEED.md) from lithography yield to in-network computation
- [Completion checklist and open questions](MANUFACTURING-COMPLETION.md)

## Semiconductor material and wafer fabrication

- [`docs/semiconductor/why-silicon-became-the-platform.md`](docs/semiconductor/why-silicon-became-the-platform.md)
- [`docs/semiconductor/why-semiconductor-purity-became-an-industrial-process.md`](docs/semiconductor/why-semiconductor-purity-became-an-industrial-process.md)
- [`docs/semiconductor/why-wafers-kept-getting-larger.md`](docs/semiconductor/why-wafers-kept-getting-larger.md)
- [`docs/semiconductor/why-planar-processing-made-ic-manufacturing-repeatable.md`](docs/semiconductor/why-planar-processing-made-ic-manufacturing-repeatable.md)
- [`docs/semiconductor/why-mask-making-became-a-machine-tool-industry.md`](docs/semiconductor/why-mask-making-became-a-machine-tool-industry.md)
- [`docs/semiconductor/why-lithography-became-a-capital-equipment-race.md`](docs/semiconductor/why-lithography-became-a-capital-equipment-race.md)
- [`docs/semiconductor/why-ion-implantation-made-doping-programmable.md`](docs/semiconductor/why-ion-implantation-made-doping-programmable.md)
- [`docs/semiconductor/why-mos-was-hard-before-it-was-cheap.md`](docs/semiconductor/why-mos-was-hard-before-it-was-cheap.md)
- [`docs/semiconductor/why-eprom-made-hardware-development-iterative.md`](docs/semiconductor/why-eprom-made-hardware-development-iterative.md)
- [`docs/semiconductor/why-the-fab-became-a-machine-around-the-machine.md`](docs/semiconductor/why-the-fab-became-a-machine-around-the-machine.md)
- [`docs/semiconductor/why-yield-is-an-architectural-constraint.md`](docs/semiconductor/why-yield-is-an-architectural-constraint.md)

## Process control, test, automation, and manufacturing data

- [`docs/manufacturing/why-equipment-vendors-became-part-of-the-process.md`](docs/manufacturing/why-equipment-vendors-became-part-of-the-process.md)
- [`docs/manufacturing/why-automatic-test-became-an-industry.md`](docs/manufacturing/why-automatic-test-became-an-industry.md)
- [`docs/manufacturing/why-process-control-became-a-product-feature.md`](docs/manufacturing/why-process-control-became-a-product-feature.md)
- [`docs/manufacturing/why-probe-and-burn-in-screened-a-population.md`](docs/manufacturing/why-probe-and-burn-in-screened-a-population.md)
- [`docs/manufacturing/why-smif-put-the-cleanroom-around-the-wafer.md`](docs/manufacturing/why-smif-put-the-cleanroom-around-the-wafer.md)
- [`docs/manufacturing/why-the-300mm-fab-needed-a-digital-shadow.md`](docs/manufacturing/why-the-300mm-fab-needed-a-digital-shadow.md)
- [`docs/manufacturing/why-design-rules-became-an-interface-to-the-fab.md`](docs/manufacturing/why-design-rules-became-an-interface-to-the-fab.md)
- [`docs/manufacturing/why-tapeout-became-a-data-interface-to-the-mask-shop.md`](docs/manufacturing/why-tapeout-became-a-data-interface-to-the-mask-shop.md)
- [`docs/manufacturing/why-foundries-separated-design-from-fabrication.md`](docs/manufacturing/why-foundries-separated-design-from-fabrication.md)

## Facility process layer

- [`docs/facilities/why-ultrapure-water-became-a-process-material.md`](docs/facilities/why-ultrapure-water-became-a-process-material.md)
- [`docs/facilities/why-clean-air-had-to-keep-moving.md`](docs/facilities/why-clean-air-had-to-keep-moving.md)
- [`docs/facilities/why-specialty-gases-became-a-fab-nervous-system.md`](docs/facilities/why-specialty-gases-became-a-fab-nervous-system.md)
- [`docs/facilities/why-clean-vacuum-became-a-process-requirement.md`](docs/facilities/why-clean-vacuum-became-a-process-requirement.md)
- [`docs/facilities/why-temperature-and-vibration-became-process-variables.md`](docs/facilities/why-temperature-and-vibration-became-process-variables.md)
- [`docs/facilities/why-static-charge-became-a-yield-problem.md`](docs/facilities/why-static-charge-became-a-yield-problem.md)
- [`docs/facilities/why-exhaust-and-abatement-became-part-of-the-process.md`](docs/facilities/why-exhaust-and-abatement-became-part-of-the-process.md)
- [`docs/facilities/why-the-fab-became-a-utility-machine.md`](docs/facilities/why-the-fab-became-a-utility-machine.md)
- [`docs/facilities/why-semiconductor-vacuum-went-dry.md`](docs/facilities/why-semiconductor-vacuum-went-dry.md)

A fab is not a building containing tools. It is a machine that continuously manufactures the artificial environment in which those tools are allowed to work.

## Reliability: when a correct device can still die later

### Interconnect and package wear

- [`docs/reliability/why-electromigration-made-wires-a-lifetime-limit.md`](docs/reliability/why-electromigration-made-wires-a-lifetime-limit.md)
- [`docs/reliability/why-solder-joints-and-delamination-became-system-failures.md`](docs/reliability/why-solder-joints-and-delamination-became-system-failures.md)

### Device aging

- [`docs/reliability/why-tddb-made-dielectrics-have-lifetimes.md`](docs/reliability/why-tddb-made-dielectrics-have-lifetimes.md)
- [`docs/reliability/why-hot-carrier-aging-made-switching-history-matter.md`](docs/reliability/why-hot-carrier-aging-made-switching-history-matter.md)
- [`docs/reliability/why-bti-made-bias-a-lifetime-variable.md`](docs/reliability/why-bti-made-bias-a-lifetime-variable.md)

### Materials that keep changing after shipment

- [`docs/reliability/why-lead-free-solder-rewrote-assembly-reliability.md`](docs/reliability/why-lead-free-solder-rewrote-assembly-reliability.md)
- [`docs/reliability/why-tin-whiskers-made-metal-finishes-grow-wires.md`](docs/reliability/why-tin-whiskers-made-metal-finishes-grow-wires.md)
- [`docs/reliability/why-tim-aging-made-cooling-a-lifetime-problem.md`](docs/reliability/why-tim-aging-made-cooling-a-lifetime-problem.md)

Reliability history restores time to objects that schematics draw as timeless.

## Packaging and assembly

- [`docs/packaging/why-a-chip-needs-a-package.md`](docs/packaging/why-a-chip-needs-a-package.md)
- [`docs/packaging/why-wire-bonds-failed-in-strange-colors.md`](docs/packaging/why-wire-bonds-failed-in-strange-colors.md)
- [`docs/packaging/why-flip-chip-shortened-the-interconnect.md`](docs/packaging/why-flip-chip-shortened-the-interconnect.md)
- [`docs/packaging/why-advanced-packaging-became-architecture.md`](docs/packaging/why-advanced-packaging-became-architecture.md)
- [`docs/packaging/why-microsd-became-a-stacking-laboratory.md`](docs/packaging/why-microsd-became-a-stacking-laboratory.md)
- [`docs/packaging/why-moisture-made-plastic-packages-popcorn.md`](docs/packaging/why-moisture-made-plastic-packages-popcorn.md)
- [`docs/memory/why-alpha-particles-made-packaging-a-memory-problem.md`](docs/memory/why-alpha-particles-made-packaging-a-memory-problem.md)

## Printed-circuit-board manufacturing and reliability

- [`docs/pcb/why-printed-wiring-replaced-hand-wiring.md`](docs/pcb/why-printed-wiring-replaced-hand-wiring.md)
- [`docs/pcb/why-the-board-became-a-system-layer.md`](docs/pcb/why-the-board-became-a-system-layer.md)
- [`docs/pcb/why-surface-mount-changed-the-board-factory.md`](docs/pcb/why-surface-mount-changed-the-board-factory.md)
- [`docs/pcb/why-inspection-became-machine-vision-and-electrical-test.md`](docs/pcb/why-inspection-became-machine-vision-and-electrical-test.md)
- [`docs/pcb/why-caf-made-laminate-a-reliability-path.md`](docs/pcb/why-caf-made-laminate-a-reliability-path.md)
- [`docs/pcb/why-ionic-residues-can-grow-dendrites.md`](docs/pcb/why-ionic-residues-can-grow-dendrites.md)
- [`docs/pcb/why-copper-roughness-and-glass-weave-became-signal-integrity.md`](docs/pcb/why-copper-roughness-and-glass-weave-became-signal-integrity.md)
- [`docs/pcb/why-via-stubs-had-to-be-drilled-away.md`](docs/pcb/why-via-stubs-had-to-be-drilled-away.md)

## Separable interfaces and household cooling

- [`docs/interconnect/why-separable-contacts-need-plating-force-and-wipe.md`](docs/interconnect/why-separable-contacts-need-plating-force-and-wipe.md)
- [`docs/interconnect/why-lga-sockets-became-precision-spring-machines.md`](docs/interconnect/why-lga-sockets-became-precision-spring-machines.md)
- [`docs/thermal/why-heat-pipes-moved-heat-without-a-pump.md`](docs/thermal/why-heat-pipes-moved-heat-without-a-pump.md)

This is where atomic-scale manufacturing finally meets the machine a user can touch.

## Source maps

- [`docs/references/manufacturing-substrate-field-set.md`](docs/references/manufacturing-substrate-field-set.md)
- [`docs/references/manufacturing-substrate-2-field-set.md`](docs/references/manufacturing-substrate-2-field-set.md)
- [`docs/references/manufacturing-substrate-3-field-set.md`](docs/references/manufacturing-substrate-3-field-set.md)
- [`docs/references/manufacturing-substrate-4-field-set.md`](docs/references/manufacturing-substrate-4-field-set.md)
- [`docs/references/manufacturing-substrate-5-field-set.md`](docs/references/manufacturing-substrate-5-field-set.md)
- [`docs/references/materials-and-consumables-field-set.md`](docs/references/materials-and-consumables-field-set.md)
- [`docs/references/deposition-and-interconnect-field-set.md`](docs/references/deposition-and-interconnect-field-set.md)
- [`docs/references/interfaces-to-home-field-set.md`](docs/references/interfaces-to-home-field-set.md)
- [`docs/references/manufacturing-completion-field-set.md`](docs/references/manufacturing-completion-field-set.md)
- [`docs/references/post-scaling-field-set.md`](docs/references/post-scaling-field-set.md)
- [`docs/references/speed-infrastructure-field-set.md`](docs/references/speed-infrastructure-field-set.md)

## Status

The manufacturing/materials/reliability track is now **first-pass structurally complete** according to [`MANUFACTURING-COMPLETION.md`](MANUFACTURING-COMPLETION.md).

The [open questions](MANUFACTURING-COMPLETION.md#what-remains-after-these-completion-passes) cover primary sources, labor and later process generations. See the [repository index](INDEX.md) for the current experiment count across all tracks.

> **A billion-transistor processor is not only a triumph of logic design. It is evidence that an enormous manufacturing civilization learned to purify matter, place atoms, reproduce patterns, manage defects, manufacture an artificial environment, preserve interfaces, and keep the whole object reliable long enough to become ordinary.**
