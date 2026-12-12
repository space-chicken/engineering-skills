# OOC synthesis: Lattice Radiant and Diamond

Starting points, not guarantees: command names and options differ between tool
versions. Check every command against the installed tool's help before running
it, and follow the help when it disagrees. Commands marked **(verify)** are the
ones most likely to differ between versions.

All files are created in the run directory. `<...>` are values collected in step 1
of the skill.

Both use Synplify Pro or LSE for synthesis. Prefer Synplify Pro, shipped with
the Lattice tool version of the project, run directly in batch so I/O insertion
can be turned off.

`ooc.prj`, run with `synplify_pro -batch ooc.prj` **(verify executable name in the Lattice install)**:

```tcl
add_file -vhdl -lib <lib> <file.vhd>
add_file -verilog <file.v>
add_file -constraint ooc_clocks.sdc     ;# (verify) FDC/SDC handling of the version
impl -add ooc -type fpga
set_option -technology <technology>     ;# Lattice family name (verify names)
set_option -part <part>
set_option -package <package>
set_option -speed_grade <speed>
set_option -top_module <module>
set_option -hdl_param -set <NAME> <value>   ;# per generic/parameter (verify)
set_option -disable_io_insertion 1
set_option -num_critical_paths 1000     ;# (verify)
project -result_file ooc/ooc.edf
project -run
```

- Utilization: "Resource Usage Report" section of `ooc/ooc.srr`.
- Logic levels and critical paths: timing report section of `ooc.srr`
  (per-path "Number of logic level(s)" **(verify)**). Synplify gives no
  distribution: derive it from the reported paths and say so in the report.
- Version: header of `ooc.srr` → `tool_version.txt` (Radiant/Diamond version +
  Synplify version).

If the project uses LSE, or Synplify cannot be run directly, use a throw-away
project in the run directory **(verify all)**:

- Radiant, `radiantc ooc.tcl`:
  `prj_create -name ooc -impl impl_1 -dev <part> -synthesis lse|synplify`,
  `prj_add_source <file>`, `prj_set_top_module <module>`,
  `prj_run Synthesis -impl impl_1`, `prj_save`, `prj_close`.
- Diamond, `pnmainc ooc.tcl` (or `diamondc`):
  `prj_project new -name ooc -impl impl1 -dev <part> -synthesis lse|synplify`,
  `prj_src add <file>`, `prj_impl option top <module>`,
  `prj_run Synthesis -impl impl1`, `prj_project save`, `prj_project close`.

Without I/O insertion turned off, the utilization contains I/O and the part may
not have enough pins for the module: if synthesis fails for that reason, stop and return the
problem in your answer. If the synthesis tool gives no per-path logic levels (LSE),
write `Not available` in the Design complexity and Critical paths sections.
