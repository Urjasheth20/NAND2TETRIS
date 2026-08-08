# Makefile for Hack ALU (VHDL)

SIM ?= ghdl
TOPLEVEL_LANG ?= vhdl

# Point to your VHDL source file
VHDL_SOURCES += $(PWD)/../../Boolean_logic/*.vhd
VHDL_SOURCES += $(PWD)/../../GATES/*.vhd
VHDL_SOURCES += $(PWD)/../../Combinational_blocks/*.vhd

# The name of your VHDL entity (TOPLEVEL)
TOPLEVEL = hack_alu

# The name of your Python test file (without .py)
MODULE = test_hack_alu

include $(shell cocotb-config --makefiles)/Makefile.sim