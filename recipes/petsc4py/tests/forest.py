"""DMFOREST on p4est (2D) and p8est (3D): refine the unit square and cube uniformly and count the cells."""

from petsc4py import PETSc

for kind, dim in (("p4est", 2), ("p8est", 3)):
    options = PETSc.Options()
    options["dm_forest_topology"] = "unit"
    options["dm_forest_initial_refinement"] = 2
    forest = PETSc.DM().create(comm=PETSc.COMM_WORLD)
    forest.setType(kind)
    forest.setFromOptions()
    forest.setUp()
    plex = forest.convert("plex")
    numbering = plex.getCellNumbering()
    owned = sum(1 for index in numbering.getIndices() if index >= 0)
    # The global count without mpi4py: a Vec with one entry per owned cell.
    cells = PETSc.Vec().createMPI((owned, PETSc.DECIDE), comm=plex.comm).getSize()
    assert plex.getDimension() == dim, (kind, plex.getDimension())
    assert cells == 4**dim, (kind, cells)
    PETSc.Sys.Print(f"{kind}: {cells} cells")
    for name in ("dm_forest_topology", "dm_forest_initial_refinement"):
        options.delValue(name)
