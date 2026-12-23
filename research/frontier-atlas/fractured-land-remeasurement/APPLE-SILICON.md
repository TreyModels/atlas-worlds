# Apple silicon

The recovered R simulation runs on CPU. The Apple GPU and Neural Engine do not automatically accelerate these R transition loops. Running independent fixed seeds in parallel can use additional CPU cores, subject to memory headroom.

The overnight runner uses up to four low priority processes with numerical threads limited to one. Actual throughput depends on memory pressure and other work. For later optimization, profile the R code first. Compiled hot loops or Accelerate libraries may help where applicable. Validate full transition traces, RNG state and outputs against the recovered baseline before using any optimized engine for measurement.
