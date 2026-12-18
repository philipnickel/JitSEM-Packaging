"""A ghost-vector halo and a PetscSF reduce on a ring of ranks, with mpi4py on the same MPI."""

import sys

import numpy as np
from mpi4py import MPI
from petsc4py import PETSc

comm = PETSc.COMM_WORLD
rank, size, n = comm.rank, comm.size, 4
# Each rank ghosts the first entry of both neighbours.
ghosts = sorted({((rank + 1) % size) * n, ((rank - 1) % size) * n} - set(range(rank * n, rank * n + n)))
vec = PETSc.Vec().createGhost(ghosts, (n, PETSc.DECIDE), comm=comm)
vec.setArray(np.arange(rank * n, rank * n + n, dtype=float))
vec.ghostUpdate(PETSc.InsertMode.INSERT, PETSc.ScatterMode.FORWARD)
with vec.localForm() as local:
    halo = local.getArray()[n:]
ok = list(halo.astype(int)) == ghosts
# Every rank adds 1 to the root of both neighbours.
sf = PETSc.SF().create(comm)
sf.setGraph(1, None, [(rank + 1) % size, 0, (rank - 1) % size, 0])
leaves, roots = np.ones(2), np.zeros(1)
sf.reduceBegin(MPI.DOUBLE, leaves, roots, MPI.SUM)
sf.reduceEnd(MPI.DOUBLE, leaves, roots, MPI.SUM)
ok = ok and roots[0] == 2
assert comm.tompi4py().allreduce(ok, op=MPI.LAND)
# PETSc's libraries (hypre, p4est, ParMETIS ...) must all be the ABI builds: none loads an
# implementation's own libmpi.
if sys.platform == "linux":
    with open("/proc/self/maps") as maps:
        native = sorted({line.split()[-1] for line in maps if "/libmpi.so" in line})
    assert not native, f"an implementation's libmpi is loaded: {native}"
PETSc.Sys.Print(f"halo and SF on {size} ranks: {MPI.Get_library_version().splitlines()[0]}")
