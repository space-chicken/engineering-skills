# OOC synthesis: Intel/Altera Quartus Prime (Pro and Standard)

Starting points, not guarantees: command names and options differ between tool
versions. Check every command against the installed tool's help before running
it, and follow the help when it disagrees. Commands marked **(verify)** are the
ones most likely to differ between versions.

All files are created in the run directory. `<...>` are values collected in step 1
of the skill.

OOC is done with a throw-away project in the run directory whose top is the
module, and virtual pins on all non-clock ports.

`ooc.tcl`, run with `quartus_sh -t ooc.tcl`:

```tcl
load_package flow
project_new ooc -overwrite
set_global_assignment -name FAMILY "<family>"
set_global_assignment -name DEVICE <part>
set_global_assignment -name TOP_LEVEL_ENTITY <module>
set_global_assignment -name VHDL_FILE <file.vhd> -library <lib>
set_global_assignment -name VERILOG_FILE <file.v>
set_global_assignment -name SYSTEMVERILOG_FILE <file.sv>
set_global_assignment -name SDC_FILE ooc_clocks.sdc
set_parameter -name <NAME> <value>                 ;# per generic/parameter, if any
set_instance_assignment -name VIRTUAL_PIN ON -to <port>   ;# every non-clock port (wildcards like data_in[*] allowed)
project_close
```

Then:

- Pro: `quartus_syn ooc -c ooc`; Standard: `quartus_map ooc -c ooc`.
- Version: `quartus_sh --version` → `tool_version.txt`.
- Utilization: Pro `output_files/ooc.syn.summary` and `ooc.syn.rpt`;
  Standard `output_files/ooc.map.summary` and `ooc.map.rpt`. If they give no
  available counts, write `% of available` as `Not available` and return the
  question whether to also run the fitter (`quartus_fit`); do not compute
  percentages yourself from datasheet figures.
- Post-synthesis timing **(verify)**: Pro `quartus_sta ooc -c ooc --snapshot=synthesized`;
  Standard `quartus_sta ooc -c ooc --post_map`. Run it with `-t sta.tcl`:

```tcl
project_open ooc -revision ooc
create_timing_netlist -post_map   ;# (verify) Pro: -snapshot synthesized
read_sdc
update_timing_netlist
report_logic_depth -npaths 1000 -file logic_levels.rpt          ;# (verify)
set paths [get_timing_paths -setup -npaths 10000]
# per path: get_path_info $p -num_logic_levels / -slack / -from / -to / -to_clock / -data_delay  (verify)
# keep paths at the highest logic level, worst slack first, max 10 -> critical_paths.rpt
```
