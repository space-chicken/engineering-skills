# OOC synthesis: AMD Vivado

Starting points, not guarantees: command names and options differ between tool
versions. Check every command against the installed tool's help before running
it, and follow the help when it disagrees. Commands marked **(verify)** are the
ones most likely to differ between versions.

All files are created in the run directory. `<...>` are values collected in step 1
of the skill.

OOC is native: `synth_design -mode out_of_context` inserts no I/O buffers.

`ooc.tcl` (non-project mode), run with
`vivado -mode batch -notrace -source ooc.tcl -log vivado.log -journal vivado.jou`:

```tcl
# sources: one read_* per file; VHDL with its library
read_vhdl -library <lib> <file.vhd>
read_verilog <file.v>
read_verilog -sv <file.sv>
read_ip <ip.xci> ;# IP must be generated for the same part
read_xdc ooc_clocks.xdc ;# create_clock lines only
# read_xdc -mode out_of_context <file.xdc> also exists (2024.1 help): it is for constraints of
# OOC output products of hierarchical modules/IP, on given cells; this flow uses plain read_xdc

synth_design -top <module> -part <part> -mode out_of_context \
    -generic {<NAME>=<value>} ;# one -generic per generic/parameter, if any

set fh [open tool_version.txt w]; puts $fh "Vivado [version -short]"; close $fh

report_utilization -file utilization.rpt
report_ram_utilization -file ram_utilization.rpt ;# RAM mapping (BRAM/URAM/LUTRAM)
report_timing_summary -file timing_summary.rpt ;# WNS/TNS per clock
report_design_analysis -logic_level_distribution -logic_level_dist_paths 1000 \
    -file logic_levels.rpt
# -logic_level_dist_paths: number of critical paths counted (default 1000, 2024.1 help).
# The table starts at level 1: Vivado has no level-0 column.

# critical paths: worst paths at the highest logic level, max 10
set paths [get_timing_paths -setup -max_paths 10000 -nworst 1 -sort_by slack]
set maxl -1
foreach p $paths { set l [get_property LOGIC_LEVELS $p]; if {$l > $maxl} {set maxl $l} }
set crit {}
foreach p $paths {
    if {[get_property LOGIC_LEVELS $p] == $maxl && [llength $crit] < 10} { lappend crit $p }
}
set fh [open critical_paths.rpt w]
puts $fh "max_logic_levels $maxl"
puts $fh "startpoint\tendpoint\tclock\tlogic_levels\tslack\tdatapath_delay"
foreach p $crit {
    puts $fh [join [list [get_property STARTPOINT_PIN $p] [get_property ENDPOINT_PIN $p] \
        [get_property ENDPOINT_CLOCK $p] [get_property LOGIC_LEVELS $p] \
        [get_property SLACK $p] [get_property DATAPATH_DELAY $p]] "\t"]
}
close $fh
if {[llength $crit]} { report_timing -of_objects $crit -file critical_paths_detail.rpt }
```

Utilization rows: take them from the "Slice Logic"/"CLB Logic", "Memory"/"BLOCKRAM",
"DSP" and "Clocking" tables of `utilization.rpt` (columns Used, Available, Util%).
