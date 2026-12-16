# One target per stage: make s0 ... make s9
# Targets are thin wrappers around scripts/ entry points; no logic here.
.PHONY: s0 s1 s2 s3 s4 s5 s6 s7 s8 s9
s0 s1 s2 s3 s4 s5 s6 s7 s8 s9:
	@echo "stage $@ not implemented yet"
