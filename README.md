# JitSEM-Packaging

What [JitSEM](https://github.com/philipnickel/JitSEM) stands on: other people's code, built our way,
and published to the conda channel **https://prefix.dev/philipnickel/jitsem-stack** for linux-64
and osx-arm64. JitSEM lists the channel and installs these packages; it builds none of them.

Every package that uses MPI is compiled against **MPICH 3.4.3** (MPI 3.1, `libmpi.so.12`), so it
runs on any MPICH-ABI library: Cray MPICH 8.1 on LUMI, Intel MPI, newer MPICH (below, "MPI").

| Recipe | Package | Source | What |
|---|---|---|---|
| `mpi4py/` | `mpi4py` 4.1.2 | PyPI sdist | mpi4py on MPICH 3.4, one abi3 package for Python 3.11 and newer |
| `hypre/` | `hypre` 3.2.1 | tag `v3.2.1` | hypre on MPICH 3.4, for PETSc's PCHYPRE and MFEM |
| `parmetis/` | `parmetis` 4.0.3 | release tarball + 2 patches | ParMETIS on MPICH 3.4, PETSc's default DMPlex partitioner |
| `gslib/` | `gslib` 1.0.9 | release tarball | Nek5000's gather-scatter and findpts library, for MFEM's `FindPointsGSLIB` |
| `caliper/` | `caliper` 2.15.0 | release tarball + 2 patches | LLNL Caliper, behind MFEM's `MFEM_PERF_*` regions |
| `libceed/` | `libceed` 1.1.2 | git commit | libCEED's processor backends, for MFEM's `ceed-cpu` device |
| `occa/` | `occa` 2.0.0 | git commit + 2 patches | The kernel language and JIT runtime of jitsem's kernels |
| `mfem/` | `mfem` 4.10.0 | tag `v4.10` | MFEM, shared, no HDF5, flag `arch:generic` (below) |
| `libsc/` | `libsc` 2.8.7 | release tarball | p4est's support library, MPI build |
| `p4est/` | `p4est` 2.8.7 | release tarball | The forest-of-octrees library, MPI build, for PETSc's DMFOREST (`p4est`, `p8est`) |
| `petsc/` | `petsc` 3.26.2 | [our fork](https://github.com/philipnickel/petsc), branch `jitsem`, one commit | PETSc with OCCA (`PETSC_DEVICE_OCCA`, `VECOCCA`), p4est, hypre and ParMETIS; no Fortran, MUMPS, ScaLAPACK, HDF5, FFTW, PT-Scotch or SuperLU_DIST |
| `petsc4py/` | `petsc4py` 3.26.2 | the same commit | One abi3 package for Python 3.11 and newer |
| `slepc/` | `slepc` 3.26.1 | release tarball | SLEPc on our PETSc |
| `slepc4py/` | `slepc4py` 3.26.1 | PyPI sdist | One abi3 package for Python 3.11 and newer |

PETSc, petsc4py, SLEPc and slepc4py carry `jitsem` and the fork commit in their build strings
(`real_jitsem_g<commit>_h…_N`, `jitsem_g<commit>_h…_N`); the other MPI packages carry
`mpi_mpich`. PETSc and SLEPc export their own commit's build, so whatever is built against them runs only with that build.
SLEPc is built here, not taken from conda-forge, because the OCCA device changes the layout of
PETSc's private Vec and Mat structs.

## MPI

The MPI packages are built against conda-forge's `mpich` 3.4.3, which stays in every environment
(laptops, the cloud, CI). MPICH 3.4 implements MPI 3.1, so nothing here calls an MPI-4 function
(`MPI_Isend_c`, `MPIX_*` ...) that Cray MPICH 8.1 (LUMI's default, MPICH 3.4) lacks; the PETSc
recipe's test checks that. PETSc requires `mpich` 3.4 at run time too: `petscsys.h` refuses to
compile against a newer MPICH's `mpi.h`. On a cluster the module's own `libmpi.so.12` is loaded in
its place with `LD_PRELOAD` (JitSEM's pixi activation does it when a cluster MPI module is loaded). `LD_PRELOAD`,
not `LD_LIBRARY_PATH`: conda-forge's linker writes `RPATH`, which wins over `LD_LIBRARY_PATH`.

conda-forge's MPI packages (its mpi4py, hypre, HDF5, MUMPS ...) require MPICH 4 or newer, which
PETSc's pin excludes; the ones jitsem needs are built here.
No Fortran MPI.

## Publishing

`.github/workflows/publish.yml` runs `pixi publish` on both platforms. It builds every package in
dependency order, runs the recipes' tests, and uploads what the channel lacks. A package whose file
is already on the channel is skipped, so **a change to a recipe or its source must raise that
recipe's `build`** (or its version). It runs on a recipe change on `main`, when the PETSc fork asks
(`repository_dispatch`, type `fork-updated`), weekly, and by hand. Pull requests build and test
only. Uploads use prefix.dev trusted publishing (OIDC): the channel trusts this repository's
`publish.yml`, and no key is stored.

A new commit of the fork's `jitsem` branch arrives as a Renovate pull request (`renovate.json`)
that moves `petsc_rev` in the petsc, petsc4py, slepc and slepc4py recipes. Its first seven
characters are in their build strings (`real_jitsem_g6126946_h…_0`), so no build number is raised,
and PETSc and SLEPc export that exact commit, so a SLEPc is never installed beside a PETSc it was not
built against. Renovate merges the pull request once its build and tests pass, and the merge
publishes. A red one stays open.

Locally:

```sh
pixi publish --dry-run --target-dir output   # what would be built, and the build strings
pixi publish --target-dir output             # build and test everything into ./output
```

## Compiler flags

**What is published is portable; what is measured is native** (JitSEM decision 2026-12-07).
Everything here is built with conda-forge's flags and nothing that names a processor, because a
package in the channel has to run on the machine of whoever installs it. jitsem's speed does not
come from these libraries: OCCA compiles the kernels when they first run, with
`OCCA_CXXFLAGS = "-O3 -march=native"`, for the machine they run on.

MFEM is the one package that is also measured, so its recipe has a build variant `arch`
(`generic` or `native`). Each build records it as a repodata v3 flag (CEP-45),
`mfem[flags=[arch:native]]`. Only `generic` is built and published here (`pixi.toml`); the
benchmark workspace builds `native` from this recipe for the machine that measures. The published
`mfem` is a v3 package, so the channel needs "Repodata v3 uploads" enabled.

`mfem` is also built with `-fno-builtin-strlen`. Installing a package rewrites the build prefix
inside its libraries to the real one and pads the rest with zero bytes. A string made from such a
path with a length the compiler worked out keeps the padding: MFEM's path to its libCEED kernels
did (linux-64, 2026-12-03). With the flag the length is measured when the program runs.

One compiler family everywhere: clang 21, with the glibc 2.28 sysroot on linux-64 and macOS 11.0
as the deployment target on osx-arm64 (`pixi.toml`).
