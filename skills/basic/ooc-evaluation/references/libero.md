# OOC synthesis: Microchip Libero SoC (Synplify Pro)

Starting points, not guarantees: command names and options differ between tool
versions. Check every command against the installed tool's help before running
it, and follow the help when it disagrees. Commands marked **(verify)** are the
ones most likely to differ between versions.

All files are created in the run directory. `<...>` are values collected in step 1
of the skill.

Run Synplify Pro directly in batch on a project in the run directory, so I/O
insertion can be turned off. Use the Synplify Pro shipped with the Libero
version of the project.

`ooc.prj`, run with `synplify_pro -batch ooc.prj` **(verify executable name in the Libero install)**:

```tcl
add_file -vhdl -lib <lib> <file.vhd>
add_file -verilog <file.v>
add_file -constraint ooc_clocks.sdc     ;# (verify) FDC/SDC handling of the version
impl -add ooc -type fpga
set_option -technology <technology>     ;# e.g. PolarFire, SmartFusion2 (verify names)
set_option -part <die>
set_option -package <package>
set_option -speed_grade <speed>
set_option -top_module <module>
set_option -hdl_param -set <NAME> <value>   ;# per generic/parameter (verify)
set_option -disable_io_insertion 1
set_option -num_critical_paths 1000     ;# (verify)
project -result_file ooc/ooc.edn
project -run
```

- Utilization: "Resource Usage Report" section of `ooc/ooc.srr`.
- Logic levels and critical paths: timing report section of `ooc.srr`
  (per-path "Number of logic level(s)" **(verify)**). Synplify gives no
  distribution: derive it from the reported paths and say so in the report.
- Version: header of `ooc.srr` → `tool_version.txt` (Libero version + Synplify version).
