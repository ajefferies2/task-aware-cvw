SHELL := /bin/bash
ROOT := $(abspath ../..)
HERE := $(abspath .)
JOBS ?= 4
TASKS ?= 2
ENTRIES ?= 256
INDEX_BITS := $(shell python3 build_config.py --tasks '$(TASKS)' --entries '$(ENTRIES)' --field index_bits)
ifeq ($(strip $(INDEX_BITS)),)
$(error Invalid predictor configuration)
endif
override TASKS := $(shell python3 build_config.py --tasks '$(TASKS)' --field tasks)
ifeq ($(strip $(TASKS)),)
$(error Invalid TASKS: specify an integer from 1 through 256)
endif
override RAM_BYTES := $(shell python3 build_config.py --tasks '$(TASKS)' --field ram_bytes)
VERILATOR ?= verilator
CROSS_COMPILE ?= /opt/zephyr-sdk/riscv64-zephyr-elf/bin/riscv64-zephyr-elf-
RTL := $(ROOT)/src/cvw.sv $(filter-out $(ROOT)/src/cvw.sv,$(shell rg --files $(ROOT)/src -g '*.sv' | sort))
BUILD := build/tasks-$(TASKS)$(if $(filter-out 256,$(ENTRIES)),-entries-$(ENTRIES))
SW_BUILD := sw/build/tasks-$(TASKS)
SIM := $(BUILD)/obj_dir/Vtask_bpred_tb

.PHONY: all sim software run test
all: sim software
sim: $(SIM)

$(SIM): Makefile build_config.py task_bpred_tb.sv dpi.cpp config/config.vh $(RTL) $(wildcard $(ROOT)/config/shared/*.vh)
	mkdir -p $(BUILD)
	@$(VERILATOR) --binary --timing --assert --trace -Wno-fatal -j $(JOBS) \
	  --top-module task_bpred_tb --Mdir $(HERE)/$(BUILD)/obj_dir \
	  -DTASK_BPRED_INDEX_BITS=$(INDEX_BITS) -DBPRED_TASKS=$(TASKS) -DTASK_BPRED_RAM_BYTES=$(RAM_BYTES) \
	  -I$(HERE)/config -I$(ROOT)/config/shared \
	  $(RTL) $(HERE)/task_bpred_tb.sv $(HERE)/dpi.cpp > $(BUILD)/compile.log 2>&1 || { tail -n 80 $(BUILD)/compile.log; exit 1; }

software:
	$(MAKE) -C sw TASKS=$(TASKS) RAM_BYTES=$(RAM_BYTES) CROSS_COMPILE=$(CROSS_COMPILE)
	python3 bin_to_mem.py --ram-bytes $(RAM_BYTES) $(SW_BUILD)/workloads.bin $(SW_BUILD)/workloads.mem

run: all
	python3 run_experiments.py --entries $(ENTRIES) --tasks $(TASKS) --workloads 0 --quanta 16 --iterations 1024 --no-plot --output $(BUILD)/smoke_results

test: all
	TASKS=$(TASKS) bash tests/run_predictor_tests.sh
	python3 run_experiments.py --entries $(ENTRIES) --tasks $(TASKS) --quanta 1 16 --iterations 64 --no-plot --output $(BUILD)/test_results
