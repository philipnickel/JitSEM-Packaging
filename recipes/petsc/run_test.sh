#!/bin/bash
# conda-forge's run_test.sh (petsc-feedstock 6750f0a), without its CUDA branch.
set -exu

export PETSC_DIR=${PREFIX}
# mpicc_abi and mpicxx_abi do not read CC and CXX, only MPICH_CC and MPICH_CXX.
export MPICH_CC="$CC" MPICH_CXX="$CXX"

# this seems to significantly improve performance for mpich
# on CI, at least
export FI_PROVIDER=tcp

pkg-config --validate PETSc
pkg-config --cflags PETSc | grep -v isystem
pkg-config --cflags PETSc | grep -q -- -DMPI_ABI
pkg-config --libs PETSc

# show petscvariables, etc.
cat $PREFIX/lib/petsc/conf/petscvariables

cd tests

make ex1

make runex1 MPIEXEC=mpiexec

make exocca
make runexocca MPIEXEC=mpiexec
